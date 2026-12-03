import json
import os
import sys
import zipfile
import xml.etree.ElementTree as ET
from collections import defaultdict

def parse_13f_zip(zip_path):
    """
    Parses a 13F ZIP file to extract holdings information.
    Returns a list of dictionaries with CUSIP, value, and other relevant fields.
    """
    holdings = []
    try:
        with zipfile.ZipFile(zip_path, 'r') as z:
            # Find the primary XML document (usually starts with info.xml or similar)
            xml_filename = None
            for name in z.namelist():
                if name.endswith('.xml') and 'infotable' in name.lower():
                    xml_filename = name
                    break
            
            if not xml_filename:
                # Fallback: look for any xml file
                for name in z.namelist():
                    if name.endswith('.xml'):
                        xml_filename = name
                        break
            
            if not xml_filename:
                return holdings

            with z.open(xml_filename) as f:
                tree = ET.parse(f)
                root = tree.getroot()
                
                # Handle namespaces
                ns = {'ns': 'http://www.sec.gov/edgar/document/thirteenf/informationtable'}
                
                # Find all infoTable entries
                for table in root.findall('.//ns:infoTable', ns):
                    entry = {}
                    
                    cusip_elem = table.find('ns:cusip', ns)
                    if cusip_elem is not None and cusip_elem.text:
                        entry['cusip'] = cusip_elem.text.strip()
                    
                    value_elem = table.find('ns:value', ns)
                    if value_elem is not None and value_elem.text:
                        try:
                            entry['value'] = float(value_elem.text.strip())
                        except ValueError:
                            entry['value'] = 0.0
                    else:
                        entry['value'] = 0.0
                    
                    shares_elem = table.find('ns:sshPrnamt', ns)
                    if shares_elem is not None and shares_elem.text:
                        entry['shares'] = shares_elem.text.strip()
                    
                    title_elem = table.find('ns:nameOfIssuer', ns)
                    if title_elem is not None and title_elem.text:
                        entry['name'] = title_elem.text.strip()
                    
                    if 'cusip' in entry:
                        holdings.append(entry)
                        
    except Exception as e:
        print(f"Error parsing {zip_path}: {e}", file=sys.stderr)
        
    return holdings

def get_berkshire_accessions():
    """
    Attempts to retrieve Berkshire Hathaway accession numbers from previous checkpoint
    or by searching the zip files directly if needed.
    """
    # First, try to read from previous checkpoint
    checkpoint_path = "/tmp/checkpoint.json"
    if os.path.exists(checkpoint_path):
        try:
            with open(checkpoint_path, 'r') as f:
                checkpoint = json.load(f)
            
            if "berkshire_accessions.json" in checkpoint:
                prev_output = checkpoint["berkshire_accessions.json"]
                if isinstance(prev_output, dict) and "path" in prev_output:
                    path = prev_output["path"]
                    if os.path.exists(path):
                        with open(path, 'r') as f:
                            accessions = json.load(f)
                        if accessions and isinstance(accessions, list):
                            return {item['quarter']: item['accession_number'] for item in accessions if 'accession_number' in item}
        except Exception as e:
            print(f"Error reading checkpoint: {e}", file=sys.stderr)
    
    # If checkpoint failed, we need to search within the zip files
    # This is a fallback since the previous node failed
    quarters = ["2025-q2", "2025-q3"]
    zip_files = {
        "2025-q2": "/root/13f-2025-q2.zip",
        "2025-q3": "/root/13f-2025-q3.zip"
    }
    
    found_accessions = {}
    
    for quarter, zip_path in zip_files.items():
        if not os.path.exists(zip_path):
            continue
            
        try:
            with zipfile.ZipFile(zip_path, 'r') as z:
                # Look for submission.xml or similar to find manager name
                for name in z.namelist():
                    if 'submission.xml' in name or 'form13fInfoTable.xml' in name:
                        # Actually, we need to scan all XMLs for Berkshire
                        break
                
                # More robust approach: scan all XML files for Berkshire Hathaway
                for name in z.namelist():
                    if name.endswith('.xml'):
                        try:
                            with z.open(name) as f:
                                content = f.read().decode('utf-8', errors='ignore')
                                if 'Berkshire Hathaway' in content or 'BERKSHIRE HATHAWAY' in content:
                                    # Extract accession number from filename or content
                                    # Accession numbers are often in the format XXXX-XX-XXXXXXXX
                                    import re
                                    acc_match = re.search(r'\d{4}-\d{2}-\d{6}', name)
                                    if acc_match:
                                        found_accessions[quarter] = acc_match.group()
                                        break
                                    
                                    # Try to find in content
                                    acc_match = re.search(r'<ACCESSION_NUMBER>(\d{4}-\d{2}-\d{6})</ACCESSION_NUMBER>', content)
                                    if acc_match:
                                        found_accessions[quarter] = acc_match.group(1)
                                        break
                        except:
                            continue
        except Exception as e:
            print(f"Error searching {zip_path}: {e}", file=sys.stderr)
    
    return found_accessions

def extract_holdings_for_accession(zip_path, target_accession):
    """
    Extract holdings for a specific accession number from a ZIP file.
    In 13F filings, each ZIP typically contains one filing, so we just parse the whole ZIP
    assuming it matches our target if we've already filtered by filename/content.
    """
    # For this dataset structure, each ZIP contains multiple filings
    # We need to find the specific filing for Berkshire
    holdings = []
    
    try:
        with zipfile.ZipFile(zip_path, 'r') as z:
            # Find all XML files
            xml_files = [name for name in z.namelist() if name.endswith('.xml')]
            
            for xml_file in xml_files:
                try:
                    with z.open(xml_file) as f:
                        content = f.read().decode('utf-8', errors='ignore')
                        
                        # Check if this filing belongs to Berkshire
                        if 'Berkshire Hathaway' not in content and 'BERKSHIRE HATHAWAY' not in content:
                            continue
                            
                        # Parse this specific XML
                        f.seek(0)
                        tree = ET.parse(f)
                        root = tree.getroot()
                        
                        ns = {'ns': 'http://www.sec.gov/edgar/document/thirteenf/informationtable'}
                        
                        for table in root.findall('.//ns:infoTable', ns):
                            entry = {}
                            
                            cusip_elem = table.find('ns:cusip', ns)
                            if cusip_elem is not None and cusip_elem.text:
                                entry['cusip'] = cusip_elem.text.strip()
                            
                            value_elem = table.find('ns:value', ns)
                            if value_elem is not None and value_elem.text:
                                try:
                                    entry['value'] = float(value_elem.text.strip())
                                except ValueError:
                                    entry['value'] = 0.0
                            else:
                                entry['value'] = 0.0
                            
                            shares_elem = table.find('ns:sshPrnamt', ns)
                            if shares_elem is not None and shares_elem.text:
                                entry['shares'] = shares_elem.text.strip()
                            
                            title_elem = table.find('ns:nameOfIssuer', ns)
                            if title_elem is not None and title_elem.text:
                                entry['name'] = title_elem.text.strip()
                            
                            if 'cusip' in entry:
                                holdings.append(entry)
                                
                except Exception as e:
                    continue
                    
    except Exception as e:
        print(f"Error extracting holdings from {zip_path}: {e}", file=sys.stderr)
    
    return holdings

def main():
    # Define paths
    q2_zip = "/root/13f-2025-q2.zip"
    q3_zip = "/root/13f-2025-q3.zip"
    
    # Get accession numbers
    accessions = get_berkshire_accessions()
    
    if not accessions:
        print(json.dumps({"error": "Could not identify Berkshire Hathaway filings in the provided ZIP files"}))
        return
    
    # Extract holdings for each quarter
    q2_holdings = {}
    q3_holdings = {}
    
    # Process Q2
    if "2025-q2" in accessions and os.path.exists(q2_zip):
        holdings_list = extract_holdings_for_accession(q2_zip, accessions["2025-q2"])
        # Aggregate by CUSIP (in case of multiple entries)
        for h in holdings_list:
            cusip = h['cusip']
            if cusip not in q2_holdings:
                q2_holdings[cusip] = {'value': 0.0, 'name': h.get('name', ''), 'shares': h.get('shares', '')}
            q2_holdings[cusip]['value'] += h.get('value', 0.0)
    
    # Process Q3
    if "2025-q3" in accessions and os.path.exists(q3_zip):
        holdings_list = extract_holdings_for_accession(q3_zip, accessions["2025-q3"])
        for h in holdings_list:
            cusip = h['cusip']
            if cusip not in q3_holdings:
                q3_holdings[cusip] = {'value': 0.0, 'name': h.get('name', ''), 'shares': h.get('shares', '')}
            q3_holdings[cusip]['value'] += h.get('value', 0.0)
    
    # Calculate changes
    changes = []
    all_cusips = set(q2_holdings.keys()) | set(q3_holdings.keys())
    
    for cusip in all_cusips:
        q2_value = q2_holdings.get(cusip, {}).get('value', 0.0)
        q3_value = q3_holdings.get(cusip, {}).get('value', 0.0)
        change = q3_value - q2_value
        
        name = q3_holdings.get(cusip, {}).get('name', '') or q2_holdings.get(cusip, {}).get('name', '')
        
        changes.append({
            'cusip': cusip,
            'name': name,
            'q2_value': q2_value,
            'q3_value': q3_value,
            'change': change
        })
    
    # Filter for increased investment (positive change)
    increased = [c for c in changes if c['change'] > 0]
    
    # Sort by dollar value increase (descending)
    increased.sort(key=lambda x: x['change'], reverse=True)
    
    # Get top 5
    top5 = increased[:5]
    
    # Prepare output
    result = {
        "baseline_quarter": "2025-q2",
        "current_quarter": "2025-q3",
        "fund": "Berkshire Hathaway",
        "top_increased_holdings": [
            {
                "rank": i + 1,
                "cusip": item['cusip'],
                "name": item['name'],
                "q2_value": item['q2_value'],
                "q3_value": item['q3_value'],
                "increase": item['change']
            }
            for i, item in enumerate(top5)
        ]
    }
    
    # Save artifact
    output_path = "/tmp/berkshire_holdings_change.json"
    with open(output_path, 'w') as f:
        json.dump(result, f, indent=2)
    
    # Print payload
    print(json.dumps({"path": output_path}))

if __name__ == "__main__":
    main()