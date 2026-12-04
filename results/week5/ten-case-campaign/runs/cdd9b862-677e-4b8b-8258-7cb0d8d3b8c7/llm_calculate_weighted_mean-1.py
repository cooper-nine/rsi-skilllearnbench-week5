import json
from openpyxl import load_workbook

wb = load_workbook('/root/gdp.xlsx')
task_sheet = wb['Task']

# Step 3: Weighted Mean of Net Exports as % of GDP for GCC
# Formula: SUMPRODUCT(Net_Exports_Amounts, GDP) / SUM(GDP) * 100
# Since Net Exports % = (Exp-Imp)/GDP*100, weighted mean = SUMPRODUCT((Exp-Imp), 100) / SUM(GDP)
# Which simplifies to: SUMPRODUCT(Exp-Imp ranges) * 100 / SUM(GDP range)

# Exports range: H12:L17 (6 countries x 5 years)
# Imports range: H19:L24 (6 countries x 5 years)
# GDP range: H26:L31 (6 countries x 5 years)

# The weighted mean formula in Excel:
# =SUMPRODUCT(H12:L17-H19:L24, H26:L31) / SUM(H26:L31) * 100
# But SUMPRODUCT doesn't support array subtraction directly, so we split it:
# =(SUMPRODUCT(H12:L17, H26:L31) - SUMPRODUCT(H19:L24, H26:L31)) / SUM(H26:L31)

# Place the formula in J50 (Step 3 result cell based on E50 label)
task_sheet['J50'] = '=(SUMPRODUCT(H12:L17,H26:L31)-SUMPRODUCT(H19:L24,H26:L31))/SUM(H26:L31)'

wb.save('/root/gdp.xlsx')

print(json.dumps({"status": "weighted_mean_formula_written", "cell": "J50"}))