import json
import openpyxl
from openpyxl.utils import get_column_letter
from openpyxl.styles import NumberFormat
import subprocess

# Load the workbook from the previous checkpoint output
input_path = '/tmp/gdp_filled.xlsx'
wb = openpyxl.load_workbook(input_path)
task_sheet = wb['Task']

# Define the range for net exports calculations: H35:L40
# Row 35-40 corresponds to the 6 GCC countries
# Columns H-L correspond to years 2019-2023

# First, we need to add formulas for Net Exports in columns H-L for rows 35-40
# Net Exports = Exports - Imports
# From the Task sheet structure:
# Exports are in rows 12-17 (H12:L17)
# Imports are in rows 19-24 (H19:L24)
# For row 35 (UAE), Exports is H12, Imports is H19
# For row 36 (Bahrain), Exports is H13, Imports is H20
# etc.

# The mapping is:
# Row 35 -> Exports row 12, Imports row 19 (offset = 35-12 = 23, 35-19 = 16)
# Row 36 -> Exports row 13, Imports row 20
# Row 37 -> Exports row 14, Imports row 21
# Row 38 -> Exports row 15, Imports row 22
# Row 39 -> Exports row 16, Imports row 23
# Row 40 -> Exports row 17, Imports row 24

# Actually, looking at the structure more carefully:
# Rows 12-17: Exports for 6 countries (UAE, Bahrain, Kuwait, Qatar, Oman, Saudi Arabia)
# Rows 19-24: Imports for 6 countries (same order)
# Rows 26-31: GDP for 6 countries (same order)
# Rows 35-40: Net Exports % of GDP for 6 countries (same order based on B35=B12, etc.)

# So for each country row in 35-40:
# Country index 0 (row 35): Exports=12, Imports=19, GDP=26
# Country index 1 (row 36): Exports=13, Imports=20, GDP=27
# etc.

# Formula for Net Exports % of GDP = (Exports - Imports) / GDP * 100
# For cell H35: =(H12-H19)/H26*100

for row in range(35, 41):
    # Calculate the corresponding exports, imports, and GDP rows
    exports_row = row - 23  # 35-23=12, 36-23=13, etc.
    imports_row = row - 16  # 35-16=19, 36-16=20, etc.
    gdp_row = row - 9       # 35-9=26, 36-9=27, etc.
    
    for col in range(8, 13):  # H=8, I=9, J=10, K=11, L=12
        col_letter = get_column_letter(col)
        
        # Formula: (Exports - Imports) / GDP * 100
        formula = f"=({col_letter}{exports_row}-{col_letter}{imports_row})/{col_letter}{gdp_row}*100"
        task_sheet[f"{col_letter}{row}"] = formula

# Now add statistics formulas below the block (rows 42-47)
# The data range is H35:L40 (6 rows x 5 columns = 30 values)
data_range = "H35:L40"

# Row 42: Minimum
task_sheet['H42'] = f"=MIN({data_range})"
# Row 43: Maximum
task_sheet['H43'] = f"=MAX({data_range})"
# Row 44: Median
task_sheet['H44'] = f"=MEDIAN({data_range})"
# Row 45: Simple Mean (Average)
task_sheet['H45'] = f"=AVERAGE({data_range})"
# Row 46: 25th Percentile
task_sheet['H46'] = f"=PERCENTILE.INC({data_range}, 0.25)"
# Row 47: 75th Percentile
task_sheet['H47'] = f"=PERCENTILE.INC({data_range}, 0.75)"

# Apply number formatting with one decimal place to all calculated cells
# Range H35:L40 (net exports percentages)
for row in range(35, 41):
    for col in range(8, 13):
        col_letter = get_column_letter(col)
        task_sheet[f"{col_letter}{row}"].number_format = '0.0'

# Statistics cells H42:H47
for row in range(42, 48):
    task_sheet[f"H{row}"].number_format = '0.0'

# Save the workbook
output_path = '/tmp/gdp_stats_calculated.xlsx'
wb.save(output_path)

# Recalculate formulas using recalc.py
try:
    result = subprocess.run(['python3', 'recalc.py', output_path], capture_output=True, text=True, timeout=60)
    recalc_output = json.loads(result.stdout) if result.stdout else {}
except Exception as e:
    recalc_output = {"error": str(e)}

# Output checkpoint
checkpoint = {
    "output_file": output_path,
    "formula_ranges_added": ["H35:L40", "H42:H47"],
    "recalc_status": recalc_output.get("status", "unknown")
}

print(json.dumps(checkpoint))
