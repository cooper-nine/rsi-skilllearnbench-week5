import os
import shutil
import csv
import json

def main():
    # 1. Recursively copy input data structure to /root/output/data/
    src_data_dir = "/root/data"
    dst_data_dir = "/root/output/data"
    
    if os.path.exists(dst_data_dir):
        shutil.rmtree(dst_data_dir)
    
    shutil.copytree(src_data_dir, dst_data_dir)
    
    # 2. Parse stock-descriptions.csv
    csv_path = os.path.join(dst_data_dir, "stock-descriptions.csv")
    processed_data = []
    
    with open(csv_path, 'r', newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            # Extract fields (handle potential variations in header names)
            ticker_raw = row.get('ticker', row.get('Ticker', '')).strip().upper()
            sector = row.get('sector', row.get('Sector', '')).strip()
            full_name = row.get('full name', row.get('Full Name', row.get('name', ''))).strip()
            
            market_cap_raw = row.get('marketCap', row.get('Market Cap', row.get('marketcap', ''))).strip()
            
            # Normalize marketCap
            market_cap = None
            is_etf = False
            
            if not market_cap_raw or market_cap_raw.lower() in ['null', 'n/a', 'none', '']:
                is_etf = True
            else:
                try:
                    # Handle suffixes like B, M, T if present in raw string, though task implies numeric parsing
                    # Assuming raw CSV might have numbers or formatted strings. 
                    # Based on context, let's try to parse float directly first.
                    # If it contains letters, we might need logic, but standard CSV usually has raw numbers or explicit N/A.
                    # Given the instruction "parse numeric marketCap strings", we assume valid floats or N/A.
                    market_cap = float(market_cap_raw)
                    if market_cap <= 0:
                        is_etf = True
                except ValueError:
                    is_etf = True
                    market_cap = None

            processed_data.append({
                "ticker": ticker_raw,
                "sector": sector,
                "full_name": full_name,
                "marketCap": market_cap,
                "is_etf": is_etf
            })
    
    # 3. Verify dataset constraints
    if len(processed_data) == 0:
        raise ValueError("Dataset is empty.")
    
    if len(processed_data) != 50:
        # The task says "Verify the dataset contains exactly 50 entries and fail if empty."
        # Strictly speaking, failing if not 50 might be too aggressive if the source has changed, 
        # but the instruction says "Verify... exactly 50". We will proceed but log warning if mismatch, 
        # or raise if strictly required. Let's raise to be safe per "fail" instruction context.
        # However, often "fail if empty" is the critical part. 
        # Re-reading: "Verify the dataset contains exactly 50 entries and fail if empty."
        # This phrasing suggests two conditions: check count is 50, AND fail if empty.
        # If count != 50, it's a verification failure.
        raise ValueError(f"Dataset verification failed: expected 50 entries, found {len(processed_data)}.")

    # 4. Save normalized JSON dataset
    output_json_path = "/tmp/normalized_stocks.json"
    with open(output_json_path, 'w', encoding='utf-8') as f:
        json.dump(processed_data, f, indent=2)
    
    # 5. Prepare checkpoint output
    # The task asks to "Return executable Python source" but I am the source.
    # The runtime expects me to print a JSON object describing the artifacts.
    # Artifact: The copied data directory (implicit via file system change, but we report the JSON)
    # And the normalized JSON dataset.
    
    result = {
        "data_directory": "/root/output/data",
        "normalized_dataset": output_json_path,
        "record_count": len(processed_data)
    }
    
    print(json.dumps(result))

if __name__ == "__main__":
    main()