"""
示例：如何在业务代码中使用代理池
"""
import requests
import sys
import os

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.pools import BusinessPools


def example_ai_call():
    """AI调用示例"""
    pools = BusinessPools()
    
    # 获取AI专用代理
    proxy_url = pools.ai_pool()
    
    if proxy_url:
        proxies = {
            "http": proxy_url,
            "https": proxy_url
        }
        
        print(f"🤖 使用代理: {proxy_url}")
        
        try:
            # 示例：调用OpenAI API
            response = requests.get(
                "https://api.ipify.org?format=json",
                proxies=proxies,
                timeout=10
            )
            
            print(f"✅ 请求成功，出口IP: {response.json()}")
        except Exception as e:
            print(f"❌ 请求失败: {e}")
    else:
        print("❌ 没有可用的代理")


def example_crawler():
    """爬虫示例"""
    pools = BusinessPools()
    
    # 获取美国代理
    proxy_url = pools.crawler_pool(country="US")
    
    if proxy_url:
        proxies = {
            "http": proxy_url,
            "https": proxy_url
        }
        
        print(f"🕷️  使用代理: {proxy_url}")
        
        try:
            response = requests.get(
                "https://httpbin.org/ip",
                proxies=proxies,
                timeout=10
            )
            
            print(f"✅ 爬取成功: {response.json()}")
        except Exception as e:
            print(f"❌ 爬取失败: {e}")
    else:
        print("❌ 没有可用的美国代理")


def example_api_call():
    """通过API服务调用示例"""
    
    # 获取代理
    response = requests.get("http://127.0.0.1:5000/get?type=ai")
    
    if response.status_code == 200:
        data = response.json()
        if data['success']:
            proxy_url = data['proxy']
            
            print(f"🌐 从API获取代理: {proxy_url}")
            
            # 使用代理
            proxies = {
                "http": proxy_url,
                "https": proxy_url
            }
            
            try:
                r = requests.get(
                    "https://api.ipify.org?format=json",
                    proxies=proxies,
                    timeout=10
                )
                print(f"✅ 当前出口IP: {r.json()}")
            except Exception as e:
                print(f"❌ 请求失败: {e}")
    else:
        print("❌ API服务未启动或无可用代理")


if __name__ == "__main__":
    print("=" * 50)
    print("代理池使用示例")
    print("=" * 50)
    
    print("\n示例1: AI调用")
    print("-" * 50)
    example_ai_call()
    
    print("\n示例2: 爬虫调用")
    print("-" * 50)
    example_crawler()
    
    print("\n示例3: API服务调用")
    print("-" * 50)
    example_api_call()
