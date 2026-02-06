"""
业务代理池 - 为不同业务场景提供定制化代理选择
"""
from typing import Optional, Dict
from .dispatcher import ProxyDispatcher


class BusinessPools:
    """业务代理池管理器"""
    
    def __init__(self, pool_file: str = "data/pool.json"):
        """
        初始化业务池
        
        Args:
            pool_file: 代理池文件路径
        """
        self.dispatcher = ProxyDispatcher(pool_file)
    
    def ai_pool(self, country: Optional[str] = None) -> Optional[str]:
        """
        AI调用专用代理池
        要求：低延迟、稳定
        
        Args:
            country: 国家代码（可选）
        
        Returns:
            SOCKS5代理URL
        """
        return self.dispatcher.get_proxy_url(
            country=country,
            max_latency=2000  # 调整为更现实的延迟阈值
        )
    
    def crawler_pool(self, country: Optional[str] = None) -> Optional[str]:
        """
        爬虫专用代理池
        要求：延迟可接受
        
        Args:
            country: 国家代码（可选）
        
        Returns:
            SOCKS5代理URL
        """
        return self.dispatcher.get_proxy_url(
            country=country,
            max_latency=1000  # 爬虫可接受较高延迟
        )
    
    def social_media_pool(self, country: Optional[str] = None) -> Optional[str]:
        """
        社媒运营专用代理池
        要求：特定地区、中等延迟
        
        Args:
            country: 国家代码（可选，建议指定）
        
        Returns:
            SOCKS5代理URL
        """
        return self.dispatcher.get_proxy_url(
            country=country,
            max_latency=600
        )
    
    def data_collection_pool(self, country: Optional[str] = None) -> Optional[str]:
        """
        数据采集专用代理池
        要求：高并发、延迟要求低
        
        Args:
            country: 国家代码（可选）
        
        Returns:
            SOCKS5代理URL
        """
        return self.dispatcher.get_proxy_url(
            country=country,
            max_latency=800
        )
    
    def get_by_type(self, pool_type: str, country: Optional[str] = None) -> Optional[str]:
        """
        根据类型获取代理
        
        Args:
            pool_type: 池类型 ("ai", "crawler", "social", "data")
            country: 国家代码（可选）
        
        Returns:
            SOCKS5代理URL
        """
        pools = {
            "ai": self.ai_pool,
            "crawler": self.crawler_pool,
            "social": self.social_media_pool,
            "data": self.data_collection_pool
        }
        
        pool_func = pools.get(pool_type.lower())
        if pool_func:
            return pool_func(country)
        
        print(f"⚠️  未知池类型: {pool_type}")
        return None


if __name__ == "__main__":
    # 测试业务池
    pools = BusinessPools()
    
    print("🤖 AI池测试:")
    ai_proxy = pools.ai_pool()
    print(f"  {ai_proxy}")
    
    print("\n🕷️  爬虫池测试:")
    crawler_proxy = pools.crawler_pool(country="US")
    print(f"  {crawler_proxy}")
