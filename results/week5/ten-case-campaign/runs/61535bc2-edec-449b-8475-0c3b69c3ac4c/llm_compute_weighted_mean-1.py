import openpyxl
import json

wb = openpyxl.load_workbook('/root/gdp.xlsx')
task_sheet = wb['Task']

# Weighted Mean in H50:L50
# Formula: SUMPRODUCT(Net Exports %, GDP) / SUM(GDP)
# Net Exports %: H35:L40, GDP: H26:L31

for col in range(8, 13):  # H=8 to L=12
    col_letter = task_sheet.cell(row=1, column=col).column_letter
    
    # SUMPRODUCT of (Net Exports % * GDP)
    # Net Exports % range: {col}35:{col}40
    # GDP range: {col}26:{col}31
    sumproduct_formula = f'=SUMPRODUCT({col_letter}35:{col_letter}40,{col_letter}26:{col_letter}31)'
    
    # SUM of GDP
    sum_gdp_formula = f'=SUM({col_letter}26:{col_letter}31)'
    
    # Weighted mean formula
    formula = f'=({sumproduct_formula})/({sum_gdp_formula})'
    
    cell = task_sheet.cell(row=50, column=col)
    cell.value = formula
    cell.number_format = '0.0'

wb.save('/root/gdp.xlsx')

print(json.dumps({"path": "/root/gdp.xlsx"}))