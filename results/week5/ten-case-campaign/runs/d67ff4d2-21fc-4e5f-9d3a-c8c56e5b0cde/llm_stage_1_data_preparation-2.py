import os
import json
import shutil
import csv

def main():
    # Paths
    tsv_path = "/root/data/stock-descriptions.tsv"
    stock_dir = "/root/data/indiv-stock/"
    output_data_dir = "/root/output/data/"
    
    # Ensure output directory exists
    os.makedirs(output_data_dir, exist_ok=True)
    
    # 1. Read TSV file to extract stock metadata
    stocks = []
    with open(tsv_path, 'r', newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f, delimiter='\t')
        for row in reader:
            stocks.append(row)
    
    # 2. Scan indiv-stock directory to identify available price history files
    available_files = []
    if os.path.isdir(stock_dir):
        for filename in os.listdir(stock_dir):
            if filename.endswith('.csv'):
                available_files.append(filename)
    
    # Create a set of tickers that have price history files (assuming filename is ticker.csv or contains ticker)
    # Based on typical conventions, let's assume the filename is {ticker}.csv
    tickers_with_history = set()
    for fname in available_files:
        ticker = fname.replace('.csv', '')
        tickers_with_history.add(ticker)
    
    # 3. Create unified JSON data structure
    unified_data = []
    
    for stock in stocks:
        ticker = stock.get('ticker', '').strip()
        name = stock.get('name', '').strip()
        sector = stock.get('sector', '').strip()
        market_cap_str = stock.get('marketCap', '').strip()
        
        # Check if we have price history for this ticker
        has_history = ticker in tickers_with_history
        
        # Parse marketCap
        market_cap = None
        if market_cap_str:
            try:
                # Handle potential formatting like "1.5B" or raw numbers
                if 'B' in market_cap_str.upper():
                    market_cap = float(market_cap_str.replace('B', '').replace('b', '')) * 1e9
                elif 'M' in market_cap_str.upper():
                    market_cap = float(market_cap_str.replace('M', '').replace('m', '')) * 1e6
                else:
                    market_cap = float(market_cap_str)
            except ValueError:
                market_cap = None
        
        # Filter out entries missing required fields for bubble chart logic
        # Required: ticker, name, sector, marketCap (ETFs lack marketCap, so we skip them if marketCap is missing)
        # Also require that we have price history data for the visualization
        if not ticker or not name or not sector:
            continue
            
        if market_cap is None:
            # Skip ETFs or entries without marketCap
            continue
            
        if not has_history:
            # Skip if no price history available
            continue
            
        unified_data.append({
            "ticker": ticker,
            "name": name,
            "sector": sector,
            "marketCap": market_cap,
            "hasHistory": True
        })
    
    # 4. Define deterministic sort order (by ticker)
    unified_data.sort(key=lambda x: x['ticker'])
    
    # 5. Copy original input files to /root/output/data/
    files_copied = []
    
    # Copy TSV
    dest_tsv = os.path.join(output_data_dir, "stock-descriptions.tsv")
    shutil.copy2(tsv_path, dest_tsv)
    files_copied.append("stock-descriptions.tsv")
    
    # Copy individual stock files
    if os.path.isdir(stock_dir):
        for fname in available_files:
            src = os.path.join(stock_dir, fname)
            dest = os.path.join(output_data_dir, fname)
            shutil.copy2(src, dest)
            files_copied.append(fname)
    
    # 6. Save processed JSON
    json_output_path = "/tmp/processed_stocks.json"
    with open(json_output_path, 'w', encoding='utf-8') as f:
        json.dump(unified_data, f, indent=2)
    
    # 7. Prepare checkpoint output
    checkpoint_output = {
        "processed_data_path": json_output_path,
        "files_copied": files_copied,
        "output_data_directory": output_data_dir,
        "record_count": len(unified_data)
    }
    
    print(json.dumps(checkpoint_output))

if __name__ == "__main__":
    main()
