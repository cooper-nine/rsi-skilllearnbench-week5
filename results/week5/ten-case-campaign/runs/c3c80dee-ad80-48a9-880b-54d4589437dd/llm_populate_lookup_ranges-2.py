import openpyxl
import json
import subprocess
import os

# Load the workbook preserving formatting
wb = openpyxl.load_workbook('/root/gdp.xlsx')
task_sheet = wb['Task']
data_sheet = wb['Data']

# Build a mapping from series_code to row index in Data sheet
# Series codes are in column B (index 2), we need to match against column D in Task sheet
series_code_to_data_row = {}
for row_idx in range(1, data_sheet.max_row + 1):
    series_code = data_sheet.cell(row=row_idx, column=2).value
    if series_code:
        series_code_to_data_row[str(series_code)] = row_idx

# Years are in row 10 of Task sheet, columns H-M (8-13)
# We need to find which column in Data sheet corresponds to each year
# In Data sheet, years are in row 4, columns H-M (8-13)
year_to_data_col = {}
for col_idx in range(8, 14):  # H=8 to M=13
    year_val = data_sheet.cell(row=4, column=col_idx).value
    if year_val is not None:
        year_to_data_col[str(int(year_val))] = col_idx

# Define the yellow ranges to fill with formulas
# Range 1: H12:M17 (rows 12-17, columns H-M)
# Range 2: H19:M24 (rows 19-24, columns H-M)
ranges_to_fill = [
    (12, 17),  # rows 12-17
    (19, 24)   # rows 19-24
]

# Column indices: H=8, I=9, J=10, K=11, L=12, M=13
year_cols = list(range(8, 14))

# Get the years from row 10
years_in_order = []
for col in year_cols:
    year_val = task_sheet.cell(row=10, column=col).value
    if year_val is not None:
        # Handle formula references like =I9+1 by getting actual value
        if isinstance(year_val, str) and year_val.startswith('='):
            # For now, we'll use the years from Data sheet row 4
            pass
        else:
            years_in_order.append(str(int(year_val)))

# If we couldn't get years from Task sheet row 10, use Data sheet
if not years_in_order:
    for col in year_cols:
        year_val = data_sheet.cell(row=4, column=col).value
        if year_val is not None:
            years_in_order.append(str(int(year_val)))

# Apply formulas to the specified ranges
for start_row, end_row in ranges_to_fill:
    for row_idx in range(start_row, end_row + 1):
        # Get the series code from column D of this row
        series_code = task_sheet.cell(row=row_idx, column=4).value
        if series_code is None:
            continue
        
        series_code_str = str(series_code)
        
        # Find the corresponding row in Data sheet
        if series_code_str not in series_code_to_data_row:
            continue
        
        data_row = series_code_to_data_row[series_code_str]
        
        # For each year column, create an INDEX/MATCH formula
        for col_idx, year in zip(year_cols, years_in_order):
            # Find the column in Data sheet for this year
            if year not in year_to_data_col:
                continue
            
            data_col = year_to_data_col[year]
            
            # Create formula: =INDEX(Data!$H$6:$M$100, MATCH(series_code, Data!$B$6:$B$100, 0), MATCH(year, Data!$H$4:$M$4, 0))
            # Simpler approach: direct cell reference using INDEX with row and column offsets
            # Actually, let's use a simpler direct reference since we know the exact row and column
            # Formula: =INDEX(Data!$H:$M, data_row, col_offset) where col_offset is relative to H
            
            # Better: Use INDEX with two MATCH functions
            # =INDEX(Data!$H$6:$M$50, MATCH($D12, Data!$B$6:$B$50, 0), MATCH(H$10, Data!$H$4:$M$4, 0))
            
            col_letter = openpyxl.utils.get_column_letter(col_idx)
            
            # Formula using INDEX and MATCH
            # Match series code in column B of Data sheet
            # Match year in row 4 of Data sheet (columns H-M)
            formula = f'=INDEX(Data!$H$6:$M$50, MATCH($D{row_idx}, Data!$B$6:$B$50, 0), MATCH({col_letter}$10, Data!$H$4:$M$4, 0))'
            
            task_sheet.cell(row=row_idx, column=col_idx).value = formula

# Save the workbook
wb.save('/root/gdp.xlsx')

# Run recalc.py to verify formulas
result = subprocess.run(['python3', 'recalc.py', '/root/gdp.xlsx'], capture_output=True, text=True)

# Parse the result
try:
    recalc_result = json.loads(result.stdout)
except json.JSONDecodeError:
    recalc_result = {"status": "error", "message": result.stdout}

# Check for errors
has_errors = recalc_result.get('status') == 'errors_found' or recalc_result.get('total_errors', 0) > 0

checkpoint = {
    "status": "success" if not has_errors else "errors_found",
    "formula_ranges_filled": ["H12:M17", "H19:M24"],
    "formula_type": "INDEX/MATCH",
    "data_sheet_referenced": True,
    "recalc_status": recalc_result.get('status', 'unknown'),
    "total_errors": recalc_result.get('total_errors', 0),
    "total_formulas": recalc_result.get('total_formulas', 0)
}

print(json.dumps(checkpoint))
