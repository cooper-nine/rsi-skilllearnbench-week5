import pandas as pd
import json

def main():
    # Load previous checkpoint to get accession numbers
    with open('/tmp/checkpoint.json', 'r') as f:
        prev_checkpoint = json.load(f)
    
    pershing_data = prev_checkpoint.get('pershing_accessions_checkpoint.json', {})
    
    q2_accession = pershing_data.get('q2_best', {}).get('accession_number')
    q3_accession = pershing_data.get('q3_best', {}).get('accession_number')
    
    if not q2_accession or not q3_accession:
        print(json.dumps({"error": "Could not find accession numbers in previous checkpoint"}))
        return

    # Read INFOTABLE TSVs
    q2_df = pd.read_csv('/root/2025-q2/INFOTABLE.tsv', sep='\t', dtype=str)
    q3_df = pd.read_csv('/root/2025-q3/INFOTABLE.tsv', sep='\t', dtype=str)
    
    # Normalize column names (lowercase, strip whitespace)
    q2_df.columns = [c.lower().strip() for c in q2_df.columns]
    q3_df.columns = [c.lower().strip() for c in q3_df.columns]
    
    # Identify the accession number column (could be 'accessionnumber', 'accession_number', etc.)
    acc_col_q2 = None
    acc_col_q3 = None
    
    for col in q2_df.columns:
        if 'accession' in col:
            acc_col_q2 = col
            break
    
    for col in q3_df.columns:
        if 'accession' in col:
            acc_col_q3 = col
            break
    
    if not acc_col_q2 or not acc_col_q3:
        # Fallback: try common variations
        possible_names = ['accessionnumber', 'accession_number', 'accessionno']
        for name in possible_names:
            if name in q2_df.columns:
                acc_col_q2 = name
            if name in q3_df.columns:
                acc_col_q3 = name
    
    if not acc_col_q2 or not acc_col_q3:
        print(json.dumps({"error": f"Could not find accession column. Q2 cols: {list(q2_df.columns)[:10]}, Q3 cols: {list(q3_df.columns)[:10]}"}))
        return

    # Filter for Pershing Square holdings
    q2_holdings = q2_df[q2_df[acc_col_q2] == q2_accession].copy()
    q3_holdings = q3_df[q3_df[acc_col_q3] == q3_accession].copy()
    
    # Identify value and CUSIP columns
    def find_column(df, candidates):
        cols_lower = {c.lower(): c for c in df.columns}
        for cand in candidates:
            if cand.lower() in cols_lower:
                return cols_lower[cand.lower()]
        return None
    
    value_candidates = ['value', 'fairmarketvalue', 'shrsorprnval', 'principalamount']
    cusip_candidates = ['cusip', 'cusiptable', 'titleofclass']
    
    val_col_q2 = find_column(q2_holdings, value_candidates)
    val_col_q3 = find_column(q3_holdings, value_candidates)
    cusip_col_q2 = find_column(q2_holdings, cusip_candidates)
    cusip_col_q3 = find_column(q3_holdings, cusip_candidates)
    
    if not val_col_q2 or not val_col_q3:
        print(json.dumps({"error": f"Could not find value column. Q2: {val_col_q2}, Q3: {val_col_q3}"}))
        return
    
    if not cusip_col_q2 or not cusip_col_q3:
        # Try to use titleofclass as fallback if cusip not found, but usually cusip exists
        # Let's check what columns we have
        print(json.dumps({"error": f"Could not find CUSIP column. Q2 cols: {list(q2_holdings.columns)}, Q3 cols: {list(q3_holdings.columns)}"}))
        return

    # Convert value to numeric
    q2_holdings['value_num'] = pd.to_numeric(q2_holdings[val_col_q2], errors='coerce').fillna(0)
    q3_holdings['value_num'] = pd.to_numeric(q3_holdings[val_col_q3], errors='coerce').fillna(0)
    
    # Aggregate by CUSIP (in case of multiple entries per CUSIP)
    q2_summary = q2_holdings.groupby(cusip_col_q2)['value_num'].sum().reset_index()
    q2_summary.columns = ['cusip', 'q2_value']
    
    q3_summary = q3_holdings.groupby(cusip_col_q3)['value_num'].sum().reset_index()
    q3_summary.columns = ['cusip', 'q3_value']
    
    # Merge Q2 and Q3 data
    merged = pd.merge(q2_summary, q3_summary, on='cusip', how='outer')
    merged['q2_value'] = merged['q2_value'].fillna(0)
    merged['q3_value'] = merged['q3_value'].fillna(0)
    
    # Calculate change
    merged['change'] = merged['q3_value'] - merged['q2_value']
    
    # Filter for positive changes and sort
    positive_changes = merged[merged['change'] > 0].sort_values('change', ascending=False)
    
    # Get top 3
    top3 = positive_changes.head(3)
    
    result = {
        "top3_stocks": top3[['cusip', 'change']].to_dict('records'),
        "cusips": top3['cusip'].tolist(),
        "q2_accession": q2_accession,
        "q3_accession": q3_accession
    }
    
    print(json.dumps(result))

if __name__ == "__main__":
    main()