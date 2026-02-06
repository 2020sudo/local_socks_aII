# Walkthrough - Modular IP Scanner & Dashboard

## Overview
This project is a high-performance, modular SOCKS5 proxy scanner with a rich web dashboard.
It features a pluggable IP provider system, allowing robust integration with unofficial APIs like `ipip0.net` for detailed IP intelligence (Risk Score, Usage Type, etc.).

## Key Components

### 1. Modular IP Provider System ([core/ip_provider.py](file:///a:/Github/local_socks_aII/core/ip_provider.py))
- **[IPProvider](file:///a:/Github/local_socks_aII/core/ip_provider.py#37-62) (ABC)**: Defines the standard interface for all providers.
- **[IPIP0Provider](file:///a:/Github/local_socks_aII/core/ip_provider.py#64-187)**: 
    - Queries `ipip0.net` for rich data (Risk Score, Proxy/VPN detection).
    - **Strategy**: Resolves proxy exit IP via a lightweight echo service, then queries the API directly.
    - **Mapping**: Automatically maps country names (e.g., "Japan") to ISO codes ("JP") for map compatibility.
- **[FallbackProvider](file:///a:/Github/local_socks_aII/core/ip_provider.py#244-265)**: Chains multiple providers (e.g., IPIP0 -> ip-api.com) to ensure data is always returned.

### 2. Scanner Logic ([core/scanner.py](file:///a:/Github/local_socks_aII/core/scanner.py))
- Uses `ThreadPoolExecutor` for concurrent scanning.
- Tests basic connectivity via `Google 204`.
- Enriches data using the configured [IPProvider](file:///a:/Github/local_socks_aII/core/ip_provider.py#37-62).
- Returns detailed flags: `is_mobile`, `is_vpn`, `is_tor`, `is_anycast`.

### 3. Dashboard ([templates/dashboard.html](file:///a:/Github/local_socks_aII/templates/dashboard.html))
- **World Map**: Visualizes proxy distribution using Leaflet.js.
- **Rich Data Columns**:
    - **Tags**: Colored badges for `PROXY`, `HOSTING`, `MOBILE`, `VPN`, etc.
    - **Risk Score**: Visual progress bar indicating IP reputation.
- **Filters**: Country, ISP, and Latency filtering.

### 4. Verification & Tools
- **[scripts/patch_pool_codes.py](file:///a:/Github/local_socks_aII/scripts/patch_pool_codes.py)**: A utility script to backfill ISO country codes (e.g., "JP") into existing [pool.json](file:///a:/Github/local_socks_aII/data/pool.json) data if they are missing or incorrect.
- **Browser Preview**: Verified that the dashboard correctly renders the map and new data columns.

## Usage

### Scanning
```bash
python main.py scan --start 10000 --end 10050
```

### Starting the Server
```bash
python main.py server
```
Access the dashboard at: `http://127.0.0.1:5000/dashboard`

## Recent Changes
- **Fixed `AttributeError`**: Hardened JSON parsing in [IPIP0Provider](file:///a:/Github/local_socks_aII/core/ip_provider.py#64-187) to handle malformed API responses.
- **Fixed World Map**: Implemented `COUNTRY_MAP` in [IPIP0Provider](file:///a:/Github/local_socks_aII/core/ip_provider.py#64-187) to ensure correct ISO country codes are saved.
- **Enhanced UI**: Added specific CSS styles for new IP tags (`.tag-mobile`, `.tag-anycast`, etc.).

## Verification Media
![Verified Dashboard Map](file:///C:/Users/vk/.gemini/antigravity/brain/c53160b1-9fe2-4ad0-8fe0-cac2be71d4d6/verify_map_display_1770371766402.webp)
*Browser preview showing functioning World Map and Rich Data Columns.*
