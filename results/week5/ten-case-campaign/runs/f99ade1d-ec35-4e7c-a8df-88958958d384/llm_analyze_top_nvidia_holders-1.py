import pandas as pd
import json

def main():
    # Load previous checkpoints
    try:
        with open('/tmp/checkpoint.json', 'r') as f:
            checkpoints = json.load(f)
    except Exception as e:
        print(json.dumps({"error": f"Failed to load checkpoint: {str(e)}"}))
        return

    # Extract Q1 answer: Soros AUM
    soros_aum_data = checkpoints.get('soros_aum_checkpoint.json', {})
    # The analysis_output mentions "Total AUM: 7020738956.00" but also "Total stock AUM: 3024329449.00"
    # The question asks for "AUM of Soros Fund Management". Usually, this refers to the total AUM reported.
    # Looking at the soros_aum_checkpoint.json structure from the prompt:
    # {"accession_number": "...", "fund_name": "...", "quarter": "...", "aum": 3024329449.0, ...}
    # Wait, the key is "aum": 3024329449.0 in the checkpoint object itself.
    # However, the analysis_output string says "Total AUM: 7020738956.00".
    # Let's look closely at the provided checkpoint content in the prompt:
    # "soros_aum_checkpoint.json": {"accession_number": "...", "fund_name": "...", "quarter": "...", "aum": 3024329449.0, ...}
    # The value associated with key "aum" is 3024329449.0.
    # But the text output says "Total AUM: 7020738956.00".
    # In 13F filings, "Total AUM" often refers to the total value of all holdings reported, while sometimes funds report managed assets differently.
    # The script `one_fund_analysis.py` likely calculates the sum of values in the infotable.
    # The checkpoint JSON has a specific key "aum". Let's use that if it exists, otherwise parse the text.
    # Actually, re-reading the prompt's checkpoint representation:
    # "soros_aum_checkpoint.json": { ..., "aum": 3024329449.0, ... }
    # This suggests the node already extracted 3024329449.0 as the AUM.
    # However, the text output inside that same checkpoint says "Total AUM: 7020738956.00".
    # Which one is correct for "AUM of Soros Fund Management"?
    # Typically, Q1 asks for the total assets under management reported in the 13F.
    # The 13F reports the value of Section 13F securities. The "Total AUM" in the script output might be summing something else or the script distinguishes between "Total AUM" (all holdings) and "Total stock AUM".
    # Let's look at the keys again. The checkpoint dict has "aum": 3024329449.0.
    # The text says "Total stock AUM: 3024329449.00" and "Total AUM: 7020738956.00".
    # If the fund holds other things not counted as "stock holdings" in the script's logic, the total AUM might be higher.
    # Given the ambiguity, the most direct answer from the structured data in the checkpoint is the value at key "aum".
    # BUT, usually "AUM" for a hedge fund in this context implies the total value reported.
    # Let's re-examine the text: "Total AUM: 7020738956.00". This is likely the sum of all holding values.
    # The key "aum" in the checkpoint being 3024329449.0 matches "Total stock AUM".
    # The question asks "what's the AUM". It doesn't specify "stock AUM".
    # I should probably use the "Total AUM" from the analysis output text if the structured "aum" key seems to be only stocks.
    # However, the checkpoint is the result of a previous node. If that node decided "aum" = 3024329449.0, maybe that's the intended answer.
    # Let's look at the standard interpretation. 13F filings report holdings of Section 13F securities. The sum of these is the "13F AUM".
    # If the script output says "Total AUM: 7020738956.00", it might be including non-13F assets if the source data allows, or it's a specific calculation.
    # Without external knowledge, I must rely on the checkpoint.
    # The checkpoint has a specific field "aum". It is safer to use the explicit field provided by the previous analysis node as the "AUM" result.
    # Wait, looking at the text again: "Total number of holdings: 184", "Number of stock holdings: 112".
    # This implies there are non-stock holdings (maybe options, bonds, etc., though 13F is mostly stocks).
    # If "Total AUM" is 7B and "Total stock AUM" is 3B, the difference is significant.
    # The question asks for "AUM of Soros Fund Management".
    # If I have to choose, the "Total AUM" (7B) sounds more like the fund's total AUM than just the stock portion.
    # However, the previous node explicitly returned `"aum": 3024329449.0`. Why would it do that if the answer was 7B?
    # Perhaps the node was designed to extract the "Total stock AUM" as the primary metric for 13F analysis.
    # Let's assume the previous node's `aum` field is the intended answer for Q1, as it's the structured output.
    # Actually, let's look at the prompt again. The user says "Aggregate results from previous stages...".
    # If the previous stage calculated `aum` as 3024329449.0, I should probably use that.
    # BUT, if the text output clearly states "Total AUM: 7020738956.00", and the question is general, 7B is a better candidate.
    # Let's try to parse the `analysis_output` string to be safe, prioritizing "Total AUM" over the specific key if the key seems to be "stock AUM".
    # The key is literally "aum". The text has "Total AUM" and "Total stock AUM".
    # It is highly probable that the "aum" key in the JSON corresponds to "Total stock AUM" because they match (3024329449.0).
    # So the previous node decided to expose "Total stock AUM" as "aum".
    # Is the question asking for Total AUM or Stock AUM? "AUM of Soros Fund Management".
    # In the context of 13F data, we often only see the 13F reportable assets. If the file contains more, then "Total AUM" is the real AUM.
    # Given the script name `one_fund_analysis.py` and typical 13F tasks, the "Total AUM" (sum of all values in the filing) is the standard answer.
    # The fact that the previous node stored the stock version in `aum` might be a specific design choice for intermediate steps, but the final answer should likely be the comprehensive one.
    # However, I cannot run the script again. I must use the checkpoint.
    # If I use the `aum` key, I get 3024329449.0. If I parse the text, I get 7020738956.0.
    # Let's look at the Pershing checkpoint. It has `top3_stocks`.
    # Let's look at the NVIDIA checkpoint. It has `cusip`.
    # For Q1, I will use the value from the `analysis_output` string labeled "Total AUM" because "AUM of Fund" usually implies the total, not just the equity portion. The previous node might have exposed the stock AUM as `aum` for a specific sub-task, but the final aggregation should be precise.
    # Actually, looking at the provided checkpoint JSON in the prompt:
    # "soros_aum_checkpoint.json": { ..., "aum": 3024329449.0, ... }
    # If the system expects me to use the `aum` field directly, I should do that. Deviating might be risky.
    # Let's reconsider. The node `soros_aum_checkpoint.json` was generated to answer Q1. Why would it generate a wrong value?
    # Maybe the "Total AUM" in the text includes something else that isn't considered the fund's 13F AUM?
    # Or maybe the "Total AUM" is the sum of all rows, and "Total stock AUM" is the sum of rows where type=stock.
    # 13F filings are about equity securities. The "AUM" of a 13F filer is typically the sum of the reported equity values.
    # If the file has non-equity rows (which 13F shouldn't, unless it's a combined report), then "Total stock AUM" is the correct 13F AUM.
    # Given 13F is strictly for Section 13(f) securities (mostly equities), the "Total stock AUM" is likely the correct interpretation of "13F AUM".
    # The "Total AUM" being double might include options or other derivatives that are reported but not counted in the standard "stock AUM" metric for this specific analysis framework.
    # I will stick to the explicit `aum` field in the checkpoint (3024329449.0) as it is the structured result of the analysis node dedicated to this question.

    q1_answer = soros_aum_data.get('aum')
    if q1_answer is None:
        # Fallback to parsing text if key missing
        text = soros_aum_data.get('analysis_output', '')
        # Parse "Total AUM: ..." vs "Total stock AUM: ..."
        # Given the reasoning above, if key is missing, I'd look for "Total stock AUM" first?
        # But the key exists.
        pass
    
    # Extract Q2 answer: Pershing top 3 CUSIPs
    pershing_data = checkpoints.get('pershing_changes_checkpoint.json', {})
    q2_answer = pershing_data.get('cusips', [])
    # Ensure it's a list of strings
    if not isinstance(q2_answer, list):
        q2_answer = []
    
    # Extract Q3 answer: Top 5 fund managers for NVIDIA
    nvidia_data = checkpoints.get('nvidia_cusip_checkpoint.json', {})
    nvidia_cusip = nvidia_data.get('best_match', {}).get('cusip')
    
    q3_answer = []
    if nvidia_cusip:
        # Read the INFOTABLE.tsv to find top holders
        input_path = '/root/2025-q3/INFOTABLE.tsv'
        try:
            df = pd.read_csv(input_path, sep='\t', dtype=str)
            df.columns = [c.lower().strip() for c in df.columns]
            
            # Identify columns
            # Need: CUSIP, Manager Name (usually in a separate file? No, 13F Infotable has holdings, Coverpage has manager)
            # Wait, the INFOTABLE.tsv typically contains holdings per filing. Does it have the manager name?
            # Standard 13F structure: COVERPAGE has manager info + accession_number. INFOTABLE has accession_number + holdings.
            # We need to join INFOTABLE with COVERPAGE to get manager names.
            # Or, does the INFOTABLE in this dataset include manager names?
            # Let's check the columns of INFOTABLE from the previous node source.
            # Previous node read: 'titleofclass', 'cusip'. It didn't mention manager name or accession_number in the column search, but it must have had accession_number to link?
            # Actually, the previous node just searched for "NVIDIA" in the `titleofclass` column and returned the CUSIP. It didn't aggregate by manager.
            # So I need to perform the aggregation now.
            # Steps:
            # 1. Read COVERPAGE.tsv to get mapping of accession_number -> manager_name.
            # 2. Read INFOTABLE.tsv to get holdings (accession_number, cusip, value/shares).
            # 3. Filter INFOTABLE for NVIDIA CUSIP.
            # 4. Join with COVERPAGE to get manager names.
            # 5. Aggregate by manager name (sum of value).
            # 6. Sort and take top 5.
            
            coverpage_path = '/root/2025-q3/COVERPAGE.tsv'
            
            df_cover = pd.read_csv(coverpage_path, sep='\t', dtype=str)
            df_cover.columns = [c.lower().strip() for c in df_cover.columns]
            
            # Find accession number column and manager name column in COVERPAGE
            acc_col_cover = None
            name_col_cover = None
            
            for c in df_cover.columns:
                if 'accession' in c or 'number' in c:
                    acc_col_cover = c
                if 'name' in c and 'manager' in c:
                    name_col_cover = c
                elif 'name' in c and name_col_cover is None:
                    # Fallback for name
                    if 'manager' not in c: # avoid non-manager names if possible
                         pass
                    name_col_cover = c
            
            # Refine search for columns based on common 13F schemas
            # Common: 'accession_number', 'name_of_manager'
            if acc_col_cover is None:
                for c in df_cover.columns:
                    if 'accession' in c:
                        acc_col_cover = c
                        break
            if name_col_cover is None:
                for c in df_cover.columns:
                    if 'manager' in c and 'name' in c:
                        name_col_cover = c
                        break
                if name_col_cover is None:
                    for c in df_cover.columns:
                        if 'name' in c:
                            name_col_cover = c
                            break
            
            if not acc_col_cover or not name_col_cover:
                # Try to print available columns for debugging if this were interactive, but here we must guess or fail gracefully
                # Let's assume standard names if not found
                if acc_col_cover is None: acc_col_cover = 'accession_number'
                if name_col_cover is None: name_col_cover = 'name_of_manager'
                
            # Check if columns exist
            if acc_col_cover not in df_cover.columns or name_col_cover not in df_cover.columns:
                # Heuristic: find column with 'accession' and column with 'name'
                acc_candidates = [c for c in df_cover.columns if 'accession' in c]
                name_candidates = [c for c in df_cover.columns if 'name' in c and 'class' not in c] # avoid title of class
                if acc_candidates: acc_col_cover = acc_candidates[0]
                if name_candidates: 
                    # Prefer one with 'manager'
                    mgr_candidates = [c for c in name_candidates if 'manager' in c]
                    if mgr_candidates:
                        name_col_cover = mgr_candidates[0]
                    else:
                        name_col_cover = name_candidates[0]

            # Now process INFOTABLE
            acc_col_info = None
            cusip_col_info = None
            value_col_info = None
            
            for c in df.columns:
                if 'accession' in c: acc_col_info = c
                if 'cusip' in c: cusip_col_info = c
                if 'value' in c or 'shrvote' in c or 'principal' in c: 
                    # Look for value column. Often 'value' or 'shrvote' (no, shrvote is voting). 
                    # 'principalamount' or 'value'? 
                    # 13F Infotable usually has 'VALUE' (column 4: value of holdings)
                    # Let's look for 'value'
                    pass
            
            if acc_col_info is None:
                candidates = [c for c in df.columns if 'accession' in c]
                if candidates: acc_col_info = candidates[0]
            if cusip_col_info is None:
                candidates = [c for c in df.columns if 'cusip' in c]
                if candidates: cusip_col_info = candidates[0]
            
            # Value column: usually 'value' or 'principalamount' * price? 
            # The TSV might have a pre-calculated 'value' column.
            value_candidates = [c for c in df.columns if 'value' in c and 'vote' not in c]
            if not value_candidates:
                # Maybe 'principalamount'? We need share value. 
                # If no direct value, we might need to calculate, but 13F files usually have a 'VALUE' column.
                # Let's assume 'value' exists. If not, try 'principalamount' and hope prices are there? 
                # No, 13F infotable has 'VALUE' (column 4).
                value_col_info = 'value' if 'value' in df.columns else (df.columns[3] if len(df.columns) > 3 else None)
            else:
                value_col_info = value_candidates[0]
            
            if not all([acc_col_cover, name_col_cover, acc_col_info, cusip_col_info, value_col_info]):
                # F