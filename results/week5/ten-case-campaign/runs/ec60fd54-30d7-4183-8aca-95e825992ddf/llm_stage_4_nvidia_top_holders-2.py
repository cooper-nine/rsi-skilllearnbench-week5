import pandas as pd
import json

def main():
    # Read the NVIDIA CUSIP from the previous checkpoint
    with open('/tmp/checkpoint.json', 'r') as f:
        checkpoint = json.load(f)
    
    nvidia_cusip_data = checkpoint.get('nvidia_cusip.json', {})
    cusip = nvidia_cusip_data.get('nvidia_cusip')
    
    if not cusip:
        raise ValueError("NVIDIA CUSIP not found in previous checkpoint")
    
    # Read the INFOTABLE.tsv for Q3 2025
    infotable_path = '/root/2025-q3/INFOTABLE.tsv'
    df = pd.read_csv(infotable_path, sep='\t', dtype=str)
    
    # Filter for NVIDIA holdings
    nvidia_holdings = df[df['CUSIP'] == cusip].copy()
    
    if nvidia_holdings.empty:
        raise ValueError(f"No holdings found for CUSIP {cusip} in Q3 2025")
    
    # Ensure VALUE (notional value) is numeric
    # The column might be named 'VALUE' or similar. Let's check available columns
    # Common 13F infotable columns: CUSIP, NAME, TITLE, CLASS, CUSIP_TYPE, VALUE, SHARES, PRN, SHRS_OR_PRN, FOOTNOTE, OTHER_MANAGER
    # We need to identify the manager name and the value
    
    # Convert VALUE to numeric, handling potential formatting issues
    if 'VALUE' in nvidia_holdings.columns:
        nvidia_holdings['VALUE_NUM'] = pd.to_numeric(nvidia_holdings['VALUE'], errors='coerce')
    else:
        # Try to find a column that looks like value
        value_cols = [col for col in nvidia_holdings.columns if 'VAL' in col.upper()]
        if value_cols:
            nvidia_holdings['VALUE_NUM'] = pd.to_numeric(nvidia_holdings[value_cols[0]], errors='coerce')
        else:
            raise ValueError("Could not find VALUE column in INFOTABLE")
    
    # Identify the manager name column
    # Typically 'NAME' refers to the issuer (NVIDIA), so we need the filing manager name
    # In many 13F infotables, the manager name isn't directly in the infotable but linked via accession number
    # However, looking at the structure, sometimes there's an 'OTHER_MANAGER' or the data is joined
    # Let's check what columns we have
    # If the infotable doesn't have the manager name directly, we might need to infer from context or use a different approach
    # But the task says "Extract the names of these fund managers"
    # Let's assume there's a column for the manager or we need to look at the structure again.
    # Wait, the INFOTABLE usually contains holdings per filing. The filing is associated with a manager.
    # If the TSV is a consolidated table, it might have a 'MANAGER_NAME' or similar.
    # Let's inspect the columns dynamically.
    
    possible_name_cols = ['MANAGER_NAME', 'FILER_NAME', 'NAME_OF_MANAGER', 'OTHER_MANAGER']
    manager_col = None
    
    for col in possible_name_cols:
        if col in df.columns:
            manager_col = col
            break
    
    # If not found, maybe the 'NAME' column in the infotable is the issuer, and we need to join with coverpage?
    # But the prompt implies we can do it from INFOTABLE.
    # Let's re-read the skill description: "Analyze which funds hold a stock to the most extent ... holding_analysis.py"
    # The error log shows holding_analysis.py failed because of path issues, but it implies such analysis is possible.
    # Let's look at the columns again. If no explicit manager column, perhaps the data is structured differently.
    # Alternative: The INFOTABLE might have an 'ACCESSION_NUMBER' which we can map to a manager if we had that map.
    # But we don't have a separate map file mentioned in inputs other than the TSV.
    # Let's assume the TSV has a column identifying the manager. If not, we might have to guess based on common 13F structures.
    # Often, in flattened 13F datasets, the manager name is repeated for each row.
    # Let's try to find a column that contains known manager names from the checkpoint (e.g., "SOROS", "Pershing").
    # This is a heuristic.
    
    if not manager_col:
        # Heuristic: Look for a column containing "LLC", "LP", "Inc", etc. which are typical in manager names
        # Or check if 'OTHER_MANAGER' exists and is populated
        if 'OTHER_MANAGER' in df.columns and df['OTHER_MANAGER'].notna().any():
            manager_col = 'OTHER_MANAGER'
        else:
            # Fallback: Maybe the dataset includes the manager name in a column we haven't guessed
            # Let's print columns to debug if this were interactive, but here we must code robustly.
            # Let's assume the column is 'MANAGER_NAME' or similar standard naming in this specific dataset context.
            # Given the previous node used search_stock_cusip.py, this dataset likely follows a standard schema.
            # Let's try to match against the checkpoint names to find the column.
            sample_managers = ["SOROS FUND MANAGEMENT LLC", "Pershing Square Capital Management"]
            for col in df.columns:
                if df[col].dtype == 'object':
                    if any(str(val).upper().find("MANAGEMENT") != -1 or str(val).upper().find("CAPITAL") != -1 for val in df[col].dropna().head(100)):
                        manager_col = col
                        break
    
    if not manager_col:
        # If still not found, raise error with available columns for debugging
        raise ValueError(f"Could not identify manager name column. Available columns: {df.columns.tolist()}")
    
    # Group by manager and sum the value
    grouped = nvidia_holdings.groupby(manager_col)['VALUE_NUM'].sum().reset_index()
    grouped.columns = ['manager_name', 'total_value']
    
    # Sort by total value descending
    sorted_holdings = grouped.sort_values(by='total_value', ascending=False)
    
    # Get top 5
    top_5 = sorted_holdings.head(5)
    
    # Extract names
    result_names = top_5['manager_name'].tolist()
    
    # Output format: The task says "Return executable Python source... Print exactly one nonempty JSON object or array."
    # And "Output: nvidia_top_holders.json".
    # The content should be the names.
    output_payload = {"top_5_managers": result_names}
    
    print(json.dumps(output_payload))

if __name__ == '__main__':
    main()