import pandas as pd
import json

# Load the 'Data' sheet from gdp.xlsx
file_path = '/root/gdp.xlsx'
df = pd.read_excel(file_path, sheet_name='Data', header=None)

# Extract numeric year headers from row 4 (columns H to M)
# Excel columns: H=8, I=9, J=10, K=11, L=12, M=13 (0-indexed: 7, 8, 9, 10, 11, 12)
year_row_idx = 3  # Row 4 is index 3
year_col_start = 7  # Column H is index 7
year_col_end = 13   # Column M is index 12 (exclusive for slicing)

years = []
for col in range(year_col_start, year_col_end):
    val = df.iloc[year_row_idx, col]
    if pd.notna(val):
        years.append(int(val))

# Extract series codes from column B (index 1)
series_code_col = 1

# Define row ranges (0-indexed)
# Exports: rows 21-26 -> indices 20-25
# Imports: rows 28-33 -> indices 27-32
exports_start = 20
exports_end = 26
imports_start = 27
imports_end = 33

# Function to extract data block
def extract_block(start_idx, end_idx, years, df, series_col, data_start_col):
    records = []
    for row_idx in range(start_idx, end_idx):
        series_code = df.iloc[row_idx, series_col]
        if pd.isna(series_code):
            continue
        series_code_str = str(series_code)
        
        values = []
        for i, year in enumerate(years):
            col_idx = data_start_col + i
            val = df.iloc[row_idx, col_idx]
            values.append(float(val) if pd.notna(val) else None)
        
        country = df.iloc[row_idx, 2]  # Column C
        indicator = df.iloc[row_idx, 3]  # Column D
        
        records.append({
            "series_code": series_code_str,
            "country": country,
            "indicator": indicator,
            "years": years,
            "values": values
        })
    return records

# Extract Exports (rows 21-26)
exports_data = extract_block(exports_start, exports_end, years, df, series_code_col, year_col_start)

# Extract Imports (rows 28-33)
imports_data = extract_block(imports_start, imports_end, years, df, series_code_col, year_col_start)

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
