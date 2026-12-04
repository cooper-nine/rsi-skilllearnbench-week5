import os
import shutil
import csv
import json

def format_market_cap(value):
    """Format numeric market cap into human-readable string."""
    if value is None:
        return "N/A"
    try:
        num = float(value)
        if num >= 1e12:
            return f"{num / 1e12:.2f}T"
        elif num >= 1e9:
            return f"{num / 1e9:.2f}B"
        elif num >= 1e6:
            return f"{num / 1e6:.2f}M"
        elif num >= 1e3:
            return f"{num / 1e3:.2f}K"
        else:
            return f"{num:.2f}"
    except (ValueError, TypeError):
        return "N/A"

def main():
    # Create output directories
    os.makedirs("/root/output/data", exist_ok=True)
    os.makedirs("/root/output/js", exist_ok=True)
    
    # Recursively copy /root/data to /root/output/data
    for item in os.listdir("/root/data"):
        src_path = os.path.join("/root/data", item)
        dst_path = os.path.join("/root/output/data", item)
        if os.path.isdir(src_path):
            shutil.copytree(src_path, dst_path, dirs_exist_ok=True)
        else:
            shutil.copy2(src_path, dst_path)
    
    # Copy D3 library
    shutil.copy2("/tmp/d3.v6.min.js", "/root/output/js/d3.v6.min.js")
    
    # Parse CSV and process data
    processed_data = []
    csv_path = "/root/data/stock-descriptions.csv"
    
    with open(csv_path, 'r', newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        
        # Find the correct column names (case-insensitive matching)
        fieldnames = reader.fieldnames
        ticker_col = next((col for col in fieldnames if col.lower().strip() == 'ticker'), None)
        sector_col = next((col for col in fieldnames if col.lower().strip() == 'sector'), None)
        name_col = next((col for col in fieldnames if 'name' in col.lower()), None)
        marketcap_col = next((col for col in fieldnames if 'marketcap' in col.lower() or 'market_cap' in col.lower()), None)
        
        if not all([ticker_col, sector_col, name_col]):
            raise ValueError("Required columns not found in CSV")
        
        for row in reader:
            ticker = row.get(ticker_col, "").strip().upper()
            sector = row.get(sector_col, "").strip()
            full_name = row.get(name_col, "").strip()
            marketcap_raw = row.get(marketcap_col, "").strip() if marketcap_col else ""
            
            # Parse market cap
            is_etf = False
            marketcap_num = None
            if marketcap_raw == "" or marketcap_raw.lower() in ['na', 'n/a', 'null', 'none']:
                is_etf = True
            else:
                try:
                    # Handle various numeric formats
                    marketcap_num = float(marketcap_raw.replace(',', '').replace('$', ''))
                except ValueError:
                    is_etf = True
            
            processed_row = {
                "ticker": ticker,
                "sector": sector,
                "full_name": full_name,
                "marketCap_raw": marketcap_num,
                "marketCap_formatted": format_market_cap(marketcap_num),
                "is_etf": is_etf
            }
            processed_data.append(processed_row)
    
    # Save processed data
    output_json_path = "/root/output/data/processed_stocks.json"
    with open(output_json_path, 'w', encoding='utf-8') as f:
        json.dump(processed_data, f, indent=2)
    
    # Print checkpoint
    result = {
        "data_copied": "/root/output/data",
        "d3_library": "/root/output/js/d3.v6.min.js",
        "processed_data": output_json_path,
        "record_count": len(processed_data)
    }
    print(json.dumps(result))

if __name__ == "__main__":
    main()