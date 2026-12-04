import pandas as pd
import json

# Load the 'Data' sheet from gdp.xlsx
file_path = '/root/gdp.xlsx'
df = pd.read_excel(file_path, sheet_name='Data', header=None)

# Extract numeric year headers from row 4 (columns H to M)
# Excel columns: H=8, I=9, J=10, K=11, L=12, M=13 (0-indexed: 7,8,9,10,11,12)
year_headers = [str(int(df.iloc[3, col])) for col in range(7, 13)]

# Extract series codes from column B (index 1)
series_codes = df.iloc[:, 1].tolist()

# Define data blocks based on row indices (0-indexed)
# Exports: rows 21-26 -> indices 20-25
# Imports: rows 28-33 -> indices 27-32
# GDP: rows 35-40 -> indices 34-39

exports_start, exports_end = 20, 25
imports_start, imports_end = 27, 32
gdp_start, gdp_end = 34, 39

# Function to extract data block
def extract_block(start_idx, end_idx):
    block_data = []
    for idx in range(start_idx, end_idx + 1):
        series_code = df.iloc[idx, 1]
        country = df.iloc[idx, 2]
        indicator = df.iloc[idx, 3]
        indicator_name = df.iloc[idx, 4]
        
        # Extract values for years H-M (columns 7-12)
        values = {}
        for i, col in enumerate(range(7, 13)):
            val = df.iloc[idx, col]
            if pd.notna(val):
                values[year_headers[i]] = val
            else:
                values[year_headers[i]] = None
        
        block_data.append({
            "series_code": series_code,
            "country": country,
            "indicator": indicator,
            "indicator_name": indicator_name,
            "data": values
        })
    return block_data

# Extract each block
exports_data = extract_block(exports_start, exports_end)
imports_data = extract_block(imports_start, imports_end)
gdp_data = extract_block(gdp_start, gdp_end)

# Verify mapping by checking series codes match expected patterns
# Exports should have BXGS_BP6, Imports BMGS_BP6, GDP NGDPD
export_codes = [d["series_code"] for d in exports_data]
import_codes = [d["series_code"] for d in imports_data]
gdp_codes = [d["series_code"] for d in gdp_data]

# Build the checkpoint output
checkpoint = {
    "years": year_headers,
    "exports": exports_data,
    "imports": imports_data,
    "gdp": gdp_data,
    "verification": {
        "export_series_count": len(exports_data),
        "import_series_count": len(imports_data),
        "gdp_series_count": len(gdp_data),
        "export_codes": export_codes,
        "import_codes": import_codes,
        "gdp_codes": gdp_codes
    }
}

# Save to JSON file
output_path = '/tmp/checkpoint-extracted-data.json'
with open(output_path, 'w') as f:
    json.dump(checkpoint, f, indent=2)

# Print the payload
print(json.dumps({"path": output_path}))
