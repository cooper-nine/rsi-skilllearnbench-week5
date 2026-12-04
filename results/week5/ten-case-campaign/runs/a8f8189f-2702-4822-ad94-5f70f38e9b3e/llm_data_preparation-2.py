import os
import shutil
import csv
import json
import re

def parse_market_cap(value):
    """Parse market cap string to float. Return None if missing/invalid."""
    if value is None or value.strip() == "":
        return None
    
    value = value.strip().upper()
    
    # Handle 'N/A', 'NULL', etc.
    if value in ['N/A', 'NULL', 'NONE', '-']:
        return None
        
    multipliers = {
        'B': 1e9,
        'M': 1e6,
        'K': 1e3,
        'T': 1e12
    }
    
    # Try to extract number and suffix
    match = re.match(r'^([\d,.]+)\s*([BMKT])?$', value)
    if match:
        num_str = match.group(1).replace(',', '')
        suffix = match.group(2)
        
        try:
            num = float(num_str)
            if suffix:
                num *= multipliers[suffix]
            return num
        except ValueError:
            return None
    
    # Try direct float conversion
    try:
        return float(value.replace(',', ''))
    except ValueError:
        return None

def normalize_ticker(ticker):
    """Normalize ticker: strip whitespace and convert to uppercase."""
    if ticker is None:
        return ""
    return ticker.strip().upper()

def main():
    # Paths
    input_csv = "/root/data/stock-descriptions.csv"
    input_data_dir = "/root/data"
    output_data_dir = "/root/output/data"
    output_js_dir = "/root/output/js"
    d3_src = "/tmp/d3.v6.min.js"
    d3_dest = "/root/output/js/d3.v6.min.js"
    
    # Ensure output directories exist
    os.makedirs(output_data_dir, exist_ok=True)
    os.makedirs(output_js_dir, exist_ok=True)
    
    # 1. Copy input data directory recursively
    if os.path.exists(input_data_dir):
        # Remove existing output data if any to ensure clean copy
        if os.path.exists(output_data_dir):
            shutil.rmtree(output_data_dir)
        shutil.copytree(input_data_dir, output_data_dir)
    
    # 2. Copy D3 library
    if os.path.exists(d3_src):
        shutil.copy2(d3_src, d3_dest)
    
    # 3. Parse stock-descriptions.csv
    processed_data = []
    
    if not os.path.exists(input_csv):
        raise FileNotFoundError(f"Input CSV not found: {input_csv}")
    
    with open(input_csv, 'r', encoding='utf-8') as f:
        # Detect delimiter (comma or tab)
        sample = f.read(4096)
        f.seek(0)
        
        # Try to detect columns
        sniffer = csv.Sniffer()
        try:
            dialect = sniffer.sniff(sample, delimiters=',\t;')
        except csv.Error:
            dialect = csv.excel  # Default to comma
        
        reader = csv.DictReader(f, dialect=dialect)
        
        # Normalize column names (lowercase, strip whitespace)
        # Map expected fields: ticker, sector, full name, marketCap
        field_mapping = {}
        if reader.fieldnames:
            for field in reader.fieldnames:
                clean_field = field.strip().lower()
                if 'ticker' in clean_field or clean_field == 'symbol':
                    field_mapping['ticker'] = field
                elif 'sector' in clean_field:
                    field_mapping['sector'] = field
                elif 'full' in clean_field and 'name' in clean_field:
                    field_mapping['full_name'] = field
                elif 'market' in clean_field and 'cap' in clean_field:
                    field_mapping['marketCap'] = field
                elif clean_field == 'name' and 'full_name' not in field_mapping:
                    field_mapping['full_name'] = field
        
        for row in reader:
            # Extract fields using mapping
            ticker_raw = row.get(field_mapping.get('ticker', 'ticker'), '')
            sector = row.get(field_mapping.get('sector', 'sector'), '')
            full_name = row.get(field_mapping.get('full_name', 'full_name'), '')
            market_cap_raw = row.get(field_mapping.get('marketCap', 'marketCap'), '')
            
            # Normalize ticker
            ticker = normalize_ticker(ticker_raw)
            
            # Skip empty tickers
            if not ticker:
                continue
            
            # Parse market cap
            market_cap = parse_market_cap(market_cap_raw)
            
            # Determine if ETF (missing market cap)
            is_etf = market_cap is None
            
            processed_data.append({
                'ticker': ticker,
                'sector': sector.strip() if sector else '',
                'full_name': full_name.strip() if full_name else '',
                'marketCap': market_cap,
                'isETF': is_etf
            })
    
    # 4. Sort deterministically by ticker
    processed_data.sort(key=lambda x: x['ticker'])
    
    # 5. Verify non-empty dataset
    if len(processed_data) == 0:
        raise ValueError("Processed dataset is empty. Check input CSV format.")
    
    # 6. Save processed data as JSON for checkpoint
    output_json_path = "/tmp/processed_stocks.json"
    with open(output_json_path, 'w', encoding='utf-8') as f:
        json.dump(processed_data, f, indent=2)
    
    # 7. Print checkpoint payload
    result = {
        "data_path": output_json_path,
        "record_count": len(processed_data),
        "etf_count": sum(1 for r in processed_data if r['isETF']),
        "sectors": list(set(r['sector'] for r in processed_data if r['sector']))
    }
    
    print(json.dumps(result))

if __name__ == "__main__":
    main()
