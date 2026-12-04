import pandas as pd
import json

# Load the 'Data' sheet from gdp.xlsx
file_path = '/root/gdp.xlsx'
df = pd.read_excel(file_path, sheet_name='Data', header=None)

# Extract numeric year headers from row 4 (index 3), columns H to M (indices 7 to 12)
years = df.iloc[3, 7:13].tolist()
years = [int(y) for y in years]  # Ensure they are integers

# Extract series codes from column B (index 1)
series_codes = df.iloc[:, 1].tolist()

# Define GCC countries and their corresponding rows for Exports and Imports
# Exports: rows 21-26 (indices 20-25)
# Imports: rows 28-33 (indices 27-32)
export_rows = list(range(20, 26))  # 0-indexed: 20 to 25
import_rows = list(range(27, 33))  # 0-indexed: 27 to 32

# Extract data blocks
exports_data = []
for idx in export_rows:
    row_data = {
        'series_code': series_codes[idx],
        'country': df.iloc[idx, 2],  # Column C
        'indicator': df.iloc[idx, 3],  # Column D
        'indicator_name': df.iloc[idx, 4],  # Column E
        'values': {}
    }
    for i, year in enumerate(years):
        value = df.iloc[idx, 7 + i]  # Columns H to M
        # Handle potential NaN or non-numeric values
        if pd.notna(value):
            try:
                row_data['values'][year] = float(value)
            except (ValueError, TypeError):
                row_data['values'][year] = None
        else:
            row_data['values'][year] = None
    exports_data.append(row_data)

imports_data = []
for idx in import_rows:
    row_data = {
        'series_code': series_codes[idx],
        'country': df.iloc[idx, 2],  # Column C
        'indicator': df.iloc[idx, 3],  # Column D
        'indicator_name': df.iloc[idx, 4],  # Column E
        'values': {}
    }
    for i, year in enumerate(years):
        value = df.iloc[idx, 7 + i]  # Columns H to M
        if pd.notna(value):
            try:
                row_data['values'][year] = float(value)
            except (ValueError, TypeError):
                row_data['values'][year] = None
        else:
            row_data['values'][year] = None
    imports_data.append(row_data)

# Verify alignment: Check that series codes match expected patterns
# Exports should have BXGS_BP6.A pattern, Imports should have BMGS_BP6.A pattern
expected_export_codes = ['419BXGS_BP6.A', '443BXGS_BP6.A', '449BXGS_BP6.A', 
                         '453BXGS_BP6.A', '456BXGS_BP6.A', '466BXGS_BP6.A']
expected_import_codes = ['419BMGS_BP6.A', '443BMGS_BP6.A', '449BMGS_BP6.A', 
                         '453BMGS_BP6.A', '456BMGS_BP6.A', '466BMGS_BP6.A']

export_codes_extracted = [e['series_code'] for e in exports_data]
import_codes_extracted = [i['series_code'] for i in imports_data]

alignment_verified = (export_codes_extracted == expected_export_codes and 
                      import_codes_extracted == expected_import_codes)

# Construct the output checkpoint
checkpoint = {
    'years': years,
    'exports': exports_data,
    'imports': imports_data,
    'alignment_verified': alignment_verified,
    'export_series_codes': export_codes_extracted,
    'import_series_codes': import_codes_extracted
}

# Save to JSON file
output_path = '/tmp/checkpoint-extracted-data.json'
with open(output_path, 'w') as f:
    json.dump(checkpoint, f, indent=2)

# Print the payload directly
print(json.dumps({'path': output_path}))
