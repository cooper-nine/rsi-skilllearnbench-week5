import json
import os
import shutil
import re

def parse_market_cap(value):
    """Parse marketCap string into numeric value, preserving None for missing/ETF indicators."""
    if value is None:
        return None
    
    if isinstance(value, (int, float)):
        return float(value)
    
    if not isinstance(value, str):
        return None
    
    value = value.strip()
    if not value or value.lower() in ['null', 'none', 'nan', '']:
        return None
    
    # Handle common suffixes like B, M, K
    multipliers = {
        'B': 1e9,
        'M': 1e6,
        'K': 1e3,
        'T': 1e12
    }
    
    # Try to extract number and suffix
    match = re.match(r'^([\d,.]+)\s*([BMKT]?)$', value, re.IGNORECASE)
    if match:
        num_str = match.group(1).replace(',', '')
        suffix = match.group(2).upper()
        
        try:
            num = float(num_str)
            if suffix:
                num *= multipliers.get(suffix, 1)
            return num
        except ValueError:
            pass
    
    # Try direct float conversion
    try:
        return float(value.replace(',', ''))
    except ValueError:
        return None

def normalize_ticker(ticker):
    """Normalize ticker: trim whitespace and standardize to uppercase."""
    if not isinstance(ticker, str):
        return str(ticker).strip().upper() if ticker else None
    return ticker.strip().upper()

def validate_record(record, index):
    """Validate that record contains required fields."""
    required_fields = ['ticker', 'sector', 'full name', 'marketCap']
    
    missing_fields = []
    for field in required_fields:
        if field not in record:
            missing_fields.append(field)
    
    if missing_fields:
        raise ValueError(f"Record at index {index} missing required fields: {missing_fields}")
    
    if not record['ticker'] or (isinstance(record['ticker'], str) and not record['ticker'].strip()):
        raise ValueError(f"Record at index {index} has empty ticker")
    
    return True

def main():
    input_json_path = '/root/data/stock-descriptions.json'
    input_stock_dir = '/root/data/indiv-stock/'
    output_data_dir = '/root/output/data/'
    
    # Create output directory
    os.makedirs(output_data_dir, exist_ok=True)
    
    # Read stock descriptions
    with open(input_json_path, 'r') as f:
        descriptions = json.load(f)
    
    if not descriptions:
        raise ValueError("Dataset is empty")
    
    if not isinstance(descriptions, list):
        # If it's a dict, try to extract list
        if isinstance(descriptions, dict):
            # Check if it has a key containing the list
            for key in descriptions:
                if isinstance(descriptions[key], list):
                    descriptions = descriptions[key]
                    break
            else:
                # Convert single dict to list
                descriptions = [descriptions]
        else:
            raise ValueError("Invalid format: expected list or dict with list")
    
    if len(descriptions) == 0:
        raise ValueError("Dataset is empty after parsing")
    
    # Process and validate records
    cleaned_records = []
    for i, record in enumerate(descriptions):
        # Validate required fields
        validate_record(record, i)
        
        # Normalize ticker
        normalized_ticker = normalize_ticker(record['ticker'])
        
        # Parse marketCap
        parsed_market_cap = parse_market_cap(record.get('marketCap'))
        
        cleaned_record = {
            'ticker': normalized_ticker,
            'sector': record['sector'],
            'full name': record['full name'],
            'marketCap': parsed_market_cap
        }
        
        # Preserve any additional fields
        for key in record:
            if key not in cleaned_record:
                cleaned_record[key] = record[key]
        
        cleaned_records.append(cleaned_record)
    
    # Copy individual stock history files
    copied_files = []
    if os.path.exists(input_stock_dir):
        for filename in os.listdir(input_stock_dir):
            src_path = os.path.join(input_stock_dir, filename)
            if os.path.isfile(src_path):
                dst_path = os.path.join(output_data_dir, filename)
                shutil.copy2(src_path, dst_path)
                copied_files.append(filename)
    
    # Save cleaned descriptions JSON
    cleaned_json_path = os.path.join(output_data_dir, 'stock-descriptions-cleaned.json')
    with open(cleaned_json_path, 'w') as f:
        json.dump(cleaned_records, f, indent=2)
    
    # Create manifest
    manifest = {
        'cleaned_descriptions_path': cleaned_json_path,
        'record_count': len(cleaned_records),
        'copied_history_files': copied_files,
        'fields': ['ticker', 'sector', 'full name', 'marketCap'],
        'sample_tickers': [r['ticker'] for r in cleaned_records[:5]]
    }
    
    # Print the manifest as JSON
    print(json.dumps(manifest))

if __name__ == '__main__':
    main()