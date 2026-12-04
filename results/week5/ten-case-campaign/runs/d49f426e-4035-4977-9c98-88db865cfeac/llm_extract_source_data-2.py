import openpyxl
import json

# Load the workbook
wb = openpyxl.load_workbook('/root/gdp.xlsx', data_only=True)
sheet = wb['Data']

# Extract numeric year headers from row 4 (columns H to M)
# Excel columns: H=8, I=9, J=10, K=11, L=12, M=13
years = []
for col in range(8, 14):  # H=8 to M=13 inclusive
    val = sheet.cell(row=4, column=col).value
    if val is not None:
        years.append(int(val))

# Define row ranges (1-indexed as per Excel)
# Exports: rows 21-26
# Imports: rows 28-33
exports_rows = list(range(21, 27))
imports_rows = list(range(28, 34))

# Function to extract data block
def extract_block(row_indices, years, sheet, data_start_col=8):
    records = []
    for row_idx in row_indices:
        series_code = sheet.cell(row=row_idx, column=2).value  # Column B
        if series_code is None:
            continue
        series_code_str = str(series_code)
        
        values = []
        for i, year in enumerate(years):
            col_idx = data_start_col + i
            val = sheet.cell(row=row_idx, column=col_idx).value
            values.append(float(val) if val is not None else None)
        
        country = sheet.cell(row=row_idx, column=3).value  # Column C
        indicator = sheet.cell(row=row_idx, column=4).value  # Column D
        
        records.append({
            "series_code": series_code_str,
            "country": country,
            "indicator": indicator,
            "years": years,
            "values": values
        })
    return records

# Extract Exports (rows 21-26)
exports_data = extract_block(exports_rows, years, sheet)

# Extract Imports (rows 28-33)
imports_data = extract_block(imports_rows, years, sheet)

# Construct output
output = {
    "years": years,
    "exports": exports_data,
    "imports": imports_data,
    "verification": {
        "exports_count": len(exports_data),
        "imports_count": len(imports_data),
        "expected_years": [2018, 2019, 2020, 2021, 2022, 2023],
        "years_matched": years == [2018, 2019, 2020, 2021, 2022, 2023]
    }
}

# Save to checkpoint file
with open('/tmp/checkpoint-extracted-data.json', 'w') as f:
    json.dump(output, f)

# Print the payload
print(json.dumps(output))
