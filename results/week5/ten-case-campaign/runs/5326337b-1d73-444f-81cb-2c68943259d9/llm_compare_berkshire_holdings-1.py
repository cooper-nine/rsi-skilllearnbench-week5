import pandas as pd
import json

# Load previous checkpoint to get accession numbers
with open('/tmp/checkpoint.json', 'r') as f:
    prev_checkpoint = json.load(f)

berkshire_info = prev_checkpoint.get('berkshire_accessions_checkpoint.json', {})
q2_accession = berkshire_info.get('q2_2025', {}).get('accession_number')
q3_accession = berkshire_info.get('q3_2025', {}).get('accession_number')

if not q2_accession or not q3_accession:
    raise ValueError("Accession numbers not found in previous checkpoint")

# Load INFOTABLE TSVs
q2_df = pd.read_csv('/root/2025-q2/INFOTABLE.tsv', sep='\t', dtype=str)
q3_df = pd.read_csv('/root/2025-q3/INFOTABLE.tsv', sep='\t', dtype=str)

# Filter for Berkshire Hathaway accessions
q2_holdings = q2_df[q2_df['ACCESSION_NUMBER'] == q2_accession].copy()
q3_holdings = q3_df[q3_df['ACCESSION_NUMBER'] == q3_accession].copy()

# Ensure CUSIP and VALUE columns exist and are numeric where needed
for df in [q2_holdings, q3_holdings]:
    if 'VALUE' in df.columns:
        df['VALUE'] = pd.to_numeric(df['VALUE'], errors='coerce').fillna(0)
    else:
        df['VALUE'] = 0

# Group by CUSIP to handle multiple share classes if any, summing values
q2_summary = q2_holdings.groupby('CUSIP')['VALUE'].sum().reset_index()
q2_summary.columns = ['CUSIP', 'Q2_VALUE']

q3_summary = q3_holdings.groupby('CUSIP')['VALUE'].sum().reset_index()
q3_summary.columns = ['CUSIP', 'Q3_VALUE']

# Merge Q2 and Q3 data on CUSIP
merged = pd.merge(q2_summary, q3_summary, on='CUSIP', how='outer')
merged['Q2_VALUE'] = merged['Q2_VALUE'].fillna(0)
merged['Q3_VALUE'] = merged['Q3_VALUE'].fillna(0)

# Calculate change in value
merged['VALUE_CHANGE'] = merged['Q3_VALUE'] - merged['Q2_VALUE']

# Filter for increased positions (positive change)
increased = merged[merged['VALUE_CHANGE'] > 0].copy()

# Rank by dollar value increase descending
increased = increased.sort_values(by='VALUE_CHANGE', ascending=False)

# Select top 5
top5 = increased.head(5)

# Extract CUSIPs
top5_cusips = top5['CUSIP'].tolist()

# Prepare output payload
output_payload = {
    "question_3_top5_cusips": top5_cusips,
    "increased_positions_count": len(increased),
    "top5_details": top5[['CUSIP', 'Q2_VALUE', 'Q3_VALUE', 'VALUE_CHANGE']].to_dict(orient='records')
}

# Save artifact to /tmp
artifact_path = '/tmp/berkshire_changes_data.json'
with open(artifact_path, 'w') as f:
    json.dump(output_payload, f)

# Print the checkpoint JSON with the artifact path
print(json.dumps({"berkshire_changes_checkpoint.json": {"path": artifact_path, **output_payload}}))