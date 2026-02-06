"""
调度模块 - 智能代理选路
"""
import json
import random
from typing import List, Dict, Optional


class ProxyDispatcher:
    """代理调度器"""
    
    def __init__(self, pool_file: str = "data/pool.json"):
        """
        初始化调度器
        
        Args:
            pool_file: 代理池文件路径
        """
        self.pool_file = pool_file
        self.proxies = self._load_pool()
    
    def _load_pool(self) -> List[Dict]:
        """加载代理池"""
        try:
            with open(self.pool_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return data.get("proxies", [])
        except FileNotFoundError:
            print(f"⚠️  代理池文件不存在: {self.pool_file}")
            return []
    
    def reload_pool(self):
        """重新加载代理池"""
        self.proxies = self._load_pool()
        print(f"🔄 代理池已重载，当前 {len(self.proxies)} 个代理")
    
    def select(self, 
               country: Optional[str] = None, 
               max_latency: Optional[int] = None,
               strategy: str = "random") -> Optional[Dict]:
        """
        选择代理
        
        Args:
            country: 国家代码过滤 (例如: "US", "JP")
            max_latency: 最大延迟过滤 (毫秒)
            strategy: 选择策略 ("random", "low_latency", "round_robin")
        
        Returns:
            代理信息字典或None
        """
        # 过滤代理
        candidates = self._filter_proxies(country, max_latency)
        
        if not candidates:
            print("❌ 没有符合条件的代理")
            return None
        
        # 根据策略选择
        if strategy == "random":
            return random.choice(candidates)
        elif strategy == "low_latency":
            return min(candidates, key=lambda x: x.get("latency", 9999))
        elif strategy == "round_robin":
            # 简单实现：随机选择（完整版需要状态管理）
            return random.choice(candidates)
        else:
            return random.choice(candidates)
    
    def _filter_proxies(self, 
                       country: Optional[str] = None, 
                       max_latency: Optional[int] = None) -> List[Dict]:
        """
        过滤代理
        
        Args:
            country: 国家代码
            max_latency: 最大延迟
        
        Returns:
            过滤后的代理列表
        """
        filtered = self.proxies.copy()
        
        # 国家过滤
        if country:
            filtered = [p for p in filtered 
                       if p.get("country_code", "").upper() == country.upper()]
        
        # 延迟过滤
        if max_latency:
            filtered = [p for p in filtered 
                       if p.get("latency", 9999) <= max_latency]
        
        return filtered
    
    def get_stats(self) -> Dict:
        """
        获取代理池统计信息
        
        Returns:
            统计信息字典
        """
        if not self.proxies:
            return {
                "total": 0,
                "countries": [],
                "avg_latency": 0
            }
        
        countries = {}
        total_latency = 0
        
        for proxy in self.proxies:
            country = proxy.get("country", "unknown")
            countries[country] = countries.get(country, 0) + 1
            total_latency += proxy.get("latency", 0)
        
        return {
            "total": len(self.proxies),
            "countries": dict(sorted(countries.items(), key=lambda x: x[1], reverse=True)),
            "avg_latency": int(total_latency / len(self.proxies)) if self.proxies else 0
        }
    
    def get_proxy_url(self, 
                     country: Optional[str] = None, 
                     max_latency: Optional[int] = None) -> Optional[str]:
        """
        获取代理URL
        
        Args:
            country: 国家代码
            max_latency: 最大延迟
        
        Returns:
            SOCKS5代理URL或None
        """
        proxy = self.select(country, max_latency)
        if proxy:
            return f"socks5h://127.0.0.1:{proxy['port']}"
        return None


if __name__ == "__main__":
    # 测试调度器
    dispatcher = ProxyDispatcher()
    
    print("📊 代理池统计:")
    stats = dispatcher.get_stats()
    print(f"  总数: {stats['total']}")
    print(f"  平均延迟: {stats['avg_latency']}ms")
    print(f"  国家分布: {stats['countries']}")
    
    print("\n🔍 测试选择:")
    proxy = dispatcher.select()
    if proxy:
        print(f"  选中: {proxy['ip']} ({proxy['country']}) - {proxy['latency']}ms")
