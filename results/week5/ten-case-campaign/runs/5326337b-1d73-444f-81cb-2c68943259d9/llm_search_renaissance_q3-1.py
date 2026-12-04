import pandas as pd
import subprocess
import json
import os

# Define paths
coverpage_path = "/root/2025-q3/COVERPAGE.tsv"
output_checkpoint = "renaissance_q3_checkpoint.json"

# Read the COVERPAGE TSV
df = pd.read_csv(coverpage_path, sep='\t', dtype=str)

# Perform fuzzy search logic manually since we are reading the raw TSV directly
# We look for 'renaissance technologies' in the FILINGMANAGER_NAME column
target_keywords = "renaissance technologies"
query_lower = target_keywords.lower().split()

def calculate_match_score(name):
    if pd.isna(name):
        return 0
    name_lower = name.lower()
    score = 0
    words = name_lower.split()
    # Simple scoring: count how many query keywords appear in the name
    for keyword in query_lower:
        if keyword in name_lower:
            score += 1
    # Boost score if the name length is close to the query length (optional heuristic)
    # But primarily we want matches containing the keywords
    return score

# Apply scoring
df['match_score'] = df['FILINGMANAGER_NAME'].apply(calculate_match_score)

# Filter for positive scores and sort by score descending, then by name length ascending (prefer concise matches)
matches = df[df['match_score'] > 0].sort_values(
    by=['match_score', 'FILINGMANAGER_NAME'], 
    ascending=[False, True]
)

if matches.empty:
    # Fallback: try substring match if token scoring fails
    mask = df['FILINGMANAGER_NAME'].str.contains('renaissance', case=False, na=False)
    matches = df[mask].sort_values(by='FILINGMANAGER_NAME')

if not matches.empty:
    top_result = matches.iloc[0]
    accession_number = top_result['ACCESSION_NUMBER']
    filing_manager_name = top_result['FILINGMANAGER_NAME']
    
    result_payload = {
        "accession_number": accession_number,
        "filing_manager_name": filing_manager_name,
        "quarter": "2025-q3",
        "search_term": "renaissance technologies"
    }
else:
    result_payload = {
        "error": "No matching fund manager found",
        "search_term": "renaissance technologies"
    }

# Print the JSON payload as required
print(json.dumps(result_payload))