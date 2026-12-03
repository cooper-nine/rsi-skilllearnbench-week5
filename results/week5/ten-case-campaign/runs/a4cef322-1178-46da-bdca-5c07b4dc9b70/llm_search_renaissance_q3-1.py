import subprocess
import json
import re

def run_fund_search(keywords, quarter, topk=10):
    """Run the fuzzy search script for funds."""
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
        return e.stdout

def parse_search_results(output_text):
    """Parse the search results to extract accession numbers and scores."""
    results = []
    
    # Split by rank markers
    blocks = re.split(r'\*\* Rank \d+ \(score = ([\d.]+)\) \*\*', output_text)
    
    # blocks[0] is empty or preamble, then pairs of (score, content)
    for i in range(1, len(blocks), 2):
        if i >= len(blocks):
            break
            
        score_str = blocks[i]
        try:
            score = float(score_str)
        except ValueError:
            continue
            
        if i + 1 >= len(blocks):
            break
            
        content = blocks[i + 1]
        
        # Extract accession number
        accession_match = re.search(r'ACCESSION_NUMBER:\s*(\S+)', content)
        name_match = re.search(r'FILINGMANAGER_NAME:\s*(.+?)(?:\n|$)', content)
        
        if accession_match:
            accession_number = accession_match.group(1).strip()
            fund_name = name_match.group(1).strip() if name_match else "Unknown"
            
            results.append({
                'score': score,
                'accession_number': accession_number,
                'fund_name': fund_name
            })
    
    return results

# Perform fuzzy search for Renaissance Technologies in Q3 2025
search_output = run_fund_search("renaissance technologies", "2025-q3", topk=10)

if not search_output:
    raise Exception("No output from search script")

# Parse results
results = parse_search_results(search_output)

if not results:
    raise Exception("No matching funds found")

# Sort by score descending to get best match
results.sort(key=lambda x: x['score'], reverse=True)

best_match = results[0]

# Create output with the best match's accession number
output_data = {
    "accession_number": best_match['accession_number'],
    "fund_name": best_match['fund_name'],
    "score": best_match['score'],
    "quarter": "2025-q3",
    "search_term": "renaissance technologies"
}

# Print the result as JSON
print(json.dumps(output_data))
