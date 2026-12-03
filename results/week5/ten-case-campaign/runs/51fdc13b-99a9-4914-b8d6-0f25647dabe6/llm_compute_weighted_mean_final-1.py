import json
from openpyxl import load_workbook
from openpyxl.styles import Font
import subprocess

# Load the workbook preserving existing styles
wb = load_workbook('/root/gdp.xlsx')
task_sheet = wb['Task']

# Define font colors per standards
black_font = Font(color="000000")  # Formulas

# Step 3: Calculate weighted mean of net exports as % of GDP for GCC
# Location: E50 (based on original workbook labels: C50="Gulf Cooperation Council (GCC)", E50="Net exports, percent of GDP, weighted mean")
# Formula: SUMPRODUCT(NetExportsRange, GDPRange) / SUM(GDPRange)
# Net Exports % of GDP is in H35:L40
# GDP values are in H26:L31
# We need to weight each country's net export % by its GDP

# The formula should be:
# =SUMPRODUCT(H35:L40, H26:L31) / SUM(H26:L31)
# This calculates the weighted average where weights are GDP values

# Insert the SUMPRODUCT formula in E50
formula = '=SUMPRODUCT(H35:L40,H26:L31)/SUM(H26:L31)'
cell = task_sheet.cell(row=50, column=5)  # E50
cell.value = formula
cell.font = black_font
cell.number_format = '0.0'  # One decimal place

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

# Read the calculated value from the saved file to write to answer.txt
wb_check = load_workbook('/root/gdp.xlsx', data_only=True)
weighted_mean_value = wb_check['Task'].cell(row=50, column=5).value

# Write the final answer to answer.txt
with open('answer.txt', 'w') as f:
    f.write(str(weighted_mean_value))

# Build checkpoint result
checkpoint_result = {
    "file_saved": "/root/gdp.xlsx",
    "weighted_mean_cell": "E50",
    "weighted_mean_formula": "=SUMPRODUCT(H35:L40,H26:L31)/SUM(H26:L31)",
    "weighted_mean_value": weighted_mean_value,
    "answer_file": "answer.txt",
    "recalc_status": status,
    "total_errors": total_errors,
    "verification_status": "success" if status == "success" and total_errors == 0 else "errors_found"
}

print(json.dumps(checkpoint_result))