import json
from openpyxl import load_workbook

# Load the workbook
wb = load_workbook('/root/gdp.xlsx', data_only=True)

# Extract year headers from row 10 of 'Data' sheet
data_sheet = wb['Data']
year_headers = []
for col in range(8, 14):  # Columns H to M (8-13)
    cell_value = data_sheet.cell(row=10, column=col).value
    if cell_value is not None:
        year_headers.append(str(cell_value))

# Extract series codes from column D (rows 21-40) of 'Data' sheet
series_codes = []
for row in range(21, 41):
    cell_value = data_sheet.cell(row=row, column=4).value  # Column D
    if cell_value is not None:
        series_codes.append(str(cell_value))

# Extract target lookup coordinates from 'Task' sheet
# Blue highlighted conditions indicate hardcoded inputs (column B for Code, C for Country, D for Series code)
task_sheet = wb['Task']
lookup_targets = []

# Rows 12-17: Exports data
for row in range(12, 18):
    code = task_sheet.cell(row=row, column=2).value
    country = task_sheet.cell(row=row, column=3).value
    series_code = task_sheet.cell(row=row, column=4).value
    indicator = task_sheet.cell(row=row, column=5).value
    units = task_sheet.cell(row=row, column=6).value
    scale = task_sheet.cell(row=row, column=7).value
    if code is not None:
        lookup_targets.append({
            "row": row,
            "code": str(code) if code else None,
            "country": country,
            "series_code": series_code,
            "indicator": indicator,
            "units": units,
            "scale": scale,
            "type": "exports"
        })

# Rows 19-24: Imports data
for row in range(19, 25):
    code = task_sheet.cell(row=row, column=2).value
    country = task_sheet.cell(row=row, column=3).value
    series_code = task_sheet.cell(row=row, column=4).value
    indicator = task_sheet.cell(row=row, column=5).value
    units = task_sheet.cell(row=row, column=6).value
    scale = task_sheet.cell(row=row, column=7).value
    if code is not None:
        lookup_targets.append({
            "row": row,
            "code": str(code) if code else None,
            "country": country,
            "series_code": series_code,
            "indicator": indicator,
            "units": units,
            "scale": scale,
            "type": "imports"
        })

# Rows 26-31: GDP data
for row in range(26, 32):
    code = task_sheet.cell(row=row, column=2).value
    country = task_sheet.cell(row=row, column=3).value
    series_code = task_sheet.cell(row=row, column=4).value
    indicator = task_sheet.cell(row=row, column=5).value
    units = task_sheet.cell(row=row, column=6).value
    scale = task_sheet.cell(row=row, column=7).value
    if code is not None:
        lookup_targets.append({
            "row": row,
            "code": str(code) if code else None,
            "country": country,
            "series_code": series_code,
            "indicator": indicator,
            "units": units,
            "scale": scale,
            "type": "gdp"
        })

# Prepare output
result = {
    "year_headers": year_headers,
    "series_codes_data_sheet": series_codes,
    "lookup_targets": lookup_targets
}

print(json.dumps(result))
