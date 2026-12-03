import json
from openpyxl import load_workbook

# Load the workbook
wb = load_workbook('/root/gdp.xlsx')
task_sheet = wb['Task']

# Define yellow fill for key assumption cells (to preserve formatting)
yellow_fill = PatternFill(start_color="FFFF00", end_color="FFFF00", fill_type="solid")

# Step 3: Calculate the weighted mean of net exports as a percentage of GDP for the GCC
# Using SUMPRODUCT formula
# Weights: GDP values in H26:L31 (we need to sum the GDP for each country across years or use a specific year)
# Actually, for weighted mean by country, we need:
# - Values: Net exports % of GDP for each country (we can use the average across years or a specific year)
# - Weights: GDP for each country (to weight by economic size)

# Looking at the structure:
# H35:L40 contains net exports % of GDP for 6 countries x 5 years
# H26:L31 contains GDP values for 6 countries x 5 years

# For a proper weighted mean across countries, we should:
# 1. Calculate total net exports (sum across countries for a given year, weighted by their GDP share)
# 2. Or calculate weighted average of the net exports % using GDP as weights

# The task asks for weighted mean using SUMPRODUCT
# Formula approach: SUMPRODUCT(values, weights) / SUM(weights)
# Where values are the net exports % and weights are the GDP values

# Since we have multiple years, we need to decide which year(s) to use
# Looking at the previous steps, it seems we're working with all 5 years (2019-2023)
# For a comprehensive weighted mean, we can:
# - Use the average net exports % for each country (from row 45, simple mean)
# - Use the average GDP for each country as weights

# However, the most accurate approach is to use SUMPRODUCT on the actual data ranges
# Let's use the 5-year data and calculate weighted mean properly

# Place the formula in cell H50 (next to "Net exports, percent of GDP, weighted mean" in E50)
# The formula should be: =SUMPRODUCT(H35:L40, H26:L31) / SUM(H26:L31)
# But this would give us a weighted average across all country-year observations

# Actually, for country-weighted mean (not time-weighted), we should:
# 1. For each country, get their average net exports % (or use a representative year)
# 2. Weight by their average GDP (or total GDP)

# Simpler approach that matches the task intent:
# Use SUMPRODUCT to calculate weighted average where:
# - Array1: Net exports % values (H35:L40)
# - Array2: GDP weights (H26:L31)
# Result = SUMPRODUCT(Array1, Array2) / SUM(Array2)

# But since we want country-level weighting (not individual year weighting), 
# let's calculate per-country weighted averages first, then average those

# Actually, re-reading the task: "weighted mean of net exports as a percentage of GDP for the GCC"
# This suggests we want one number representing the GCC as a whole
# The proper formula is: Total Net Exports / Total GDP * 100
# Which equals: SUMPRODUCT(NetExports_in_USD, 1) / SUMPRODUCT(GDP_in_USD, 1) * 100

# But we already have net exports as % of GDP in H35:L40
# To get the correct weighted mean, we need to weight by GDP
# Formula: =SUMPRODUCT(H35:L40, H26:L31) / SUM(H26:L31)
# This gives the GDP-weighted average of net exports %

# Let's place this formula in H50
task_sheet['H50'] = '=SUMPRODUCT(H35:L40,H26:L31)/SUM(H26:L31)'

# Apply number formatting (0.0 for one decimal place)
task_sheet['H50'].number_format = '0.0'

# Apply yellow fill to match other key calculation cells
from openpyxl.styles import PatternFill
yellow_fill = PatternFill(start_color="FFFF00", end_color="FFFF00", fill_type="solid")
task_sheet['H50'].fill = yellow_fill

# Save the workbook
wb.save('/root/gdp.xlsx')

# Output checkpoint
result = {
    "status": "weighted_mean_calculated",
    "formula_cell": "H50",
    "formula": "=SUMPRODUCT(H35:L40,H26:L31)/SUM(H26:L31)",
    "output_file": "/root/gdp.xlsx"
}

print(json.dumps(result))