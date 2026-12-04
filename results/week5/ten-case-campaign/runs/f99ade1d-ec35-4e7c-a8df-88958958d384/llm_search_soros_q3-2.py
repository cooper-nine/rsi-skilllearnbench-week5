import pandas as pd
import json
import os
from difflib import SequenceMatcher

# Define paths
input_file = "/root/2025-q3/COVERPAGE.tsv"
output_file = "soros_q3_checkpoint.json"
search_term = "soros fund management"

def calculate_similarity(s1, s2):
    """Calculate similarity ratio between two strings."""
    return SequenceMatcher(None, s1.lower(), s2.lower()).ratio()

# Read the TSV file
try:
    df = pd.read_csv(input_file, sep='\t', dtype=str)
except Exception as e:
    print(json.dumps({"error": str(e)}))
    exit(1)

# Ensure necessary columns exist
required_columns = ['ACCESSION_NUMBER', 'FILINGMANAGER_NAME']
for col in required_columns:
    if col not in df.columns:
        # Try to find case-insensitive match for column names
        found = False
        for c in df.columns:
            if c.upper() == col.upper():
                df.rename(columns={c: col}, inplace=True)
                found = True
                break
        if not found:
            print(json.dumps({"error": f"Column {col} not found in data"}))
            exit(1)

# Perform fuzzy search
best_match = None
highest_score = 0.0

for index, row in df.iterrows():
    fund_name = row['FILINGMANAGER_NAME']
    if pd.isna(fund_name):
        continue
    
    score = calculate_similarity(search_term, fund_name)
    
    if score > highest_score:
        highest_score = score
        best_match = row

if best_match is None:
    result = {"found": False, "message": "No matching fund found"}
else:
    result = {
        "found": True,
        "score": round(highest_score * 100, 3),
        "accession_number": best_match['ACCESSION_NUMBER'],
        "fund_name": best_match['FILINGMANAGER_NAME'],
        "report_date": best_match.get('REPORTCALENDARORQUARTER', 'N/A')
    }

# Print the result as JSON
print(json.dumps(result))
