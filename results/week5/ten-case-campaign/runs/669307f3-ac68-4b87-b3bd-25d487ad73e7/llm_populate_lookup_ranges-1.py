import json
from openpyxl import load_workbook

# Load the workbook
wb = load_workbook('/root/gdp.xlsx')
task_ws = wb['Task']
data_ws = wb['Data']

# Define the ranges to populate (yellow cells)
# Exports: H12:L17 (rows 12-17, cols 8-12)
# Imports: H19:L24 (rows 19-24, cols 8-12)
# GDP: H26:L31 (rows 26-31, cols 8-12)

# Data sheet structure:
# Years are in row 4, columns H-M (8-13)
# Series codes are in column B (2)
# Exports block: rows 21-26
# Imports block: rows 28-33
# GDP block: rows 35-40

# Build formulas for each range
# Formula pattern: =INDEX(Data!$H$<start_row>:$M$<end_row>, MATCH(Task!D<row>, Data!$B$<start_row>:Data!$B$<end_row>, 0), MATCH(Task!H$9, Data!$H$4:Data!$M$4, 0))

# For Exports (rows 12-17, data rows 21-26)
for row in range(12, 18):
    for col in range(8, 13):  # H=8, I=9, J=10, K=11, L=12
        year_col_letter = chr(64 + col)  # H, I, J, K, L
        formula = f'=INDEX(Data!$H$21:$M$26, MATCH(Task!$D{row}, Data!$B$21:Data!$B$26, 0), MATCH(Task!${year_col_letter}$9, Data!$H$4:Data!$M$4, 0))'
        task_ws.cell(row=row, column=col).value = formula

# For Imports (rows 19-24, data rows 28-33)
for row in range(19, 25):
    for col in range(8, 13):
        year_col_letter = chr(64 + col)
        formula = f'=INDEX(Data!$H$28:$M$33, MATCH(Task!$D{row}, Data!$B$28:Data!$B$33, 0), MATCH(Task!${year_col_letter}$9, Data!$H$4:Data!$M$4, 0))'
        task_ws.cell(row=row, column=col).value = formula

# For GDP (rows 26-31, data rows 35-40)
for row in range(26, 32):
    for col in range(8, 13):
        year_col_letter = chr(64 + col)
        formula = f'=INDEX(Data!$H$35:$M$40, MATCH(Task!$D{row}, Data!$B$35:Data!$B$40, 0), MATCH(Task!${year_col_letter}$9, Data!$H$4:Data!$M$4, 0))'
        task_ws.cell(row=row, column=col).value = formula

# Save the workbook
wb.save('/root/gdp.xlsx')

# Output checkpoint
print(json.dumps({"path": "/root/gdp.xlsx"}))