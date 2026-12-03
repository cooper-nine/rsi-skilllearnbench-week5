import json
from openpyxl import load_workbook
from openpyxl.styles import NumberFormat
import subprocess

# Load the workbook
wb = load_workbook('/root/gdp.xlsx')
task_sheet = wb['Task']

# The task requires calculating Net Exports as a percentage of GDP for six GCC countries.
# Range H35:L40 corresponds to:
# Rows 35-40: The six countries (UAE, Bahrain, Kuwait, Qatar, Oman, Saudi Arabia)
# Columns H-L: Years 2019-2023

# Based on the previous node and labels:
# Row 35: UAE (Code 466)
# Row 36: Bahrain (Code 419)
# Row 37: Kuwait (Code 443)
# Row 38: Qatar (Code 453)
# Row 39: Oman (Code 449)
# Row 40: Saudi Arabia (Code 456)

# Net Exports = Exports - Imports
# In the 'Task' sheet:
# Exports are in rows 12-17 (H12:L17)
# Imports are in rows 19-24 (H19:L24)
# GDP is in rows 26-31 (H26:L31)

# Mapping for Net Exports calculation (Rows 35-40):
# Row 35 (UAE) -> Exports Row 12, Imports Row 19, GDP Row 26
# Row 36 (Bahrain) -> Exports Row 13, Imports Row 20, GDP Row 27
# Row 37 (Kuwait) -> Exports Row 14, Imports Row 21, GDP Row 28
# Row 38 (Qatar) -> Exports Row 15, Imports Row 22, GDP Row 29
# Row 39 (Oman) -> Exports Row 16, Imports Row 23, GDP Row 30
# Row 40 (Saudi Arabia) -> Exports Row 17, Imports Row 24, GDP Row 31

# Formula: =(Exports - Imports) / GDP * 100
# Example for H35: =(H12-H19)/H26*100

# Define the mapping
country_rows = [35, 36, 37, 38, 39, 40]
exports_rows = [12, 13, 14, 15, 16, 17]
imports_rows = [19, 20, 21, 22, 23, 24]
gdp_rows = [26, 27, 28, 29, 30, 31]

# Columns H to L (indices 8 to 12)
col_start = 8
col_end = 12

formula_count = 0

for i, row in enumerate(country_rows):
    exp_row = exports_rows[i]
    imp_row = imports_rows[i]
    gdp_row = gdp_rows[i]
    
    for col in range(col_start, col_end + 1):
        # Get column letter
        col_letter = task_sheet.cell(row=1, column=col).coordinate[0]
        
        # Construct formula: =(Exp - Imp) / GDP * 100
        # Using relative references for columns, absolute for rows where needed
        # Actually, since we are filling a block, we can use relative references for all
        # But to be safe and clear, let's use the specific row numbers calculated above
        # Formula: =(H12-H19)/H26*100
        
        formula = f'=({col_letter}{exp_row}-{col_letter}{imp_row})/{col_letter}{gdp_row}*100'
        
        cell = task_sheet.cell(row=row, column=col)
        cell.value = formula
        # Format to one decimal place
        cell.number_format = '0.0'
        formula_count += 1

# Now calculate statistics below the range (rows 42-47)
# For each country's column (H to L), calculate:
# Row 42: MIN
# Row 43: MAX
# Row 44: MEDIAN
# Row 45: AVERAGE (Simple Mean)
# Row 46: PERCENTILE.INC (25th)
# Row 47: PERCENTILE.INC (75th)

# Data range for each column is rows 35-40 (e.g., H35:H40)

stats_formulas = {
    42: 'MIN',
    43: 'MAX',
    44: 'MEDIAN',
    45: 'AVERAGE',
    46: 'PERCENTILE.INC',
    47: 'PERCENTILE.INC'
}

stats_checkpoint = {}

for col in range(col_start, col_end + 1):
    col_letter = task_sheet.cell(row=1, column=col).coordinate[0]
    data_range = f'{col_letter}35:{col_letter}40'
    
    for stat_row, func_name in stats_formulas.items():
        if func_name == 'PERCENTILE.INC':
            # Need to specify the percentile value
            if stat_row == 46:
                k = 0.25
            else: # stat_row == 47
                k = 0.75
            formula = f'={func_name}({data_range},{k})'
        else:
            formula = f'={func_name}({data_range})'
        
        cell = task_sheet.cell(row=stat_row, column=col)
        cell.value = formula
        cell.number_format = '0.0'
        
        # Track for checkpoint
        col_key = f"Col_{col_letter}"
        if col_key not in stats_checkpoint:
            stats_checkpoint[col_key] = {}
        stats_checkpoint[col_key][f"Row_{stat_row}_{func_name}"] = formula

# Save the workbook
wb.save('/root/gdp.xlsx')

# Run recalc.py to verify zero formula errors
result = subprocess.run(['python3', 'recalc.py', '/root/gdp.xlsx'], capture_output=True, text=True)
recalc_output = result.stdout

try:
    recalc_data = json.loads(recalc_output)
    status = recalc_data.get('status', 'unknown')
    total_errors = recalc_data.get('total_errors', -1)
except json.JSONDecodeError:
    status = 'failed_to_parse'
    total_errors = -1

checkpoint_result = {
    "net_exports_formulas_inserted": formula_count,
    "net_exports_range": "H35:L40",
    "statistics_formulas": stats_checkpoint,
    "statistics_range": "H42:L47",
    "recalc_status": status,
    "total_errors": total_errors,
    "file_saved": "/root/gdp.xlsx"
}

print(json.dumps(checkpoint_result))
