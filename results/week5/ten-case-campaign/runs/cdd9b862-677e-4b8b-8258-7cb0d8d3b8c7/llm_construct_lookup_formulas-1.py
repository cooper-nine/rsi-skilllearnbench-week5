import json
from openpyxl import load_workbook

# Load the workbook
wb = load_workbook('/root/gdp.xlsx')
task_sheet = wb['Task']

# Define the three yellow ranges and their corresponding Data sheet row blocks
# Exports block: Data rows 21-26 (H21:M26)
# Imports block: Data rows 28-33 (H28:M33)
# GDP block: Data rows 35-40 (H35:M40)

# Range 1: H12:L17 (Exports) - 6 rows x 5 columns
# Range 2: H19:L24 (Imports) - 6 rows x 5 columns  
# Range 3: H26:L31 (GDP) - 6 rows x 5 columns

# Year headers in Task sheet are in row 10, columns H-L (columns 8-12)
# These correspond to Data sheet columns H-M (columns 8-13) for years 2019-2023

# For each cell in the yellow ranges, we need to construct a formula that:
# 1. Matches Series Code (column D of Task) against column B of Data
# 2. Matches Year (row 10 of Task) against row 4 of Data
# 3. Applies correct row offset for the indicator block

# Helper function to create INDEX/MATCH formula
def create_formula(task_row, task_col, data_start_row, data_end_row):
    # Task sheet: Series code is in column D, Year header is in row 10
    series_code_cell = f"D{task_row}"
    year_cell = f"{chr(task_col + 64)}10"  # Convert column number to letter
    
    # Data sheet: 
    # - Column B has series codes
    # - Row 4 has years
    # - Data range is H{start}:M{end}
    
    # Formula logic:
    # =INDEX(Data!$H${start}:$M${end}, 
    #        MATCH($D{row}, Data!$B${start}:$B${end}, 0),
    #        MATCH({year_cell}, Data!$H$4:$M$4, 0))
    
    formula = f'=INDEX(Data!$H${data_start_row}:$M${data_end_row},MATCH($D{task_row},Data!$B${data_start_row}:$B${data_end_row},0),MATCH({year_cell},Data!$H$4:$M$4,0))'
    return formula

# Fill Exports range H12:L17 (rows 12-17, columns 8-12)
# Data block: rows 21-26
for row in range(12, 18):
    for col in range(8, 13):  # H=8, I=9, J=10, K=11, L=12
        formula = create_formula(row, col, 21, 26)
        task_sheet.cell(row=row, column=col).value = formula

# Fill Imports range H19:L24 (rows 19-24, columns 8-12)
# Data block: rows 28-33
for row in range(19, 25):
    for col in range(8, 13):
        formula = create_formula(row, col, 28, 33)
        task_sheet.cell(row=row, column=col).value = formula

# Fill GDP range H26:L31 (rows 26-31, columns 8-12)
# Data block: rows 35-40
for row in range(26, 32):
    for col in range(8, 13):
        formula = create_formula(row, col, 35, 40)
        task_sheet.cell(row=row, column=col).value = formula

# Save the workbook
wb.save('/root/gdp.xlsx')

# Output checkpoint
print(json.dumps({"status": "formulas_written", "ranges": ["H12:L17", "H19:L24", "H26:L31"]}))
