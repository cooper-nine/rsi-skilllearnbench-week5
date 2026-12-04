import openpyxl
import json

# Load the workbook
wb = load_workbook('/root/gdp.xlsx', data_only=True)
data_sheet = wb['Data']

# Extract year headers from row 4 (H4:M4) - columns H=8, I=9, J=10, K=11, L=12, M=13
years = []
for col in range(8, 14):  # H to M
    cell_value = data_sheet.cell(row=4, column=col).value
    if cell_value is not None:
        years.append(str(int(cell_value)))

# Extract Exports data (rows 21-26)
exports_data = []
for row in range(21, 27):  # rows 21 to 26
    series_code = data_sheet.cell(row=row, column=2).value  # Column B
    country = data_sheet.cell(row=row, column=3).value  # Column C
    values = []
    for col in range(8, 14):  # H to M
        val = data_sheet.cell(row=row, column=col).value
        values.append(val if val is not None else None)
    exports_data.append({
        'series_code': series_code,
        'country': country,
        'values': values
    })

# Extract Imports data (rows 28-33)
imports_data = []
for row in range(28, 34):  # rows 28 to 33
    series_code = data_sheet.cell(row=row, column=2).value  # Column B
    country = data_sheet.cell(row=row, column=3).value  # Column C
    values = []
    for col in range(8, 14):  # H to M
        val = data_sheet.cell(row=row, column=col).value
        values.append(val if val is not None else None)
    imports_data.append({
        'series_code': series_code,
        'country': country,
        'values': values
    })

# Build the checkpoint output
result = {
    'years': years,
    'exports': exports_data,
    'imports': imports_data
}

print(json.dumps(result))