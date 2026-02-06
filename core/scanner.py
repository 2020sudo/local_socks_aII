"""
端口扫描模块 - 批量探测端口并记录质量

重构说明:
- 使用可插拔的 IPProvider 系统
- 默认使用 IPIP0Provider (非官方API)，支持降级到 ip-api.com
"""
import requests
import time
import json
from typing import List, Dict, Optional

# 导入可插拔的 Provider 系统
from core.ip_provider import (
    IPProvider, 
    IPIP0Provider, 
    IPAPIProvider, 
    FallbackProvider,
    resolve_proxy_ip
)


def test_port(port: int, timeout: int = 10, 
              provider: Optional[IPProvider] = None) -> Optional[Dict]:
    """
    测试单个端口的代理质量
    
    测试逻辑:
    1. 使用 Google generate_204 测试真实连接延迟
    2. 通过轻量服务获取代理出口 IP
    3. 使用 IPProvider 获取丰富的地理/风险信息
    
    Args:
        port: SOCKS5代理端口
        timeout: 超时时间（秒）
        provider: IP信息提供者（可选，默认使用 IPIP0 + ip-api 降级）
    
    Returns:
        代理信息字典或None（如果失败）
    """
    proxy_url = f"socks5h://127.0.0.1:{port}"
    proxies = {"http": proxy_url, "https": proxy_url}
    
    # 初始化默认 Provider（带降级）
    if provider is None:
        provider = FallbackProvider([
            IPIP0Provider(timeout=timeout),
            IPAPIProvider(timeout=timeout)
        ])
    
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
        
        # Step 2: 获取代理出口 IP（通过代理访问轻量服务）
        exit_ip = resolve_proxy_ip(proxy_url, timeout=timeout)
        if not exit_ip:
            print(f"⚠️ Port {port}: Failed to resolve exit IP")
            return None
        
        # Step 3: 使用 Provider 获取 IP 详细信息（直接访问，不走代理）
        ip_info = provider.get_ip_info(exit_ip)
        
        if ip_info:
            return {
                "port": port,
                "ip": ip_info.ip,
                "country": ip_info.country,
                "country_code": ip_info.country_code,
                "city": ip_info.city,
                "region": ip_info.region,
                "isp": ip_info.isp,
                "org": ip_info.org,
                "asn": ip_info.asn,
                "is_proxy": ip_info.is_proxy,
                "is_hosting": ip_info.is_hosting,
                "is_mobile": ip_info.is_mobile,
                "is_vpn": ip_info.is_vpn,
                "is_tor": ip_info.is_tor,
                "is_anycast": ip_info.is_anycast,
                "risk_score": ip_info.risk_score,
                "latency": latency,
                "status": "active",
                "last_check": int(time.time()),
                "provider": provider.name
            }
        else:
            # Provider 全部失败，返回基本信息
            return {
                "port": port,
                "ip": exit_ip,
                "country": "unknown",
                "country_code": "XX",
                "city": "unknown",
                "isp": "unknown",
                "latency": latency,
                "status": "active",
                "last_check": int(time.time()),
                "provider": "none"
            }
            
    except Exception as e:
        print(f"❌ Port {port} failed: {str(e)}")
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
