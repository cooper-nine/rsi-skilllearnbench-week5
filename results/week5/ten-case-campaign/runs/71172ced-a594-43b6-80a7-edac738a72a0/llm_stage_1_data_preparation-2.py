import os
import json
import shutil
import re

def parse_market_cap(value):
    """Parse market cap string to numeric value. Return None for ETFs/missing."""
    if not value or value.strip() == '' or value.strip().upper() == 'N/A':
        return None
    
    value = value.strip().upper()
    
    # Handle suffixes like B, M, K
    multipliers = {'B': 1e9, 'M': 1e6, 'K': 1e3}
    
    match = re.match(r'^([\d,.]+)\s*([BMK])?$', value)
    if not match:
        # Try parsing as plain number
        try:
            return float(value.replace(',', ''))
        except ValueError:
            return None
    
    num_str, suffix = match.groups()
    try:
        num = float(num_str.replace(',', ''))
        if suffix:
            num *= multipliers.get(suffix, 1)
        return num
    except ValueError:
        return None

def normalize_ticker(ticker):
    """Normalize ticker symbol: strip whitespace and convert to uppercase."""
    if not ticker:
        return ""
    return ticker.strip().upper()

def main():
    tsv_path = "/root/data/stock-descriptions.tsv"
    source_stock_dir = "/root/data/indiv-stock/"
    output_dir = "checkpoint-data-prepared"
    
    # Create output directory
    os.makedirs(output_dir, exist_ok=True)
    history_output_dir = os.path.join(output_dir, "history")
    os.makedirs(history_output_dir, exist_ok=True)
    
    stocks = []
    
    # Read TSV file
    with open(tsv_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    if len(lines) < 2:
        raise ValueError("TSV file is empty or has no data rows")
    
    # Parse header
    header = lines[0].strip().split('\t')
    header_lower = [h.lower().strip() for h in header]
    
    # Find column indices
    ticker_idx = -1
    sector_idx = -1
    name_idx = -1
    market_cap_idx = -1
    
    for i, col in enumerate(header_lower):
        if 'ticker' in col or col == 'symbol':
            ticker_idx = i
        elif 'sector' in col:
            sector_idx = i
        elif 'name' in col or 'full name' in col or 'company' in col:
            name_idx = i
        elif 'marketcap' in col or 'market cap' in col or 'cap' in col:
            market_cap_idx = i
    
    if ticker_idx == -1:
        raise ValueError("Could not find ticker column in TSV")
    
    # Parse data rows
    for line_num, line in enumerate(lines[1:], start=2):
        parts = line.strip().split('\t')
        if len(parts) <= max(ticker_idx, sector_idx, name_idx, market_cap_idx):
            # Pad with empty strings if needed
            parts.extend([''] * (max(ticker_idx, sector_idx, name_idx, market_cap_idx) - len(parts) + 1))
        
        ticker = normalize_ticker(parts[ticker_idx] if ticker_idx < len(parts) else '')
        sector = parts[sector_idx].strip() if sector_idx >= 0 and sector_idx < len(parts) else ''
        full_name = parts[name_idx].strip() if name_idx >= 0 and name_idx < len(parts) else ''
        market_cap_raw = parts[market_cap_idx].strip() if market_cap_idx >= 0 and market_cap_idx < len(parts) else ''
        
        if not ticker:
            continue
        
        market_cap = parse_market_cap(market_cap_raw)
        is_etf = market_cap is None
        
        stocks.append({
            'ticker': ticker,
            'sector': sector,
            'full_name': full_name,
            'marketCap': market_cap,
            'is_etf': is_etf
        })
    
    if len(stocks) == 0:
        raise ValueError("No valid stock records found in TSV file")
    
    # Copy individual stock history files
    available_history_files = []
    
    if os.path.isdir(source_stock_dir):
        for filename in os.listdir(source_stock_dir):
            src_path = os.path.join(source_stock_dir, filename)
            if os.path.isfile(src_path):
                # Normalize filename to match ticker format if possible
                dst_path = os.path.join(history_output_dir, filename)
                shutil.copy2(src_path, dst_path)
                available_history_files.append(filename)
    
    # Prepare consolidated JSON structure
    result = {
        'stocks': stocks,
        'history_files': sorted(available_history_files),
        'total_stocks': len(stocks),
        'total_etfs': sum(1 for s in stocks if s['is_etf']),
        'history_dir': 'history'
    }
    
    # Save metadata JSON
    metadata_path = os.path.join(output_dir, 'metadata.json')
    with open(metadata_path, 'w', encoding='utf-8') as f:
        json.dump(result, f, indent=2)
    
    # Print checkpoint payload
    print(json.dumps({
        'path': metadata_path,
        'stocks_count': len(stocks),
        'history_files_count': len(available_history_files)
    }))

if __name__ == '__main__':
    main()