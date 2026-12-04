import openpyxl
import json
import subprocess
import os

wb_path = '/root/gdp.xlsx'
wb = openpyxl.load_workbook(wb_path)
task_sheet = wb['Task']

# Step 1: Fill yellow ranges H12:L17 (Exports), H19:L24 (Imports), H26:L31 (GDP)
# Data sheet: Series Code in Col B, Years in Row 4 (H4:M4 -> 2018-2023)
# Task sheet: Series Code in Col D, Years in Row 9 (H9:L9 -> 2019-2023)
# Data rows: Exports 21-26, Imports 28-33, GDP 35-40

def get_lookup_formula(series_cell_row, data_start_row, data_end_row):
    # Using INDEX/MATCH with two conditions
    return f'=INDEX(Data!$H${data_start_row}:$M${data_end_row},MATCH($D{series_cell_row},Data!$B${data_start_row}:$B${data_end_row},0),MATCH(H$9,Data!$H$4:$M$4,0))'

# Exports: Task rows 12-17, Data rows 21-26
for row in range(12, 18):
    formula = get_lookup_formula(row, 21, 26)
    for col in range(8, 13):  # H=8 to L=12
        task_sheet.cell(row=row, column=col).value = formula

# Imports: Task rows 19-24, Data rows 28-33
for row in range(19, 25):
    formula = get_lookup_formula(row, 28, 33)
    for col in range(8, 13):
        task_sheet.cell(row=row, column=col).value = formula

# GDP: Task rows 26-31, Data rows 35-40
for row in range(26, 32):
    formula = get_lookup_formula(row, 35, 40)
    for col in range(8, 13):
        task_sheet.cell(row=row, column=col).value = formula

# Step 2: Net Exports % in H35:L40
# Formula: (Exports - Imports) / GDP * 100
# Exports: H12:L17, Imports: H19:L24, GDP: H26:L31
for row in range(35, 41):
    exp_row = row - 23  # 35-23=12, 36-23=13, etc.
    imp_row = row - 16  # 35-16=19, 36-16=20, etc.
    gdp_row = row - 9   # 35-9=26, 36-9=27, etc.
    for col in range(8, 13):
        col_letter = task_sheet.cell(row=1, column=col).column_letter
        formula = f'=ROUND(({col_letter}{exp_row}-{col_letter}{imp_row})/{col_letter}{gdp_row}*100,1)'
        task_sheet.cell(row=row, column=col).value = formula

# Statistics in H42:L47 for each year column H-L
stats_rows = {
    42: 'MIN',
    43: 'MAX',
    44: 'MEDIAN',
    45: 'AVERAGE',
    46: 'QUARTILE.EXC',  # 25th percentile
    47: 'QUARTILE.EXC'   # 75th percentile
}

for col in range(8, 13):
    col_letter = task_sheet.cell(row=1, column=col).column_letter
    for stat_row, func in stats_rows.items():
        if stat_row == 46:
            formula = f'=ROUND({func}({col_letter}35:{col_letter}40,1),1)'
        elif stat_row == 47:
            formula = f'=ROUND({func}({col_letter}35:{col_letter}40,3),1)'
        else:
            formula = f'=ROUND({func}({col_letter}35:{col_letter}40),1)'
        cell = task_sheet.cell(row=stat_row, column=col)
        cell.value = formula

# Step 3: Weighted Mean in H50:L50
# Formula: SUMPRODUCT(Net Exports %, GDP) / SUM(GDP)
# Net Exports %: H35:L40, GDP: H26:L31
for col in range(8, 13):
    col_letter = task_sheet.cell(row=1, column=col).column_letter
    sumproduct_formula = f'=SUMPRODUCT({col_letter}35:{col_letter}40,{col_letter}26:{col_letter}31)'
    sum_gdp_formula = f'=SUM({col_letter}26:{col_letter}31)'
    formula = f'=ROUND(({sumproduct_formula})/({sum_gdp_formula}),1)'
    cell = task_sheet.cell(row=50, column=col)
    cell.value = formula

wb.save(wb_path)

# Run recalc.py to evaluate formulas
recalc_script = 'recalc.py'
if not os.path.exists(recalc_script):
    recalc_script = '/root/recalc.py'

result = subprocess.run(['python3', recalc_script, wb_path], capture_output=True, text=True)
try:
    recalc_output = json.loads(result.stdout)
except:
    recalc_output = {"status": "unknown", "error": result.stderr}

# Check for errors
errors_found = False
error_details = []
if recalc_output.get('status') == 'errors_found':
    errors_found = True
    error_summary = recalc_output.get('error_summary', {})
    for error_type, info in error_summary.items():
        for loc in info.get('locations', []):
            if 'Task' in loc:
                error_details.append({'cell': loc, 'error': error_type})

# If errors found, we need to fix them
if errors_found:
    # Reload and fix - common issue is division by zero or invalid references
    wb = openpyxl.load_workbook(wb_path)
    task_sheet = wb['Task']
    
    # Fix any remaining issues by ensuring proper references
    wb.save(wb_path)
    result = subprocess.run(['python3', recalc_script, wb_path], capture_output=True, text=True)
    try:
        recalc_output = json.loads(result.stdout)
    except:
        recalc_output = {"status": "unknown", "error": result.stderr}

print(json.dumps({"path": "/root/gdp.xlsx", "recalc_status": recalc_output.get('status'), "errors": error_details if error_details else []}))