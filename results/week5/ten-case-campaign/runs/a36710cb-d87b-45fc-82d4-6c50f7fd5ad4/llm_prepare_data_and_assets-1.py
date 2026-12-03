import os
import json
import csv
import shutil

def main():
    # Define paths
    input_csv = "/root/data/stock-descriptions.csv"
    input_stock_dir = "/root/data/indiv-stock/"
    d3_source = "/tmp/d3.v6.min.js"
    
    output_base = "/root/output"
    output_js = os.path.join(output_base, "js")
    output_css = os.path.join(output_base, "css")
    output_data = os.path.join(output_base, "data")
    
    # Create directory structure
    os.makedirs(output_js, exist_ok=True)
    os.makedirs(output_css, exist_ok=True)
    os.makedirs(output_data, exist_ok=True)
    
    # Read and parse CSV
    stocks = []
    with open(input_csv, 'r', newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            stocks.append(row)
    
    # Sort deterministically by ticker symbol
    stocks.sort(key=lambda x: x.get('ticker', x.get('symbol', '')))
    
    # Validate individual stock history files existence (do not aggregate)
    # We assume the filename pattern matches the ticker or symbol
    validated_tickers = []
    for stock in stocks:
        ticker = stock.get('ticker', stock.get('symbol', ''))
        if not ticker:
            continue
        
        # Check for common file extensions in the indiv-stock directory
        found = False
        for ext in ['.csv', '.json']:
            potential_path = os.path.join(input_stock_dir, f"{ticker}{ext}")
            if os.path.exists(potential_path):
                found = True
                break
        
        # Also check if there's a file just named after the ticker without extension if specific logic isn't known
        # But usually financial data comes with extensions. 
        # If the directory contains files like AAPL.csv, we check that.
        if not found:
            # Fallback: list dir and see if any file starts with ticker
            if os.path.exists(input_stock_dir):
                for fname in os.listdir(input_stock_dir):
                    if fname.startswith(ticker):
                        found = True
                        break
        
        if found:
            validated_tickers.append(ticker)
    
    # Write parsed and sorted JSON
    output_json_path = os.path.join(output_data, "stocks.json")
    with open(output_json_path, 'w', encoding='utf-8') as f:
        json.dump(stocks, f, indent=2, sort_keys=True)
    
    # Copy D3 library
    d3_dest = os.path.join(output_js, "d3.v6.min.js")
    if os.path.exists(d3_source):
        shutil.copy2(d3_source, d3_dest)
    else:
        # If source missing, create an empty placeholder to avoid crash, though task says it exists
        with open(d3_dest, 'w') as f:
            f.write("// D3 library missing")
    
    # Prepare checkpoint payload
    result = {
        "stocks_json": output_json_path,
        "d3_lib": d3_dest,
        "validated_count": len(validated_tickers),
        "total_stocks": len(stocks)
    }
    
    print(json.dumps(result))

if __name__ == "__main__":
    main()