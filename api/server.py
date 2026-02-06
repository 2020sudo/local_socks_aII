"""
API服务层 - 提供HTTP接口访问代理池
前后端分离版本
"""
from flask import Flask, jsonify, request, render_template
from datetime import datetime
import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.pools import BusinessPools
from core.scanner import scan_port_range, save_pool
from core.dispatcher import ProxyDispatcher

# 配置模板和静态文件目录
template_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'templates')
static_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'static')

app = Flask(__name__, template_folder=template_dir, static_folder=static_dir)

# 开发模式下禁用静态文件缓存
app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 0

# 初始化业务池
pools = BusinessPools()
dispatcher = ProxyDispatcher()


def get_flag(country_code):
    """获取国家旗帜emoji"""
    flags = {
        'US': '🇺🇸', 'JP': '🇯🇵', 'DE': '🇩🇪', 'GB': '🇬🇧', 'FR': '🇫🇷',
        'SG': '🇸🇬', 'KR': '🇰🇷', 'HK': '🇭🇰', 'TW': '🇹🇼', 'CA': '🇨🇦',
        'AU': '🇦🇺', 'NL': '🇳🇱', 'RU': '🇷🇺', 'IN': '🇮🇳', 'BR': '🇧🇷'
    }
    return flags.get(country_code, '🌍')


# 注册模板函数
app.jinja_env.globals.update(get_flag=get_flag)


@app.route('/favicon.ico')
def favicon():
    return app.send_static_file('favicon.ico')


@app.route('/')
def index():
    """API首页"""
    stats = dispatcher.get_stats()
    return render_template('index.html', stats=stats)


@app.route('/dashboard')
def dashboard():
    """可视化大屏"""
    stats = dispatcher.get_stats()
    proxies = dispatcher.proxies
    current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    return render_template('dashboard.html', 
                         stats=stats, 
                         proxies=proxies, 
                         current_time=current_time)


@app.route('/api/country-stats')
def country_stats():
    """
    获取各国家代理数量统计
    返回: {"JP": 5, "US": 3, "DE": 2}
    """
    stats = {}
    for proxy in dispatcher.proxies:
        code = proxy.get('country_code', 'XX')
        if code and code != 'unknown':
            stats[code] = stats.get(code, 0) + 1
    return jsonify(stats)


@app.route('/test/<int:port>')
def test_single(port):
    """
    测试单个代理连接
    返回: {"success": bool, "latency": int, "port": int}
    """
    import requests
    import time
    
    proxy = f"socks5h://127.0.0.1:{port}"
    proxies = {
        "http": proxy,
        "https": proxy
    }
    
    try:
        start_time = time.time()
        response = requests.get(
            "https://www.google.com/generate_204",
            proxies=proxies,
            timeout=10
        )
        latency = int((time.time() - start_time) * 1000)
        
        if response.status_code in [200, 204]:
            # 更新 dispatcher 中的延迟值
            for p in dispatcher.proxies:
                if p['port'] == port:
                    p['latency'] = latency
                    p['last_check'] = int(time.time())
                    break
            
            return jsonify({
                "success": True,
                "latency": latency,
                "port": port
            })
        else:
            return jsonify({
                "success": False,
                "error": f"HTTP {response.status_code}",
                "port": port
            })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)[:100],
            "port": port
        })


@app.route('/test/all')
def test_all():
    """
    批量测试所有代理
    返回: {"results": [...], "success_count": int, "total": int}
    """
    from concurrent.futures import ThreadPoolExecutor, as_completed
    import requests
    import time
    
    def test_proxy(proxy_info):
        port = proxy_info['port']
        proxy = f"socks5h://127.0.0.1:{port}"
        proxies = {
            "http": proxy,
            "https": proxy
        }
        
        try:
            start_time = time.time()
            response = requests.get(
                "https://www.google.com/generate_204",
                proxies=proxies,
                timeout=10
            )
            latency = int((time.time() - start_time) * 1000)
            
            if response.status_code in [200, 204]:
                return {"port": port, "success": True, "latency": latency}
            else:
                return {"port": port, "success": False, "error": f"HTTP {response.status_code}"}
        except Exception as e:
            return {"port": port, "success": False, "error": str(e)[:50]}
    
    results = []
    success_count = 0
    
    with ThreadPoolExecutor(max_workers=10) as executor:
        futures = {executor.submit(test_proxy, p): p for p in dispatcher.proxies}
        
        for future in as_completed(futures):
            result = future.result()
            results.append(result)
            
            if result.get('success'):
                success_count += 1
                # 更新 dispatcher 中的延迟值
                for p in dispatcher.proxies:
                    if p['port'] == result['port']:
                        p['latency'] = result['latency']
                        p['last_check'] = int(time.time())
                        break
    
    return jsonify({
        "results": results,
        "success_count": success_count,
        "total": len(dispatcher.proxies)
    })


@app.route('/get')
def get_proxy():
    """
    获取代理
    参数:
        - type: 业务类型 (ai, crawler, social, data)
        - country: 国家代码 (可选)
    """
    pool_type = request.args.get('type', 'ai')
    country = request.args.get('country', None)
    
    proxy_url = pools.get_by_type(pool_type, country)
    
    if proxy_url:
        port = int(proxy_url.split(':')[-1])
        proxy_info = None
        for p in dispatcher.proxies:
            if p['port'] == port:
                proxy_info = p
                break
        
        return jsonify({
            "success": True,
            "proxy": proxy_url,
            "info": proxy_info
        })
    else:
        return jsonify({
            "success": False,
            "error": "没有可用的代理"
        }), 404


@app.route('/stats')
def get_stats():
    """获取代理池统计信息"""
    stats = dispatcher.get_stats()
    return jsonify({
        "success": True,
        "stats": stats,
        "proxies": dispatcher.proxies
    })


@app.route('/scan')
def scan_proxies():
    """
    扫描端口
    参数:
        - start: 起始端口 (默认: 10000)
        - end: 结束端口 (默认: 10200)
    """
    start_port = int(request.args.get('start', 10000))
    end_port = int(request.args.get('end', 10200))
    
    proxies = scan_port_range(start_port, end_port, max_workers=10)
    
    if proxies:
        save_pool(proxies)
        dispatcher.reload_pool()
        pools.dispatcher.reload_pool()
        
        return jsonify({
            "success": True,
            "scanned": len(proxies),
            "proxies": proxies
        })
    else:
        return jsonify({
            "success": False,
            "error": "未发现有效代理"
        }), 404


@app.route('/reload')
def reload_pool():
    """重新加载代理池"""
    dispatcher.reload_pool()
    pools.dispatcher.reload_pool()
    
    return jsonify({
        "success": True,
        "message": "代理池已重载",
        "total": len(dispatcher.proxies)
    })


@app.route('/health')
def health_check():
    """健康检查"""
    total_proxies = len(dispatcher.proxies)
    
    return jsonify({
        "success": True,
        "healthy": total_proxies > 0,
        "total_proxies": total_proxies
    })


@app.route('/list')
def list_proxies():
    """
    列出所有代理
    参数:
        - country: 国家代码过滤 (可选)
        - max_latency: 最大延迟过滤 (可选)
    """
    country = request.args.get('country', None)
    max_latency = request.args.get('max_latency', None)
    
    if max_latency:
        max_latency = int(max_latency)
    
    filtered = dispatcher._filter_proxies(country, max_latency)
    
    return jsonify({
        "success": True,
        "total": len(filtered),
        "proxies": filtered
    })


@app.errorhandler(404)
def not_found(error):
    """404错误处理"""
    return jsonify({
        "success": False,
        "error": "接口不存在"
    }), 404


@app.errorhandler(500)
def internal_error(error):
    """500错误处理"""
    return jsonify({
        "success": False,
        "error": "服务器内部错误"
    }), 500


if __name__ == '__main__':
    print("🚀 代理池API服务启动中...")
    print("📍 本机访问: http://127.0.0.1:5000")
    print("📍 局域网访问: http://0.0.0.0:5000")
    print("📖 Dashboard: http://[你的IP]:5000/dashboard")
    
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True
    )
