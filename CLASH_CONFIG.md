# Clash 配置指南

本文档说明如何配置 Clash Verge 以支持多端口代理池。

## 方法1：手动配置 listeners

在 Clash 配置文件中添加：

```yaml
# config.yaml
proxies:
  - name: "节点1"
    type: ss
    server: server1.example.com
    port: 443
    cipher: aes-256-gcm
    password: password1
  
  - name: "节点2"
    type: vmess
    server: server2.example.com
    port: 443
    uuid: xxxxx-xxxx-xxxx-xxxx
    alterId: 0

listeners:
  - name: proxy-pool-10000
    type: socks
    port: 10000
    proxy: 节点1
  
  - name: proxy-pool-10001
    type: socks
    port: 10001
    proxy: 节点2
  
  # 继续添加更多端口...
```

## 方法2：Script 自动生成（推荐）

### 2.1 启用 Script 模式

在 Clash Verge 设置中启用 Script 模式。

### 2.2 添加 Script 脚本

创建 `script.js` 文件：

```javascript
// script.js - Clash Meta Script
// 自动为每个节点创建独立SOCKS端口

function main(config) {
    const startPort = 10000;
    
    // 初始化 listeners
    if (!config.listeners) {
        config.listeners = [];
    }
    
    // 获取所有代理节点
    const proxies = config.proxies || [];
    
    // 为每个节点分配端口
    proxies.forEach((proxy, index) => {
        const port = startPort + index;
        
        config.listeners.push({
            name: `pool-${port}`,
            type: 'socks',
            port: port,
            proxy: proxy.name
        });
        
        console.log(`✅ 创建端口 ${port} → ${proxy.name}`);
    });
    
    console.log(`🎉 总计创建 ${proxies.length} 个SOCKS端口`);
    
    return config;
}
```

### 2.3 应用 Script

在 Clash Verge 中：
1. 打开 Settings → Script
2. 粘贴上述脚本
3. 点击保存并重启 Clash

## 方法3：使用 Prepend/Append

在订阅链接后添加 `&prepend=` 参数自动注入配置。

## 验证配置

### 检查端口监听

```powershell
netstat -an | findstr "10000"
```

应该看到类似输出：
```
TCP    127.0.0.1:10000        0.0.0.0:0              LISTENING
TCP    127.0.0.1:10001        0.0.0.0:0              LISTENING
```

### 测试单个端口

```python
import requests

proxy = "socks5h://127.0.0.1:10000"
proxies = {"http": proxy, "https": proxy}

response = requests.get("https://api.ipify.org?format=json", proxies=proxies)
print(response.json())
```

## 性能建议

- **端口数量**：建议不超过200个（10000-10199）
- **节点选择**：优先使用低延迟、高稳定性节点
- **定期更新**：每周更新一次订阅，移除失效节点

## 故障排查

### 问题1：端口未监听

**原因**：Clash 未正确加载配置

**解决**：
1. 重启 Clash Verge
2. 检查配置文件语法
3. 查看 Clash 日志

### 问题2：连接超时

**原因**：节点失效或网络问题

**解决**：
1. 在 Clash 中测试节点延迟
2. 更换其他节点
3. 检查防火墙设置

### 问题3：Script 不生效

**原因**：Script 模式未启用或脚本有错误

**解决**：
1. 确认 Clash Meta 内核版本
2. 检查 JavaScript 语法错误
3. 查看控制台日志

## 高级配置

### 按地区分组

```javascript
function main(config) {
    const regions = {
        'US': 10000,
        'JP': 10100,
        'SG': 10200
    };
    
    config.proxies.forEach((proxy, index) => {
        // 根据节点名称判断地区
        const region = detectRegion(proxy.name);
        const basePort = regions[region] || 10300;
        
        config.listeners.push({
            type: 'socks',
            port: basePort + index,
            proxy: proxy.name
        });
    });
    
    return config;
}

function detectRegion(name) {
    if (name.includes('美国') || name.includes('US')) return 'US';
    if (name.includes('日本') || name.includes('JP')) return 'JP';
    if (name.includes('新加坡') || name.includes('SG')) return 'SG';
    return 'OTHER';
}
```

### 负载均衡

```yaml
# 为相同国家的节点创建负载均衡组
proxy-groups:
  - name: US-Pool
    type: load-balance
    proxies:
      - 节点1
      - 节点2
    url: http://www.gstatic.com/generate_204
    interval: 300

listeners:
  - name: pool-us
    type: socks
    port: 10000
    proxy: US-Pool
```

## 监控与维护

### 定时检测脚本

```python
# monitor.py
import schedule
import time
from core.scanner import scan_port_range, save_pool

def daily_scan():
    """每日扫描"""
    print("开始每日扫描...")
    proxies = scan_port_range(10000, 10200)
    save_pool(proxies)
    print(f"扫描完成，发现 {len(proxies)} 个有效代理")

# 每天凌晨2点执行
schedule.every().day.at("02:00").do(daily_scan)

while True:
    schedule.run_pending()
    time.sleep(60)
```

## 参考资源

- [Clash Meta 官方文档](https://wiki.metacubex.one/)
- [Clash Verge 使用指南](https://github.com/zzzgydi/clash-verge)
- [Listeners 配置说明](https://wiki.metacubex.one/config/listeners/)
