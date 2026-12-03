import json
import os
import subprocess
import sys

def main():
    # Perform fuzzy search for Palantir using the provided script
    try:
        result = subprocess.run(
            ["python3", "scripts/search_stock_cusip.py", "--keywords", "palantir", "--topk", "1"],
            capture_output=True,
            text=True,
            check=True
        )
        output_text = result.stdout
    except subprocess.CalledProcessError as e:
        print(json.dumps({"error": f"Search script failed: {e.stderr}"}))
        return
    except FileNotFoundError:
        print(json.dumps({"error": "search_stock_cusip.py script not found"}))
        return

    # Parse the output to extract CUSIP
    # Expected format includes lines like "CUSIP: 69608A108"
    cusip = None
    name = None
    
    for line in output_text.split('\n'):
        if 'CUSIP:' in line:
            parts = line.split('CUSIP:')
            if len(parts) > 1:
                cusip = parts[1].strip()
        if 'Name:' in line and name is None:
            parts = line.split('Name:')
            if len(parts) > 1:
                name = parts[1].strip()

    if not cusip:
        # Fallback parsing if format varies slightly
        import re
        match = re.search(r'CUSIP:\s*([A-Z0-9]+)', output_text)
        if match:
            cusip = match.group(1)
        else:
            print(json.dumps({"error": "Could not parse CUSIP from search results", "raw_output": output_text}))
            return

    result_data = {
        "stock_name": name if name else "Palantir Technologies Inc",
        "cusip": cusip,
        "search_query": "palantir"
    }

    # Save artifact
    output_path = "/tmp/palantir_cusip.json"
    with open(output_path, 'w') as f:
        json.dump(result_data, f, indent=2)

    # Print payload
    print(json.dumps({"path": output_path}))

if __name__ == "__main__":
    main()