import pandas as pd
import json
import subprocess
import re

# Run the fuzzy search script for Palantir to get the CUSIP
result = subprocess.run(
    ["python3", "/root/scripts/search_stock_cusip.py", "--keywords", "palantir", "--topk", "1"],
    capture_output=True,
    text=True
)

output_text = result.stdout
cusip = None

# Parse the output to extract the CUSIP
# Expected format: ** Rank 1 (score = ...) ** \n Name: ... \n CUSIP: ...
lines = output_text.split('\n')
for line in lines:
    if line.strip().startswith("CUSIP:"):
        cusip = line.split(":")[1].strip()
        break

if not cusip:
    # Fallback: try to find it via regex if formatting varies
    match = re.search(r"CUSIP:\s*([A-Z0-9]+)", output_text)
    if match:
        cusip = match.group(1)

if not cusip:
    raise ValueError("Could not retrieve CUSIP for Palantir from search script output.")

# Prepare the checkpoint payload
payload = {
    "stock_name": "Palantir",
    "cusip": cusip
}

# Print the JSON object as required
print(json.dumps({"palantir_cusip_checkpoint.json": payload}))