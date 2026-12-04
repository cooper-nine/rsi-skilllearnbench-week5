import json
from openpyxl import load_workbook

# Load the workbook and access the 'Data' sheet
wb = load_workbook('/root/gdp.xlsx', data_only=True)
ws = wb['Data']

# Extract numeric year headers from row 4 (columns H to M)
# Excel rows are 1-indexed, so row 4 is index 4. Columns H=8, M=13
years = []
for col in range(8, 14):  # H=8, I=9, J=10, K=11, L=12, M=13
    cell_value = ws.cell(row=4, column=col).value
    if cell_value is not None:
        years.append(int(cell_value))

# Define the data blocks (Excel row numbers)
exports_rows = list(range(21, 27))  # rows 21-26
imports_rows = list(range(28, 34))  # rows 28-33
gdp_rows = list(range(35, 41))      # rows 35-40

# Function to extract data block
def extract_block(row_indices):
    block_data = {}
    for row_idx in row_indices:
        series_code = ws.cell(row=row_idx, column=2).value  # Column B
        country = ws.cell(row=row_idx, column=3).value      # Column C
        
        values = []
        for col in range(8, 14):  # Columns H-M
            cell_value = ws.cell(row=row_idx, column=col).value
            try:
                values.append(float(cell_value) if cell_value is not None else None)
            except (ValueError, TypeError):
                values.append(None)
        
        if series_code is not None:
            block_data[str(series_code)] = {
                'country': str(country) if country else None,
                'years': {str(years[i]): values[i] for i in range(len(years))}
            }
    return block_data

# Extract each block
exports_data = extract_block(exports_rows)
imports_data = extract_block(imports_rows)
gdp_data = extract_block(gdp_rows)

# Compile the final result
result = {
    'years': years,
    'exports': exports_data,
    'imports': imports_data,
    'gdp': gdp_data
}

# Print the JSON output
print(json.dumps(result))
