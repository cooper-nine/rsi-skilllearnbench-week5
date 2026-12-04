import json
import openpyxl
from openpyxl.utils import get_column_letter
import subprocess
import os

# Load the workbook
wb = openpyxl.load_workbook('/root/gdp.xlsx')
data_sheet = wb['Data']
task_sheet = wb['Task']

# Based on inspection:
# Data sheet: Series_code is in column B (col 2), Year headers start at row 4, columns H onwards (2018, 2019, etc.)
# Task sheet: Years are in row 10 (H10=2019, I10=2020, J10=2021, K10=2022, L10=2023)
# Series codes are in column D of Task sheet

# Data sheet structure:
# Column B: Series_code (e.g., "466BXGS_BP6.A")
# Row 4: Year headers (H4=2018, I4=2019, J4=2020, K4=2021, L4=2022, M4=2023)
# Data rows: 21-40 for the relevant indicators

# We need to create INDEX/MATCH formulas for ranges:
# H12:L17 (Exports - rows 12-17)
# H19:L24 (Imports - rows 19-24)
# H26:L31 (GDP - rows 26-31)

# Formula pattern:
# =INDEX(Data!$H$21:$M$40, MATCH($D12, Data!$B$21:$B$40, 0), MATCH(H$10, Data!$H$4:$M$4, 0))

# For each range, we need to adjust the data row range based on the indicator block:
# Exports (BXGS_BP6): Data rows 21-26
# Imports (BMGS_BP6): Data rows 28-33
# GDP (NGDPD): Data rows 35-40

def create_formula(row, col_letter, data_start_row, data_end_row):
    """Create INDEX/MATCH formula for a specific cell"""
    series_col = 'D'
    year_row = 10
    
    # INDEX range: Data!$H$<start>:$M$<end>
    index_range = f"Data!$H${data_start_row}:$M${data_end_row}"
    
    # MATCH for series code: MATCH($D<row>, Data!$B$<start>:$B$<end>, 0)
    series_match = f"MATCH(${series_col}${row}, Data!$B${data_start_row}:$B${data_end_row}, 0)"
    
    # MATCH for year: MATCH(<col>$10, Data!$H$4:$M$4, 0)
    year_match = f"MATCH({col_letter}${year_row}, Data!$H$4:$M$4, 0)"
    
    return f"=INDEX({index_range}, {series_match}, {year_match})"

# Apply formulas to H12:L17 (Exports - Data rows 21-26)
for row in range(12, 18):
    for col in range(8, 13):  # H=8, I=9, J=10, K=11, L=12
        col_letter = get_column_letter(col)
        task_sheet[f"{col_letter}{row}"] = create_formula(row, col_letter, 21, 26)

# Apply formulas to H19:L24 (Imports - Data rows 28-33)
for row in range(19, 25):
    for col in range(8, 13):
        col_letter = get_column_letter(col)
        task_sheet[f"{col_letter}{row}"] = create_formula(row, col_letter, 28, 33)

# Apply formulas to H26:L31 (GDP - Data rows 35-40)
for row in range(26, 32):
    for col in range(8, 13):
        col_letter = get_column_letter(col)
        task_sheet[f"{col_letter}{row}"] = create_formula(row, col_letter, 35, 40)

# Save the workbook
output_path = '/tmp/gdp_filled.xlsx'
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
    "formula_ranges_filled": ["H12:L17", "H19:L24", "H26:L31"],
    "recalc_status": recalc_output.get("status", "unknown")
}

print(json.dumps(checkpoint))
