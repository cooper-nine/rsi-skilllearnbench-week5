import json
import subprocess
import sys
import re

def main():
    # Read the accession number from the previous checkpoint
    try:
        with open("checkpoint-soros-q3-accession.json", "r") as f:
            prev_data = json.load(f)
        accession_number = prev_data.get("accession_number")
    except Exception as e:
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
        print(json.dumps({"error": f"Script execution failed: {e.stderr}"}))
        sys.exit(1)

    # Extract AUM value from the script output
    aum_value = None
    # Look for patterns like "AUM: $123,456,789" or "Assets Under Management: ..."
    for line in output_text.splitlines():
        # Common patterns in financial reports
        if "AUM" in line.upper() or "ASSETS UNDER MANAGEMENT" in line.upper():
            # Try to extract numeric value (handling commas and currency symbols)
            match = re.search(r'[\$]?([0-9,]+(?:\.[0-9]+)?)', line)
            if match:
                raw_val = match.group(1).replace(',', '')
                try:
                    aum_value = float(raw_val)
                    break
                except ValueError:
                    continue
    
    if aum_value is None:
        # Fallback: try to find any large number that looks like AUM if specific label missing
        # But usually the script outputs labeled fields. If not found, error out.
        print(json.dumps({"error": "Could not parse AUM value from script output", "output_sample": output_text[:500]}))
        sys.exit(1)

    # Prepare the checkpoint payload
    # The task asks to store the AUM value as the answer for Question 1.
    # We will structure the output as requested: a JSON object with the path if saving a file, 
    # but here we are producing a scalar/value result for the checkpoint.
    # The instruction says: "Print exactly one nonempty JSON object or array."
    # And "Store the AUM value as the answer for Question 1 in the checkpoint."
    
    checkpoint_payload = {
        "question_1_aum": aum_value,
        "accession_number": accession_number,
        "quarter": "2025-q3"
    }

    # Write to the output file explicitly if needed by the runner convention, 
    # though the prompt says "Print the payload directly... the runner adds the output-name key".
    # However, previous nodes wrote to a file. Let's follow suit for consistency if expected,
    # but the primary requirement is printing the JSON.
    with open("checkpoint-soros-aum.json", "w") as f:
        json.dump(checkpoint_payload, f)

    # Print the payload for the runner
    print(json.dumps(checkpoint_payload))

if __name__ == "__main__":
    main()