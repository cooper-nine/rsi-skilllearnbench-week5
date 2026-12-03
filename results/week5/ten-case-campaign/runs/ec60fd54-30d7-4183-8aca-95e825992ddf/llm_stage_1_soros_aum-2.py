import pandas as pd
import json
import os
from difflib import SequenceMatcher

def fuzzy_match_score(s1, s2):
    return SequenceMatcher(None, s1.lower(), s2.lower()).ratio()

def find_best_match(df, search_term):
    best_score = -1
    best_row = None
    
    for idx, row in df.iterrows():
        name = str(row.get('FILINGMANAGER_NAME', ''))
        score = fuzzy_match_score(name, search_term)
        if score > best_score:
            best_score = score
            best_row = row
            
    return best_row, best_score

# Load Q3 2025 data
q3_path = '/root/2025-q3/COVERPAGE.tsv'
q2_path = '/root/2025-q2/COVERPAGE.tsv'

df_q3 = pd.read_csv(q3_path, sep='\t', dtype=str)
df_q2 = pd.read_csv(q2_path, sep='\t', dtype=str)

# Search for Soros Fund Management in Q3
soros_search = 'soros fund management'
soros_row_q3, soros_score_q3 = find_best_match(df_q3, soros_search)

soros_accession = None
if soros_row_q3 is not None:
    soros_accession = soros_row_q3.get('ACCESSION_NUMBER')

# Search for Pershing Square Capital Management in Q2 and Q3
pershing_search = 'pershing square capital management'

pershing_row_q2, pershing_score_q2 = find_best_match(df_q2, pershing_search)
pershing_row_q3, pershing_score_q3 = find_best_match(df_q3, pershing_search)

pershing_accession_q2 = None
pershing_accession_q3 = None

if pershing_row_q2 is not None:
    pershing_accession_q2 = pershing_row_q2.get('ACCESSION_NUMBER')
    
if pershing_row_q3 is not None:
    pershing_accession_q3 = pershing_row_q3.get('ACCESSION_NUMBER')

result = {
    "soros_fund_management_q3": {
        "accession_number": soros_accession,
        "score": soros_score_q3,
        "name": soros_row_q3.get('FILINGMANAGER_NAME') if soros_row_q3 is not None else None
    },
    "pershing_square_capital_management_q2": {
        "accession_number": pershing_accession_q2,
        "score": pershing_score_q2,
        "name": pershing_row_q2.get('FILINGMANAGER_NAME') if pershing_row_q2 is not None else None
    },
    "pershing_square_capital_management_q3": {
        "accession_number": pershing_accession_q3,
        "score": pershing_score_q3,
        "name": pershing_row_q3.get('FILINGMANAGER_NAME') if pershing_row_q3 is not None else None
    }
}

print(json.dumps(result))