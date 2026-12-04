import pandas as pd
import json
import subprocess
import sys

# Load the previous checkpoint to get the accession number
try:
    with open('/tmp/checkpoint.json', 'r') as f:
        checkpoints = json.load(f)
    
    prev_data = checkpoints.get('soros_q3_checkpoint.json')
    if not prev_data or not isinstance(prev_data, dict):
        raise ValueError("Previous checkpoint not found or invalid")
    
    accession_number = prev_data.get('accession_number')
    fund_name = prev_data.get('fund_name', 'SOROS FUND MANAGEMENT LLC')
    
    if not accession_number:
        raise ValueError("Accession number not found in previous checkpoint")

except Exception as e:
    print(json.dumps({"error": str(e)}))
    sys.exit(1)

# Run the one_fund_analysis.py script
script_path = '/root/scripts/one_fund_analysis.py'
quarter = '2025-q3'

cmd = [
    'python3',
    script_path,
    '--accession_number', accession_number,
    '--quarter', quarter
]

try:
    result = subprocess.run(cmd, capture_output=True, text=True, check=False)
    
    # Parse the output from the script
    output_lines = result.stdout.strip().split('\n')
    
    aum_value = None
    total_holdings = None
    
    for line in output_lines:
        if 'AUM' in line.upper() or 'ASSETS UNDER MANAGEMENT' in line.upper():
            # Try to extract numeric value
            parts = line.split(':')
            if len(parts) > 1:
                try:
                    # Clean and parse the value
                    val_str = parts[-1].strip().replace(',', '').replace('$', '')
                    aum_value = float(val_str)
                except ValueError:
                    pass
        
        if 'TOTAL NUMBER OF HOLDINGS' in line.upper() or 'NUMBER OF HOLDINGS' in line.upper():
            parts = line.split(':')
            if len(parts) > 1:
                try:
                    val_str = parts[-1].strip().replace(',', '')
                    total_holdings = int(float(val_str))
                except ValueError:
                    pass
    
    checkpoint_result = {
        "accession_number": accession_number,
        "fund_name": fund_name,
        "quarter": quarter,
        "aum": aum_value,
        "total_holdings": total_holdings,
        "analysis_output": result.stdout.strip()
    }
    
    if result.stderr:
        checkpoint_result["stderr"] = result.stderr.strip()
    
    print(json.dumps(checkpoint_result))

except Exception as e:
    print(json.dumps({"error": str(e), "accession_number": accession_number}))
    sys.exit(1)