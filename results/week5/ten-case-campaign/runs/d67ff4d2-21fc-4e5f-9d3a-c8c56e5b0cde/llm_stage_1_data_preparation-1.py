import os
import json
import shutil
import pandas as pd
from pathlib import Path

def main():
    # Paths
    tsv_path = "/root/data/stock-descriptions.tsv"
    stock_dir = "/root/data/indiv-stock/"
    output_data_dir = "/root/output/data/"
    checkpoint_output_path = "/tmp/checkpoint-data-prepared.json"
    
    # Ensure output directory exists
    os.makedirs(output_data_dir, exist_ok=True)
    
    # 1. Read TSV file
    if not os.path.exists(tsv_path):
        raise FileNotFoundError(f"TSV file not found: {tsv_path}")
    
    df = pd.read_csv(tsv_path, sep='\t')
    
    # Normalize column names (strip whitespace, lowercase for safety)
    df.columns = [c.strip().lower() for c in df.columns]
    
    # Expected fields: ticker, name, sector, marketcap (or similar)
    # Map common variations to standard keys
    col_map = {}
    for col in df.columns:
        if 'ticker' in col or 'symbol' in col:
            col_map[col] = 'ticker'
        elif 'name' in col or 'company' in col:
            col_map[col] = 'name'
        elif 'sector' in col or 'industry' in col:
            col_map[col] = 'sector'
        elif 'marketcap' in col or 'market_cap' in col or 'cap' in col:
            col_map[col] = 'marketCap'
    
    df.rename(columns=col_map, inplace=True)
    
    # Ensure required columns exist, fill missing with None
    required_cols = ['ticker', 'name', 'sector', 'marketCap']
    for col in required_cols:
        if col not in df.columns:
            df[col] = None
            
    # 2. Scan indiv-stock directory for price history files
    available_files = []
    if os.path.isdir(stock_dir):
        for f in os.listdir(stock_dir):
            if f.endswith('.csv') or f.endswith('.json'):
                # Extract ticker from filename (e.g., AAPL.csv -> AAPL)
                ticker_candidate = os.path.splitext(f)[0]
                available_files.append({
                    "filename": f,
                    "ticker": ticker_candidate,
                    "path": os.path.join(stock_dir, f)
                })
    
    # Create a set of available tickers from files
    available_tickers = {item['ticker'] for item in available_files}
    
    # 3. Create unified JSON structure
    unified_data = []
    
    for _, row in df.iterrows():
        ticker = str(row.get('ticker', '')).strip()
        if not ticker:
            continue
            
        entry = {
            "ticker": ticker,
            "name": row.get('name'),
            "sector": row.get('sector'),
            "marketCap": row.get('marketCap'),
            "hasPriceHistory": ticker in available_tickers
        }
        
        # Filter out entries missing required fields for bubble chart
        # Bubble chart needs: ticker, name, sector, marketCap (unless ETF, but we filter those without cap)
        # Note: Task says "ETFs lack marketCap", implying we should filter out entries WITHOUT marketCap
        # unless they are explicitly marked as ETFs? The instruction says "Filter out any entries missing required fields... noting that ETFs lack marketCap".
        # Interpretation: If marketCap is missing/NaN, exclude it because bubble size depends on it.
        
        if entry['marketCap'] is None or (isinstance(entry['marketCap'], float) and pd.isna(entry['marketCap'])):
            continue
        if entry['name'] is None or (isinstance(entry['name'], float) and pd.isna(entry['name'])):
            continue
        if entry['sector'] is None or (isinstance(entry['sector'], float) and pd.isna(entry['sector'])):
            continue
            
        unified_data.append(entry)
    
    # 4. Deterministic sort order (by ticker)
    unified_data.sort(key=lambda x: x['ticker'])
    
    # 5. Copy original input files to /root/output/data/
    files_copied = []
    
    # Copy TSV
    dest_tsv = os.path.join(output_data_dir, "stock-descriptions.tsv")
    shutil.copy2(tsv_path, dest_tsv)
    files_copied.append(dest_tsv)
    
    # Copy indiv-stock files
    if os.path.isdir(stock_dir):
        dest_stock_dir = os.path.join(output_data_dir, "indiv-stock")
        os.makedirs(dest_stock_dir, exist_ok=True)
        for f in os.listdir(stock_dir):
            src = os.path.join(stock_dir, f)
            if os.path.isfile(src):
                dst = os.path.join(dest_stock_dir, f)
                shutil.copy2(src, dst)
                files_copied.append(dst)
    
    # Also copy the D3 library to output data? The task says "Copy the original input files". 
    # D3 is at /tmp, not /root/data. But usually good to have assets together. 
    # Strictly following "Copy the original input files": only tsv and indiv-stock dir contents.
    # However, the checkpoint needs to know about the data prepared.
    
    # Save processed JSON
    processed_json_path = "/tmp/processed_stocks.json"
    with open(processed_json_path, 'w') as f:
        json.dump(unified_data, f, indent=2)
    
    # Prepare checkpoint payload
    # The task asks to "Save the processed JSON and the list of files to copy into the checkpoint."
    # And "Print exactly one nonempty JSON object or array."
    # "Persist every intermediate result requested by this node, and put each artifact path under a descriptive key in your stdout JSON."
    
    checkpoint_payload = {
        "processed_data_path": processed_json_path,
        "files_copied_to_output": files_copied,
        "record_count": len(unified_data),
        "tickers": [d['ticker'] for d in unified_data]
    }
    
    # Print the payload
    print(json.dumps(checkpoint_payload))

if __name__ == "__main__":
    main()
