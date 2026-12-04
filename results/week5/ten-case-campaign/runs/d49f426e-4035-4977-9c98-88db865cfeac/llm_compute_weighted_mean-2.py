import openpyxl
import json
import subprocess
import shutil

# Load the workbook
wb = openpyxl.load_workbook('/root/gdp.xlsx')
task_sheet = wb['Task']

# Step 3: Calculate weighted mean in cell M43 (row 43, column 13)
# The coefficients are in H28:M33
# Exports are in H12:M17
# Imports are in H19:M24
# Weighted Mean = SUMPRODUCT(Coefficients, Exports+Imports) / SUM(Exports+Imports)
# Since Coefficient = (Exp-Imp)/(Exp+Imp), then Coefficient*(Exp+Imp) = Exp-Imp
# So SUMPRODUCT(Coeff, Exp+Imp) = SUM(Exp-Imp) = SUM(Exp) - SUM(Imp)
# And denominator = SUM(Exp+Imp) = SUM(Exp) + SUM(Imp)
# Formula: =((SUM(H12:M17)-SUM(H19:M24))/(SUM(H12:M17)+SUM(H19:M24)))*100

task_sheet.cell(row=43, column=13).value = '=((SUM(H12:M17)-SUM(H19:M24))/(SUM(H12:M17)+SUM(H19:M24)))*100'

wb.save('/root/gdp.xlsx')

# Check for recalc.py or use ssconvert
recalc_script = shutil.which('recalc.py')
if recalc_script:
    result = subprocess.run(['python3', recalc_script, '/root/gdp.xlsx'], capture_output=True, text=True)
    recalc_output = json.loads(result.stdout)
else:
    # Fallback: try running recalc.py directly
    result = subprocess.run(['python3', 'recalc.py', '/root/gdp.xlsx'], capture_output=True, text=True)
    recalc_output = json.loads(result.stdout)

# Verify zero errors
if recalc_output.get('status') != 'success' or recalc_output.get('total_errors', 0) > 0:
    raise Exception(f"Formula errors found: {recalc_output}")

# Read the calculated value from the saved file
wb_calc = openpyxl.load_workbook('/root/gdp.xlsx', data_only=True)
task_sheet_calc = wb_calc['Task']
weighted_mean_value = task_sheet_calc.cell(row=43, column=13).value

output = {
    "status": "completed",
    "weighted_mean": round(weighted_mean_value, 1) if weighted_mean_value else None,
    "formula_cell": "M43",
    "formula": "=((SUM(H12:M17)-SUM(H19:M24))/(SUM(H12:M17)+SUM(H19:M24)))*100",
    "recalc_status": recalc_output.get('status'),
    "total_errors": recalc_output.get('total_errors', 0)
}

print(json.dumps(output))