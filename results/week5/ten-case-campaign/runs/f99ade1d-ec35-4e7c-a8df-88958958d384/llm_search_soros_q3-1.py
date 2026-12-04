import pandas as pd
import json
import os
from fuzzywuzzy import fuzz

# Define paths
input_file = "/root/2025-q3/COVERPAGE.tsv"
output_file = "soros_q3_checkpoint.json"
search_term = "soros fund management"

# Read the TSV file
# Based on typical 13F coverpage structures and the skill description, columns likely include:
# ACCESSION_NUMBER, REPORTCALENDARORQUARTER, FILINGMANAGER_NAME, etc.
df = pd.read_csv(input_file, sep='\t', dtype=str)

# Ensure column names are stripped of whitespace
df.columns = df.columns.str.strip()

# Identify the column containing the fund manager name
# Common names based on the skill excerpt: FILINGMANAGER_NAME
name_col = None
possible_names = ['FILINGMANAGER_NAME', 'MANAGER_NAME', 'NAME']
for col in possible_names:
    if col in df.columns:
        name_col = col
        break

if name_col is None:
    # Fallback: search for any column with 'NAME' in it if exact match fails
    name_cols = [c for c in df.columns if 'NAME' in c.upper()]
    if name_cols:
        name_col = name_cols[0]
    else:
        raise ValueError("Could not identify the fund name column in COVERPAGE.tsv")

# Perform fuzzy search
# We calculate a ratio score for each row against the search term
def calculate_score(name):
    if pd.isna(name):
        return 0
    return fuzz.ratio(str(name).lower(), search_term.lower())

df['match_score'] = df[name_col].apply(calculate_score)

# Filter for high matches or sort by score to find the best one
# A score > 60 is usually a good indicator of a fuzzy match for names
best_match = df.loc[df['match_score'].idxmax()]
best_score = best_match['match_score']

# Extract the accession number
# Column name typically ACCESSION_NUMBER
acc_col = None
possible_acc = ['ACCESSION_NUMBER', 'ACCESSSION_NUMBER', 'ACC_NUM']
for col in possible_acc:
    if col in df.columns:
        acc_col = col
        break

if acc_col is None:
    acc_cols = [c for c in df.columns if 'ACCESSION' in c.upper()]
    if acc_cols:
        acc_col = acc_cols[0]
    else:
        raise ValueError("Could not identify the accession number column")

accession_number = best_match[acc_col]

# Prepare the result payload
result = {
    "search_term": search_term,
    "best_match_name": best_match[name_col],
    "match_score": int(best_score),
    "accession_number": accession_number,
    "quarter": "2025-q3"
}

# Print the JSON object as required by the runner
print(json.dumps(result))