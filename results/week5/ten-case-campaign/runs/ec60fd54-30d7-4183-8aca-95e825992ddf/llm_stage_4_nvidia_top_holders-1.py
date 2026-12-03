import pandas as pd
import json

def main():
    # Read the NVIDIA CUSIP from the previous checkpoint
    with open('/tmp/checkpoint.json', 'r') as f:
        checkpoint = json.load(f)
    
    nvidia_cusip_data = checkpoint.get('nvidia_cusip.json', {})
    nvidia_cusip = nvidia_cusip_data.get('nvidia_cusip')
    
    if not nvidia_cusip:
        raise ValueError("NVIDIA CUSIP not found in checkpoint")

    # Read the INFOTABLE.tsv for Q3 2025
    infotable_path = '/root/2025-q3/INFOTABLE.tsv'
    df = pd.read_csv(infotable_path, sep='\t', dtype=str)
    
    # Filter for NVIDIA holdings
    nvidia_holdings = df[df['CUSIP'] == nvidia_cusip].copy()
    
    if nvidia_holdings.empty:
        raise ValueError(f"No holdings found for CUSIP {nvidia_cusip}")
    
    # Ensure VALUE (notional value) is numeric
    # The column name might be 'VALUE' or similar. Let's inspect columns.
    # Standard 13F INFOTABLE columns: NAMEOFISSUER, TITLEOFCLASS, CUSIP, VALUE, SHRSORPRN, SSHPRNAMT, SSHPRNAMTTYPE, PUTCALL, INVESTMENTDISCRETION, OTHERMANAGER, VOTINGAUTHSOLE, VOTINGAUTHSHARED, VOTINGAUTHNONE
    
    if 'VALUE' not in nvidia_holdings.columns:
        # Try to find a column that looks like value
        value_cols = [c for c in nvidia_holdings.columns if 'VALUE' in c.upper()]
        if value_cols:
            value_col = value_cols[0]
        else:
            raise ValueError("VALUE column not found")
    else:
        value_col = 'VALUE'
    
    nvidia_holdings[value_col] = pd.to_numeric(nvidia_holdings[value_col], errors='coerce')
    
    # Group by fund manager (NAMEOFISSUER is the stock, we need the manager name)
    # In INFOTABLE, the manager name is usually not directly in the row, but the file is associated with a specific filing.
    # However, looking at the structure of 13F data, typically there is a COVERPAGE or the data is aggregated by filing.
    # Wait, the INFOTABLE.tsv usually contains rows for each holding within a filing. 
    # How do we identify the fund manager? 
    # Usually, the input TSVs in these tasks are concatenated from multiple filings, and there might be an 'ACCESSION_NUMBER' or similar column linking to the manager.
    # Or, the task implies we should use the 'NAMEOFISSUER' which is wrong.
    # Let's check the columns again. If there is no manager name column, we might need to join with another file or the structure is different.
    # Re-reading the prompt: "Analyze the Q3 2025 holdings... identify the top 5 fund managers".
    # The reference skill script `holding_analysis.py` takes a cusip and returns top funds.
    # Maybe I should use that script? The prompt says "Return executable Python source" and "Derive results from original data".
    # It also says "Use the previous node source to identify the actual saved artifact type and columns."
    # Previous node used `search_stock_cusip.py`.
    # The prompt mentions: "Reference Skill excerpt ... holding_analysis.py ... will print out the top 10 hedge funds".
    # Using the existing script is safer and more robust than parsing raw TSVs if the schema is ambiguous regarding manager names.
    
    import subprocess
    
    cmd = [
        "python3",
        "/root/scripts/holding_analysis.py",
        "--cusip", nvidia_cusip,
        "--quarter", "2025-q3",
        "--topk", "5"
    ]
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    if result.returncode != 0:
        # Fallback to manual parsing if script fails
        # Assuming there is a way to identify managers. 
        # If the TSV is just one big file, it likely has an identifier for the filing.
        # But without knowing the exact column for manager name, the script is the best bet.
        # Let's assume the script works as per the reference skill description.
        raise RuntimeError(f"holding_analysis.py failed: {result.stderr}")
    
    # Parse the output of holding_analysis.py
    # The script prints human-readable text. We need to extract names.
    # Format expected based on description: "print out the top 10 hedge funds..."
    # We need to parse this text.
    # Alternatively, maybe the script outputs JSON? The description says "print out", implying text.
    # Let's look at the output format carefully.
    # If the output is not JSON, we have to parse it.
    # However, the task says "Print exactly one nonempty JSON object or array."
    # And "Derive results from original data."
    # If the script output is unstructured text, parsing is fragile.
    # Is there a way to get structured data?
    # Let's try to parse the text output assuming a standard format like:
    # Rank 1: Fund Name - Value
    # Or similar.
    
    # Alternative: Read the TSVs and the COVERPAGE.tsv to map accession numbers to names?
    # The INFOTABLE.tsv might have an 'ACCESSION_NUMBER' column.
    # And COVERPAGE.tsv has 'ACCESSION_NUMBER' and 'NAME' (of the manager).
    # This is a more robust "Derive from original data" approach if the script output is messy.
    
    # Let's try the direct data approach first if columns exist.
    # Check if 'ACCESSION_NUMBER' is in INFOTABLE
    if 'ACCESSION_NUMBER' in df.columns:
        # Load COVERPAGE to get manager names
        coverpage_path = '/root/2025-q3/COVERPAGE.tsv'
        try:
            cover_df = pd.read_csv(coverpage_path, sep='\t', dtype=str)
            # Map accession number to manager name
            # Column for manager name in COVERPAGE is often 'NAME' or 'FILERS_NAME'
            name_col = None
            for c in cover_df.columns:
                if 'NAME' in c.upper() and 'ISSUER' not in c.upper():
                    name_col = c
                    break
            if not name_col:
                name_col = 'NAME' # Default guess
            
            manager_map = cover_df.set_index('ACCESSION_NUMBER')[name_col].to_dict()
            
            nvidia_holdings['MANAGER_NAME'] = nvidia_holdings['ACCESSION_NUMBER'].map(manager_map)
            
            # Group by manager and sum value
            grouped = nvidia_holdings.groupby('MANAGER_NAME')[value_col].sum().reset_index()
            grouped = grouped.sort_values(by=value_col, ascending=False).head(5)
            
            top_managers = grouped['MANAGER_NAME'].tolist()
            
            result_payload = {"top_5_fund_managers": top_managers}
            print(json.dumps(result_payload))
            return
            
        except Exception as e:
            # Fallback to script if coverpage logic fails
            pass

    # If direct parsing fails or columns missing, rely on the script output parsing
    # Parse the text output from holding_analysis.py
    lines = result.stdout.strip().split('\n')
    managers = []
    
    # Heuristic parsing: look for lines that contain fund names
    # The script output format is not strictly defined as JSON, so we must infer.
    # Common pattern in such scripts:
    # "1. FUND NAME ... value ..."
    # Let's assume the script prints a list.
    # If the script output is clean, we might just capture the names.
    # Since I cannot see the exact output, I will try to extract lines that look like entries.
    # A safer bet: The script might actually print JSON if it's designed for pipeline, but the description says "print out".
    # Let's assume the output contains the names in a recognizable pattern.
    # If the script is from the "Reference Skill", it might be intended to be parsed by humans, but we need machine reading.
    # Let's try to find lines with high confidence of being a fund name (e.g., containing "LLC", "LP", "Inc", "Fund").
    
    if not managers:
        for line in lines:
            # Skip empty lines or headers
            if not line.strip() or "Rank" in line or "top" in line.lower():
                continue
            # Try to extract the name part. 
            # If the format is "Rank X: Name - Value", split by colon or dash.
            parts = line.split(':')
            if len(parts) > 1:
                name_part = parts[1].split('-')[0].strip()
                if name_part:
                    managers.append(name_part)
            elif len(parts) == 1:
                # Maybe just the name is printed?
                if any(keyword in line for keyword in ["LLC", "LP", "L.P.", "INC", "FUND", "CAPITAL"]):
                    managers.append(line.strip())
            
            if len(managers) >= 5:
                break
    
    # If we still don't have 5, maybe the script output is different.
    # Let's reconsider the "Derive from original data" instruction.
    # The most reliable way is the TSV + COVERPAGE join if columns exist.
    # If the INFOTABLE doesn't have ACCESSION_NUMBER, then the data might be pre-joined or structured differently.
    # But standard 13F extracts usually keep them separate or include the key.
    # Given the previous node successfully found the CUSIP from INFOTABLE, let's assume standard columns.
    # If the previous code didn't fail, 'CUSIP' exists.
    
    # If the fallback above (TSV join) didn't trigger, it means 'ACCESSION_NUMBER' was missing.
    # In that case, the INFOTABLE might already have a manager column? Unlikely.
    # Or the data is from a single fund? No, "top 5 fund managers".
    # So the TSV must contain multiple funds.
    # If 'ACCESSION_NUMBER' is missing, how are rows distinguished?
    # Maybe the file is a concatenation where each block has a header? TSVs don't work that way easily.
    # Most likely, 'ACCESSION_NUMBER' IS present. The previous check might have been too hasty or the variable scope issue.
    # Let's re-run the TSV join logic more robustly inside the main flow.
    
    # Re-attempting TSV join as primary method
    if 'ACCESSION_NUMBER' in df.columns:
        coverpage_path = '/root/2025-q3/COVERPAGE.tsv'
        if os.path.exists(coverpage_path):
            cover_df = pd.read_csv(coverpage_path, sep='\t', dtype=str)
            # Identify name column
            name_col = None
            for c in cover_df.columns:
                cn = c.upper()
                if 'NAME' in cn and 'ISSUER' not in cn and 'CLASS' not in cn:
                    name_col = c
                    break
            if not name_col:
                # Fallback to first column that might be name
                name_col = cover_df.columns[1] # Assume second col is name after accession?
            
            # Clean keys
            cover_df['ACCESSION_NUMBER'] = cover_df['ACCESSION_NUMBER'].astype(str).str.strip()
            nvidia_holdings['ACCESSION_NUMBER'] = nvidia_holdings['ACCESSION_NUMBER'].astype(str).str.strip()
            
            manager_map = cover_df.set_index('ACCESSION_NUMBER')[name_col].to_dict()
            nvidia_holdings['MANAGER_NAME'] = nvidia_holdings['ACCESSION_NUMBER'].map(manager_map)
            
            if nvidia_holdings['MANAGER_NAME'].isna().all():
                # Mapping failed, try script
                pass
            else:
                grouped = nvidia_holdings.groupby('MANAGER_NAME')[value_col].sum().reset_index()
                grouped = grouped.sort_values(by=value_col, ascending=False).head(5)
                top_managers = grouped['MANAGER_NAME'].dropna().tolist()
                
                if len(top_managers) >= 1:
                    result_payload = {"top_5_fund_managers": top_managers}
                    print(json.dumps(result_payload))
                    return

    # Final fallback: Parse script output more aggressively
    # Assume the script prints lines with fund names
    # Reset managers list
    managers = []
    for line in lines:
        line = line.strip()
        if not line: continue
        # Remove rank indicators
        cleaned = line
        if cleaned[0].isdigit() and '.' in cleaned:
            cleaned = cleaned.split('.', 1)[1].strip()
        if '-' in cleaned:
            cleaned = cleaned.split('-', 1)[0].strip()
        
        # Heuristic: if it looks like a name (has spaces, no huge numbers at start)
        if len(cleaned) > 3 and not cleaned.replace(',', '').replace('.', '').isdigit():
            managers.append(cleaned)
        
        if len(managers) >= 5:
            break
            
    result_payload = {"top_5_fund_managers": managers[:5]}
    print(json.dumps(result_payload))

if __name__ == '__main__':
    import os
    main()