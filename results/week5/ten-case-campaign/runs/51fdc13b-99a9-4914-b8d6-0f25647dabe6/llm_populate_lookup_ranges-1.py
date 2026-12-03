import json
from openpyxl import load_workbook

# Load the workbook
wb = load_workbook('/root/gdp.xlsx')
task_sheet = wb['Task']
data_sheet = wb['Data']

# Define the yellow cell ranges to populate
# H12:L17 (Exports), H19:L24 (Imports), H26:L31 (GDP)
ranges_to_populate = [
    {'start_row': 12, 'end_row': 17, 'start_col': 8, 'end_col': 12},  # H=8, L=12
    {'start_row': 19, 'end_row': 24, 'start_col': 8, 'end_col': 12},
    {'start_row': 26, 'end_row': 31, 'start_col': 8, 'end_col': 12}
]

# In the Data sheet:
# Series codes are in Column B (index 2)
# Years headers are in Row 4, columns H to M (indices 8 to 13)
# Data rows are 21 to 40

# We need to construct a formula for each cell in the Task sheet ranges.
# The formula should look up the value based on:
# 1. The series code in column D of the current row in Task sheet.
# 2. The year in row 10 of the current column in Task sheet.

# Strategy:
# Use INDEX/MATCH with two conditions or a helper column approach.
# Since we cannot add helper columns easily, we can use an array formula logic or SUMPRODUCT/Index/Match combo.
# However, Excel's standard INDEX/MATCH doesn't support 2D lookup directly without array formulas (Ctrl+Shift+Enter).
# A robust way is: INDEX(data_range, MATCH(series_code, code_column, 0), MATCH(year, year_header_row, 0))
# But the data_range must be aligned.
# In 'Data' sheet:
# - Codes are in B21:B40
# - Years are in H4:M4
# - Values are in H21:M40
# So we can use: =INDEX(Data!$H$21:$M$40, MATCH($D12, Data!$B$21:$B$40, 0), MATCH(H$10, Data!$H$4:$M$4, 0))
# Note: H$10 refers to the year in the Task sheet header row (row 10).
# $D12 refers to the series code in the Task sheet column D for the current row.

# Let's verify the Task sheet structure from the labels:
# Row 10 has years: H10=2019, I10=2020, J10=2021, K10=2022, L10=2023
# Column D has series codes: D12, D13, etc.

# Formula construction:
# For a cell at (row, col) in Task sheet:
# Series code cell: $D{row} (absolute column D, relative row)
# Year cell: {col_letter}$10 (relative column, absolute row 10)
# Data range: Data!$H$21:$M$40
# Code lookup range: Data!$B$21:$B$40
# Year lookup range: Data!$H$4:$M$4

# Helper to get column letter
def get_col_letter(col_index):
    letters = ""
    while col_index > 0:
        col_index -= 1
        letters = chr(65 + (col_index % 26)) + letters
        col_index //= 26
    return letters

# Apply formulas
for r in ranges_to_populate:
    for row in range(r['start_row'], r['end_row'] + 1):
        for col in range(r['start_col'], r['end_col'] + 1):
            col_letter = get_col_letter(col)
            
            # Construct the formula
            # INDEX(Data!$H$21:$M$40, MATCH($D{row}, Data!$B$21:$B$40, 0), MATCH({col_letter}$10, Data!$H$4:$M$4, 0))
            formula = f'=INDEX(Data!$H$21:$M$40, MATCH($D{row}, Data!$B$21:$B$40, 0), MATCH({col_letter}$10, Data!$H$4:$M$4, 0))'
            
            task_sheet.cell(row=row, column=col).value = formula

# Save the workbook
wb.save('/root/gdp.xlsx')

# Now run recalc.py to verify zero formula errors
import subprocess
result = subprocess.run(['python', 'recalc.py', '/root/gdp.xlsx'], capture_output=True, text=True)
recalc_output = result.stdout

# Parse the recalc output to check status
try:
    recalc_json = json.loads(recalc_output)
    status = recalc_json.get('status', 'unknown')
    total_errors = recalc_json.get('total_errors', -1)
except json.JSONDecodeError:
    status = 'parse_error'
    total_errors = -1

checkpoint_result = {
    "formula_insertion_status": "completed",
    "ranges_updated": ["H12:L17", "H19:L24", "H26:L31"],
    "recalc_status": status,
    "total_formula_errors": total_errors,
    "file_saved": "/root/gdp.xlsx"
}

print(json.dumps(checkpoint_result))
