import pandas as pd
import json
import subprocess
import sys

# Use the reference skill script to perform the fuzzy search
# The script is located at /root/scripts/search_fund.py based on the skill description
search_term = "renaissance technologies"
quarter = "2025-q3"

try:
    # Execute the search_fund.py script with the appropriate arguments
    result = subprocess.run(
        [
            "python3", 
            "/root/scripts/search_fund.py", 
            "--keywords", search_term, 
            "--quarter", quarter, 
            "--topk", "1"
        ],
        capture_output=True,
        text=True,
        check=True
    )
    
    output_text = result.stdout
    
    # Parse the output to extract accession number and filing manager name
    # The output format is:
    # ** Rank 1 (score = XX.XXX) **
    #   ACCESSION_NUMBER: ...
    #   REPORTCALENDARORQUARTER: ...
    #   FILINGMANAGER_NAME: ...
    #   ...
    
    accession_number = None
    filing_manager_name = None
    match_score = None
    
    lines = output_text.split('\n')
    for line in lines:
        if line.startswith("  ACCESSION_NUMBER:"):
            accession_number = line.split(":", 1)[1].strip()
        elif line.startswith("  FILINGMANAGER_NAME:"):
            filing_manager_name = line.split(":", 1)[1].strip()
        elif "** Rank 1" in line and "score =" in line:
            # Extract score from line like "** Rank 1 (score = 81.818) **"
            try:
                score_part = line.split("score =")[1].split(")")[0].strip()
                match_score = float(score_part)
            except:
                pass
    
    if accession_number and filing_manager_name:
        checkpoint_data = {
            "accession_number": accession_number,
            "filing_manager_name": filing_manager_name,
            "match_score": match_score,
            "search_term": search_term,
            "quarter": quarter
        }
    else:
        checkpoint_data = {
            "error": "Could not parse search results",
            "raw_output": output_text[:500],
            "search_term": search_term
        }

except subprocess.CalledProcessError as e:
    checkpoint_data = {
        "error": f"Search script failed: {e.stderr}",
        "search_term": search_term
    }
except FileNotFoundError:
    # Fallback: manual fuzzy search if script is not found
    # Load the COVERPAGE data
    input_path = "/root/2025-q3/COVERPAGE.tsv"
    df = pd.read_csv(input_path, sep='\t', dtype=str)
    
    # Simple case-insensitive substring search as fallback
    search_lower = search_term.lower()
    df['name_lower'] = df['FILINGMANAGER_NAME'].fillna('').str.lower()
    
    # Try exact substring match first
    matches = df[df['name_lower'].str.contains(search_lower, na=False)]
    
    if len(matches) > 0:
        best_row = matches.iloc[0]
        accession_number = best_row['ACCESSION_NUMBER']
        filing_manager_name = best_row['FILINGMANAGER_NAME']
        match_score = 100.0
    else:
        # If no substring match, try to find closest by length difference
        df['len_diff'] = df['name_lower'].apply(lambda x: abs(len(x) - len(search_lower)) if x else float('inf'))
        sorted_df = df.sort_values('len_diff')
        best_row = sorted_df.iloc[0]
        accession_number = best_row['ACCESSION_NUMBER']
        filing_manager_name = best_row['FILINGMANAGER_NAME']
        match_score = 50.0  # Arbitrary low score for poor match
    
    checkpoint_data = {
        "accession_number": accession_number,
        "filing_manager_name": filing_manager_name,
        "match_score": match_score,
        "search_term": search_term,
        "quarter": quarter,
        "method": "fallback_substring_search"
    }

print(json.dumps(checkpoint_data))