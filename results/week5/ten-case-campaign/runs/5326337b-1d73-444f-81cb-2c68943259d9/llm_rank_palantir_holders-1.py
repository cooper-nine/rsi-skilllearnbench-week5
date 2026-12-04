import pandas as pd
import json

# Load previous checkpoints
with open('/tmp/checkpoint.json', 'r') as f:
    prev_checkpoints = json.load(f)

# Extract required data from previous stages
renaissance_data = prev_checkpoints['renaissance_analysis_checkpoint.json']
berkshire_data = prev_checkpoints['berkshire_changes_checkpoint.json']
palantir_data = prev_checkpoints['palantir_cusip_checkpoint.json']

q1_aum = renaissance_data['question_1_aum']
q2_holdings = renaissance_data['question_2_distinct_holdings']
q3_top5_cusips = berkshire_data['question_3_top5_cusips']
palantir_cusip = palantir_data['cusip']

# Load Q3 2025 data files
infotable_path = '/root/2025-q3/INFOTABLE.tsv'
coverpage_path = '/root/2025-q3/COVERPAGE.tsv'

infotable = pd.read_csv(infotable_path, sep='\t', dtype=str)
coverpage = pd.read_csv(coverpage_path, sep='\t', dtype=str)

# Filter infotable for Palantir CUSIP
palantir_holdings = infotable[infotable['CUSIP'] == palantir_cusip].copy()

if palantir_holdings.empty:
    raise ValueError(f"No holdings found for Palantir CUSIP {palantir_cusip}")

# Calculate share value (VALUE column is typically in thousands, but let's check the data first)
# Usually in 13F, VALUE is in thousands of dollars. We'll use it as is for ranking.
# Ensure VALUE is numeric
palantir_holdings['VALUE'] = pd.to_numeric(palantir_holdings['VALUE'], errors='coerce').fillna(0)

# Aggregate by accession number to get total value per fund
fund_values = palantir_holdings.groupby('ACCESSION_NUMBER')['VALUE'].sum().reset_index()
fund_values.columns = ['ACCESSION_NUMBER', 'TOTAL_VALUE']

# Join with coverpage to get manager names
fund_names = fund_values.merge(coverpage[['ACCESSION_NUMBER', 'NAME']], on='ACCESSION_NUMBER', how='left')

# Sort by total value descending
fund_names_sorted = fund_names.sort_values(by='TOTAL_VALUE', ascending=False)

# Get top 3 fund manager names
top_3_managers = fund_names_sorted.head(3)['NAME'].tolist()

# Construct final answers
answers = {
    "q1_answer": q1_aum,
    "q2_answer": q2_holdings,
    "q3_answer": q3_top5_cusips,
    "q4_answer": top_3_managers
}

# Save to /root/answers.json
with open('/root/answers.json', 'w') as f:
    json.dump(answers, f, indent=2)

# Print completion checkpoint
print(json.dumps({"path": "/root/answers.json"}))