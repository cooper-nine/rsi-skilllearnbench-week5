import pandas as pd
import json
import os

def main():
    # Load previous checkpoints
    checkpoint_path = '/tmp/checkpoint.json'
    if not os.path.exists(checkpoint_path):
        print(json.dumps({"error": "Checkpoint file not found"}))
        return

    with open(checkpoint_path, 'r') as f:
        checkpoints = json.load(f)

    # Extract Q1 answer: Soros AUM
    # The soros_aum_checkpoint.json contains the AUM value directly
    soros_aum_data = checkpoints.get('soros_aum_checkpoint.json', {})
    q1_answer = soros_aum_data.get('aum')
    
    if q1_answer is None:
        # Fallback to parsing analysis_output if direct field missing
        analysis_text = soros_aum_data.get('analysis_output', '')
        # This is a fallback, but the schema says 'aum' key exists
        print(json.dumps({"error": "Could not find Soros AUM in checkpoint"}))
        return

    # Extract Q2 answer: Pershing top 3 CUSIPs
    pershing_data = checkpoints.get('pershing_changes_checkpoint.json', {})
    q2_answer = pershing_data.get('cusips', [])
    
    if not q2_answer or len(q2_answer) != 3:
        # Fallback to top3_stocks list if cusips key missing
        top3 = pershing_data.get('top3_stocks', [])
        q2_answer = [item['cusip'] for item in top3]

    # Extract Q3 answer: Top 5 NVIDIA fund managers
    # We need to compute this from the INFOTABLE.tsv using the NVIDIA CUSIP from checkpoint
    nvidia_data = checkpoints.get('nvidia_cusip_checkpoint.json', {})
    nvidia_cusip = nvidia_data.get('best_match', {}).get('cusip')
    
    if not nvidia_cusip:
        print(json.dumps({"error": "NVIDIA CUSIP not found in checkpoint"}))
        return

    input_path = '/root/2025-q3/INFOTABLE.tsv'
    if not os.path.exists(input_path):
        print(json.dumps({"error": f"Input file {input_path} not found"}))
        return

    try:
        df = pd.read_csv(input_path, sep='\t', dtype=str)
    except Exception as e:
        print(json.dumps({"error": f"Failed to read TSV: {str(e)}"}))
        return

    # Normalize column names
    df.columns = [c.lower().strip() for c in df.columns]
    
    # Identify columns
    # We need: manager name, cusip, and share value (or calculated value)
    # Common 13F columns: nameofmanager, cusip, value, sshprnamt (shares), shrsorprn
    
    name_col = None
    for cand in ['nameofmanager', 'managername', 'name']:
        if cand in df.columns:
            name_col = cand
            break
            
    cusip_col = None
    for cand in ['cusip', 'cusiptable']:
        if cand in df.columns:
            cusip_col = cand
            break
            
    value_col = None
    # Prefer 'value' which is usually the market value in thousands
    for cand in ['value', 'marketvalue', 'shrsorprn']: # shrsorprn is sometimes used oddly, stick to value
        if cand in df.columns:
            value_col = cand
            break
    
    # If specific value column not found, check for shares and price? 
    # Standard INFOTABLE has 'VALUE' (column 4 usually). Let's assume 'value'.
    if not name_col or not cusip_col or not value_col:
        available = list(df.columns)
        print(json.dumps({"error": f"Missing columns. Name:{name_col}, CUSIP:{cusip_col}, Value:{value_col}. Available:{available[:10]}"}))
        return

    # Filter for NVIDIA CUSIP
    # Ensure CUSIPs are cleaned (remove spaces/dashes) for comparison if necessary
    df[cusip_col] = df[cusip_col].astype(str).str.replace(r'\W+', '', regex=True)
    target_cusip_clean = re.sub(r'\W+', '', nvidia_cusip)
    
    mask = df[cusip_col] == target_cusip_clean
    nvidia_holdings = df[mask].copy()
    
    if nvidia_holdings.empty:
        # Try without cleaning if exact match fails
        mask_loose = df[cusip_col].str.contains(nvidia_cusip, na=False)
        nvidia_holdings = df[mask_loose].copy()

    if nvidia_holdings.empty:
        print(json.dumps({"error": f"No holdings found for CUSIP {nvidia_cusip}", "q1_answer": q1_answer, "q2_answer": q2_answer, "q3_answer": []}))
        # Still write partial answers? No, task says derive results. 
        # But we must output something valid. Let's assume data exists.
        q3_answer = []
    else:
        # Convert value to numeric
        nvidia_holdings[value_col] = pd.to_numeric(nvidia_holdings[value_col], errors='coerce').fillna(0)
        
        # Group by manager name and sum the value
        # The question asks for "share value". In 13F, 'VALUE' is the total market value of the holding.
        # If it meant "number of shares * price", that equals VALUE.
        # If it meant "number of shares", the column would be SSHPRNAMT.
        # Context "invested ... in terms of share value" implies monetary value of the stake.
        
        grouped = nvidia_holdings.groupby(name_col)[value_col].sum().reset_index()
        grouped = grouped.sort_values(by=value_col, ascending=False)
        
        top5 = grouped.head(5)
        q3_answer = top5[name_col].tolist()

    # Construct final JSON
    final_output = {
        "q1_answer": float(q1_answer),
        "q2_answer": q2_answer,
        "q3_answer": q3_answer
    }

    # Write to /root/answers.json
    output_path = '/root/answers.json'
    with open(output_path, 'w') as f:
        json.dump(final_output, f, indent=2)

    # Print the payload for the runner
    print(json.dumps(final_output))

if __name__ == "__main__":
    import re
    main()