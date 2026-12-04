import openpyxl
import json

# Load the workbook
wb = openpyxl.load_workbook('/root/gdp.xlsx')
task_sheet = wb['Task']
data_sheet = wb['Data']

# Define ranges based on the task description
# Exports block in Data sheet: rows 21-26 (B21:B26 for series codes, H21:M26 for values)
# Imports block in Data sheet: rows 28-33 (B28:B33 for series codes, H28:M33 for values)
# Year headers in Task sheet row 9 (H9:M9)

# Export range: H12:M17 (6 rows x 6 columns)
# Import range: H19:M24 (6 rows x 6 columns)

# For each cell in the export range (H12:M17)
# Row 12-17 corresponds to countries in Task sheet
# Column H-M corresponds to years 2018-2023
# Formula needs to match series code in column D of Task sheet with column B of Data sheet
# And match year header in row 9 of Task sheet with row 4 of Data sheet

# Export formulas for H12:M17
for row in range(12, 18):  # Rows 12-17
    for col in range(8, 14):  # Columns H=8 to M=13
        # Get the year from row 9 of the same column
        year_col_letter = openpyxl.utils.get_column_letter(col)
        series_col = 'D'  # Series code column in Task sheet
        
        # Build INDEX/MATCH formula for Exports (Data rows 21-26)
        # MATCH series code in Task!D[row] against Data!B21:B26
        # MATCH year header in Task!{year_col}9 against Data!H4:M4
        # INDEX returns value from Data!H21:M26
        
        formula = f'=INDEX(Data!$H$21:$M$26,MATCH(Task!${series_col}${row},Data!$B$21:$B$26,0),MATCH(Task!{year_col_letter}$9,Data!$H$4:$M$4,0))'
        task_sheet.cell(row=row, column=col).value = formula

# Import formulas for H19:M24
for row in range(19, 25):  # Rows 19-24
    for col in range(8, 14):  # Columns H=8 to M=13
        year_col_letter = openpyxl.utils.get_column_letter(col)
        series_col = 'D'
        
        # Build INDEX/MATCH formula for Imports (Data rows 28-33)
        formula = f'=INDEX(Data!$H$28:$M$33,MATCH(Task!${series_col}${row},Data!$B$28:$B$33,0),MATCH(Task!{year_col_letter}$9,Data!$H$4:$M$4,0))'
        task_sheet.cell(row=row, column=col).value = formula

# Save the workbook
wb.save('/root/gdp.xlsx')

# Create checkpoint output
output = {
    "status": "formulas_inserted",
    "export_range": "H12:M17",
    "import_range": "H19:M24",
    "formula_type": "INDEX/MATCH",
    "data_references": {
        "exports_block": "Data!H21:M26",
        "imports_block": "Data!H28:M33",
        "series_code_column": "Data!B",
        "year_header_row": "Data!H4:M4"
    }
}

print(json.dumps(output))