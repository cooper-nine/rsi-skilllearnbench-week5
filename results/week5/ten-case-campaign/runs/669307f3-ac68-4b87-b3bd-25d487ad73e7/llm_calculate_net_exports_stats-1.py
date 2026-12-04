import json
from openpyxl import load_workbook

wb = load_workbook('/root/gdp.xlsx')
task_ws = wb['Task']

# Net Exports % of GDP for 6 countries, 5 years (2019-2023)
# Range H35:L40
# Formula: ((Exports - Imports) / GDP) * 100
# Exports: rows 12-17, cols H-L (8-12)
# Imports: rows 19-24, cols H-L (8-12)
# GDP: rows 26-31, cols H-L (8-12)

for row in range(35, 41):  # rows 35-40
    for col in range(8, 13):  # cols H-L (8-12)
        year_col_letter = chr(64 + col)
        # Exports row offset: row - 23 (35->12, 36->13, etc.)
        exp_row = row - 23
        imp_row = row - 16  # 35->19
        gdp_row = row - 9   # 35->26
        formula = f'=ROUND(((Task!${year_col_letter}${exp_row}-Task!${year_col_letter}${imp_row})/Task!${year_col_letter}${gdp_row})*100,1)'
        task_ws.cell(row=row, column=col).value = formula

# Statistics below the block (rows 42-47, columns H-L)
# Min, Max, Median, Mean, 25th %, 75th %
# Data range: H35:L40

# Row 42: Min
for col in range(8, 13):
    year_col_letter = chr(64 + col)
    formula = f'=ROUND(MIN(Task!${year_col_letter}$35:Task!${year_col_letter}$40),1)'
    task_ws.cell(row=42, column=col).value = formula

# Row 43: Max
for col in range(8, 13):
    year_col_letter = chr(64 + col)
    formula = f'=ROUND(MAX(Task!${year_col_letter}$35:Task!${year_col_letter}$40),1)'
    task_ws.cell(row=43, column=col).value = formula

# Row 44: Median
for col in range(8, 13):
    year_col_letter = chr(64 + col)
    formula = f'=ROUND(MEDIAN(Task!${year_col_letter}$35:Task!${year_col_letter}$40),1)'
    task_ws.cell(row=44, column=col).value = formula

# Row 45: Simple Mean (AVERAGE)
for col in range(8, 13):
    year_col_letter = chr(64 + col)
    formula = f'=ROUND(AVERAGE(Task!${year_col_letter}$35:Task!${year_col_letter}$40),1)'
    task_ws.cell(row=45, column=col).value = formula

# Row 46: 25th Percentile
for col in range(8, 13):
    year_col_letter = chr(64 + col)
    formula = f'=ROUND(PERCENTILE.INC(Task!${year_col_letter}$35:Task!${year_col_letter}$40,0.25),1)'
    task_ws.cell(row=46, column=col).value = formula

# Row 47: 75th Percentile
for col in range(8, 13):
    year_col_letter = chr(64 + col)
    formula = f'=ROUND(PERCENTILE.INC(Task!${year_col_letter}$35:Task!${year_col_letter}$40,0.75),1)'
    task_ws.cell(row=47, column=col).value = formula

wb.save('/root/gdp.xlsx')

print(json.dumps({"path": "/root/gdp.xlsx"}))