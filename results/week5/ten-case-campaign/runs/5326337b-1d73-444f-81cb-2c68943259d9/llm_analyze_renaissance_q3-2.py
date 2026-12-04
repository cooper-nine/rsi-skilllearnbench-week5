import pandas as pd
import json
import os

# Read previous checkpoint from /tmp/checkpoint.json using the key 'renaissance_q3_checkpoint.json'
checkpoint_path = '/tmp/checkpoint.json'
with open(checkpoint_path, 'r') as f:
    full_checkpoint = json.load(f)

prev_data = full_checkpoint['renaissance_q3_checkpoint.json']
accession_number = prev_data['accession_number']

# Read the INFOTABLE.tsv for Q3 2025
infotable_path = '/root/2025-q3/INFOTABLE.tsv'
df = pd.read_csv(infotable_path, sep='\t', dtype=str)

# Filter rows for the specific accession number
fund_df = df[df['ACCESSION_NUMBER'] == accession_number]

# Calculate AUM: Sum of VALUE column (convert to numeric, handle errors)
fund_df['VALUE_NUMERIC'] = pd.to_numeric(fund_df['VALUE'], errors='coerce').fillna(0)
aum = float(fund_df['VALUE_NUMERIC'].sum())

# Count distinct stock holdings
# Strategy: Use CUSIP if available and non-empty, otherwise fallback to NAME_OF_ISSUER + CLASS_OF_SECURITIES
distinct_holdings = 0
if 'CUSIP' in fund_df.columns:
    # Clean CUSIPs: drop NaN and empty strings
    cusip_col = fund_df['CUSIP'].replace('', pd.NA).dropna()
    if not cusip_col.empty:
        distinct_holdings = cusip_col.nunique()
    else:
        # Fallback
        if 'NAME_OF_ISSUER' in fund_df.columns and 'CLASS_OF_SECURITIES' in fund_df.columns:
            distinct_holdings = fund_df.groupby(['NAME_OF_ISSUER', 'CLASS_OF_SECURITIES']).ngroups
        else:
            distinct_holdings = len(fund_df)
else:
    # Fallback
    if 'NAME_OF_ISSUER' in fund_df.columns and 'CLASS_OF_SECURITIES' in fund_df.columns:
        distinct_holdings = fund_df.groupby(['NAME_OF_ISSUER', 'CLASS_OF_SECURITIES']).ngroups
    else:
        distinct_holdings = len(fund_df)

# Prepare the output payload
result = {
    "question_1_aum": aum,
    "question_2_distinct_holdings": int(distinct_holdings),
    "accession_number": accession_number,
    "quarter": "2025-q3"
}

print(json.dumps(result))