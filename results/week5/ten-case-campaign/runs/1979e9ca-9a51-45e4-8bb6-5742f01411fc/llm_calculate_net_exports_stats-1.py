import json
from openpyxl import load_workbook
from openpyxl.styles import PatternFill, Font, Alignment, NumberFormat

# Load the workbook
wb = load_workbook('/root/gdp.xlsx')
task_sheet = wb['Task']

# Define yellow fill for key assumption cells
yellow_fill = PatternFill(start_color="FFFF00", end_color="FFFF00", fill_type="solid")

# The task requires populating H35:L40 with formulas for net exports as % of GDP
# Net Exports = Exports - Imports
# Net Exports % of GDP = (Exports - Imports) / GDP * 100
# 
# From the previous checkpoint:
# - Rows 12-17: Exports (BXGS_BP6) in H12:L17
# - Rows 19-24: Imports (BMGS_BP6) in H19:L24
# - Rows 26-31: GDP (NGDPD) in H26:L31
#
# For row 35 (UAE): Exports=H12, Imports=H19, GDP=H26
# Formula: =(H12-H19)/H26*100
#
# General pattern for row r (35-40):
# - Exports row = r - 23 (35-23=12, 36-23=13, etc.)
# - Imports row = r - 16 (35-16=19, 36-16=20, etc.)
# - GDP row = r - 9 (35-9=26, 36-9=27, etc.)

# Populate H35:L40 with formulas
for row in range(35, 41):  # Rows 35 to 40
    exports_row = row - 23
    imports_row = row - 16
    gdp_row = row - 9
    
    for col in range(8, 13):  # Columns H(8) to L(12)
        col_letter = chr(64 + col)
        
        # Formula: (Exports - Imports) / GDP * 100
        formula = f'=({col_letter}{exports_row}-{col_letter}{imports_row})/{col_letter}{gdp_row}*100'
        
        cell = task_sheet.cell(row=row, column=col)
        cell.value = formula
        
        # Apply yellow background
        cell.fill = yellow_fill
        
        # Apply number formatting for one decimal place
        cell.number_format = '0.0'

# Now add statistics below rows 35-40
# Row 42: MIN
# Row 43: MAX
# Row 44: MEDIAN
# Row 45: AVERAGE (simple mean)
# Row 46: PERCENTILE.INC (25th)
# Row 47: PERCENTILE.INC (75th)

stats_functions = [
    (42, 'MIN'),
    (43, 'MAX'),
    (44, 'MEDIAN'),
    (45, 'AVERAGE'),
    (46, 'PERCENTILE.INC', 0.25),
    (47, 'PERCENTILE.INC', 0.75)
]

for stat_row, func_name, *args in stats_functions:
    for col in range(8, 13):  # Columns H(8) to L(12)
        col_letter = chr(64 + col)
        
        if func_name == 'PERCENTILE.INC':
            percentile = args[0]
            formula = f'={func_name}({col_letter}$35:{col_letter}$40,{percentile})'
        else:
            formula = f'={func_name}({col_letter}$35:{col_letter}$40)'
        
        cell = task_sheet.cell(row=stat_row, column=col)
        cell.value = formula
        cell.number_format = '0.0'

# Save the workbook
wb.save('/root/gdp.xlsx')

# Output checkpoint
result = {
    "status": "formulas_inserted",
    "ranges_populated": ["H35:L40"],
    "stats_rows": ["H42:L42 (MIN)", "H43:L43 (MAX)", "H44:L44 (MEDIAN)", "H45:L45 (AVERAGE)", "H46:L46 (25th %ile)", "H47:L47 (75th %ile)"],
    "formula_pattern": "=(Exports-Imports)/GDP*100"
}

print(json.dumps(result))