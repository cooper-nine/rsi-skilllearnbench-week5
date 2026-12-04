import json
import subprocess
import shutil
from openpyxl import load_workbook

# Load the workbook preserving formatting
wb = load_workbook('/root/gdp.xlsx')
task_sheet = wb['Task']

# Step 2: Net Exports % of GDP formulas (H35:L40)
# Formula: (Exports - Imports) / GDP * 100
# Exports: H12:L17, Imports: H19:L24, GDP: H26:L31
for row in range(35, 41):  # Rows 35 to 40
    for col in range(8, 13):  # Columns H(8) to L(12)
        cell = task_sheet.cell(row=row, column=col)
        exp_cell = task_sheet.cell(row=row-23, column=col)  # H12:L17
        imp_cell = task_sheet.cell(row=row-16, column=col)  # H19:L24
        gdp_cell = task_sheet.cell(row=row-9, column=col)   # H26:L31
        cell.value = f'=({exp_cell.coordinate}-{imp_cell.coordinate})/{gdp_cell.coordinate}*100'

# Step 2: Statistics formulas (J42:J47)
stats_formulas = {
    'J42': '=MIN(H35:L40)',
    'J43': '=MAX(H35:L40)',
    'J44': '=MEDIAN(H35:L40)',
    'J45': '=AVERAGE(H35:L40)',
    'J46': '=PERCENTILE.INC(H35:L40,0.25)',
    'J47': '=PERCENTILE.INC(H35:L40,0.75)'
}

for cell_ref, formula in stats_formulas.items():
    task_sheet[cell_ref].value = formula

# Step 3: Weighted Mean formula (J50)
# =(SUMPRODUCT(Exports, GDP) - SUMPRODUCT(Imports, GDP)) / SUM(GDP)
task_sheet['J50'].value = '=(SUMPRODUCT(H12:L17,H26:L31)-SUMPRODUCT(H19:L24,H26:L31))/SUM(H26:L31)'

# Save the workbook
wb.save('/root/gdp.xlsx')

# Find recalc.py or use ssconvert
recalc_script = shutil.which('recalc.py')
if not recalc_script:
    recalc_script = 'recalc.py'

# Run recalc.py to evaluate formulas
try:
    result = subprocess.run(['python3', recalc_script, '/root/gdp.xlsx'], capture_output=True, text=True, timeout=60)
    recalc_output = json.loads(result.stdout)
except Exception as e:
    recalc_output = {"status": "error", "message": str(e)}

# Check for errors
if recalc_output.get('status') == 'success' and recalc_output.get('total_errors', 0) == 0:
    checkpoint = {
        "status": "success",
        "recalculation": "completed",
        "errors": 0,
        "final_artifact": "/root/gdp.xlsx"
    }
else:
    checkpoint = {
        "status": "errors_found",
        "recalculation": "completed",
        "error_summary": recalc_output.get('error_summary', {}),
        "final_artifact": "/root/gdp.xlsx"
    }

print(json.dumps(checkpoint))