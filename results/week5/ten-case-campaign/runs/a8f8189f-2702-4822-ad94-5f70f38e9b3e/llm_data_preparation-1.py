import os
import json
import shutil
import pandas as pd
from pathlib import Path

def parse_market_cap(value):
    """Parse marketCap string into a number. Return None if missing/invalid."""
    if pd.isna(value) or str(value).strip() == '':
        return None
    
    s = str(value).strip().upper()
    
    # Handle common suffixes
    multiplier = 1.0
    if s.endswith('B'):
        multiplier = 1e9
        s = s[:-1].strip()
    elif s.endswith('M'):
        multiplier = 1e6
        s = s[:-1].strip()
    elif s.endswith('K'):
        multiplier = 1e3
        s = s[:-1].strip()
    elif s.endswith('T'):
        multiplier = 1e12
        s = s[:-1].strip()
    
    # Remove currency symbols and commas
    s = s.replace('$', '').replace(',', '').strip()
    
    try:
        return float(s) * multiplier
    except ValueError:
        return None

def main():
    # Paths
    input_csv = "/root/data/stock-descriptions.csv"
    input_data_dir = "/root/data"
    d3_lib = "/tmp/d3.v6.min.js"
    
    output_data_dir = "/root/output/data"
    output_js_dir = "/root/output/js"
    
    # Ensure output directories exist
    os.makedirs(output_data_dir, exist_ok=True)
    os.makedirs(output_js_dir, exist_ok=True)
    
    # 1. Copy input data directory recursively to /root/output/data
    # We need to preserve structure, so copy the contents of /root/data into /root/output/data
    # If /root/output/data exists, we copy items from source to dest
    for item in os.listdir(input_data_dir):
        src_path = os.path.join(input_data_dir, item)
        dst_path = os.path.join(output_data_dir, item)
        if os.path.isdir(src_path):
            shutil.copytree(src_path, dst_path, dirs_exist_ok=True)
        else:
            shutil.copy2(src_path, dst_path)
    
    # 2. Copy D3 v6 library
    shutil.copy2(d3_lib, os.path.join(output_js_dir, "d3.v6.min.js"))
    
    # 3. Parse stock-descriptions.csv
    df = pd.read_csv(input_csv)
    
    # Normalize column names (strip whitespace, lowercase for matching if needed, but keep original case for output)
    # Let's inspect columns first
    cols = [c.strip() for c in df.columns]
    # Map normalized names to actual names
    col_map = {}
    target_fields = ['ticker', 'sector', 'full name', 'marketcap']
    
    for c in df.columns:
        c_clean = c.strip().lower()
        if c_clean == 'ticker':
            col_map['ticker'] = c
        elif c_clean == 'sector':
            col_map['sector'] = c
        elif c_clean in ['fullname', 'full name', 'name']:
            col_map['full_name'] = c
        elif c_clean in ['marketcap', 'market cap', 'marketcapitalization']:
            col_map['marketCap'] = c
            
    # Extract and normalize
    processed_data = []
    
    for idx, row in df.iterrows():
        ticker_raw = row.get(col_map.get('ticker', 'Ticker'), '')
        if isinstance(ticker_raw, str):
            ticker = ticker_raw.strip().upper()
        else:
            ticker = str(ticker_raw).strip().upper()
            
        sector = row.get(col_map.get('sector', 'Sector'), '')
        if not isinstance(sector, str):
            sector = str(sector)
        sector = sector.strip()
        
        full_name = row.get(col_map.get('full_name', 'Full Name'), '')
        if not isinstance(full_name, str):
            full_name = str(full_name)
        full_name = full_name.strip()
        
        market_cap_raw = row.get(col_map.get('marketCap', 'MarketCap'), '')
        market_cap_num = parse_market_cap(market_cap_raw)
        
        is_etf = market_cap_num is None
        
        processed_data.append({
            "ticker": ticker,
            "sector": sector,
            "full_name": full_name,
            "marketCap": market_cap_num,
            "isETF": is_etf
        })
    
    # Sort deterministically by ticker
    processed_data.sort(key=lambda x: x['ticker'])
    
    # Verify no empty dataset
    if len(processed_data) == 0:
        raise ValueError("Dataset is empty after processing.")
    
    # Save processed data to /tmp for the checkpoint
    # The task says: "If this node produces a dataset, save it under /tmp using JSON..."
    dataset_path = "/tmp/processed_stocks.json"
    with open(dataset_path, 'w') as f:
        json.dump(processed_data, f, indent=2)
    
    # Prepare output payload
    # "Print the payload directly with print(json.dumps(dict_or_list)); the runner adds the output-name key."
    # "For a saved artifact print a JSON object with its path."
    # "Persist every intermediate result requested by this node, and put each artifact path under a descriptive key in your stdout JSON."
    
    output_payload = {
        "data_path": dataset_path,
        "copied_data_dir": output_data_dir,
        "d3_library_path": os.path.join(output_js_dir, "d3.v6.min.js"),
        "record_count": len(processed_data)
    }
    
    print(json.dumps(output_payload))

if __name__ == "__main__":
    main()