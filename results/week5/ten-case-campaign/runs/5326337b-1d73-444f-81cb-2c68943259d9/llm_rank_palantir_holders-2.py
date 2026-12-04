import pandas as pd
import json

# Load previous checkpoints to get aggregated data from prior stages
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

# Ensure VALUE is numeric
palantir_holdings['VALUE'] = pd.to_numeric(palantir_holdings['VALUE'], errors='coerce').fillna(0)

# Aggregate by accession number to get total value per fund
fund_values = palantir_holdings.groupby('ACCESSION_NUMBER')['VALUE'].sum().reset_index()
fund_values.columns = ['ACCESSION_NUMBER', 'TOTAL_VALUE']

# Join with coverpage to get manager names. 
# The error indicated 'NAME' was not in index. Let's inspect available columns or use the correct one.
# Common column names in 13F COVERPAGE are 'NAME', 'FILING_MANAGER_NAME', etc.
# Based on previous checkpoint 'filing_manager_name', let's check coverpage columns dynamically or try common ones.
available_cols = coverpage.columns.tolist()
name_col = None
if 'NAME' in available_cols:
    name_col = 'NAME'
elif 'FILING_MANAGER_NAME' in available_cols:
    name_col = 'FILING_MANAGER_NAME'
else:
    # Fallback: assume the second column or print error
    # Looking at typical 13F structure, it's often 'NAME' or similar. 
    # Given the error, 'NAME' wasn't there. Let's try to find a column containing 'name' case-insensitive
    for col in available_cols:
        if 'name' in col.lower():
            name_col = col
            break
    
if name_col is None:
    raise KeyError(f"No suitable name column found in COVERPAGE. Available: {available_cols}")

fund_names = fund_values.merge(coverpage[['ACCESSION_NUMBER', name_col]], on='ACCESSION_NUMBER', how='left')

# Sort by total value descending
fund_names_sorted = fund_names.sort_values(by='TOTAL_VALUE', ascending=False)

# Get top 3 fund manager names
top_3_managers = fund_names_sorted.head(3)[name_col].tolist()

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