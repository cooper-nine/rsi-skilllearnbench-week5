import json
from openpyxl import load_workbook

# Load the workbook in data_only mode to get calculated values
wb = load_workbook('/root/gdp.xlsx', data_only=True)
sheet = wb['Data']

# Extract numeric year headers from row 4 (columns H to M)
# Excel columns: H=8, I=9, J=10, K=11, L=12, M=13
years = []
for col in range(8, 14):  # H to M
    cell_value = sheet.cell(row=4, column=col).value
    if cell_value is not None:
        years.append(int(cell_value))

# Define the data blocks based on the task description
# Exports: rows 21-26, Imports: rows 28-33, GDP: rows 35-40
exports_rows = list(range(21, 27))   # Excel rows 21-26
imports_rows = list(range(28, 34))   # Excel rows 28-33
gdp_rows = list(range(35, 41))       # Excel rows 35-40

# Function to extract data block
def extract_block(row_indices):
    block_data = {}
    for row_idx in row_indices:
        series_code = sheet.cell(row=row_idx, column=2).value  # Column B
        country = sheet.cell(row=row_idx, column=3).value      # Column C
        indicator = sheet.cell(row=row_idx, column=4).value    # Column D
        indicator_name = sheet.cell(row=row_idx, column=5).value # Column E
        
        # Extract values for the years (columns H to M, indices 8 to 13)
        values = {}
        for i, col in enumerate(range(8, 14)):
            val = sheet.cell(row=row_idx, column=col).value
            if val is not None:
                values[years[i]] = val
        
        block_data[series_code] = {
            'country': country,
            'indicator': indicator,
            'indicator_name': indicator_name,
            'values': values
        }
    return block_data

# Extract the three blocks
exports_data = extract_block(exports_rows)
imports_data = extract_block(imports_rows)
gdp_data = extract_block(gdp_rows)

# Verify alignment: ensure all blocks have the same countries and years
export_countries = set(v['country'] for v in exports_data.values())
import_countries = set(v['country'] for v in imports_data.values())
gdp_countries = set(v['country'] for v in gdp_data.values())

# Check that all six GCC countries are present in each block
all_countries = export_countries & import_countries & gdp_countries

# Check that years are consistent across all data points
all_years = set()
for block in [exports_data, imports_data, gdp_data]:
    for series in block.values():
        all_years.update(series['values'].keys())

# Construct the final output structure
output = {
    'years': sorted(years),
    'exports': exports_data,
    'imports': imports_data,
    'gdp': gdp_data,
    'verification': {
        'gcc_countries': sorted(list(all_countries)),
        'available_years': sorted(list(all_years)),
        'alignment_valid': len(all_countries) == 6 and len(all_years) > 0
    }
}

# Print the JSON output
print(json.dumps(output))
