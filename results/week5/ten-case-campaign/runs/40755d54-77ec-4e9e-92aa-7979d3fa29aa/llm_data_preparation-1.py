import os
import csv
import json
import shutil
import re

def parse_market_cap(value):
    """Convert marketCap string to float. Handle suffixes like M, B, T."""
    if value is None or value == '' or value.strip() == '':
        return None
    
    value = value.strip().upper()
    
    # Remove currency symbols and commas
    value = re.sub(r'[$,]', '', value)
    
    multipliers = {
        'M': 1e6,
        'B': 1e9,
        'T': 1e12,
        'K': 1e3
    }
    
    match = re.match(r'^([\d.]+)\s*([MBTK]?)$', value)
    if match:
        num = float(match.group(1))
        suffix = match.group(2)
        if suffix:
            num *= multipliers.get(suffix, 1)
        return num
    
    try:
        return float(value)
    except ValueError:
        return None

def main():
    input_csv = '/root/data/stock-descriptions.csv'
    input_dir = '/root/data/indiv-stock/'
    output_dir = '/root/output/data/'
    
    # Ensure output directory exists
    os.makedirs(output_dir, exist_ok=True)
    
    stocks = []
    
    # Read stock descriptions
    with open(input_csv, 'r', newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames
        
        for row in reader:
            # Identify ticker field (common names: ticker, symbol, Ticker, Symbol)
            ticker = None
            for key in ['ticker', 'Ticker', 'symbol', 'Symbol', 'SYMBOL', 'TICKER']:
                if key in row and row[key]:
                    ticker = row[key].strip()
                    break
            
            if not ticker:
                continue  # Exclude rows with missing critical identifier
            
            # Get name
            name = None
            for key in ['name', 'Name', 'company', 'Company', 'COMPANY']:
                if key in row and row[key]:
                    name = row[key].strip()
                    break
            
            # Get sector
            sector = None
            for key in ['sector', 'Sector', 'SECTOR', 'industry', 'Industry']:
                if key in row and row[key]:
                    sector = row[key].strip()
                    break
            
            # Get marketCap
            market_cap_raw = None
            for key in ['marketCap', 'MarketCap', 'market_cap', 'Market_Cap', 'MARKETCAP', 'market cap']:
                if key in row:
                    market_cap_raw = row[key]
                    break
            
            market_cap = parse_market_cap(market_cap_raw)
            
            # Handle ETFs with missing marketCap - assign uniform size value
            if market_cap is None:
                # Check if it's an ETF
                is_etf = False
                for key in ['type', 'Type', 'asset_type', 'AssetType']:
                    if key in row and row[key] and 'etf' in row[key].lower():
                        is_etf = True
                        break
                
                if is_etf:
                    market_cap = 1e9  # Uniform size value for ETFs (1 billion)
            
            # Get country
            country = None
            for key in ['country', 'Country', 'COUNTRY', 'nation', 'Nation']:
                if key in row and row[key]:
                    country = row[key].strip()
                    break
            
            # Get website
            website = None
            for key in ['website', 'Website', 'WEBSITE', 'url', 'URL']:
                if key in row and row[key]:
                    website = row[key].strip()
                    break
            
            stock_entry = {
                'ticker': ticker,
                'name': name,
                'sector': sector,
                'marketCap': market_cap,
                'country': country,
                'website': website
            }
            
            stocks.append(stock_entry)
    
    # Sort deterministically by ticker symbol
    stocks.sort(key=lambda x: x['ticker'])
    
    # Copy individual stock price history files
    copied_files = []
    if os.path.isdir(input_dir):
        for filename in os.listdir(input_dir):
            # Match files by ticker pattern (e.g., AAPL.csv, GOOG.json)
            base_name = os.path.splitext(filename)[0]
            tickers_in_dataset = {s['ticker'] for s in stocks}
            
            if base_name.upper() in {t.upper() for t in tickers_in_dataset}:
                src_path = os.path.join(input_dir, filename)
                dst_path = os.path.join(output_dir, filename)
                
                if os.path.isfile(src_path):
                    shutil.copy2(src_path, dst_path)
                    copied_files.append(filename)
    
    # Prepare output JSON structure
    output_data = {
        'stocks': stocks,
        'copied_files': copied_files,
        'total_stocks': len(stocks),
        'data_path': output_dir
    }
    
    # Print the checkpoint payload
    print(json.dumps(output_data))

if __name__ == '__main__':
    main()