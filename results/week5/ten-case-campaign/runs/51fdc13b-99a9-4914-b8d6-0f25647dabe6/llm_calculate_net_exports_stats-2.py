import json
from openpyxl import load_workbook
from openpyxl.styles import PatternFill, Font
import subprocess

# Load the workbook
wb = load_workbook('/root/gdp.xlsx')
task_sheet = wb['Task']

# Define colors
blue_font = Font(color="0000FF")  # Hardcoded inputs
black_font = Font(color="000000")  # Formulas
yellow_fill = PatternFill(start_color="FFFF00", end_color="FFFF00", fill_type="solid")

# Step 1: Calculate Net Exports in H35:L40
# Net Exports = Exports (H12:L17) - Imports (H19:L24)
# Rows 35-40 correspond to countries: UAE, Bahrain, Kuwait, Qatar, Oman, Saudi Arabia
# Which map to rows 12, 13, 14, 15, 16, 17 for Exports and 19, 20, 21, 22, 23, 24 for Imports

net_exports_rows = range(35, 41)  # 35 to 40
export_rows = [12, 13, 14, 15, 16, 17]
import_rows = [19, 20, 21, 22, 23, 24]
cols = range(8, 13)  # H=8, I=9, J=10, K=11, L=12

for i, row in enumerate(net_exports_rows):
    exp_row = export_rows[i]
    imp_row = import_rows[i]
    for col in cols:
        col_letter = task_sheet.cell(row=1, column=col).coordinate[0]
        # Formula: =(Exports - Imports)
        formula = f'=({col_letter}{exp_row}-{col_letter}{imp_row})'
        cell = task_sheet.cell(row=row, column=col)
        cell.value = formula
        cell.font = black_font

# Step 2: Calculate Net Exports as % of GDP in H35:L40 (overwriting or adjacent?)
# Wait, re-reading the task: "calculate Net Exports as a percentage of GDP for the six GCC countries in range H35:L40"
# But H35:L40 was just used for Net Exports absolute values in previous steps?
# Let's check the original workbook labels.
# Row 35: B35=C12 (UAE), E35="Net Exports...", F35="Percent of GDP"
# The task says "in range H35:L40".
# Previous step (populated-lookups) filled H12:L17 (Exports), H19:L24 (Imports), H26:L31 (GDP).
# This node asks to calculate Net Exports % of GDP in H35:L40.
# So H35:L40 should contain the percentage, not the absolute net exports.
# Formula: (Net Exports / GDP) * 100
# Net Exports = Exports - Imports
# GDP is in H26:L31 (rows 26-31 correspond to same countries as 35-40)
# GDP rows: 26, 27, 28, 29, 30, 31

gdp_rows = [26, 27, 28, 29, 30, 31]

for i, row in enumerate(net_exports_rows):
    exp_row = export_rows[i]
    imp_row = import_rows[i]
    gdp_row = gdp_rows[i]
    for col in cols:
        col_letter = task_sheet.cell(row=1, column=col).coordinate[0]
        # Formula: ((Exports - Imports) / GDP) * 100
        formula = f'=(({col_letter}{exp_row}-{col_letter}{imp_row})/{col_letter}{gdp_row})*100'
        cell = task_sheet.cell(row=row, column=col)
        cell.value = formula
        cell.font = black_font
        cell.number_format = '0.0'  # One decimal place

# Step 3: Calculate statistics below H35:L40
# Rows 42-47 for min, max, median, mean, 25th percentile, 75th percentile
# For each country column (H, I, J, K, L)

stats_rows = {
    42: 'MIN',
    43: 'MAX',
    44: 'MEDIAN',
    45: 'AVERAGE',
    46: 'PERCENTILE.INC',
    47: 'PERCENTILE.INC'
}

for col in cols:
    col_letter = task_sheet.cell(row=1, column=col).coordinate[0]
    data_range = f'{col_letter}35:{col_letter}40'
    
    for row, func in stats_rows.items():
        if func == 'PERCENTILE.INC':
            if row == 46:
                formula = f'=PERCENTILE.INC({data_range}, 0.25)'
            else:  # row == 47
                formula = f'=PERCENTILE.INC({data_range}, 0.75)'
        else:
            formula = f'={func}({data_range})'
        
        cell = task_sheet.cell(row=row, column=col)
        cell.value = formula
        cell.font = black_font
        cell.number_format = '0.0'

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

# Build checkpoint with statistical formulas info
stat_formulas = {}
for col in cols:
    col_letter = task_sheet.cell(row=1, column=col).coordinate[0]
    data_range = f'{col_letter}35:{col_letter}40'
    stat_formulas[col_letter] = {
        "min": f"=MIN({data_range})",
        "max": f"=MAX({data_range})",
        "median": f"=MEDIAN({data_range})",
        "mean": f"=AVERAGE({data_range})",
        "p25": f"=PERCENTILE.INC({data_range}, 0.25)",
        "p75": f"=PERCENTILE.INC({data_range}, 0.75)"
    }

checkpoint_result = {
    "file_saved": "/root/gdp.xlsx",
    "net_exports_pct_range": "H35:L40",
    "statistics_range": "H42:L47",
    "statistical_formulas": stat_formulas,
    "recalc_status": status,
    "total_errors": total_errors
}

print(json.dumps(checkpoint_result))