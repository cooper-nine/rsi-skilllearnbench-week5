import pandas as pd
import json
import re

def main():
    # Read the INFOTABLE.tsv for Q3
    input_path = '/root/2025-q3/INFOTABLE.tsv'
    
    try:
        df = pd.read_csv(input_path, sep='\t', dtype=str)
    except Exception as e:
        print(json.dumps({"error": f"Failed to read TSV: {str(e)}"}))
        return

    # Normalize column names
    df.columns = [c.lower().strip() for c in df.columns]
    
    # Identify relevant columns
    name_col = None
    cusip_col = None
    
    # Look for name/title column
    name_candidates = ['titleofclass', 'name', 'security_name', 'title']
    for cand in name_candidates:
        if cand in df.columns:
            name_col = cand
            break
    
    # Look for CUSIP column
    cusip_candidates = ['cusip', 'cusiptable']
    for cand in cusip_candidates:
        if cand in df.columns:
            cusip_col = cand
            break
            
    if not name_col or not cusip_col:
        available_cols = list(df.columns)
        print(json.dumps({"error": f"Could not find required columns. Name col found: {name_col}, CUSIP col found: {cusip_col}. Available: {available_cols[:15]}"}))
        return

    # Target search term
    target = "nvidia"
    
    # Perform fuzzy search using simple string matching and Levenshtein-like scoring
    # Since we don't have external libraries like fuzzywuzzy, we'll implement a basic similarity check
    # and also do a direct substring match which is usually sufficient for "NVIDIA"
    
    results = []
    
    # First pass: direct substring match (case-insensitive)
    mask = df[name_col].str.lower().str.contains(target, na=False)
    matches = df[mask].copy()
    
    if len(matches) > 0:
        for _, row in matches.iterrows():
            results.append({
                "name": row[name_col],
                "cusip": row[cusip_col],
                "score": 100.0,
                "match_type": "substring"
            })
    else:
        # Fallback: simple token-based similarity if no direct match
        # Split target into tokens
        target_tokens = set(target.lower().split())
        
        for _, row in df.iterrows():
            name_val = row[name_col]
            if pd.isna(name_val):
                continue
            name_lower = name_val.lower()
            name_tokens = set(re.findall(r'\w+', name_lower))
            
            # Calculate overlap
            intersection = target_tokens & name_tokens
            if len(intersection) > 0:
                score = len(intersection) / len(target_tokens) * 100
                results.append({
                    "name": name_val,
                    "cusip": row[cusip_col],
                    "score": score,
                    "match_type": "token_overlap"
                })
    
    # Sort by score descending
    results.sort(key=lambda x: x['score'], reverse=True)
    
    # Take top result as the definitive CUSIP
    if len(results) == 0:
        print(json.dumps({"found": False, "query": target, "results": []}))
        return
    
    best_match = results[0]
    
    # Deduplicate results by CUSIP while keeping highest score
    seen_cusips = set()
    unique_results = []
    for r in results:
        if r['cusip'] not in seen_cusips:
            seen_cusips.add(r['cusip'])
            unique_results.append(r)
    
    output = {
        "found": True,
        "query": target,
        "best_match": {
            "name": best_match['name'],
            "cusip": best_match['cusip'],
            "score": best_match['score']
        },
        "top_results": unique_results[:5]  # Return top 5 unique CUSIPs
    }
    
    print(json.dumps(output))

if __name__ == "__main__":
    main()