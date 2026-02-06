# ipip0.net 非官方 API 技术参考文档

> **免责声明**: 本文档基于 2026 年 2 月的技术分析生成。该 API 为 ipip0.net 网站内部使用，官方并未公开文档。使用时请遵守相关法律法规及网站服务条款，严禁高频滥用。

## 目录
1.  [API 核心机制](#1-api-核心机制)
2.  [IP 详情查询 API](#2-ip-详情查询-api)
3.  [全球延迟测试 API (高级)](#3-全球延迟测试-api-高级)
4.  [Python 集成示例](#4-python-集成示例)

---

## 1. API 核心机制
ipip0.net 采用 **Server-Side Rendering (SSR)** + **Client-Side Hydration** 的混合模式。
*   **页面访问**: 首次访问通过 HTML 返回数据。
*   **接口调用**: 网站虽然没有明显的 AJAX 翻页，但暴露出了一套完整的 RESTful 风格 JSON 接口，用于移动端或内部数据聚合。
*   **数据源**: 后端聚合了 Maxmind、IP2Location、IPInfo、DB-IP 等多个商业数据库，一次接口调用即可获取所有源的对比数据，无需分别请求第三方。

---

## 2. IP 详情查询 API

这是最核心的接口，提供关于 IP 地址的全方位信息。

### 接口定义
*   **Endpoint**: `https://ipip0.net/api/ip/{ip_address}`
*   **Method**: `GET`
*   **Auth**: 无需鉴权
*   **Header**: 建议携带标准 Browser User-Agent

### 请求参数
| 参数 | 类型 | 必填 | 示例 | 描述 |
|:---|:---|:---|:---|:---|
| `ip_address` | string | 是 | `8.8.8.8` | 目标 IPv4 或 IPv6 地址 |

### 响应详解 (`JSON`)
返回结果分为四个核心对象：

#### 2.1 `primary` (主数据)
网站认为最准确的聚合结果。
```json
"primary": {
    "ip": "8.8.8.8",
    "city": "Mountain View",          // 城市
    "region": "California",           // 省/州
    "country": "US",                  // 国家代码 (ISO 3166-1 alpha-2)
    "location": {
        "latitude": 37.4056,
        "longitude": -122.0775
    },
    "asn": {
        "number": 15169,              // ASN 号码
        "name": "GOOGLE",             // ASN 注册名称
        "org": "Google LLC"           // 组织名称
    },
    "timezone": "America/Los_Angeles" // 时区
}
```

#### 2.2 `flags` (属性标签)
用于程序快速进行业务判断的布尔值。
| 字段 | 含义 | 业务场景 |
|:---|:---|:---|
| `is_mobile` | 移动网络 | 判断是否为手机流量用户 |
| `is_proxy` | 代理 IP | 风控：识别代理/机场节点 |
| `is_vpn` | VPN | 风控：识别 VPN 用户 |
| `is_tor` | Tor 节点 | 风控：拦截匿名网络 |
| `is_hosting` | 机房/Hosting | 识别非真人用户/爬虫 |
| `is_anycast` | 任播 IP | 网络分析 |

#### 2.3 `computed` (计算画像)
| 字段 | 含义 | 范围/类型 |
|:---|:---|:---|
| `risk_score` | 风险评分 | 0-100 (分数越高越危险) |
| `abuse_score` | 滥用指数 | 0-100 |
| `bot_status` | 机器人类型 | `not_detected`, `good_bot`, `bad_bot` |

#### 2.4 `sources` (多源数据)
**原理**: 后端并行查询多个商业库后的原始结果。
```json
"sources": {
    "ipinfo": { "city": "xxx", "country": "xxx" },
    "maxmind": { "city": "xxx", "country": "xxx" },
    "db-ip": { ... },
    "ip2location": { ... }
}
```

---

## 3. 全球延迟测试 API (高级)
**原理**: 这是一个“异步任务”系统。由 `ipip0.net` 前端向第三方 `globalping.io` 发起任务，然后轮询 `ipip0.net` 后端获取结果。

### 步骤 A: 创建测试任务
直接调用底层 Globalping API。
*   **URL**: `https://api.globalping.io/v1/measurements`
*   **Method**: `POST`
*   **Payload**:
    ```json
    {
      "type": "ping",
      "target": "1.1.1.1",       // 目标 IP
      "locations": [             // 指定测试源节点
        { "country": "HK", "limit": 1 },  // 香港
        { "country": "US", "limit": 1 }   // 美国
      ]
    }
    ```
*   **Response**: `{"id": "measurement_id_xxx"}`

### 步骤 B: 获取测试结果
通过 ipip0 代理接口轮询。
*   **URL**: `https://ipip0.net/api/ping/measurements/{measurement_id_xxx}`
*   **Method**: `GET`
*   **Response**:
    ```json
    {
      "status": "finished", // 或 "in_progress"
      "results": [
        {
           "probe": { "city": "Hong Kong", "country": "HK" },
           "latency_ms": 15.5
        }
      ]
    }
    ```

---

## 4. Python 集成示例
该脚本封装了上述所有逻辑，可直接运行。

```python
import requests
import time

class Ipip0Client:
    def __init__(self):
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0 Safari/537.36"
        }

    def get_ip_info(self, ip):
        """核心功能：获取 IP 详情及多源数据"""
        try:
            url = f"https://ipip0.net/api/ip/{ip}"
            resp = requests.get(url, headers=self.headers)
            if resp.status_code == 200:
                data = resp.json()
                print(f"[+] IP: {data['primary']['ip']} ({data['primary']['country']})")
                print(f"    Risk Score: {data['computed']['risk_score']}")
                print(f"    Is Proxy? {data['flags']['is_proxy']}")
                return data
            return None
        except Exception as e:
            print(f"[-] Error: {e}")
            return None

    def run_ping_test(self, ip):
        """高级功能：全球 Ping 测试"""
        # 1. Start Task
        print("[*] Starting Global Ping...")
        init_resp = requests.post("https://api.globalping.io/v1/measurements", json={
            "type": "ping", "target": ip,
            "locations": [{"country": "CN", "limit": 2}, {"country": "US", "limit": 2}]
        })
        if init_resp.status_code != 202:
            return
        
        mid = init_resp.json()['id']
        
        # 2. Poll Results
        for _ in range(10):
            time.sleep(1.5)
            res_resp = requests.get(f"https://ipip0.net/api/ping/measurements/{mid}")
            data = res_resp.json()
            if data['status'] == 'finished':
                print("[+] Ping Results:")
                for r in data['results']:
                    print(f"    {r['probe']['city']} ({r['country_code']}): {r['latency_ms']}ms")
                break

if __name__ == "__main__":
    client = Ipip0Client()
    client.get_ip_info("8.8.8.8")
    client.run_ping_test("8.8.8.8")
```
