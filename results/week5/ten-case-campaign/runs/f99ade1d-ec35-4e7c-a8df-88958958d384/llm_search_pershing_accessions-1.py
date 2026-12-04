import pandas as pd
import json
import subprocess
import sys
from difflib import SequenceMatcher

def fuzzy_match_score(s1, s2):
    return SequenceMatcher(None, s1.lower(), s2.lower()).ratio() * 100

def search_fund_in_tsv(tsv_path, keywords, topk=5):
    try:
        df = pd.read_csv(tsv_path, sep='\t', dtype=str)
    except Exception as e:
        return []

    # Identify relevant columns (case-insensitive)
    cols = {c.lower(): c for c in df.columns}
    name_col = cols.get('filingmanager_name')
    acc_col = cols.get('accession_number')
    date_col = cols.get('reportcalendarorquarter')
    
    if not name_col or not acc_col:
        return []

    results = []
    target = keywords.lower()
    
    for _, row in df.iterrows():
        name = row[name_col]
        if pd.isna(name):
            continue
        score = fuzzy_match_score(target, name)
        if score > 50:  # Threshold for relevance
            results.append({
                'score': round(score, 3),
                'accession_number': row[acc_col],
                'fund_name': name,
                'report_date': row[date_col] if date_col and date_col in row else None
            })
    
    # Sort by score descending
    results.sort(key=lambda x: x['score'], reverse=True)
    return results[:topk]

def main():
    q2_path = '/root/2025-q2/COVERPAGE.tsv'
    q3_path = '/root/2025-q3/COVERPAGE.tsv'
    keywords = 'Pershing Square Capital Management'
    
    q2_results = search_fund_in_tsv(q2_path, keywords, topk=5)
    q3_results = search_fund_in_tsv(q3_path, keywords, topk=5)
    
    # Select best match for each quarter
    best_q2 = q2_results[0] if q2_results else None
    best_q3 = q3_results[0] if q3_results else None
    
    output = {
        "q2_search": {
            "found": best_q2 is not None,
            "results": q2_results
        },
        "q3_search": {
            "found": best_q3 is not None,
            "results": q3_results
        }
    }
    
    if best_q2:
        output["q2_best"] = best_q2
    if best_q3:
        output["q3_best"] = best_q3
        
    print(json.dumps(output))

if __name__ == "__main__":
    main()