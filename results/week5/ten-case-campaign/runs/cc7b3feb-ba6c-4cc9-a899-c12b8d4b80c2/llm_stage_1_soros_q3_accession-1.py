import pandas as pd
import json
import subprocess
import sys

def main():
    # Execute the fuzzy search using the provided skill script
    # Quarter is 2025-q3 based on input path /root/2025-q3/COVERPAGE.tsv
    cmd = [
        "python3",
        "/root/scripts/search_fund.py",
        "--keywords", "soros fund management",
        "--quarter", "2025-q3",
        "--topk", "1"
    ]
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        output_text = result.stdout
    except subprocess.CalledProcessError as e:
        # If the script fails, try reading the TSV directly as fallback
        output_text = ""
        pass

    accession_number = None
    
    # Parse the output to find the ACCESSION_NUMBER of the top match
    if output_text:
        for line in output_text.splitlines():
            if "ACCESSION_NUMBER:" in line:
                parts = line.split("ACCESSION_NUMBER:")
                if len(parts) > 1:
                    accession_number = parts[1].strip()
                    break
    
    # Fallback: Direct TSV search if script output parsing failed or returned nothing
    if not accession_number:
        try:
            df = pd.read_csv("/root/2025-q3/COVERPAGE.tsv", sep="\t", dtype=str)
            # Simple case-insensitive contains search as fallback if fuzzy script fails
            mask = df['FILINGMANAGER_NAME'].str.contains('soros', case=False, na=False)
            matches = df[mask]
            if not matches.empty:
                # Take the first match as best effort if fuzzy logic isn't available via script
                accession_number = matches.iloc[0]['ACCESSION_NUMBER']
        except Exception:
            pass

    if not accession_number:
        print(json.dumps({"error": "No matching fund found"}))
        sys.exit(1)

    # Save to checkpoint
    checkpoint_data = {
        "accession_number": accession_number
    }
    
    # Write to the specific output file required
    with open("checkpoint-soros-q3-accession.json", "w") as f:
        json.dump(checkpoint_data, f)
    
    # Print the payload for the runner
    print(json.dumps(checkpoint_data))

if __name__ == "__main__":
    main()
