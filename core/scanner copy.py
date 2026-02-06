"""
端口扫描模块 - 批量探测端口并记录质量
"""
import requests
import time
import json
from typing import List, Dict, Optional

def test_port(port: int, timeout: int = 10) -> Optional[Dict]:
    """
    测试单个端口的代理质量
    
    测试逻辑:
    1. 使用 Google generate_204 测试真实连接延迟
    2. 使用 ip-api.com 获取地理位置信息
    
    Args:
        port: SOCKS5代理端口
        timeout: 超时时间（秒）
    
    Returns:
        代理信息字典或None（如果失败）
    """
    proxy = f"socks5h://127.0.0.1:{port}"
    proxies = {
        "http": proxy,
        "https": proxy
    }
    
    try:
        # Step 1: 使用 Google 204 测试真实延迟 (最轻量级连接测试)
        start_time = time.time()
        latency_response = requests.get(
            "https://www.google.com/generate_204",
            proxies=proxies,
            timeout=timeout
        )
        latency = int((time.time() - start_time) * 1000)
        
        # 检查连接是否成功 (204 = No Content, 正常响应)
        if latency_response.status_code not in [200, 204]:
            print(f"⚠️ Port {port}: Google 204 returned {latency_response.status_code}")
            return None
        
        # Step 2: 获取IP地理位置信息 (单独请求，不计入延迟)
        geo_response = requests.get(
            "http://ip-api.com/json/",
            proxies=proxies,
            timeout=timeout
        )
        
        if geo_response.status_code == 200:
            data = geo_response.json()
            return {
                "port": port,
                "ip": data.get("query", "unknown"),
                "country": data.get("country", "unknown"),
                "country_code": data.get("countryCode", "unknown"),
                "city": data.get("city", "unknown"),
                "isp": data.get("isp", "unknown"),
                "latency": latency,  # 这是真实的Google延迟
                "status": "active",
                "last_check": int(time.time())
            }
        else:
            # 即使 ip-api 失败，也返回基本信息
            return {
                "port": port,
                "ip": "unknown",
                "country": "unknown",
                "country_code": "XX",
                "city": "unknown",
                "isp": "unknown",
                "latency": latency,
                "status": "active",
                "last_check": int(time.time())
            }
            
    except Exception as e:
        print(f"❌ Port {port} failed: {str(e)}")
        return None
    
    return None


def scan_port_range(start_port: int = 10000, end_port: int = 10200, 
                    max_workers: int = 10) -> List[Dict]:
    """
    批量扫描端口范围
    
    Args:
        start_port: 起始端口
        end_port: 结束端口
        max_workers: 最大并发数
    
    Returns:
        有效代理列表
    """
    from concurrent.futures import ThreadPoolExecutor, as_completed
    
    print(f"🔍 开始扫描端口范围 {start_port}-{end_port}...")
    
    valid_proxies = []
    
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {executor.submit(test_port, port): port 
                  for port in range(start_port, end_port + 1)}
        
        for future in as_completed(futures):
            result = future.result()
            if result:
                valid_proxies.append(result)
                print(f"✅ Port {result['port']}: {result['ip']} ({result['country']}) - {result['latency']}ms")
    
    print(f"\n📊 扫描完成: 发现 {len(valid_proxies)} 个有效代理")
    return valid_proxies


def save_pool(proxies: List[Dict], filename: str = "data/pool.json"):
    """
    保存代理池到文件
    
    Args:
        proxies: 代理列表
        filename: 保存文件路径
    """
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump({
            "proxies": proxies,
            "total": len(proxies),
            "updated_at": int(time.time())
        }, f, indent=2, ensure_ascii=False)
    
    print(f"💾 代理池已保存到 {filename}")


def load_pool(filename: str = "data/pool.json") -> List[Dict]:
    """
    从文件加载代理池
    
    Args:
        filename: 文件路径
    
    Returns:
        代理列表
    """
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            data = json.load(f)
            return data.get("proxies", [])
    except FileNotFoundError:
        print(f"⚠️  文件不存在: {filename}")
        return []


if __name__ == "__main__":
    # 测试扫描
    proxies = scan_port_range(10000, 10020, max_workers=5)
    if proxies:
        save_pool(proxies)
