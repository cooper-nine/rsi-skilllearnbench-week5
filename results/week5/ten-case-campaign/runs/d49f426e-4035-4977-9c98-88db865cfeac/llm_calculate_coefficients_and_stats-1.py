import openpyxl
import json

wb = openpyxl.load_workbook('/root/gdp.xlsx')
task_sheet = wb['Task']

# Coefficient range H28:M33 (6 rows x 6 columns)
# Row 28-33, Column H(8)-M(13)
for row in range(28, 34):
    for col in range(8, 14):
        col_letter = openpyxl.utils.get_column_letter(col)
        # Exports are in rows 12-17, Imports in rows 19-24
        # Same column for both
        formula = f'=(({col_letter}{row-16}-{col_letter}{row-5})/({col_letter}{row-16}+{col_letter}{row-5}))*100'
        task_sheet.cell(row=row, column=col).value = formula

# Statistics below the table (rows 35-40, column J to align with data)
# Using column J (10) as reference column for stats
coeff_range = 'H28:M33'

# Row 35: MIN
task_sheet.cell(row=35, column=10).value = f'=MIN({coeff_range})'
# Row 36: MAX
task_sheet.cell(row=36, column=10).value = f'=MAX({coeff_range})'
# Row 37: MEDIAN
task_sheet.cell(row=37, column=10).value = f'=MEDIAN({coeff_range})'
# Row 38: AVERAGE (simple mean)
task_sheet.cell(row=38, column=10).value = f'=AVERAGE({coeff_range})'
# Row 39: 25th percentile (PERCENTILE.INC)
task_sheet.cell(row=39, column=10).value = f'=PERCENTILE.INC({coeff_range},0.25)'
# Row 40: 75th percentile (PERCENTILE.INC)
task_sheet.cell(row=40, column=10).value = f'=PERCENTILE.INC({coeff_range},0.75)'

wb.save('/root/gdp.xlsx')

output = {
    "status": "coefficients_and_stats_calculated",
    "coefficient_range": "H28:M33",
    "stats_range": "J35:J40",
    "formula": "((Exports - Imports) / (Exports + Imports)) * 100"
}

print(json.dumps(output))