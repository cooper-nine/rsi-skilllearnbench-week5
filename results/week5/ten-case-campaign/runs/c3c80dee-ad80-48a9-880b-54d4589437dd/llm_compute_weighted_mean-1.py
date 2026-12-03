import openpyxl
import json
import subprocess

# Load the workbook
wb = openpyxl.load_workbook('/root/gdp.xlsx')
task_sheet = wb['Task']

# Step 3: Calculate weighted mean using SUMPRODUCT formula
# Weights = total trade volume (Exports + Imports) for each country/year
# Coefficients are in H28:M33
# Exports are in H12:M17
# Imports are in H19:M24

# The weighted mean formula: SUMPRODUCT(Coefficients, Weights) / SUM(Weights)
# Where Weights = Exports + Imports

# Place the weighted mean formula in cell H43 (next to "Trade Balance Coefficient, Percent, weighted mean")
# Formula: =SUMPRODUCT(H28:M33, (H12:M17+H19:M24)) / SUM(H12:M17+H19:M24)
# This calculates: sum(coefficient * weight) / sum(weight)
# The coefficients are already multiplied by 100 (from step 2), so result is in percent

weighted_mean_formula = '=SUMPRODUCT(H28:M33,(H12:M17+H19:M24))/SUM(H12:M17+H19:M24)'

task_sheet.cell(row=43, column=8).value = weighted_mean_formula
task_sheet.cell(row=43, column=8).number_format = '0.0'

# Save the workbook
wb.save('/root/gdp.xlsx')

# Run recalc.py to verify formulas
result = subprocess.run(['python3', 'recalc.py', '/root/gdp.xlsx'], capture_output=True, text=True)

# Parse the result
try:
    recalc_result = json.loads(result.stdout)
except json.JSONDecodeError:
    recalc_result = {"status": "error", "message": result.stdout}

# Check for errors and get the calculated value
if recalc_result.get('status') == 'errors_found' or recalc_result.get('total_errors', 0) > 0:
    checkpoint = {
        "status": "errors_found",
        "error_details": recalc_result,
        "file_integrity": "verified_with_errors"
    }
else:
    # Reload workbook with data_only=True to get calculated values
    wb_calc = openpyxl.load_workbook('/root/gdp.xlsx', data_only=True)
    task_sheet_calc = wb_calc['Task']
    
    # Extract the weighted mean value from H43
    weighted_mean_value = task_sheet_calc.cell(row=43, column=8).value
    
    # Round to one decimal place if it's a number
    if isinstance(weighted_mean_value, (int, float)):
        weighted_mean_value = round(weighted_mean_value, 1)
    
    checkpoint = {
        "status": "success",
        "weighted_mean_trade_balance_coefficient": weighted_mean_value,
        "weighting_criterion": "total trade volume (exports + imports)",
        "formula_used": "SUMPRODUCT(Coefficients, Weights) / SUM(Weights)",
        "result_cell": "H43",
        "file_path": "/root/gdp.xlsx",
        "file_integrity": "verified",
        "recalc_status": recalc_result.get('status', 'unknown'),
        "total_formulas": recalc_result.get('total_formulas', 0),
        "total_errors": recalc_result.get('total_errors', 0)
    }

print(json.dumps(checkpoint))
