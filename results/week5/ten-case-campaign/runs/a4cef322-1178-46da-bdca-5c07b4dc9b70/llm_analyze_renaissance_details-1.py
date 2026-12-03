import subprocess
import json
import sys
import os
import re

def run_one_fund_analysis(accession_number, quarter):
    """
    Runs the one_fund_analysis.py script for a specific fund and quarter.
    Returns the stdout of the command.
    """
    cmd = [
        "python3",
        "scripts/one_fund_analysis.py",
        "--accession_number", accession_number,
        "--quarter", quarter
    ]
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        return result.stdout
    except subprocess.CalledProcessError as e:
        print(f"Error running analysis: {e.stderr}", file=sys.stderr)
        # Even if check=True fails, we might have partial output in stderr or stdout depending on implementation
        # But usually check=True raises. Let's try to return stdout if available, else raise.
        if e.stdout:
            return e.stdout
        raise

def parse_analysis_output(output):
    """
    Parses the text output from one_fund_analysis.py to extract AUM and stock holdings count.
    Expected format based on typical CLI outputs:
    - Assets Under Management (AUM): $XX.XX Million
    - Total number of stock holdings: XX
    """
    metrics = {}
    
    if not output:
        return metrics

    lines = output.split('\n')
    
    for line in lines:
        line = line.strip()
        
        # Pattern for AUM: "Assets Under Management (AUM): $123.45 Million"
        aum_match = re.search(r'Assets Under Management \(AUM\):\s*\$?([\d,.]+)\s*(Million|Billion)?', line, re.IGNORECASE)
        if aum_match:
            value_str = aum_match.group(1).replace(',', '')
            unit = aum_match.group(2)
            value = float(value_str)
            if unit and unit.lower() == 'billion':
                value *= 1000
            # Standardize to Million if needed, or just store raw value with unit context. 
            # The prompt asks for AUM, usually a number. Let's store the float value in Millions.
            metrics['aum_millions'] = value
            
        # Pattern for holdings: "Total number of stock holdings: 123"
        holdings_match = re.search(r'Total number of stock holdings:\s*(\d+)', line, re.IGNORECASE)
        if holdings_match:
            metrics['stock_holdings_count'] = int(holdings_match.group(1))
            
    return metrics

def main():
    # Read the previous checkpoint to get the accession number
    checkpoint_path = "/tmp/checkpoint.json"
    
    if not os.path.exists(checkpoint_path):
        print(json.dumps({"error": "Checkpoint file not found"}))
        return

    with open(checkpoint_path, 'r') as f:
        checkpoint_data = json.load(f)
    
    # The previous node saved a file path under the key "renaissance_q3_accession.json"
    # Or it might have failed. Let's check.
    prev_node_key = "renaissance_q3_accession.json"
    
    if prev_node_key not in checkpoint_data:
        print(json.dumps({"error": "Previous node output not found in checkpoint"}))
        return
        
    prev_output = checkpoint_data[prev_node_key]
    
    # Check if the previous node reported an error
    if isinstance(prev_output, dict) and "error" in prev_output:
        print(json.dumps({"error": f"Previous stage failed: {prev_output['error']}"}))
        return
    
    # The previous node printed {"path": "/tmp/renaissance_q3_accession.json"}
    if isinstance(prev_output, dict) and "path" in prev_output:
        accession_file_path = prev_output["path"]
    else:
        # Fallback if the structure is different, though spec says print JSON object with path
        print(json.dumps({"error": "Invalid previous output format"}))
        return

    if not os.path.exists(accession_file_path):
        print(json.dumps({"error": f"Accession file not found at {accession_file_path}"}))
        return

    with open(accession_file_path, 'r') as f:
        accession_data = json.load(f)
    
    accession_number = accession_data.get("accession_number")
    
    if not accession_number:
        print(json.dumps({"error": "No accession number found in previous output"}))
        return

    # Run the analysis for 2025-q3
    quarter = "2025-q3"
    print(f"Running analysis for {accession_number} in {quarter}...", file=sys.stderr)
    
    try:
        analysis_output = run_one_fund_analysis(accession_number, quarter)
    except Exception as e:
        print(json.dumps({"error": str(e)}))
        return

    # Parse the output
    metrics = parse_analysis_output(analysis_output)
    
    if not metrics:
        # If parsing failed, output the raw text for debugging or return error
        print(json.dumps({"error": "Could not parse AUM or holdings from script output", "raw_output": analysis_output[:500]}))
        return

    # Prepare the final result
    result = {
        "accession_number": accession_number,
        "quarter": quarter,
        "aum_millions": metrics.get('aum_millions'),
        "stock_holdings_count": metrics.get('stock_holdings_count')
    }
    
    # Save to artifact file as requested ("Persist every intermediate result... save it under /tmp using JSON")
    output_artifact_path = "/tmp/renaissance_fund_metrics.json"
    with open(output_artifact_path, 'w') as f:
        json.dump(result, f, indent=2)
    
    # Print the payload directly as required: "Print the payload directly with print(json.dumps(dict_or_list))"
    # And "For a saved artifact print a JSON object with its path."
    # The instruction says: "If this node produces a dataset, save it under /tmp... Print the payload directly... For a saved artifact print a JSON object with its path."
    # Since the output name is renaissance_fund_metrics.json, and it's a small metric set, we can both save it and report the path.
    # However, the prompt says "Output: renaissance_fund_metrics.json". Usually this means the content of that JSON is the output.
    # But the specific instruction "For a saved artifact print a JSON object with its path" suggests returning the path.
    # Let's follow the pattern of the previous node which returned {"path": ...}.
    
    print(json.dumps({"path": output_artifact_path}))

if __name__ == "__main__":
    main()