import pandas as pd
import json
import subprocess
import sys

def main():
    # Use the reference skill script to fuzzy search for NVIDIA
    cmd = [
        "python3",
        "/root/scripts/search_stock_cusip.py",
        "--keywords", "nvidia",
        "--topk", "1"
    ]
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    cusip = None
    
    if result.returncode == 0 and result.stdout:
        output = result.stdout
        # Parse the output to extract CUSIP
        # Format expected:
        # ** Rank 1 (score = XX.XXX) **
        #   Name: ...
        #   CUSIP: XXXXXXXXX
        
        lines = output.split('\n')
        for i, line in enumerate(lines):
            if 'CUSIP:' in line:
                cusip = line.split('CUSIP:')[1].strip()
                break
    
    # Fallback: If script fails or returns nothing, search the INFOTABLE.tsv directly
    if not cusip:
        infotable_path = '/root/2025-q3/INFOTABLE.tsv'
        df = pd.read_csv(infotable_path, sep='\t', dtype=str)
        
        # Filter rows where NAME contains 'NVIDIA' (case-insensitive)
        mask = df['NAME'].str.contains('NVIDIA', case=False, na=False)
        nvidia_rows = df[mask]
        
        if not nvidia_rows.empty:
            # Get the first match's CUSIP
            cusip = nvidia_rows.iloc[0]['CUSIP']
    
    if not cusip:
        raise ValueError("Could not find CUSIP for NVIDIA")
    
    # Output the result
    result_payload = {"nvidia_cusip": cusip}
    print(json.dumps(result_payload))

if __name__ == '__main__':
    main()