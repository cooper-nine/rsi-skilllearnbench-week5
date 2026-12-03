import pandas as pd
import json
import subprocess
import sys

def run_one_fund_analysis(accession_number, quarter, baseline_quarter=None, baseline_accession_number=None):
    """Run the one_fund_analysis.py script and capture output."""
    cmd = [
        "python3",
        "/root/scripts/one_fund_analysis.py",
        "--accession_number", accession_number,
        "--quarter", quarter
    ]
    
    if baseline_quarter and baseline_accession_number:
        cmd.extend(["--baseline_quarter", baseline_quarter])
        cmd.extend(["--baseline_accession_number", baseline_accession_number])
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    if result.returncode != 0:
        print(f"Error running script: {result.stderr}", file=sys.stderr)
        return None
    
    # Parse the output - it should be JSON or structured text
    output = result.stdout.strip()
    
    # Try to parse as JSON first
    try:
        return json.loads(output)
    except json.JSONDecodeError:
        # If not JSON, parse the structured text output
        return parse_text_output(output, baseline_quarter is not None)

def parse_text_output(output, is_comparative=False):
    """Parse the text output from one_fund_analysis.py"""
    lines = output.split('\n')
    result = {}
    
    if not is_comparative:
        # Single fund analysis - look for AUM
        for line in lines:
            if 'AUM' in line or 'Assets Under Management' in line:
                # Extract numeric value
                parts = line.split(':')
                if len(parts) >= 2:
                    value_str = parts[1].strip().replace('$', '').replace(',', '')
                    try:
                        result['aum'] = float(value_str)
                    except ValueError:
                        pass
            elif 'Total Holdings' in line or 'Number of Holdings' in line:
                parts = line.split(':')
                if len(parts) >= 2:
                    try:
                        result['total_holdings'] = int(parts[1].strip())
                    except ValueError:
                        pass
    else:
        # Comparative analysis - look for increased investments
        result['increased_holdings'] = []
        
        # Find the section with increased holdings
        in_increased_section = False
        for line in lines:
            if 'increased' in line.lower() or 'purchased' in line.lower():
                in_increased_section = True
                continue
            
            if in_increased_section:
                # Look for lines with CUSIP and value information
                # Expected format might be: CUSIP | Name | Value | Change
                if '|' in line or '\t' in line:
                    parts = line.replace('|', '\t').split('\t')
                    if len(parts) >= 4:
                        try:
                            cusip = parts[0].strip()
                            # Find the dollar change value (might be in different positions)
                            change_value = None
                            for part in parts[1:]:
                                part_clean = part.strip().replace('$', '').replace(',', '')
                                try:
                                    val = float(part_clean)
                                    if change_value is None or abs(val) > abs(change_value):
                                        change_value = val
                                except ValueError:
                                    continue
                            
                            if cusip and change_value is not None and change_value > 0:
                                result['increased_holdings'].append({
                                    'cusip': cusip,
                                    'value_increase': change_value
                                })
                        except (ValueError, IndexError):
                            continue
                
                # Stop if we hit a new section
                if 'decreased' in line.lower() or 'sold' in line.lower():
                    break
    
    return result

def main():
    # Load accession numbers from previous checkpoint
    with open('/tmp/checkpoint.json', 'r') as f:
        checkpoint = json.load(f)
    
    accession_data = checkpoint.get('soros_accession_numbers.json', {})
    
    # Get accession numbers
    soros_q3 = accession_data.get('soros_fund_management_q3', {}).get('accession_number')
    pershing_q2 = accession_data.get('pershing_square_capital_management_q2', {}).get('accession_number')
    pershing_q3 = accession_data.get('pershing_square_capital_management_q3', {}).get('accession_number')
    
    if not all([soros_q3, pershing_q2, pershing_q3]):
        raise ValueError("Missing accession numbers")
    
    results = {}
    
    # 1. Run single fund analysis for Soros Fund Management Q3
    soros_result = run_one_fund_analysis(soros_q3, '2025-q3')
    if soros_result and 'aum' in soros_result:
        results['soros_aum'] = soros_result['aum']
    else:
        # Fallback: try to extract AUM from INFOTABLE.tsv directly
        q3_infotable = '/root/2025-q3/INFOTABLE.tsv'
        df_q3 = pd.read_csv(q3_infotable, sep='\t', dtype=str)
        soros_rows = df_q3[df_q3['ACCESSION_NUMBER'] == soros_q3]
        if not soros_rows.empty:
            # Calculate AUM from VALUE field
            values = pd.to_numeric(soros_rows['VALUE'], errors='coerce').fillna(0)
            results['soros_aum'] = values.sum()
        else:
            results['soros_aum'] = 0.0
    
    # 2. Run comparative holding analysis for Pershing Square (Q2 to Q3)
    pershing_result = run_one_fund_analysis(
        pershing_q3, 
        '2025-q3', 
        baseline_quarter='2025-q2', 
        baseline_accession_number=pershing_q2
    )
    
    top_3_cusips = []
    
    if pershing_result and 'increased_holdings' in pershing_result:
        # Sort by value increase and get top 3
        increased = sorted(
            pershing_result['increased_holdings'], 
            key=lambda x: x.get('value_increase', 0), 
            reverse=True
        )[:3]
        top_3_cusips = [item['cusip'] for item in increased if 'cusip' in item]
    
    if len(top_3_cusips) < 3:
        # Fallback: manually compare INFOTABLE.tsv files
        q2_infotable = '/root/2025-q2/INFOTABLE.tsv'
        q3_infotable = '/root/2025-q3/INFOTABLE.tsv'
        
        df_q2 = pd.read_csv(q2_infotable, sep='\t', dtype=str)
        df_q3 = pd.read_csv(q3_infotable, sep='\t', dtype=str)
        
        # Filter for Pershing Square
        pershing_q2_data = df_q2[df_q2['ACCESSION_NUMBER'] == pershing_q2]
        pershing_q3_data = df_q3[df_q3['ACCESSION_NUMBER'] == pershing_q3]
        
        # Group by CUSIP and sum values
        q2_by_cusip = pershing_q2_data.groupby('CUSIP')['VALUE'].apply(
            lambda x: pd.to_numeric(x, errors='coerce').fillna(0).sum()
        ).to_dict()
        
        q3_by_cusip = pershing_q3_data.groupby('CUSIP')['VALUE'].apply(
            lambda x: pd.to_numeric(x, errors='coerce').fillna(0).sum()
        ).to_dict()
        
        # Calculate increases
        increases = []
        all_cusips = set(q2_by_cusip.keys()) | set(q3_by_cusip.keys())
        
        for cusip in all_cusips:
            q2_val = q2_by_cusip.get(cusip, 0)
            q3_val = q3_by_cusip.get(cusip, 0)
            increase = q3_val - q2_val
            
            if increase > 0:
                increases.append({'cusip': cusip, 'value_increase': increase})
        
        # Sort and get top 3
        increases.sort(key=lambda x: x['value_increase'], reverse=True)
        top_3_cusips = [item['cusip'] for item in increases[:3]]
    
    results['top_3_increased_cusips'] = top_3_cusips
    
    # Output the results
    print(json.dumps(results))

if __name__ == '__main__':
    main()