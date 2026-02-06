# 📘 本地多端口代理池系统

一个基于 Windows + Clash 的本地代理管理和调度系统，支持多场景业务代理分配。

## ✨ 特性

- ✅ **可视化监控** - 实时大屏，支持国家旗帜显示 🇯🇵🇺🇸🇩🇪
- ✅ **前端分离** - 基于 Jinja2 模板引擎，易于定制和维护
- ✅ **交互式表格** - 支持任意列升降排序 (IP/数值智能排序) ↕️
- ✅ **局域网访问** - 支持 iPhone/Android/其他设备连接管理
- ✅ **本地化部署** - 无需云服务，完全本地运行
- ✅ **多端口映射** - 一节点一端口，独立IP出口
- ✅ **智能调度** - 支持按国家、延迟、业务类型筛选
- ✅ **业务定制** - AI、爬虫、社媒等场景专用池
- ✅ **多源IP识别** - 集成 IPIP0/IP-API，提供精准画像 (风险评分 🛡️, Usage Type 🏷️)
- ✅ **HTTP API** - 统一接口，便于集成

## 📦 系统架构

```
业务系统 → API服务 (Flask) → 调度层 → 多端口池 → Clash → 订阅源
             ↓
        HTML模板 (Dashboard/Docs)
```

## 🔧 环境要求

- Windows 10+
- Python 3.9+
- Clash Verge (已配置listeners)

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置 Clash

确保 Clash Verge 已启动，并在配置中添加 listeners：

```yaml
# 在 Clash 配置中添加
listeners:
  - name: proxy-pool-10000
    type: socks
    port: 10000
    proxy: 节点1
  - name: proxy-pool-10001
    type: socks
    port: 10001
    proxy: 节点2
  # ... 更多端口
```

或使用 Script 自动生成（推荐）。

### 3. 扫描可用端口

```bash
python main.py scan --start 10000 --end 10050
```

### 4. 启动 API 服务

```bash
python main.py server
```

服务启动后：
- 📍 **本机访问**: http://127.0.0.1:5000
- 📍 **局域网访问**: http://[你的IP]:5000 (支持手机访问)
- 🖥️ **监控大屏**: http://127.0.0.1:5000/dashboard

## 📖 API 使用文档

### 🖥️ 可视化监控 (Dashboard)

访问 `/dashboard` 查看实时大屏，包含：
- 活跃代理统计
- 平均延迟分析
- 国家分布 (支持 Windows 彩色标签和 iOS 国旗 Emoji)
- 详细代理列表 (IP, ISP, 延迟状态)

### 获取代理

```http
GET /get?type=ai&country=US
```

**参数：**
- `type`: 业务类型
  - `ai`: 低延迟优化 (<2000ms)，适合 OpenAI/Claude
  - `crawler`: 稳定性优化 (<3000ms)，适合爬虫
  - `social`: 速度优化 (<2000ms)，适合社媒
  - `data`: 吞吐量优化 (<2500ms)，适合数据采集
- `country`: 国家代码 (可选，例如 `US`, `JP`)

### 代理池统计

```http
GET /stats
```

包含完整代理列表和统计概览。

### 列出所有代理

```http
GET /list?country=US&max_latency=1000
```

**参数：**
- `country`: 国家过滤
- `max_latency`: 最大延迟过滤(ms)

### 扫描端口

```http
GET /scan?start=10000&end=10100
```

### 其他接口
- `GET /reload`: 重载配置
- `GET /health`: 健康检查

## 💻 代码示例

### Python 直接调用

```python
from core.pools import BusinessPools

# 初始化业务池
pools = BusinessPools()

# 获取AI专用代理 (自动筛选低延迟)
proxy_url = pools.ai_pool(country="US")

# 使用代理
import requests
proxies = {
    "http": proxy_url,
    "https": proxy_url
}
response = requests.get("https://api.openai.com/...", proxies=proxies)
```

### 通过 API 调用

```python
import requests

# 获取代理
response = requests.get("http://127.0.0.1:5000/get?type=ai")
data = response.json()

if data['success']:
    proxy_url = data['proxy']
    # ...
```

## 📁 项目结构

```
local_socks_aII/
├── core/                 # 核心模块
│   ├── scanner.py        # 端口扫描
│   ├── ip_provider.py    # IP信息提供者 (IPIP0/IP-API)
│   ├── dispatcher.py     # 代理调度
│   └── pools.py          # 业务池
├── api/                  # API服务
│   └── server.py         # Flask后端逻辑
├── templates/            # HTML模板 (前端)
│   ├── index.html        # API文档页
│   └── dashboard.html    # 监控大屏
├── static/               # 静态资源
│   └── css/              # 样式文件
├── scripts/              # 脚本工具
│   ├── start.bat         # 启动脚本
│   └── scan.bat          # 扫描脚本
├── data/                 # 数据目录
│   └── pool.json         # 代理池数据
├── main.py               # 主程序入口
└── requirements.txt      # 依赖清单
```

## 🎯 业务场景适配

### AI 调用
- 延迟要求：< 400ms
- 适用：OpenAI、Claude、Gemini等API调用

```python
proxy = pools.ai_pool(country="US")
```

### 网络爬虫
- 延迟要求：< 1000ms
- 适用：数据采集、网页抓取

```python
proxy = pools.crawler_pool()
```

### 社媒运营
- 延迟要求：< 600ms
- 建议：指定目标国家

```python
proxy = pools.social_media_pool(country="US")
```

### 数据采集
- 延迟要求：< 800ms
- 适用：高并发数据收集

```python
proxy = pools.data_collection_pool()
```

## ⚙️ 高级配置

### 自定义延迟阈值

编辑 `core/pools.py`，调整各业务池的 `max_latency` 参数。

### 调度策略

在 `core/dispatcher.py` 中，`select()` 方法支持三种策略：
- `random`: 随机选择
- `low_latency`: 低延迟优先
- `round_robin`: 轮询（需状态管理）

### 自动维护

建议设置定时任务：
- 每日重新扫描端口
- 每周清理失效代理
- 每月优化节点配置

## 🔍 故障排查

| 问题 | 可能原因 | 解决方案 |
|------|----------|----------|
| pool.json为空 | Clash未启动 | 检查Clash是否运行 |
| 请求超时 | 节点失效 | 重新扫描端口 |
| TLS错误 | DNS问题 | 使用socks5h协议 |
| API 404 | 服务未启动 | 运行start.bat |

## 📊 性能优化

### 并发检测
使用异步IO提升扫描速度：

```python
# 在scanner.py中调整
scan_port_range(10000, 10200, max_workers=20)
```

### 缓存代理
减少重复查询：

```python
# 定期重载而非每次请求
dispatcher.reload_pool()  # 每小时执行一次
```

## 🛣️ 升级路线

- [ ] V1.0 - 本地代理池 ✅
- [ ] V1.1 - WebUI 管理界面
- [ ] V1.2 - 独立内核驱动 (去 Clash Verge 化)
    - 剥离 GUI 依赖，Python 直接管理 Mihomo 进程
    - 自动生成端口映射配置，实现零手动配置
- [ ] V2.0 - Redis分布式支持
- [ ] V2.1 - Docker容器化部署
- [ ] V3.0 - 云端同步与商用化

## 📝 许可证

MIT License

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📮 联系方式

有问题或建议？欢迎反馈！

---

**注意事项：**
1. 仅限本地开发和测试使用
2. 请遵守目标网站的使用条款
3. 合理控制请求频率，避免滥用
