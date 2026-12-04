import pandas as pd
import json

def main():
    # Load previous checkpoint to get accession numbers
    with open('/tmp/checkpoint.json', 'r') as f:
        prev_checkpoint = json.load(f)
    
    pershing_data = prev_checkpoint.get('pershing_accessions_checkpoint.json', {})
    
    q2_accession = None
    q3_accession = None
    
    if 'q2_best' in pershing_data:
        q2_accession = pershing_data['q2_best'].get('accession_number')
    if 'q3_best' in pershing_data:
        q3_accession = pershing_data['q3_best'].get('accession_number')
    
    if not q2_accession or not q3_accession:
        print(json.dumps({"error": "Could not find accession numbers for Pershing Square"}))
        return

    # Read Q2 and Q3 INFOTABLE.tsv files
    q2_df = pd.read_csv('/root/2025-q2/INFOTABLE.tsv', sep='\t', dtype=str)
    q3_df = pd.read_csv('/root/2025-q3/INFOTABLE.tsv', sep='\t', dtype=str)
    
    # Filter for Pershing Square holdings using accession numbers
    q2_holdings = q2_df[q2_df['accessionNumber'] == q2_accession].copy()
    q3_holdings = q3_df[q3_df['accessionNumber'] == q3_accession].copy()
    
    # Ensure we have the necessary columns
    required_cols = ['cusip', 'value']
    for col in required_cols:
        if col not in q2_holdings.columns or col not in q3_holdings.columns:
            # Try alternative column names
            alt_col_map = {'cusip': ['cusip', 'CUSIP'], 'value': ['value', 'VALUE']}
            for orig, alts in alt_col_map.items():
                if orig not in q2_holdings.columns:
                    for alt in alts:
                        if alt in q2_holdings.columns:
                            q2_holdings[orig] = q2_holdings[alt]
                            break
                if orig not in q3_holdings.columns:
                    for alt in alts:
                        if alt in q3_holdings.columns:
                            q3_holdings[orig] = q3_holdings[alt]
                            break
    
    # Convert value to numeric
    q2_holdings['value_num'] = pd.to_numeric(q2_holdings['value'], errors='coerce').fillna(0)
    q3_holdings['value_num'] = pd.to_numeric(q3_holdings['value'], errors='coerce').fillna(0)
    
    # Group by CUSIP to handle any duplicates
    q2_summary = q2_holdings.groupby('cusip')['value_num'].sum().reset_index()
    q2_summary.columns = ['cusip', 'q2_value']
    
    q3_summary = q3_holdings.groupby('cusip')['value_num'].sum().reset_index()
    q3_summary.columns = ['cusip', 'q3_value']
    
    # Merge Q2 and Q3 data
    merged = pd.merge(q2_summary, q3_summary, on='cusip', how='outer')
    merged['q2_value'] = merged['q2_value'].fillna(0)
    merged['q3_value'] = merged['q3_value'].fillna(0)
    
    # Calculate change
    merged['change'] = merged['q3_value'] - merged['q2_value']
    
    # Filter for positive changes only
    positive_changes = merged[merged['change'] > 0]
    
    # Sort by change descending and get top 3
    top3 = positive_changes.sort_values('change', ascending=False).head(3)
    
    # Prepare output
    result = {
        "top3_positive_changes": [
            {"cusip": row['cusip'], "change": float(row['change'])}
            for _, row in top3.iterrows()
        ],
        "q2_accession": q2_accession,
        "q3_accession": q3_accession
    }
    
    print(json.dumps(result))

if __name__ == "__main__":
    main()