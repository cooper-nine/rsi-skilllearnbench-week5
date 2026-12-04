import openpyxl
import json

wb = openpyxl.load_workbook('/root/gdp.xlsx')
task_sheet = wb['Task']

# Net Exports % GDP in H35:L40
# Formula: ((Exports - Imports) / GDP) * 100
# Exports: H12:L17, Imports: H19:L24, GDP: H26:L31

for row in range(35, 41):
    country_offset = row - 35  # 0 to 5
    exports_row = 12 + country_offset
    imports_row = 19 + country_offset
    gdp_row = 26 + country_offset
    
    for col in range(8, 13):  # H=8 to L=12
        exp_cell = task_sheet.cell(row=exports_row, column=col).coordinate
        imp_cell = task_sheet.cell(row=imports_row, column=col).coordinate
        gdp_cell = task_sheet.cell(row=gdp_row, column=col).coordinate
        
        formula = f'=(({exp_cell}-{imp_cell})/{gdp_cell})*100'
        cell = task_sheet.cell(row=row, column=col)
        cell.value = formula
        cell.number_format = '0.0'

# Statistics below H35:L40 (rows 42-47)
# Min, Max, Median, Mean, 25th %, 75th %
stats_rows = {
    42: ('MIN', 'min'),
    43: ('MAX', 'max'),
    44: ('MEDIAN', 'median'),
    45: ('AVERAGE', 'mean'),
    46: ('PERCENTILE.INC', 'p25'),
    47: ('PERCENTILE.INC', 'p75')
}

for stat_row, (func_name, _) in stats_rows.items():
    for col in range(8, 13):  # H=8 to L=12
        if func_name == 'PERCENTILE.INC':
            k = 0.25 if stat_row == 46 else 0.75
            formula = f'={func_name}(H35:L35,{k})'
            # Adjust range per column
            col_letter = task_sheet.cell(row=1, column=col).column_letter
            formula = f'={func_name}({col_letter}35:{col_letter}40,{k})'
        else:
            col_letter = task_sheet.cell(row=1, column=col).column_letter
            formula = f'={func_name}({col_letter}35:{col_letter}40)'
        
        cell = task_sheet.cell(row=stat_row, column=col)
        cell.value = formula
        cell.number_format = '0.0'

wb.save('/root/gdp.xlsx')

print(json.dumps({"path": "/root/gdp.xlsx"}))