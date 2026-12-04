import pandas as pd
import json
import os
from difflib import SequenceMatcher

def fuzzy_match_score(s1, s2):
    return SequenceMatcher(None, s1.lower(), s2.lower()).ratio()

def find_berkshire_accession(tsv_path, search_term="berkshire hathaway"):
    if not os.path.exists(tsv_path):
        return None
    
    df = pd.read_csv(tsv_path, sep='\t', dtype=str)
    
    # Ensure required columns exist
    if 'ACCESSION_NUMBER' not in df.columns or 'FILINGMANAGER_NAME' not in df.columns:
        return None
        
    best_score = -1
    best_row = None
    
    for idx, row in df.iterrows():
        name = row['FILINGMANAGER_NAME']
        if pd.isna(name):
            continue
            
        score = fuzzy_match_score(name, search_term)
        
        # Prioritize exact matches or very high scores for "Berkshire Hathaway"
        # Also check for common variations like "Berkshire Hathaway Inc."
        if score > best_score:
            best_score = score
            best_row = row
            
    # We expect a high score match for Berkshire Hathaway
    if best_row is not None and best_score > 0.8:
        return {
            "accession_number": best_row['ACCESSION_NUMBER'],
            "filing_manager_name": best_row['FILINGMANAGER_NAME'],
            "score": best_score
        }
    
    return None

# Q2 2025
q2_path = "/root/2025-q2/COVERPAGE.tsv"
q2_result = find_berkshire_accession(q2_path)

# Q3 2025
q3_path = "/root/2025-q3/COVERPAGE.tsv"
q3_result = find_berkshire_accession(q3_path)

output = {}

if q2_result:
    output["q2_2025"] = {
        "accession_number": q2_result["accession_number"],
        "filing_manager_name": q2_result["filing_manager_name"],
        "quarter": "2025-q2"
    }

if q3_result:
    output["q3_2025"] = {
        "accession_number": q3_result["accession_number"],
        "filing_manager_name": q3_result["filing_manager_name"],
        "quarter": "2025-q3"
    }

print(json.dumps(output))