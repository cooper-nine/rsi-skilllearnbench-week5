import json
from openpyxl import load_workbook

wb = load_workbook('/root/gdp.xlsx')
task_sheet = wb['Task']

# Net Exports % GDP formulas in H35:L40 (rows 35-40, columns 8-12)
# Exports are in H12:L17, Imports in H19:L24, GDP in H26:L31
# Formula: ((Exports - Imports) / GDP) * 100

for row in range(35, 41):  # rows 35-40
    data_row = row - 23  # maps 35->12, 36->13, etc. for exports/imports
    gdp_row = row - 9    # maps 35->26, 36->27, etc. for GDP
    for col in range(8, 13):  # H=8 to L=12
        cell_letter = chr(col + 64)
        exports_cell = f"{cell_letter}{data_row}"
        imports_cell = f"{cell_letter}{data_row + 7}"  # 12+7=19, 13+7=20, etc.
        gdp_cell = f"{cell_letter}{gdp_row}"
        formula = f'=(({exports_cell}-{imports_cell})/{gdp_cell})*100'
        task_sheet.cell(row=row, column=col).value = formula

# Statistics below the table (rows 42-47, column J which is column 10)
# Range of net export values: H35:L40
net_export_range = 'H35:L40'

# Row 42: Min
task_sheet['J42'] = f'=MIN({net_export_range})'
# Row 43: Max
task_sheet['J43'] = f'=MAX({net_export_range})'
# Row 44: Median
task_sheet['J44'] = f'=MEDIAN({net_export_range})'
# Row 45: Simple Mean (Average)
task_sheet['J45'] = f'=AVERAGE({net_export_range})'
# Row 46: 25th Percentile
task_sheet['J46'] = f'=PERCENTILE.INC({net_export_range},0.25)'
# Row 47: 75th Percentile
task_sheet['J47'] = f'=PERCENTILE.INC({net_export_range},0.75)'

wb.save('/root/gdp.xlsx')

print(json.dumps({"status": "stats_formulas_written", "net_exports_range": "H35:L40", "stats_cells": ["J42", "J43", "J44", "J45", "J46", "J47"]}))