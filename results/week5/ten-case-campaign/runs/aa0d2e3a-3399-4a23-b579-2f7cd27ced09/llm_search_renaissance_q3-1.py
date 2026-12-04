import pandas as pd
from thefuzz import process

# Load the COVERPAGE data for Q3 2025
input_path = "/root/2025-q3/COVERPAGE.tsv"
df = pd.read_csv(input_path, sep='\t', dtype=str)

# Define the search term
search_term = "renaissance technologies"

# Prepare a list of filing manager names for fuzzy matching
# Handle potential NaNs just in case, though dtype=str should handle it
names_list = df['FILINGMANAGER_NAME'].fillna('').tolist()

# Perform fuzzy search to find the best match
# extractOne returns (match_string, score, index)
best_match = process.extractOne(search_term, names_list)

if best_match:
    match_name, score, index = best_match
    
    # Get the row corresponding to the best match
    best_row = df.iloc[index]
    
    # Extract required fields
    accession_number = best_row['ACCESSION_NUMBER']
    filing_manager_name = best_row['FILINGMANAGER_NAME']
    
    result = {
        "accession_number": accession_number,
        "filing_manager_name": filing_manager_name,
        "match_score": score,
        "search_term": search_term
    }
else:
    result = {
        "error": "No matching fund manager found",
        "search_term": search_term
    }

# Print the result as JSON
import json
print(json.dumps(result))