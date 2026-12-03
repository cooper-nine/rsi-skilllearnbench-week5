import json
from openpyxl import load_workbook
import subprocess

# Load the workbook
wb = load_workbook('/root/gdp.xlsx')
task_sheet = wb['Task']
data_sheet = wb['Data']

# Define the yellow cell ranges to populate
# Range 1: H12:L17 (Rows 12-17, Cols H-L)
# Range 2: H19:L24 (Rows 19-24, Cols H-L)
# Range 3: H26:L31 (Rows 26-31, Cols H-L)
# Columns H=8, I=9, J=10, K=11, L=12

# In 'Data' sheet:
# Series codes are in Column B (index 2), rows 21-40.
# Year headers are in Row 4, columns H-M (indices 8-13).
# Data values are in rows 21-40, columns H-M.

# We need to construct a formula for each cell in the target ranges.
# The formula should lookup the value based on:
# 1. Series Code: Found in Column D of the 'Task' sheet for that row.
# 2. Year: Found in Row 10 of the 'Task' sheet for that column.

# However, the 'Data' sheet has Series Codes in Column B.
# Let's verify the mapping.
# Task Sheet D12 = "466BXGS_BP6.A"
# Data Sheet B26 = "466BXGS_BP6.A" (Row 26 corresponds to UAE Exports)
# So we need to match Task!D[row] with Data!B[21:41].

# The year in Task Sheet Row 10 (e.g., H10="2019") matches the header in Data Sheet Row 4 (e.g., I4="2019").
# Note: Task H10 is 2019, Data H4 is 2018. Task I10 is 2020, Data I4 is 2019.
# Wait, let's check the labels provided.
# Task: H10="2019", I10="2020", J10="2021", K10="2022", L10="2023"
# Data: H4="2018", I4="2019", J4="2020", K4="2021", L4="2022", M4="2023"
# So Task H10 (2019) corresponds to Data I4 (2019).
# Task I10 (2020) corresponds to Data J4 (2020).
# Generally, Task Col X (where X is H..L) corresponds to Data Col Y where Y is the column with the same year header.
# Since the years in Task Row 10 are a subset of Data Row 4, we can use MATCH to find the column index dynamically.

# Formula Strategy:
# Use INDEX/MATCH or XLOOKUP.
# We need to find the row in 'Data' where Column B matches the Series Code in Task!D[row].
# Then find the column in 'Data' where Row 4 matches the Year in Task!10[col].
# Then return the value at that intersection.

# Excel Formula Construction:
# Let's say we are in Task!H12.
# Series Code is in Task!D12.
# Year is in Task!H10.
# Formula:
# =INDEX(Data!$H$21:$M$40, 
#        MATCH($D12, Data!$B$21:$B$40, 0), 
#        MATCH(H$10, Data!$H$4:$M$4, 0))
#
# Explanation:
# - Data!$H$21:$M$40 is the data range (rows 21-40, cols H-M).
# - MATCH($D12, Data!$B$21:$B$40, 0) finds the row offset within the data range.
# - MATCH(H$10, Data!$H$4:$M$4, 0) finds the column offset within the data range.
#   - H$10 is the year in the Task sheet.
#   - Data!$H$4:$M$4 are the year headers in the Data sheet.
#   - This will correctly align 2019 in Task!H10 to 2019 in Data!I4 (which is the 2nd column in H:M range).

# Ranges to fill:
ranges = [
    (12, 17), # Rows 12 to 17
    (19, 24), # Rows 19 to 24
    (26, 31)  # Rows 26 to 31
]

# Columns H to L (indices 8 to 12)
col_start = 8
col_end = 12

formula_count = 0

for start_row, end_row in ranges:
    for row in range(start_row, end_row + 1):
        for col in range(col_start, col_end + 1):
            # Construct the formula
            # Task Sheet Column D holds the series code
            # Task Sheet Row 10 holds the year
            # Absolute references for Data sheet ranges
            # Relative/Mixed references for Task sheet lookups
            
            # Column letter for the current column (for the year reference)
            # We use mixed reference: Column relative, Row absolute for year (H$10)
            # For series code: Column absolute, Row relative ($D12)
            
            col_letter = task_sheet.cell(row=1, column=col).coordinate[0] # Get letter like 'H'
            
            # Formula:
            # =INDEX(Data!$H$21:$M$40, MATCH($D{row}, Data!$B$21:$B$40, 0), MATCH({col_letter}$10, Data!$H$4:$M$4, 0))
            
            formula = f'=INDEX(Data!$H$21:$M$40, MATCH($D{row}, Data!$B$21:$B$40, 0), MATCH({col_letter}$10, Data!$H$4:$M$4, 0))'
            
            task_sheet.cell(row=row, column=col).value = formula
            formula_count += 1

# Save the workbook
wb.save('/root/gdp.xlsx')

# Run recalc.py to verify zero formula errors
result = subprocess.run(['python3', 'recalc.py', '/root/gdp.xlsx'], capture_output=True, text=True)
recalc_output = result.stdout

try:
    recalc_data = json.loads(recalc_output)
    status = recalc_data.get('status', 'unknown')
    total_errors = recalc_data.get('total_errors', -1)
except json.JSONDecodeError:
    status = 'failed_to_parse'
    total_errors = -1

checkpoint_result = {
    "formulas_inserted": formula_count,
    "ranges_populated": ["H12:L17", "H19:L24", "H26:L31"],
    "recalc_status": status,
    "total_errors": total_errors,
    "file_saved": "/root/gdp.xlsx"
}

print(json.dumps(checkpoint_result))
