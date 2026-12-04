import openpyxl
import json

wb = openpyxl.load_workbook('/root/gdp.xlsx')
task_sheet = wb['Task']

# Step 1: Populate data using INDEX/MATCH formulas
# Export range H12:M17 (rows 12-17, cols 8-13)
# Import range H19:M24 (rows 19-24, cols 8-13)
# Data sheet: Series codes in column B, years in row 4 (H4:M4)
# Exports: rows 21-26, Imports: rows 28-33

for row in range(12, 18):  # Rows 12-17 for exports
    series_code_cell = task_sheet.cell(row=row, column=4).value  # Column D
    for col in range(8, 14):  # Columns H-M (8-13)
        year_cell = task_sheet.cell(row=9, column=col).value
        if isinstance(year_cell, str) and year_cell.startswith('='):
            year = 2017 + (col - 7)
        else:
            year = int(year_cell) if year_cell else 2017 + (col - 7)
        
        # INDEX/MATCH formula: match series code in Data!B:B, match year in Data!H4:M4
        # For exports, data is in rows 21-26
        formula = f'=INDEX(Data!$H$21:$M$26,MATCH($D{row},Data!$B$21:$B$26,0),MATCH({year},Data!$H$4:$M$4,0))'
        task_sheet.cell(row=row, column=col).value = formula

for row in range(19, 25):  # Rows 19-24 for imports
    series_code_cell = task_sheet.cell(row=row, column=4).value  # Column D
    for col in range(8, 14):  # Columns H-M (8-13)
        year_cell = task_sheet.cell(row=9, column=col).value
        if isinstance(year_cell, str) and year_cell.startswith('='):
            year = 2017 + (col - 7)
        else:
            year = int(year_cell) if year_cell else 2017 + (col - 7)
        
        # For imports, data is in rows 28-33
        formula = f'=INDEX(Data!$H$28:$M$33,MATCH($D{row},Data!$B$28:$B$33,0),MATCH({year},Data!$H$4:$M$4,0))'
        task_sheet.cell(row=row, column=col).value = formula

# Step 2: Trade Balance Coefficient in H28:M33
# Formula: =((Exports-Imports)/(Exports+Imports))*100
# Exports are in rows 12-17, Imports in rows 19-24
# Coefficient rows 28-33 correspond to countries in same order

for row in range(28, 34):  # Rows 28-33
    export_row = row - 16  # Row 28 -> Export row 12
    import_row = row - 9   # Row 28 -> Import row 19
    for col in range(8, 14):  # Columns H-M
        col_letter = openpyxl.utils.get_column_letter(col)
        formula = f'=(({col_letter}{export_row}-{col_letter}{import_row})/({col_letter}{export_row}+{col_letter}{import_row}))*100'
        task_sheet.cell(row=row, column=col).value = formula

# Statistics below coefficient table (rows 35-40, columns H-M)
# Min, Max, Median, Mean, 25th percentile, 75th percentile
stats_formulas = {
    35: '=ROUND(MIN(H28:M28)*100,1)',  # This is wrong - should be per column
    36: '=ROUND(MAX(H28:M28)*100,1)',
    37: '=ROUND(MEDIAN(H28:M28)*100,1)',
    38: '=ROUND(AVERAGE(H28:M28)*100,1)',
    39: '=ROUND(PERCENTILE.INC(H28:M28,0.25)*100,1)',
    40: '=ROUND(PERCENTILE.INC(H28:M28,0.75)*100,1)',
}

# Actually, statistics should be calculated per year (per column), not per row
# Looking at the structure, each row 35-40 should have formulas for each column H-M
for row in range(35, 41):
    for col in range(8, 14):
        col_letter = openpyxl.utils.get_column_letter(col)
        if row == 35:  # Min
            formula = f'=ROUND(MIN({col_letter}28:{col_letter}33)*100,1)'
        elif row == 36:  # Max
            formula = f'=ROUND(MAX({col_letter}28:{col_letter}33)*100,1)'
        elif row == 37:  # Median
            formula = f'=ROUND(MEDIAN({col_letter}28:{col_letter}33)*100,1)'
        elif row == 38:  # Mean
            formula = f'=ROUND(AVERAGE({col_letter}28:{col_letter}33)*100,1)'
        elif row == 39:  # 25th percentile
            formula = f'=ROUND(PERCENTILE.INC({col_letter}28:{col_letter}33,0.25)*100,1)'
        elif row == 40:  # 75th percentile
            formula = f'=ROUND(PERCENTILE.INC({col_letter}28:{col_letter}33,0.75)*100,1)'
        task_sheet.cell(row=row, column=col).value = formula

# Step 3: Weighted mean in row 43, columns H-M
# Weighted mean = SUMPRODUCT(coefficients, total_trade) / SUM(total_trade)
# Total trade = Exports + Imports
# For each year column, calculate weighted mean across 6 countries

for col in range(8, 14):
    col_letter = openpyxl.utils.get_column_letter(col)
    # Numerator: SUMPRODUCT of coefficients (H28:H33) and total trade (H12:H17 + H19:H24)
    # Split into two SUMPRODUCTs as requested
    # SUMPRODUCT(H28:H33, H12:H17) + SUMPRODUCT(H28:H33, H19:H24) but with sign adjustment
    # Actually: coefficient = ((E-I)/(E+I))*100, weight = E+I
    # Weighted sum = SUM(coefficient * (E+I)) = SUM(((E-I)/(E+I))*100 * (E+I)) = SUM((E-I)*100)
    # But let's follow the instruction: sum of (coefficient * total trade)
    # Numerator: SUMPRODUCT(H28:H33, H12:H17+H19:H24) - need to split
    # Using: SUMPRODUCT(H28:H33,H12:H17) + SUMPRODUCT(H28:H33,H19:H24)
    # Denominator: SUM(H12:H17) + SUM(H19:H24)
    formula = f'=(SUMPRODUCT({col_letter}28:{col_letter}33,{col_letter}12:{col_letter}17)+SUMPRODUCT({col_letter}28:{col_letter}33,{col_letter}19:{col_letter}24))/(SUM({col_letter}12:{col_letter}17)+SUM({col_letter}19:{col_letter}24))'
    task_sheet.cell(row=43, column=col).value = formula

# Save the workbook
output_path = '/tmp/checkpoint-formulas-inserted.xlsx'
wb.save(output_path)

# Print checkpoint JSON
print(json.dumps({"path": output_path}))