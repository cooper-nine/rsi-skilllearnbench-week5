import json
from openpyxl import load_workbook

wb = load_workbook('/root/gdp.xlsx')
task_ws = wb['Task']

# Step 3: Calculate weighted mean of net exports as % of GDP for GCC
# Location: Cell H50 (based on row 50 label "Net exports, percent of GDP, weighted mean")
# Formula: SUMPRODUCT(NetExportsRange, GDPRange) / SUM(GDPRange) * 100
# Net Exports % of GDP range: H35:L40 (6 countries x 5 years)
# GDP range: H26:L31 (corresponding GDP values for weighting)

# The weighted mean formula should be:
# =SUMPRODUCT(H35:L40, H26:L31) / SUM(H26:L31)
# But we need to multiply by 100 to get percentage format
# Actually, H35:L40 already contains percentages (multiplied by 100 from step 2)
# So the formula is: =SUMPRODUCT(H35:L40, H26:L31) / SUM(H26:L31)

# Place the formula in cell H50
task_ws['H50'] = '=ROUND(SUMPRODUCT(Task!$H$35:$L$40, Task!$H$26:$L$31) / SUM(Task!$H$26:$L$31), 1)'

wb.save('/root/gdp.xlsx')

print(json.dumps({"path": "/root/gdp.xlsx"}))