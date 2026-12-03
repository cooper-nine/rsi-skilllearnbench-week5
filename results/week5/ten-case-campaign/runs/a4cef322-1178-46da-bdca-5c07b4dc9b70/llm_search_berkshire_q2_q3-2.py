import subprocess
import json
import sys
import os
import re

def run_fund_search(keywords, quarter, topk=5):
    """
    Runs the search_fund.py script to fuzzy search for a fund.
    Returns the stdout of the command.
    """
    cmd = [
        "python3",
        "scripts/search_fund.py",
        "--keywords", keywords,
        "--quarter", quarter,
        "--topk", str(topk)
    ]
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, check=False)
        # Return stdout even if check=False, as search might return 0 results without error code
        return result.stdout
    except Exception as e:
        return ""

def parse_search_results(output, target_name_pattern=None):
    """
    Parses the text output from search_fund.py to extract accession numbers.
    Looks for blocks starting with "** Rank X **" and extracts ACCESSION_NUMBER.
    Optionally filters by name pattern if provided.
    """
    results = []
    if not output:
        return results
    
    lines = output.split('\n')
    current_block = {}
    
    for line in lines:
        line = line.strip()
        
        if line.startswith("** Rank"):
            if current_block:
                results.append(current_block)
            current_block = {}
            continue
            
        if ": " in line:
            key, value = line.split(": ", 1)
            key = key.strip()
            value = value.strip()
            current_block[key] = value
            
    if current_block:
        results.append(current_block)
        
    return results

def main():
    target_name = "Berkshire Hathaway"
    quarters = ["2025-q2", "2025-q3"]
    found_accessions = {}
    
    for q in quarters:
        print(f"Searching for '{target_name}' in {q}...", file=sys.stderr)
        output = run_fund_search(target_name, q, topk=5)
        
        if not output:
            print(f"No output received for {q}", file=sys.stderr)
            continue
            
        matches = parse_search_results(output)
        
        # Try to find the best match for Berkshire Hathaway
        best_match = None
        highest_score = -1
        
        for match in matches:
            score_str = match.get("Rank", "").split("(")[-1].split(")")[0] if "(" in match.get("Rank", "") else "0"
            try:
                # The rank line contains the score, but we parsed it into the 'Rank' key incorrectly above.
                # Let's re-extract score from the original line logic or assume the first result is best if sorted by tool.
                # The tool output format: "** Rank 1 (score = 81.818) **"
                # Our parser put "** Rank 1 (score = 81.818) **" into the 'Rank' key? No, split logic was simple.
                # Let's rely on the order: the tool returns top-k sorted by score.
                pass
            except:
                pass
            
            # Check if the name looks like Berkshire
            filing_name = match.get("FILINGMANAGER_NAME", "").lower()
            if "berkshire" in filing_name:
                best_match = match
                break # Take the first fuzzy match that contains "berkshire"
        
        if best_match:
            acc_num = best_match.get("ACCESSION_NUMBER")
            if acc_num:
                found_accessions[q] = {
                    "accession_number": acc_num,
                    "filing_manager_name": best_match.get("FILINGMANAGER_NAME"),
                    "quarter": q
                }
                print(f"Found: {acc_num} for {q}", file=sys.stderr)
            else:
                print(f"Match found but no accession number for {q}", file=sys.stderr)
        else:
            print(f"No suitable match found for {q}", file=sys.stderr)

    # Prepare output
    # Convert dict to list of records for the JSON array output, or keep as dict keyed by quarter?
    # The prompt asks for "berkshire_accessions.json". Usually a list of findings is safer.
    output_list = list(found_accessions.values())
    
    if not output_list:
        # If nothing found, still output an empty list or error object? 
        # Prompt says "Print exactly one nonempty JSON object or array". 
        # If empty, we might have to print an error object to satisfy "nonempty" if interpreted strictly, 
        # but usually an empty list [] is valid JSON. However, "nonempty" constraint suggests we must find something.
        # If we fail, we print an error object.
        print(json.dumps({"error": "Could not find Berkshire Hathaway accessions in specified quarters"}))
        return

    # Save artifact
    output_artifact_path = "/tmp/berkshire_accessions.json"
    with open(output_artifact_path, 'w') as f:
        json.dump(output_list, f, indent=2)
    
    # Print payload: The instruction says "For a saved artifact print a JSON object with its path."
    # But also "Print exactly one nonempty JSON object or array".
    # Following the pattern of previous nodes which returned {"path": ...} when saving artifacts.
    print(json.dumps({"path": output_artifact_path}))

if __name__ == "__main__":
    main()