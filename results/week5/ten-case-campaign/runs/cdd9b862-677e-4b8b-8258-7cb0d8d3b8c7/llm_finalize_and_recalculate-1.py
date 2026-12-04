import json
import subprocess
from openpyxl import load_workbook

# Load the workbook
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
# Range H35:L40 contains net exports % of GDP
stats_formulas = {
    'J42': '=MIN(H35:L40)',      # Min
    'J43': '=MAX(H35:L40)',      # Max
    'J44': '=MEDIAN(H35:L40)',   # Median
    'J45': '=AVERAGE(H35:L40)',  # Simple Mean
    'J46': '=PERCENTILE.INC(H35:L40,0.25)',  # 25th percentile
    'J47': '=PERCENTILE.INC(H35:L40,0.75)'   # 75th percentile
}

for cell_ref, formula in stats_formulas.items():
    task_sheet[cell_ref].value = formula

# Step 3: Weighted Mean formula (J50)
# Weighted mean = SUMPRODUCT(Net Exports Amounts, GDP) / SUM(GDP)
# Net Exports Amounts = Exports - Imports
# Since we have percentages, we need: SUMPRODUCT((Exp-Imp), 1) / SUM(GDP) * 100
# But actually weighted mean of % = SUM(Net Export $) / SUM(GDP) * 100
# Net Export $ = Exp $ - Imp $
# So: (SUMPRODUCT(Exp range, 1) - SUMPRODUCT(Imp range, 1)) / SUM(GDP range) * 100
# Which simplifies to: (SUM(Exp range) - SUM(Imp range)) / SUM(GDP range) * 100
task_sheet['J50'].value = '=(SUM(H12:L17)-SUM(H19:L24))/SUM(H26:L31)*100'

# Save the workbook
wb.save('/root/gdp.xlsx')

# Run recalc.py to evaluate formulas
result = subprocess.run(['python', 'recalc.py', '/root/gdp.xlsx'], capture_output=True, text=True)
recalc_output = json.loads(result.stdout)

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