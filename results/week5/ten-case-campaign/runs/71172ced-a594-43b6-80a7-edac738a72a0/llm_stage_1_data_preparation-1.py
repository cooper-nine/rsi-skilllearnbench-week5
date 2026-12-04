import os
import json
import shutil
import pandas as pd
from pathlib import Path

def parse_market_cap(value):
    """Parse marketCap string into numeric value. Return None for ETFs (missing data)."""
    if pd.isna(value) or value == '' or value == 'N/A':
        return None
    
    value = str(value).strip().upper()
    
    # Handle suffixes like M, B, T
    multipliers = {'M': 1e6, 'B': 1e9, 'T': 1e12}
    
    for suffix, mult in multipliers.items():
        if value.endswith(suffix):
            try:
                num_part = float(value[:-1].replace(',', ''))
                return num_part * mult
            except ValueError:
                return None
    
    # Try parsing as plain number
    try:
        return float(value.replace(',', ''))
    except ValueError:
        return None

def normalize_ticker(ticker):
    """Normalize ticker symbols for consistent lookup."""
    if pd.isna(ticker):
        return ""
    return str(ticker).strip().upper()

def main():
    # Input paths
    tsv_path = "/root/data/stock-descriptions.tsv"
    stock_dir = "/root/data/indiv-stock/"
    output_dir = "checkpoint-data-prepared"
    
    # Create output directory
    os.makedirs(output_dir, exist_ok=True)
    history_output_dir = os.path.join(output_dir, "history")
    os.makedirs(history_output_dir, exist_ok=True)
    
    # Read TSV file
    df = pd.read_csv(tsv_path, sep='\t', dtype=str)
    
    # Verify required columns exist
    required_cols = ['ticker', 'sector', 'full name', 'marketCap']
    available_cols = [c.lower() for c in df.columns]
    
    # Map column names case-insensitively
    col_map = {}
    for req in required_cols:
        for col in df.columns:
            if col.lower() == req.lower():
                col_map[req] = col
                break
    
    if len(col_map) < len(required_cols):
        missing = set(required_cols) - set(col_map.keys())
        raise ValueError(f"Missing required columns: {missing}")
    
    # Extract and clean data
    cleaned_data = []
    for idx, row in df.iterrows():
        ticker = normalize_ticker(row[col_map['ticker']])
        sector = str(row[col_map['sector']]).strip() if pd.notna(row[col_map['sector']]) else ""
        full_name = str(row[col_map['full name']]).strip() if pd.notna(row[col_map['full name']]) else ""
        market_cap_raw = row[col_map['marketCap']]
        market_cap = parse_market_cap(market_cap_raw)
        
        # Identify ETFs by missing marketCap
        is_etf = market_cap is None
        
        cleaned_data.append({
            "ticker": ticker,
            "sector": sector,
            "full_name": full_name,
            "marketCap": market_cap,
            "is_etf": is_etf
        })
    
    # Verify dataset is not empty
    if len(cleaned_data) == 0:
        raise ValueError("No valid records found in the dataset")
    
    # Copy individual stock history files
    available_history_files = []
    if os.path.exists(stock_dir):
        for filename in os.listdir(stock_dir):
            src_path = os.path.join(stock_dir, filename)
            if os.path.isfile(src_path):
                dst_path = os.path.join(history_output_dir, filename)
                shutil.copy2(src_path, dst_path)
                available_history_files.append(filename)
    
    # Prepare consolidated JSON structure
    result = {
        "metadata": cleaned_data,
        "history_files": sorted(available_history_files),
        "total_records": len(cleaned_data),
        "etf_count": sum(1 for r in cleaned_data if r["is_etf"]),
        "stock_count": sum(1 for r in cleaned_data if not r["is_etf"])
    }
    
    # Save metadata to JSON file in output directory
    metadata_path = os.path.join(output_dir, "stock_metadata.json")
    with open(metadata_path, 'w') as f:
        json.dump(result, f, indent=2)
    
    # Print the checkpoint payload
    print(json.dumps({
        "path": metadata_path,
        "history_dir": history_output_dir,
        "total_records": result["total_records"],
        "etf_count": result["etf_count"],
        "stock_count": result["stock_count"],
        "history_file_count": len(available_history_files)
    }))

if __name__ == "__main__":
    main()
