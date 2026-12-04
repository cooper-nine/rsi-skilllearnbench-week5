import json
import openpyxl
from openpyxl.utils import get_column_letter
from openpyxl.styles import PatternFill, Font, Alignment, NumberFormat
import subprocess

# Load the workbook from previous checkpoint
wb = openpyxl.load_workbook('/tmp/gdp_filled.xlsx')
task_sheet = wb['Task']

# Define the range for net exports calculations (H35:L40)
# Row 35-40: 6 GCC countries
# Columns H-L: Years 2019-2023

# First, we need to add formulas for Net Exports in rows 35-40, columns H-L
# Net Exports = Exports - Imports
# Exports are in H12:L17, Imports are in H19:L24
# So for row 35 (UAE), column H: =H12-H19
# For row 36 (Bahrain), column H: =H13-H20
# etc.

# Apply Net Exports formulas (Exports - Imports)
for row in range(35, 41):  # Rows 35-40
    exports_row = row - 23  # 35-23=12, 36-23=13, etc.
    imports_row = row - 16  # 35-16=19, 36-16=20, etc.
    for col in range(8, 13):  # H=8, I=9, J=10, K=11, L=12
        col_letter = get_column_letter(col)
        exports_cell = f"{col_letter}{exports_row}"
        imports_cell = f"{col_letter}{imports_row}"
        task_sheet[f"{col_letter}{row}"] = f"={exports_cell}-{imports_cell}"

# Now calculate Net Exports as % of GDP for the same range H35:L40
# But wait - the task says "Insert formulas in the 'Task' sheet yellow range H35:L40 to calculate net exports as a percentage of GDP"
# Looking at the original labels, rows 35-40 already have structure for "Net Exports, Good and Services" with "Percent of GDP" in column F
# So H35:L40 should contain: (Net Exports / GDP) * 100
# Net Exports = Exports - Imports (which we calculated above but need to reference differently)
# Actually, re-reading: we need to put the percentage formula directly in H35:L40

# Let me reconsider: The yellow range H35:L40 should have formulas for Net Exports % of GDP
# Net Exports = Exports (H12:L17) - Imports (H19:L24)
# GDP is in H26:L31
# Formula: ((Exports - Imports) / GDP) * 100

# For UAE (row 35): Exports row 12, Imports row 19, GDP row 26
# For Bahrain (row 36): Exports row 13, Imports row 20, GDP row 27
# etc.

# Clear and rewrite H35:L40 with correct percentage formulas
for row in range(35, 41):  # Rows 35-40
    exports_row = row - 23  # 35-23=12, 36-23=13, ..., 40-23=17
    imports_row = row - 16  # 35-16=19, 36-16=20, ..., 40-16=24
    gdp_row = row - 9       # 35-9=26, 36-9=27, ..., 40-9=31
    for col in range(8, 13):  # H=8, I=9, J=10, K=11, L=12
        col_letter = get_column_letter(col)
        exports_cell = f"{col_letter}{exports_row}"
        imports_cell = f"{col_letter}{imports_row}"
        gdp_cell = f"{col_letter}{gdp_row}"
        # Formula: (Exports - Imports) / GDP * 100
        task_sheet[f"{col_letter}{row}"] = f"=({exports_cell}-{imports_cell})/{gdp_cell}*100"

# Now add statistics below the block (rows 42-47)
# H42:L42: MIN
# H43:L43: MAX
# H44:L44: MEDIAN
# H45:L45: AVERAGE (simple mean)
# H46:L46: PERCENTILE 25th
# H47:L47: PERCENTILE 75th

# For each column (H through L), calculate stats on the range H35:H40, I35:I40, etc.
stats_formulas = {
    42: "MIN",
    43: "MAX",
    44: "MEDIAN",
    45: "AVERAGE",
    46: "PERCENTILE.INC",
    47: "PERCENTILE.INC"
}

for col in range(8, 13):  # H=8, I=9, J=10, K=11, L=12
    col_letter = get_column_letter(col)
    data_range = f"{col_letter}35:{col_letter}40"
    
    # MIN
    task_sheet[f"{col_letter}42"] = f"=MIN({data_range})"
    # MAX
    task_sheet[f"{col_letter}43"] = f"=MAX({data_range})"
    # MEDIAN
    task_sheet[f"{col_letter}44"] = f"=MEDIAN({data_range})"
    # AVERAGE
    task_sheet[f"{col_letter}45"] = f"=AVERAGE({data_range})"
    # 25th percentile (0.25)
    task_sheet[f"{col_letter}46"] = f"=PERCENTILE.INC({data_range},0.25)"
    # 75th percentile (0.75)
    task_sheet[f"{col_letter}47"] = f"=PERCENTILE.INC({data_range},0.75)"

# Apply number formatting (one decimal place) to H35:L47
num_format = NumberFormat('0.0')
for row in range(35, 48):  # 35-47
    for col in range(8, 13):  # H-L
        col_letter = get_column_letter(col)
        cell = task_sheet[f"{col_letter}{row}"]
        cell.number_format = '0.0'

# Also ensure the yellow background is preserved/applied to H35:L40
yellow_fill = PatternFill(start_color='FFFF00', end_color='FFFF00', fill_type='solid')
for row in range(35, 41):
    for col in range(8, 13):
        col_letter = get_column_letter(col)
        task_sheet[f"{col_letter}{row}"].fill = yellow_fill

# Save the workbook
output_path = '/tmp/gdp_stats.xlsx'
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
    "formula_ranges_added": ["H35:L40", "H42:L47"],
    "recalc_status": recalc_output.get("status", "unknown")
}

print(json.dumps(checkpoint))
