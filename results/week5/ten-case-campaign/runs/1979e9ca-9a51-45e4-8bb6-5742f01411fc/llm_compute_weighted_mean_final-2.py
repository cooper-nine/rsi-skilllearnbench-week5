import json
from openpyxl import load_workbook

# Load the workbook
wb = load_workbook('/root/gdp.xlsx')
task_sheet = wb['Task']

# Step 3: Calculate weighted mean of net exports as percentage of GDP for GCC
# Using SUMPRODUCT formula: SUMPRODUCT(net_exports_range, gdp_range) / SUM(gdp_range)
# Net exports are in H35:L40 (rows 35-40, columns H-L)
# GDP weights are in H26:L31 (rows 26-31, columns H-L)
# The result should be in a designated cell (likely near row 50 based on labels)

# According to the task labels, E50 contains "Net exports, percent of GDP, weighted mean"
# We need to place the formula in the corresponding value cell (likely H50 or similar)
# Looking at the pattern, stats are in columns H-L for rows 42-47
# For weighted mean, we'll use column H (first country column) in row 50

# The weighted mean formula using SUMPRODUCT:
# =SUMPRODUCT(H35:H40, H26:H31) / SUM(H26:H31)
# But since we have 6 countries across columns H-L, we need to consider all of them
# Actually, each row 35-40 represents a country's net export % of GDP
# And each row 26-31 represents a country's GDP
# So we need to weight each country's net export % by its GDP

# For a proper weighted mean across all 6 GCC countries:
# Weighted Mean = SUM(GDP_i * NetExportPercent_i) / SUM(GDP_i)
# Where i ranges over the 6 countries

# Since net exports % is already calculated as ((Exports-Imports)/GDP)*100 in rows 35-40
# And GDP values are in rows 26-31
# We can use SUMPRODUCT of (NetExportPercent * GDP) / SUM(GDP)

# The formula for cell H50 (weighted mean):
# =SUMPRODUCT(H35:H40, H26:H31) / SUM(H26:H31)
# This calculates the weighted average for one column, but we need across all countries

# Actually, looking more carefully:
# Rows 35-40: Each row is a country, columns H-L are years 2019-2023
# Rows 26-31: Each row is a country's GDP, columns H-L are years 2019-2023

# For weighted mean across countries for each year:
# Column H (2019): Weighted mean = SUMPRODUCT(H35:H40, H26:H31) / SUM(H26:H31)
# We'll place this in H50 and copy across to L50

for col in range(8, 13):  # Columns H(8) to L(12)
    col_letter = chr(64 + col)
    
    # SUMPRODUCT of net exports % (rows 35-40) and GDP (rows 26-31) divided by SUM of GDP
    formula = f'=SUMPRODUCT({col_letter}35:{col_letter}40,{col_letter}26:{col_letter}31)/SUM({col_letter}26:{col_letter}31)'
    
    cell = task_sheet.cell(row=50, column=col)
    cell.value = formula
    cell.number_format = '0.0'

# Save the workbook
wb.save('/root/gdp.xlsx')

# Output checkpoint
result = {
    "status": "weighted_mean_calculated",
    "formula_cell": "H50:L50",
    "formula_pattern": "=SUMPRODUCT({col}35:{col}40,{col}26:{col}31)/SUM({col}26:{col}31)",
    "output_file": "/root/gdp.xlsx"
}

print(json.dumps(result))