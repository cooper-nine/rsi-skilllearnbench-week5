import openpyxl
import json

# Load the workbook
wb = openpyxl.load_workbook('/root/gdp.xlsx', data_only=True)
sheet = wb['Data']

# Extract numeric year headers from row 4 (columns H to M)
# Excel columns: H=8, I=9, J=10, K=11, L=12, M=13
years = []
for col in range(8, 14):
    val = sheet.cell(row=4, column=col).value
    if val is not None:
        years.append(str(int(val)))
    else:
        years.append(None)

# Define data blocks (1-indexed rows as per task description)
# Exports: rows 21-26
# Imports: rows 28-33
# GDP: rows 35-40

def extract_block(start_row, end_row):
    block_data = []
    for row_idx in range(start_row, end_row + 1):
        series_code = sheet.cell(row=row_idx, column=2).value  # Column B
        country = sheet.cell(row=row_idx, column=3).value      # Column C
        indicator = sheet.cell(row=row_idx, column=4).value    # Column D
        indicator_name = sheet.cell(row=row_idx, column=5).value  # Column E
        
        # Extract values for years H-M (columns 8-13)
        values = {}
        for i, col in enumerate(range(8, 14)):
            val = sheet.cell(row=row_idx, column=col).value
            if years[i]:
                values[years[i]] = val
            else:
                values[f"col_{col}"] = val
        
        block_data.append({
            "series_code": series_code,
            "country": country,
            "indicator": indicator,
            "indicator_name": indicator_name,
            "data": values
        })
    return block_data

# Extract each block using 1-indexed row numbers
exports_data = extract_block(21, 26)
imports_data = extract_block(28, 33)
gdp_data = extract_block(35, 40)

# Build verification info
export_codes = [d["series_code"] for d in exports_data]
import_codes = [d["series_code"] for d in imports_data]
gdp_codes = [d["series_code"] for d in gdp_data]

# Build the checkpoint output
checkpoint = {
    "years": years,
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