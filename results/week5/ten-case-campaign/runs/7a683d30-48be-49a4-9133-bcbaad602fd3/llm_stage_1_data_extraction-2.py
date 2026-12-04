import openpyxl
import json

# Load the workbook
wb = openpyxl.load_workbook('/root/gdp.xlsx', data_only=True)
sheet = wb['Data']

# Extract numeric year headers from row 4 (columns H to M, which are columns 8 to 13)
years = []
for col in range(8, 14):  # H=8, I=9, J=10, K=11, L=12, M=13
    cell_value = sheet.cell(row=4, column=col).value
    if cell_value is not None:
        years.append(int(cell_value))

# Extract Export values (rows 21-26, columns H-M) and series codes from column B
export_values = []
export_series_codes = []
for row_idx in range(21, 27):  # rows 21 to 26
    series_code = sheet.cell(row=row_idx, column=2).value  # Column B
    export_series_codes.append(series_code)
    row_data = []
    for col in range(8, 14):  # H=8 to M=13
        cell_value = sheet.cell(row=row_idx, column=col).value
        row_data.append(cell_value if cell_value is not None else 0)
    export_values.append(row_data)

# Extract Import values (rows 28-33, columns H-M) and series codes from column B
import_values = []
import_series_codes = []
for row_idx in range(28, 34):  # rows 28 to 33
    series_code = sheet.cell(row=row_idx, column=2).value  # Column B
    import_series_codes.append(series_code)
    row_data = []
    for col in range(8, 14):  # H=8 to M=13
        cell_value = sheet.cell(row=row_idx, column=col).value
        row_data.append(cell_value if cell_value is not None else 0)
    import_values.append(row_data)

# Create the checkpoint dictionary
checkpoint = {
    "years": years,
    "export_series_codes": export_series_codes,
    "import_series_codes": import_series_codes,
    "exports": export_values,
    "imports": import_values
}

# Print the JSON checkpoint
print(json.dumps(checkpoint))