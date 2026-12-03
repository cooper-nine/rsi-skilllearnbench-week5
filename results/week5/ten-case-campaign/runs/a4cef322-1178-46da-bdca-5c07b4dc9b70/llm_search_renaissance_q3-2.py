import subprocess
import json
import sys
import os

def run_fund_search(keywords, quarter, topk=10):
    cmd = [
        "python3",
        "scripts/search_fund.py",
        "--keywords", keywords,
        "--quarter", quarter,
        "--topk", str(topk)
    ]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        return result.stdout
    except subprocess.CalledProcessError as e:
        print(f"Error running search: {e.stderr}", file=sys.stderr)
        return None

def parse_search_output(output):
    if not output:
        return []
    
    results = []
    lines = output.split('\n')
    
    current_entry = {}
    for line in lines:
        line = line.strip()
        if line.startswith("** Rank"):
            if current_entry:
                results.append(current_entry)
            current_entry = {}
        elif line.startswith("ACCESSION_NUMBER:"):
            current_entry["accession_number"] = line.split(":", 1)[1].strip()
        elif line.startswith("FILINGMANAGER_NAME:"):
            current_entry["filing_manager_name"] = line.split(":", 1)[1].strip()
        elif line.startswith("REPORTCALENDARORQUARTER:"):
            current_entry["report_calendar_or_quarter"] = line.split(":", 1)[1].strip()
    
    if current_entry:
        results.append(current_entry)
    
    return results

def main():
    # Perform fuzzy search for Renaissance Technologies in Q3 2025
    search_output = run_fund_search("renaissance technologies", "2025-q3", topk=10)
    
    if search_output is None:
        print(json.dumps({"error": "Search failed"}))
        return
    
    results = parse_search_output(search_output)
    
    if not results:
        print(json.dumps({"error": "No results found"}))
        return
    
    # Get the best match (first result with highest score)
    best_match = results[0]
    
    accession_number = best_match.get("accession_number")
    
    if not accession_number:
        print(json.dumps({"error": "No accession number found"}))
        return
    
    # Create output JSON
    output_data = {
        "accession_number": accession_number,
        "filing_manager_name": best_match.get("filing_manager_name"),
        "report_calendar_or_quarter": best_match.get("report_calendar_or_quarter"),
        "search_query": "renaissance technologies",
        "quarter": "2025-q3"
    }
    
    # Save to file
    output_path = "/tmp/renaissance_q3_accession.json"
    with open(output_path, 'w') as f:
        json.dump(output_data, f, indent=2)
    
    # Print the result as required
    print(json.dumps({"path": output_path}))

if __name__ == "__main__":
    main()
