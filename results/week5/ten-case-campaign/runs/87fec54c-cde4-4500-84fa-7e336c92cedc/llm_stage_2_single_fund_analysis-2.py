import subprocess
import json
import re
import os

def run_search(keywords, quarter):
    """Run the search_fund.py script to find an accession number."""
    cmd = [
        "python3",
        "/root/scripts/search_fund.py",
        "--keywords", keywords,
        "--quarter", quarter,
        "--topk", "1"
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    output = result.stdout
    
    # Parse the accession number from the output
    match = re.search(r'ACCESSION_NUMBER:\s*(\S+)', output)
    if match:
        return match.group(1)
    return None

def run_one_fund_analysis(accession_number, quarter):
    """Run the one_fund_analysis.py script to get AUM and holdings count."""
    cmd = [
        "python3",
        "/root/scripts/one_fund_analysis.py",
        "--accession_number", accession_number,
        "--quarter", quarter
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    return result.stdout

def parse_analysis_output(output):
    """Parse the output of one_fund_analysis.py to extract AUM and stock holdings count."""
    aum = None
    stock_holdings_count = None
    
    for line in output.splitlines():
        if "AUM" in line or "Assets Under Management" in line:
            # Try to extract numeric value
            match = re.search(r'[\$]?([\d,]+(?:\.\d+)?)', line.replace(',', ''))
            if match:
                aum = float(match.group(1).replace(',', ''))
        elif "Total number of stock holdings" in line or "Stock Holdings" in line:
            match = re.search(r'(\d+)', line)
            if match:
                stock_holdings_count = int(match.group(1))
    
    return aum, stock_holdings_count

def main():
    # First, try to get Renaissance Q3 accession from previous checkpoint
    try:
        with open('/tmp/checkpoint.json', 'r') as f:
            prev_checkpoint = json.load(f)
        
        if 'checkpoint-fund-ids.json' in prev_checkpoint:
            fund_ids = prev_checkpoint['checkpoint-fund-ids.json']
            renaissance_q3_accession = fund_ids.get('renaissance_q3_accession')
            
            if renaissance_q3_accession:
                print(f"Found Renaissance Q3 accession in checkpoint: {renaissance_q3_accession}")
            else:
                # Need to search for it
                renaissance_q3_accession = run_search("renaissance technologies", "2025-q3")
                if not renaissance_q3_accession:
                    raise ValueError("Could not find Renaissance Technologies Q3 accession number")
        else:
            # Need to search for it
            renaissance_q3_accession = run_search("renaissance technologies", "2025-q3")
            if not renaissance_q3_accession:
                raise ValueError("Could not find Renaissance Technologies Q3 accession number")
                
    except FileNotFoundError:
        # No previous checkpoint, need to search
        renaissance_q3_accession = run_search("renaissance technologies", "2025-q3")
        if not renaissance_q3_accession:
            raise ValueError("Could not find Renaissance Technologies Q3 accession number")
    
    print(f"Using Renaissance Q3 accession: {renaissance_q3_accession}")
    
    # Run the one fund analysis for Q3 2025
    analysis_output = run_one_fund_analysis(renaissance_q3_accession, "2025-q3")
    print(f"Analysis output:\n{analysis_output}")
    
    # Parse the results
    aum, stock_holdings_count = parse_analysis_output(analysis_output)
    
    if aum is None or stock_holdings_count is None:
        # Try alternative parsing - look for common patterns
        for line in analysis_output.splitlines():
            line_lower = line.lower()
            if 'aum' in line_lower or 'assets under management' in line_lower:
                numbers = re.findall(r'[\$]?([\d,]+(?:\.\d+)?)', line.replace(',', ''))
                if numbers:
                    aum = float(numbers[0])
            if 'holding' in line_lower and 'count' in line_lower or 'number of' in line_lower:
                numbers = re.findall(r'(\d+)', line)
                if numbers:
                    stock_holdings_count = int(numbers[-1])
    
    # Create the checkpoint data
    checkpoint_data = {
        "renaissance_q3_aum": aum,
        "renaissance_q3_stock_holdings_count": stock_holdings_count,
        "renaissance_q3_accession": renaissance_q3_accession
    }
    
    print(json.dumps(checkpoint_data))

if __name__ == "__main__":
    main()