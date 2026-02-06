"""
本地多端口代理池系统 - 主程序入口
"""
import sys
import os
import argparse

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def run_server(host='127.0.0.1', port=5000, debug=True):
    """启动API服务"""
    from api.server import app
    print(f"\n[INFO] Starting API server at http://{host}:{port}")
    print("[INFO] Press Ctrl+C to stop\n")
    app.run(host=host, port=port, debug=debug)


def run_scan(start_port=10000, end_port=10050, workers=10):
    """扫描端口"""
    from core.scanner import scan_port_range, save_pool
    print(f"\n[INFO] Scanning ports {start_port}-{end_port}...")
    proxies = scan_port_range(start_port, end_port, max_workers=workers)
    if proxies:
        save_pool(proxies)
        print(f"[OK] Found {len(proxies)} valid proxies, saved to data/pool.json")
    else:
        print("[WARN] No valid proxies found")
    return proxies


def show_stats():
    """显示代理池统计"""
    from core.dispatcher import ProxyDispatcher
    dispatcher = ProxyDispatcher()
    stats = dispatcher.get_stats()
    
    print("\n" + "=" * 60)
    print("  Proxy Pool Statistics")
    print("=" * 60)
    print(f"\n  Total proxies: {stats['total']}")
    print(f"  Average latency: {stats['avg_latency']}ms")
    
    print("\n  Countries:")
    for country, count in stats['countries'].items():
        print(f"    - {country}: {count}")
    
    print("\n" + "-" * 60)
    print("  Detailed Proxy List:")
    print("-" * 60)
    print(f"  {'Port':<8} {'IP':<18} {'Country':<15} {'Latency':<10}")
    print("-" * 60)
    
    for proxy in dispatcher.proxies:
        port = proxy.get('port', 'N/A')
        ip = proxy.get('ip', 'N/A')
        country = proxy.get('country_code', proxy.get('country', 'N/A'))[:12]
        latency = f"{proxy.get('latency', 0)}ms"
        print(f"  {port:<8} {ip:<18} {country:<15} {latency:<10}")
    
    print("=" * 60 + "\n")


def main():
    parser = argparse.ArgumentParser(description='Local Proxy Pool System')
    parser.add_argument('command', choices=['server', 'scan', 'stats'],
                       help='Command to run: server, scan, or stats')
    parser.add_argument('--host', default='0.0.0.0', help='API server host (0.0.0.0 for LAN)')
    parser.add_argument('--port', type=int, default=5000, help='API server port')
    parser.add_argument('--start', type=int, default=10000, help='Scan start port')
    parser.add_argument('--end', type=int, default=10050, help='Scan end port')
    parser.add_argument('--workers', type=int, default=10, help='Scan workers')
    
    args = parser.parse_args()
    
    if args.command == 'server':
        run_server(args.host, args.port)
    elif args.command == 'scan':
        run_scan(args.start, args.end, args.workers)
    elif args.command == 'stats':
        show_stats()


if __name__ == '__main__':
    if len(sys.argv) == 1:
        # 无参数时显示帮助
        print("Local Proxy Pool System")
        print("=" * 40)
        print("\nUsage:")
        print("  python main.py server   - Start API server")
        print("  python main.py scan     - Scan proxy ports")
        print("  python main.py stats    - Show pool stats")
        print("\nExamples:")
        print("  python main.py server --port 8080")
        print("  python main.py scan --start 10000 --end 10100")
    else:
        main()
