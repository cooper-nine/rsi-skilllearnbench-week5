import openpyxl
import json
import subprocess

# Load the workbook preserving formatting
wb = openpyxl.load_workbook('/root/gdp.xlsx')
task_sheet = wb['Task']
data_sheet = wb['Data']

# Years are in row 10, columns H-M (8-13)
years = []
for col in range(8, 14):
    cell_value = task_sheet.cell(row=10, column=col).value
    if cell_value is not None:
        years.append(str(int(cell_value)))

# Map series codes to Data sheet row numbers
series_code_to_data_row = {}
for row_idx in range(21, 34):
    series_code = data_sheet.cell(row=row_idx, column=2).value
    if series_code:
        series_code_to_data_row[series_code] = row_idx

# Build INDEX/MATCH formulas for yellow ranges
# Range 1: H12:M17 (Exports)
# Range 2: H19:M24 (Imports)
# Formula logic: INDEX(Data!$H$21:$M$33, MATCH(series_code, Data!$B$21:$B$33, 0), MATCH(year, Data!$H$4:$M$4, 0))

# For each target cell, construct formula based on:
# - Series code from column D of same row
# - Year from row 10 of same column

def get_year_col_offset(col):
    """Get offset from column H (col 8) to determine which year column in Data sheet"""
    return col - 8  # 0 for H, 1 for I, etc.

# Process Exports range H12:M17 (rows 12-17, cols 8-13)
for row in range(12, 18):
    series_code_cell = f'D{row}'
    for col in range(8, 14):
        year_col_offset = get_year_col_offset(col)
        # Data sheet years are in row 4, columns H-M (8-13)
        # Data sheet values are in rows 21-33, columns H-M (8-13)
        # Use INDEX with MATCH for series code (column B) and year (row 4)
        # INDEX(Data!$H$21:$M$33, MATCH(series_code, Data!$B$21:$B$33, 0), MATCH(year, Data!$H$4:$M$4, 0))
        
        year_header_col = 8 + year_col_offset  # H=8, I=9, etc.
        col_letter = openpyxl.utils.get_column_letter(year_header_col)
        
        # Formula: INDEX(Data!$H$21:$M$33, MATCH($D12, Data!$B$21:$B$33, 0), MATCH(H$10, Data!$H$4:$M$4, 0))
        formula = f'=INDEX(Data!$H$21:$M$33, MATCH($D{row}, Data!$B$21:$B$33, 0), MATCH({col_letter}$10, Data!$H$4:$M$4, 0))'
        task_sheet.cell(row=row, column=col).value = formula

# Process Imports range H19:M24 (rows 19-24, cols 8-13)
for row in range(19, 25):
    series_code_cell = f'D{row}'
    for col in range(8, 14):
        year_col_offset = get_year_col_offset(col)
        year_header_col = 8 + year_col_offset
        col_letter = openpyxl.utils.get_column_letter(year_header_col)
        
        formula = f'=INDEX(Data!$H$21:$M$33, MATCH($D{row}, Data!$B$21:$B$33, 0), MATCH({col_letter}$10, Data!$H$4:$M$4, 0))'
        task_sheet.cell(row=row, column=col).value = formula

# Save the workbook
wb.save('/root/gdp.xlsx')

# Run recalc.py to verify zero formula errors
result = subprocess.run(['python', 'recalc.py', '/root/gdp.xlsx'], capture_output=True, text=True)
recalc_output = result.stdout

# Parse recalc output
try:
    recalc_json = json.loads(recalc_output)
    status = recalc_json.get('status', 'unknown')
    total_errors = recalc_json.get('total_errors', -1)
except json.JSONDecodeError:
    status = 'parse_error'
    total_errors = -1

# Create checkpoint
checkpoint = {
    'status': 'success' if status == 'success' and total_errors == 0 else 'errors_found',
    'formula_ranges_filled': ['H12:M17', 'H19:M24'],
    'formula_type': 'INDEX/MATCH',
    'total_formula_errors': total_errors if total_errors >= 0 else 'unknown',
    'recalc_status': status
}

print(json.dumps(checkpoint))
