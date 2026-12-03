import pandas as pd
from fuzzywuzzy import fuzz
import json

def find_best_match(df, search_term, column_name='FILINGMANAGER_NAME'):
    """
    Finds the row with the highest fuzzy match score for the given search term.
    Returns the accession number of the best match or None if no good match found.
    """
    if df.empty:
        return None
    
    # Calculate fuzzy token sort ratio for each row
    scores = df[column_name].apply(lambda x: fuzz.token_sort_ratio(str(x).lower(), search_term.lower()))
    
    # Get the index of the maximum score
    max_idx = scores.idxmax()
    max_score = scores[max_idx]
    
    # Heuristic: if the best score is too low, it might not be a valid match
    # However, for specific names like Soros and Pershing, we expect high scores.
    if max_score < 60:
        return None
        
    return df.loc[max_idx, 'ACCESSION_NUMBER'], max_score, df.loc[max_idx, 'FILINGMANAGER_NAME']

# Load Q3 2025 Data
q3_path = '/root/2025-q3/COVERPAGE.tsv'
q3_df = pd.read_csv(q3_path, sep='\t', dtype=str)

# Load Q2 2025 Data
q2_path = '/root/2025-q2/COVERPAGE.tsv'
q2_df = pd.read_csv(q2_path, sep='\t', dtype=str)

results = {}

# 1. Fuzzy search for 'soros fund management' in Q3 2025
search_soros = "soros fund management"
soros_result = find_best_match(q3_df, search_soros)

if soros_result:
    results['soros_q3_accession_number'] = soros_result[0]
    results['soros_q3_score'] = soros_result[1]
    results['soros_q3_name'] = soros_result[2]
else:
    results['soros_q3_accession_number'] = None
    results['soros_q3_score'] = 0
    results['soros_q3_name'] = None

# 2. Fuzzy search for 'pershing square capital management' in Q3 2025
search_pershing = "pershing square capital management"
pershing_q3_result = find_best_match(q3_df, search_pershing)

if pershing_q3_result:
    results['pershing_q3_accession_number'] = pershing_q3_result[0]
    results['pershing_q3_score'] = pershing_q3_result[1]
    results['pershing_q3_name'] = pershing_q3_result[2]
else:
    results['pershing_q3_accession_number'] = None
    results['pershing_q3_score'] = 0
    results['pershing_q3_name'] = None

# 3. Fuzzy search for 'pershing square capital management' in Q2 2025
pershing_q2_result = find_best_match(q2_df, search_pershing)

if pershing_q2_result:
    results['pershing_q2_accession_number'] = pershing_q2_result[0]
    results['pershing_q2_score'] = pershing_q2_result[1]
    results['pershing_q2_name'] = pershing_q2_result[2]
else:
    results['pershing_q2_accession_number'] = None
    results['pershing_q2_score'] = 0
    results['pershing_q2_name'] = None

# Output the results as JSON
print(json.dumps(results))