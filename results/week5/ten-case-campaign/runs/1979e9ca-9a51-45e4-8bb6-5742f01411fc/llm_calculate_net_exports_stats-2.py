import json
from openpyxl import load_workbook
from openpyxl.styles import PatternFill, Font, Alignment

# Load the workbook
wb = load_workbook('/root/gdp.xlsx')
task_sheet = wb['Task']

# Define yellow fill for key assumption cells
yellow_fill = PatternFill(start_color="FFFF00", end_color="FFFF00", fill_type="solid")

# Populate H35:L40 with formulas for net exports as percentage of GDP
# Net Exports = Exports - Imports
# Percentage of GDP = (Net Exports / GDP) * 100
# Exports are in H12:L17, Imports in H19:L24, GDP in H26:L31

for row in range(35, 41):
    # Map task rows to data rows
    # Row 35 -> Exports row 12, Imports row 19, GDP row 26
    # Row 36 -> Exports row 13, Imports row 20, GDP row 27
    # etc.
    offset = row - 35
    exports_row = 12 + offset
    imports_row = 19 + offset
    gdp_row = 26 + offset
    
    for col in range(8, 13):  # Columns H(8) to L(12)
        col_letter = chr(64 + col)
        
        # Formula: (Exports - Imports) / GDP * 100
        formula = f'=(({col_letter}{exports_row}-{col_letter}{imports_row})/{col_letter}{gdp_row})*100'
        
        cell = task_sheet.cell(row=row, column=col)
        cell.value = formula
        cell.fill = yellow_fill
        cell.number_format = '0.0'

# Add statistics formulas below rows 35-40 (starting at row 42)
# For each country column (H-L), calculate min, max, median, mean, 25th percentile, 75th percentile
# The data range for each country is H35:H40, I35:I40, etc.

stats_rows = {
    'min': 42,
    'max': 43,
    'median': 44,
    'mean': 45,
    'p25': 46,
    'p75': 47
}

for col in range(8, 13):  # Columns H(8) to L(12)
    col_letter = chr(64 + col)
    data_range = f'{col_letter}35:{col_letter}40'
    
    # MIN
    task_sheet.cell(row=42, column=col).value = f'=MIN({data_range})'
    task_sheet.cell(row=42, column=col).number_format = '0.0'
    
    # MAX
    task_sheet.cell(row=43, column=col).value = f'=MAX({data_range})'
    task_sheet.cell(row=43, column=col).number_format = '0.0'
    
    # MEDIAN
    task_sheet.cell(row=44, column=col).value = f'=MEDIAN({data_range})'
    task_sheet.cell(row=44, column=col).number_format = '0.0'
    
    # AVERAGE (simple mean)
    task_sheet.cell(row=45, column=col).value = f'=AVERAGE({data_range})'
    task_sheet.cell(row=45, column=col).number_format = '0.0'
    
    # 25th PERCENTILE
    task_sheet.cell(row=46, column=col).value = f'=PERCENTILE.INC({data_range},0.25)'
    task_sheet.cell(row=46, column=col).number_format = '0.0'
    
    # 75th PERCENTILE
    task_sheet.cell(row=47, column=col).value = f'=PERCENTILE.INC({data_range},0.75)'
    task_sheet.cell(row=47, column=col).number_format = '0.0'

# Save the workbook
wb.save('/root/gdp.xlsx')

# Output checkpoint
result = {
    "status": "formulas_inserted",
    "ranges_populated": ["H35:L40"],
    "stats_rows": ["H42:L47"],
    "formula_pattern_net_exports": "=((H{exports_row}-H{imports_row})/H{gdp_row})*100",
    "stats_functions": ["MIN", "MAX", "MEDIAN", "AVERAGE", "PERCENTILE.INC"]
}

print(json.dumps(result))
