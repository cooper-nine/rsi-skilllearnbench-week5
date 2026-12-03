import openpyxl
import json

# Load the workbook
wb = openpyxl.load_workbook('/root/gdp.xlsx', data_only=True)
data_sheet = wb['Data']

# Parse year headers from row 4 (based on actual data structure, years are in row 4 columns H-M)
# Looking at the schema: H4=2018, I4=2019, J4=2020, K4=2021, L4=2022, M4=2023
years = []
for col in range(8, 14):  # H=8 to M=13
    cell_value = data_sheet.cell(row=4, column=col).value
    if cell_value is not None:
        years.append(str(int(cell_value)))

# Extract rows 21-33 (1-indexed as per Excel)
# Rows 21-26: Exports (BXGS_BP6)
# Rows 28-33: Imports (BMGS_BP6)
# Note: The task says rows 21-33, but looking at the data:
# Row 21-26: Bahrain, Kuwait, Oman, Qatar, Saudi Arabia, UAE - Exports
# Row 28-33: Bahrain, Kuwait, Oman, Qatar, Saudi Arabia, UAE - Imports

exports_rows = []
imports_rows = []
series_code_to_row = {}

for row_idx in range(21, 34):
    series_code_cell = data_sheet.cell(row=row_idx, column=2).value  # Column B has full series code
    indicator_code = data_sheet.cell(row=row_idx, column=4).value  # Column D has indicator code
    
    if series_code_cell is None:
        continue
        
    country = data_sheet.cell(row=row_idx, column=3).value
    indicator_name = data_sheet.cell(row=row_idx, column=5).value
    
    # Store mapping
    series_code_to_row[series_code_cell] = row_idx
    
    # Identify Exports vs Imports based on indicator code in column D
    if indicator_code == 'BXGS_BP6':
        exports_rows.append(row_idx)
    elif indicator_code == 'BMGS_BP6':
        imports_rows.append(row_idx)

# Extract data for Exports and Imports
gcc_countries = ['Bahrain', 'Kuwait', 'Oman', 'Qatar', 'Saudi Arabia', 'United Arab Emirates']

exports_data = {}
imports_data = {}

# Process exports (rows 21-26)
for row_idx in exports_rows:
    country = data_sheet.cell(row=row_idx, column=3).value
    series_code = data_sheet.cell(row=row_idx, column=2).value
    
    values = []
    for col_idx, year in enumerate(years, start=8):  # Start from column H (8)
        cell_value = data_sheet.cell(row=row_idx, column=col_idx).value
        values.append(cell_value if cell_value is not None else None)
    
    exports_data[country] = {
        'series_code': series_code,
        'row_number': row_idx,
        'values': values,
        'years': years
    }

# Process imports (rows 28-33)
for row_idx in imports_rows:
    country = data_sheet.cell(row=row_idx, column=3).value
    series_code = data_sheet.cell(row=row_idx, column=2).value
    
    values = []
    for col_idx, year in enumerate(years, start=8):
        cell_value = data_sheet.cell(row=row_idx, column=col_idx).value
        values.append(cell_value if cell_value is not None else None)
    
    imports_data[country] = {
        'series_code': series_code,
        'row_number': row_idx,
        'values': values,
        'years': years
    }

# Build checkpoint output
checkpoint = {
    'years': years,
    'series_code_mapping': series_code_to_row,
    'exports_row_indices': exports_rows,
    'imports_row_indices': imports_rows,
    'exports': exports_data,
    'imports': imports_data
}

print(json.dumps(checkpoint))
