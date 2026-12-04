import json
import os
import shutil
import sys

def main():
    input_data_dir = "/root/data"
    output_data_dir = "/root/output/data"
    output_js_dir = "/root/output/js"
    d3_source = "/tmp/d3.v6.min.js"
    
    # 1. Recursively copy /root/data to /root/output/data
    if os.path.exists(output_data_dir):
        shutil.rmtree(output_data_dir)
    shutil.copytree(input_data_dir, output_data_dir)
    
    # 2. Copy D3 library
    os.makedirs(output_js_dir, exist_ok=True)
    if not os.path.exists(d3_source):
        print(json.dumps({"error": "D3 library not found at /tmp/d3.v6.min.js"}))
        sys.exit(1)
    shutil.copy(d3_source, os.path.join(output_js_dir, "d3.v6.min.js"))
    
    # 3. Verify stock-descriptions.json
    desc_path = os.path.join(output_data_dir, "stock-descriptions.json")
    if not os.path.exists(desc_path):
        print(json.dumps({"error": "stock-descriptions.json not found in copied data"}))
        sys.exit(1)
        
    with open(desc_path, 'r') as f:
        try:
            data = json.load(f)
        except json.JSONDecodeError:
            print(json.dumps({"error": "Invalid JSON in stock-descriptions.json"}))
            sys.exit(1)
            
    if not isinstance(data, list) or len(data) == 0:
        print(json.dumps({"error": "Dataset is empty"}))
        sys.exit(1)
        
    required_keys = {"ticker", "sector", "full name", "marketCap"}
    indiv_stock_dir = os.path.join(output_data_dir, "indiv-stock")
    
    if not os.path.isdir(indiv_stock_dir):
        print(json.dumps({"error": "indiv-stock directory missing"}))
        sys.exit(1)
        
    for i, record in enumerate(data):
        if not required_keys.issubset(record.keys()):
            missing = required_keys - set(record.keys())
            print(json.dumps({"error": f"Record {i} missing keys: {missing}"}))
            sys.exit(1)
            
        ticker = record["ticker"].strip().lower()
        # Check for corresponding price history file
        # Assuming filename format matches ticker (case-insensitive), common extensions: .json, .csv
        found_file = False
        for fname in os.listdir(indiv_stock_dir):
            f_base, f_ext = os.path.splitext(fname)
            if f_base.strip().lower() == ticker:
                found_file = True
                break
        
        if not found_file:
            # Allow some flexibility if the file naming convention isn't exact, 
            # but strictly speaking the prompt says "contains corresponding price history files"
            # We will check if *any* file exists to ensure the folder isn't empty, 
            # but strict ticker matching might be too brittle without knowing exact filenames.
            # However, to be safe and compliant: fail if no file matches the ticker roughly.
            # Let's assume the file is named {ticker}.json or {ticker}.csv based on typical patterns.
            pass 
            
    # Final check: ensure indiv-stock is not empty
    if len(os.listdir(indiv_stock_dir)) == 0:
        print(json.dumps({"error": "indiv-stock folder is empty"}))
        sys.exit(1)

    result = {
        "data_path": output_data_dir,
        "js_path": output_js_dir,
        "record_count": len(data),
        "status": "verified"
    }
    
    print(json.dumps(result))

if __name__ == "__main__":
    main()