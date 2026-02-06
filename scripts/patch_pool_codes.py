import json
import os
import sys

# Define the mapping from IPIP0Provider
COUNTRY_MAP = {
    "Japan": "JP",
    "United States": "US",
    "Germany": "DE", 
    "United Kingdom": "GB",
    "Great Britain": "GB",
    "France": "FR",
    "Canada": "CA",
    "Australia": "AU",
    "Singapore": "SG",
    "Hong Kong": "HK",
    "South Korea": "KR", 
    "Korea": "KR",
    "Netherlands": "NL",
    "The Netherlands": "NL",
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
    "Vietnam": "VN",
    "Philippines": "PH"
}

def patch_pool():
    pool_file = "data/pool.json"
    if not os.path.exists(pool_file):
        print(f"File not found: {pool_file}")
        return

    with open(pool_file, 'r', encoding='utf-8') as f:
        data = json.load(f)

    proxies = data.get("proxies", [])
    count = 0
    for p in proxies:
        country = p.get("country")
        code = p.get("country_code")
        
        # If code matches country name (wrong) or is missing, try to patch
        if code == country or code == "XX" or not code:
            if country in COUNTRY_MAP:
                p["country_code"] = COUNTRY_MAP[country]
                count += 1
            else:
                print(f"Warning: No map for country '{country}'")

    with open(pool_file, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    print(f"✅ Patched {count} proxies in {pool_file}")

if __name__ == "__main__":
    patch_pool()
