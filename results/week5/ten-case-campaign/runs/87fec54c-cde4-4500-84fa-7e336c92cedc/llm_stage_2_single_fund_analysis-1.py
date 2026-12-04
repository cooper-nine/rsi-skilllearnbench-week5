import json
import subprocess
import re
import os

def main():
    # Read previous checkpoint to get the Renaissance Q3 accession number
    with open('/tmp/checkpoint.json', 'r') as f:
        prev_checkpoint = json.load(f)
    
    fund_ids = prev_checkpoint.get('checkpoint-fund-ids.json', {})
    renaissance_q3_accession = fund_ids.get('renaissance_q3_accession')
    
    if not renaissance_q3_accession:
        raise ValueError("Renaissance Q3 accession number not found in previous checkpoint")
    
    # Run the one_fund_analysis.py script for Q3 2025
    cmd = [
        "python3",
        "/root/scripts/one_fund_analysis.py",
        "--accession_number", renaissance_q3_accession,
        "--quarter", "2025-q3"
    ]
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    output = result.stdout
    
    # Parse AUM and total count of stock holdings from the output
    # The script typically outputs lines like:
    # "Assets Under Management (AUM): $X,XXX,XXX,XXX"
    # "Total number of stock holdings: XXXX"
    
    aum = None
    stock_holdings_count = None
    
    for line in output.split('\n'):
        # Look for AUM
        aum_match = re.search(r'Assets Under Management \(AUM\):\s*\$?([\d,]+)', line)
        if aum_match:
            aum_str = aum_match.group(1).replace(',', '')
            aum = int(aum_str)
        
        # Look for total stock holdings
        holdings_match = re.search(r'Total number of stock holdings:\s*(\d+)', line)
        if holdings_match:
            stock_holdings_count = int(holdings_match.group(1))
    
    if aum is None or stock_holdings_count is None:
        # If regex parsing fails, try alternative patterns or print output for debugging
        # Alternative pattern for AUM might be just "AUM:" or similar
        for line in output.split('\n'):
            if 'AUM' in line.upper() and aum is None:
                numbers = re.findall(r'\d+', line)
                if numbers:
                    # Take the largest number as AUM (usually in dollars)
                    aum = int(''.join(numbers))
            
            if 'holdings' in line.lower() and 'stock' in line.lower() and stock_holdings_count is None:
                numbers = re.findall(r'\d+', line)
                if numbers:
                    stock_holdings_count = int(numbers[-1])
    
    if aum is None or stock_holdings_count is None:
        raise ValueError(f"Could not parse AUM or stock holdings from output:\n{output}")
    
    # Create the checkpoint data
    checkpoint_data = {
        "aum": aum,
        "stock_holdings_count": stock_holdings_count
    }
    
    # Print the checkpoint data as JSON
    print(json.dumps(checkpoint_data))

if __name__ == "__main__":
    main()