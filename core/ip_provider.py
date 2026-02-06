"""
IP Provider 模块 - 可插拔的 IP 信息查询接口

设计原则:
- 抽象基类定义统一接口
- 非官方 API 与核心逻辑分离，便于日后替换
- 支持直接查询（不走代理）以提升速度和稳定性
"""
import requests
import time
from abc import ABC, abstractmethod
from typing import Dict, Optional
from dataclasses import dataclass


@dataclass
class IPInfo:
    """标准化的 IP 信息数据结构"""
    ip: str
    country: str = "unknown"
    country_code: str = "XX"
    city: str = "unknown"
    region: str = "unknown"
    isp: str = "unknown"
    asn: Optional[int] = None
    org: str = "unknown"
    is_proxy: Optional[bool] = None
    is_hosting: Optional[bool] = None
    is_mobile: Optional[bool] = None
    is_vpn: Optional[bool] = None
    is_tor: Optional[bool] = None
    is_anycast: Optional[bool] = None
    risk_score: Optional[int] = None
    raw_data: Optional[Dict] = None  # 保留原始响应，便于调试


class IPProvider(ABC):
    """
    IP 信息提供者抽象基类
    
    所有 Provider 必须实现 get_ip_info 方法
    """
    
    @abstractmethod
    def get_ip_info(self, ip: str) -> Optional[IPInfo]:
        """
        查询 IP 信息
        
        Args:
            ip: 目标 IP 地址
        
        Returns:
            IPInfo 对象或 None（查询失败时）
        """
        pass
    
    @property
    @abstractmethod
    def name(self) -> str:
        """Provider 名称，用于日志和调试"""
        pass


class IPIP0Provider(IPProvider):
    """
    IPIP0.net 非官方 API Provider
    
    ⚠️ 警告: 这是非官方 API，可能随时失效
    
    策略:
    1. 直接查询 ipip0.net API（不走代理）
    2. 返回丰富的 IP 画像数据（风险评分、代理检测等）
    """
    
    BASE_URL = "https://ipip0.net/api/ip"
    
    # 常用国家名称到 ISO 代码的映射
    COUNTRY_MAP = {
        "Japan": "JP",
        "United States": "US",
        "Germany": "DE", 
        "United Kingdom": "GB",
        "France": "FR",
        "Canada": "CA",
        "Australia": "AU",
        "Singapore": "SG",
        "Hong Kong": "HK",
        "South Korea": "KR", 
        "Korea": "KR",
        "Netherlands": "NL",
        "Switzerland": "CH",
        "Sweden": "SE",
        "Norway": "NO",
        "Finland": "FI",
        "Italy": "IT",
        "Spain": "ES",
        "Brazil": "BR",
        "India": "IN",
        "Russia": "RU",
        "China": "CN",
        "Taiwan": "TW",
        "Malaysia": "MY",
        "Indonesia": "ID",
        "Thailand": "TH",
        "Vietnam": "VN"
    }
    
    def __init__(self, timeout: int = 10):
        self.timeout = timeout
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0 Safari/537.36"
        }
    
    @property
    def name(self) -> str:
        return "IPIP0 (Unofficial)"
    
    def get_ip_info(self, ip: str) -> Optional[IPInfo]:
        """
        通过 ipip0.net API 查询 IP 信息
        
        注意: 此方法直接访问 API，不使用代理
        """
        try:
            url = f"{self.BASE_URL}/{ip}"
            response = requests.get(
                url, 
                headers=self.headers, 
                timeout=self.timeout
            )
            
            if response.status_code != 200:
                print(f"⚠️ IPIP0 API returned {response.status_code} for {ip}")
                return None
            
            data = response.json()
            if not isinstance(data, dict):
                print(f"⚠️ IPIP0 API returned non-dict response for {ip}: {data}")
                return None
            
            # 安全获取嵌套字典
            primary = data.get("primary")
            if not isinstance(primary, dict):
                primary = {}
                
            flags = data.get("flags")
            if not isinstance(flags, dict):
                flags = {}
                
            computed = data.get("computed")
            if not isinstance(computed, dict):
                computed = {}
                
            asn_data = primary.get("asn")
            if not isinstance(asn_data, dict):
                asn_data = {}
            
            # 映射国家代码
            country_name = primary.get("country", "unknown")
            country_code = self.COUNTRY_MAP.get(country_name, "XX")
            
            # Fallback for ISP/Org if unknown (IPIP0 often misses this for some ranges)
            isp = asn_data.get("name", "unknown")
            org = asn_data.get("org", "unknown")
            
            if (isp == "unknown" or org == "unknown") and ip:
                try:
                    # Quick fallback to ip-api.com for ISP/Org data
                    # Use short timeout to avoid blocking
                    ipapi_url = f"http://ip-api.com/json/{ip}?fields=isp,org"
                    fallback_resp = requests.get(ipapi_url, timeout=3)
                    if fallback_resp.status_code == 200:
                        fallback_data = fallback_resp.json()
                        if isp == "unknown":
                            isp = fallback_data.get("isp", "unknown")
                        if org == "unknown":
                            org = fallback_data.get("org", "unknown")
                except Exception:
                    # Ignore fallback errors, keep original data
                    pass

            return IPInfo(
                ip=primary.get("ip", ip),
                country=country_name,
                country_code=country_code,
                city=primary.get("city", "unknown"),
                region=primary.get("region", "unknown"),
                isp=isp,
                asn=asn_data.get("number"),
                org=org,
                is_proxy=flags.get("is_proxy"),
                is_hosting=flags.get("is_hosting"),
                is_mobile=flags.get("is_mobile"),
                is_vpn=flags.get("is_vpn"),
                is_tor=flags.get("is_tor"),
                is_anycast=flags.get("is_anycast"),
                risk_score=computed.get("risk_score"),
                raw_data=data
            )
            
        except requests.RequestException as e:
            print(f"❌ IPIP0 request failed for {ip}: {e}")
            return None
        except (KeyError, ValueError, TypeError, AttributeError) as e:
            print(f"❌ IPIP0 parse error for {ip}: {e}")
            return None


class IPAPIProvider(IPProvider):
    """
    ip-api.com Provider (原始实现，作为备用)
    
    特点:
    - 免费、稳定
    - 信息较少（无风险评分、代理检测）
    """
    
    BASE_URL = "http://ip-api.com/json"
    
    def __init__(self, timeout: int = 10, proxies: Optional[Dict] = None):
        self.timeout = timeout
        self.proxies = proxies  # 可选：通过代理查询
    
    @property
    def name(self) -> str:
        return "ip-api.com"
    
    def get_ip_info(self, ip: str) -> Optional[IPInfo]:
        """通过 ip-api.com 查询 IP 信息"""
        try:
            url = f"{self.BASE_URL}/{ip}" if ip else self.BASE_URL
            response = requests.get(
                url,
                proxies=self.proxies,
                timeout=self.timeout
            )
            
            if response.status_code != 200:
                return None
            
            data = response.json()
            if not isinstance(data, dict):
                return None
                
            if data.get("status") != "success":
                return None
            
            return IPInfo(
                ip=data.get("query", ip),
                country=data.get("country", "unknown"),
                country_code=data.get("countryCode", "XX"),
                city=data.get("city", "unknown"),
                region=data.get("regionName", "unknown"),
                isp=data.get("isp", "unknown"),
                org=data.get("org", "unknown"),
                raw_data=data
            )
            
        except Exception as e:
            print(f"❌ ip-api request failed: {e}")
            return None


class FallbackProvider(IPProvider):
    """
    故障转移 Provider
    
    按顺序尝试多个 Provider，直到成功
    """
    
    def __init__(self, providers: list):
        self.providers = providers
    
    @property
    def name(self) -> str:
        names = [p.name for p in self.providers]
        return f"Fallback({' -> '.join(names)})"
    
    def get_ip_info(self, ip: str) -> Optional[IPInfo]:
        for provider in self.providers:
            result = provider.get_ip_info(ip)
            if result:
                return result
        return None


# ============================================================
# 辅助函数：获取代理的出口 IP
# ============================================================

def resolve_proxy_ip(proxy_url: str, timeout: int = 10) -> Optional[str]:
    """
    通过轻量级服务获取代理的出口 IP
    
    Args:
        proxy_url: SOCKS5 代理地址，如 "socks5h://127.0.0.1:10001"
        timeout: 超时时间
    
    Returns:
        出口 IP 地址字符串，或 None
    """
    proxies = {"http": proxy_url, "https": proxy_url}
    
    # 使用多个后备服务，按可靠性排序
    endpoints = [
        "http://ip-api.com/line?fields=query",  # 最轻量，仅返回 IP
        "https://api.ipify.org",
        "https://icanhazip.com",
    ]
    
    for endpoint in endpoints:
        try:
            response = requests.get(endpoint, proxies=proxies, timeout=timeout)
            if response.status_code == 200:
                return response.text.strip()
        except Exception:
            continue
    
    return None
