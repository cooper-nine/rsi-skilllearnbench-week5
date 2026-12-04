import os
import shutil
import csv
import json
import sys

def parse_market_cap(value):
    """Parse marketCap string to numeric value. Return None for missing/ETF."""
    if value is None or value.strip() == '':
        return None
    
    value = value.strip()
    
    # Handle various suffixes (M, B, T)
    multipliers = {
        'M': 1e6,
        'B': 1e9,
        'T': 1e12
    }
    
    # Check for suffix
    for suffix, mult in multipliers.items():
        if value.upper().endswith(suffix):
            try:
                num = float(value[:-1].strip())
                return num * mult
            except ValueError:
                return None
    
    # Try plain number
    try:
        return float(value)
    except ValueError:
        return None

def main():
    input_dir = '/root/data'
    output_data_dir = '/root/output/data'
    
    # Recursively copy /root/data to /root/output/data
    if os.path.exists(output_data_dir):
        shutil.rmtree(output_data_dir)
    shutil.copytree(input_dir, output_data_dir)
    
    # Parse the CSV
    csv_path = os.path.join(output_data_dir, 'stock-descriptions.csv')
    
    if not os.path.exists(csv_path):
        print("Error: stock-descriptions.csv not found", file=sys.stderr)
        sys.exit(1)
    
    cleaned_data = []
    
    with open(csv_path, 'r', newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        
        # Find the actual column names (case-insensitive matching)
        fieldnames = reader.fieldnames
        if not fieldnames:
            print("Error: CSV has no headers", file=sys.stderr)
            sys.exit(1)
        
        # Map expected fields to actual column names
        col_map = {}
        expected_fields = ['ticker', 'sector', 'full name', 'marketCap']
        
        for fn in fieldnames:
            fn_lower = fn.lower().strip()
            for expected in expected_fields:
                if fn_lower == expected.lower().replace(' ', '') or fn_lower == expected.lower():
                    col_map[expected] = fn
                    break
                elif expected == 'full name' and fn_lower in ['fullname', 'name', 'full_name']:
                    col_map[expected] = fn
                    break
                elif expected == 'marketCap' and fn_lower in ['marketcap', 'market_cap', 'cap']:
                    col_map[expected] = fn
                    break
        
        # Verify required columns exist
        required = ['ticker', 'sector', 'full name']
        for req in required:
            if req not in col_map:
                print(f"Error: Required column '{req}' not found in CSV", file=sys.stderr)
                sys.exit(1)
        
        market_cap_col = col_map.get('marketCap')
        
        for row in reader:
            ticker = row.get(col_map['ticker'], '').strip().upper()
            sector = row.get(col_map['sector'], '').strip()
            full_name = row.get(col_map['full name'], '').strip()
            
            if not ticker:
                continue
            
            market_cap = None
            is_etf = False
            
            if market_cap_col and market_cap_col in row:
                raw_cap = row[market_cap_col]
                if raw_cap is None or raw_cap.strip() == '':
                    is_etf = True
                else:
                    market_cap = parse_market_cap(raw_cap)
                    if market_cap is None:
                        is_etf = True
            else:
                is_etf = True
            
            cleaned_data.append({
                'ticker': ticker,
                'sector': sector,
                'full_name': full_name,
                'marketCap': market_cap,
                'is_etf': is_etf
            })
    
    # Validate dataset is not empty
    if len(cleaned_data) == 0:
        print("Error: No valid records found in dataset", file=sys.stderr)
        sys.exit(1)
    
    # Save cleaned data to checkpoint
    checkpoint_output = {
        'data': cleaned_data,
        'record_count': len(cleaned_data),
        'etf_count': sum(1 for r in cleaned_data if r['is_etf']),
        'copy_path': output_data_dir
    }
    
    print(json.dumps(checkpoint_output))

if __name__ == '__main__':
    main()