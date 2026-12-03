import openpyxl
import json
import subprocess
import os

# Load the workbook
wb = openpyxl.load_workbook('/root/gdp.xlsx')
task_sheet = wb['Task']

# Define the range for Trade Balance Coefficient calculations: H28:M33
# Rows 28-33, Columns H-M (8-13)
# Exports are in rows 12-17 (H12:M17)
# Imports are in rows 19-24 (H19:M24)
# Row mapping: 28->12, 29->13, 30->14, 31->15, 32->16, 33->17
#              28->19, 29->20, 30->21, 31->22, 32->23, 33->24

year_cols = list(range(8, 14))  # H=8 to M=13

# Fill formulas for Trade Balance Coefficient in H28:M33
for row_idx in range(28, 34):
    export_row = row_idx - 16  # 28-16=12, 29-16=13, etc.
    import_row = row_idx - 9   # 28-9=19, 29-9=20, etc.
    
    for col_idx in year_cols:
        col_letter = openpyxl.utils.get_column_letter(col_idx)
        
        # Formula: ((Exports - Imports) / (Exports + Imports)) * 100
        # Using cell references from the populated lookup ranges
        export_cell = f"{col_letter}{export_row}"
        import_cell = f"{col_letter}{import_row}"
        
        # Add IFERROR to handle division by zero
        formula = f'=IFERROR((({export_cell}-{import_cell})/({export_cell}+{import_cell}))*100, 0)'
        
        task_sheet.cell(row=row_idx, column=col_idx).value = formula
        
        # Format to one decimal place
        cell = task_sheet.cell(row=row_idx, column=col_idx)
        cell.number_format = '0.0'

# Now calculate statistics below the coefficients (rows 35-40)
# The coefficients are in H28:M33 (6 rows x 6 columns = 36 values)
# We need Min, Max, Median, Mean, 25th percentile, 75th percentile

# Row mapping for statistics:
# Row 35: Min
# Row 36: Max
# Row 37: Median
# Row 38: Simple Mean (Average)
# Row 39: 25th Percentile
# Row 40: 75th Percentile

stat_formulas = {
    35: '=MIN(H28:M33)',
    36: '=MAX(H28:M33)',
    37: '=MEDIAN(H28:M33)',
    38: '=AVERAGE(H28:M33)',
    39: '=PERCENTILE.INC(H28:M33, 0.25)',
    40: '=PERCENTILE.INC(H28:M33, 0.75)'
}

for row_idx, formula in stat_formulas.items():
    # Place the formula in column H (column 8) for each statistic row
    task_sheet.cell(row=row_idx, column=8).value = formula
    task_sheet.cell(row=row_idx, column=8).number_format = '0.0'

# Save the workbook
wb.save('/root/gdp.xlsx')

# Run recalc.py to verify formulas
result = subprocess.run(['python3', 'recalc.py', '/root/gdp.xlsx'], capture_output=True, text=True)

# Parse the result
try:
    recalc_result = json.loads(result.stdout)
except json.JSONDecodeError:
    recalc_result = {"status": "error", "message": result.stdout}

# Check for errors
if recalc_result.get('status') == 'errors_found' or recalc_result.get('total_errors', 0) > 0:
    print(json.dumps({"status": "errors_found", "error_details": recalc_result}))
else:
    # Reload workbook with data_only=True to get calculated values
    wb_calc = openpyxl.load_workbook('/root/gdp.xlsx', data_only=True)
    task_sheet_calc = wb_calc['Task']
    
    # Extract statistical values from rows 35-40, column H
    stats = {
        "min": task_sheet_calc.cell(row=35, column=8).value,
        "max": task_sheet_calc.cell(row=36, column=8).value,
        "median": task_sheet_calc.cell(row=37, column=8).value,
        "simple_mean": task_sheet_calc.cell(row=38, column=8).value,
        "percentile_25": task_sheet_calc.cell(row=39, column=8).value,
        "percentile_75": task_sheet_calc.cell(row=40, column=8).value
    }
    
    # Also extract the coefficient values from H28:M33
    coefficients = []
    for row_idx in range(28, 34):
        for col_idx in year_cols:
            val = task_sheet_calc.cell(row=row_idx, column=col_idx).value
            if val is not None:
                coefficients.append(round(val, 1) if isinstance(val, (int, float)) else val)
    
    checkpoint = {
        "status": "success",
        "statistics": stats,
        "coefficient_count": len(coefficients),
        "recalc_status": recalc_result.get('status', 'unknown'),
        "total_formulas": recalc_result.get('total_formulas', 0)
    }
    
    print(json.dumps(checkpoint))
