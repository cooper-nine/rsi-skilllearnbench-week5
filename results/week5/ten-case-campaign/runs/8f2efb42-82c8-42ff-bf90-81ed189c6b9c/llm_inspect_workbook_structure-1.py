import json
import openpyxl
from openpyxl.styles import PatternFill

# Load the workbook
wb = openpyxl.load_workbook('/root/gdp.xlsx')

# Inspect 'Data' sheet
data_sheet = wb['Data']

# Find year header row (row with numeric years like 2018, 2019, etc.)
year_header_row = None
series_code_col = None

# Check row 4 for headers based on labels
for col in range(1, 20):
    cell_val = data_sheet.cell(row=4, column=col).value
    if cell_val == 'Series_code':
        series_code_col = col
    # Check for year headers
    if isinstance(cell_val, int) and 2010 <= cell_val <= 2030:
        year_header_row = 4
        break

# If not found in row 4, scan other rows
if year_header_row is None:
    for row in range(1, 10):
        for col in range(1, 20):
            cell_val = data_sheet.cell(row=row, column=col).value
            if isinstance(cell_val, int) and 2010 <= cell_val <= 2030:
                year_header_row = row
                break
        if year_header_row:
            break

# Verify series_code_col
if series_code_col is None:
    for col in range(1, 20):
        if data_sheet.cell(row=4, column=col).value == 'Series_code':
            series_code_col = col
            break

# Inspect 'Task' sheet
task_sheet = wb['Task']

# Define yellow target ranges
yellow_ranges = ['H12:L17', 'H19:L24', 'H26:L31', 'H35:L40']
yellow_fill = PatternFill(start_color='FFFF00', end_color='FFFF00', fill_type='solid')

# Find blue-highlighted condition cells (blue text typically means hardcoded inputs)
# Blue text color in openpyxl is Font(color='0000FF')
blue_cells = []
for row in range(1, 60):
    for col in range(1, 20):
        cell = task_sheet.cell(row=row, column=col)
        if cell.font and cell.font.color and cell.font.color.rgb:
            # Check for blue color (RGB 0000FF or similar)
            color_str = str(cell.font.color.rgb)
            if '0000FF' in color_str or color_str == '0000FFFF':
                blue_cells.append(f"{openpyxl.utils.get_column_letter(col)}{row}")

# Check for GDP data presence (NGDPD series in Data sheet)
gdp_data_present = False
for row in range(21, 50):
    series_code = data_sheet.cell(row=row, column=series_code_col).value if series_code_col else None
    if series_code and 'NGDPD' in str(series_code):
        gdp_data_present = True
        break

# Build checkpoint result
result = {
    "data_sheet_year_header_row": year_header_row,
    "data_sheet_series_code_col": series_code_col,
    "task_sheet_blue_condition_cells": blue_cells,
    "task_sheet_yellow_target_ranges": yellow_ranges,
    "gdp_data_present": gdp_data_present
}

print(json.dumps(result))