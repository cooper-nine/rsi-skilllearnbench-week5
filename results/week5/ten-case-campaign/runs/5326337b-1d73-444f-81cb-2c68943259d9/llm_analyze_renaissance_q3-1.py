import pandas as pd
import json

# Read previous checkpoint to get the accession number
with open('/tmp/renaissance_q3_checkpoint.json', 'r') as f:
    prev_data = json.load(f)

accession_number = prev_data['accession_number']

# Read the INFOTABLE.tsv for Q3 2025
infotable_path = '/root/2025-q3/INFOTABLE.tsv'
df = pd.read_csv(infotable_path, sep='\t', dtype=str)

# Filter rows for the specific accession number
fund_df = df[df['ACCESSION_NUMBER'] == accession_number]

# Calculate AUM: Sum of VALUE column (convert to numeric, handle errors)
fund_df['VALUE_NUMERIC'] = pd.to_numeric(fund_df['VALUE'], errors='coerce').fillna(0)
aum = fund_df['VALUE_NUMERIC'].sum()

# Count distinct stock holdings: Count unique CUSIPs or NAME_OF_ISSUER + CLASS combination
# Based on typical 13F analysis, distinct holdings are usually counted by unique CUSIP or Issuer+Class
# Let's use CUSIP if available and non-empty, otherwise fallback to issuer/class combo
if 'CUSIP' in fund_df.columns:
    # Filter out empty CUSIPs if any
    valid_cusips = fund_df['CUSIP'].dropna()
    # In some datasets, CUSIP might be empty strings
    valid_cusips = valid_cusips[valid_cusips != '']
    if not valid_cusips.empty:
        distinct_holdings = valid_cusips.nunique()
    else:
        # Fallback to NAME_OF_ISSUER + CLASS_OF_SECURITIES
        distinct_holdings = fund_df.groupby(['NAME_OF_ISSUER', 'CLASS_OF_SECURITIES']).ngroups
else:
    distinct_holdings = fund_df.groupby(['NAME_OF_ISSUER', 'CLASS_OF_SECURITIES']).ngroups

# Prepare the output payload
result = {
    "question_1_aum": aum,
    "question_2_distinct_holdings": int(distinct_holdings),
    "accession_number": accession_number,
    "quarter": "2025-q3"
}

print(json.dumps(result))