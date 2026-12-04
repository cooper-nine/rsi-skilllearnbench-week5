import json
import subprocess
import sys
import re

def main():
    # Read the accession number from the previous checkpoint file in /tmp
    prev_checkpoint_path = "/tmp/checkpoint-soros-q3-accession.json"
    try:
        with open(prev_checkpoint_path, "r") as f:
            prev_data = json.load(f)
        accession_number = prev_data.get("accession_number")
    except Exception as e:
        # Fallback to current directory if /tmp not populated as expected by runner context
        try:
            with open("checkpoint-soros-q3-accession.json", "r") as f:
                prev_data = json.load(f)
            accession_number = prev_data.get("accession_number")
        except Exception:
            print(json.dumps({"error": f"Failed to read previous checkpoint: {str(e)}"}))
            sys.exit(1)

    if not accession_number:
        print(json.dumps({"error": "No accession number found in previous checkpoint"}))
        sys.exit(1)

    # Run one_fund_analysis.py for Q3 2025 with the retrieved accession number
    cmd = [
        "python3",
        "/root/scripts/one_fund_analysis.py",
        "--accession_number", accession_number,
        "--quarter", "2025-q3"
    ]

    try:
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        output_text = result.stdout
    except subprocess.CalledProcessError as e:
        print(json.dumps({"error": f"Script execution failed: {e.stderr}", "stdout_sample": e.stdout[:500] if e.stdout else ""}))
        sys.exit(1)

    # Extract AUM value from the script output
    aum_value = None
    
    # The script likely outputs lines like "AUM: $123,456,789" or similar
    # We look for numeric values associated with AUM keywords
    for line in output_text.splitlines():
        upper_line = line.upper()
        if "AUM" in upper_line or "ASSETS UNDER MANAGEMENT" in upper_line:
            # Extract numbers, handling commas and optional currency symbols
            # Pattern matches integers or floats with commas
            match = re.search(r'[\$]?([0-9]{1,3}(?:,[0-9]{3})*(?:\.[0-9]+)?)', line)
            if match:
                raw_val = match.group(1).replace(',', '')
                try:
                    aum_value = float(raw_val)
                    break
                except ValueError:
                    continue
    
    if aum_value is None:
        # If specific label not found, try to find a large number that might be AUM
        # But usually the script is formatted. If still None, error out with sample.
        print(json.dumps({
            "error": "Could not parse AUM value from script output", 
            "output_sample": output_text[:1000]
        }))
        sys.exit(1)

    # Prepare the checkpoint payload
    # Store the AUM value as the answer for Question 1
    checkpoint_payload = {
        "question_1_aum": aum_value,
        "accession_number": accession_number,
        "quarter": "2025-q3"
    }

    # Write to the output file explicitly
    output_file = "checkpoint-soros-aum.json"
    with open(output_file, "w") as f:
        json.dump(checkpoint_payload, f)

    # Print the payload for the runner
    print(json.dumps(checkpoint_payload))

if __name__ == "__main__":
    main()