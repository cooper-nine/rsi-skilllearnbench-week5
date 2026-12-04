import subprocess
import json
import re

def run_search(keywords, quarter):
    cmd = [
        "python3",
        "/root/scripts/search_fund.py",
        "--keywords", keywords,
        "--quarter", quarter,
        "--topk", "1"
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    output = result.stdout
    
    # Parse the accession number from the output
    # Format: ACCESSION_NUMBER: 0001172661-25-003151
    match = re.search(r'ACCESSION_NUMBER:\s*(\S+)', output)
    if match:
        return match.group(1)
    return None

# Execute searches
renaissance_q3 = run_search("renaissance technologies", "2025-q3")
berkshire_q2 = run_search("berkshire hathaway", "2025-q2")
berkshire_q3 = run_search("berkshire hathaway", "2025-q3")

# Create checkpoint data
checkpoint_data = {
    "renaissance_q3_accession": renaissance_q3,
    "berkshire_q2_accession": berkshire_q2,
    "berkshire_q3_accession": berkshire_q3
}

print(json.dumps(checkpoint_data))