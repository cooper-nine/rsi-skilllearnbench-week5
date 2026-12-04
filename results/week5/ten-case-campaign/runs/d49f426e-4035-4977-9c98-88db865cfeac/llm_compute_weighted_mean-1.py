import openpyxl
import json
import subprocess

wb = openpyxl.load_workbook('/root/gdp.xlsx')
task_sheet = wb['Task']

# Step 3: Calculate weighted mean in cell M43 (based on E43 label "Trade Balance Coefficient, Percent, weighted mean")
# The coefficients are in H28:M33
# Exports are in H12:M17
# Imports are in H19:M24
# Weighted Mean = SUMPRODUCT(Coefficients, Exports+Imports) / SUM(Exports+Imports)
# Since SUMPRODUCT doesn't support array addition directly, we split it:
# Numerator = SUMPRODUCT(Coefficients, Exports) + SUMPRODUCT(Coefficients, Imports)
# But actually the formula is: Sum of (Coefficient * Total Trade Volume) / Sum of Total Trade Volume
# Coefficient = (Exports - Imports) / (Exports + Imports)
# So Weighted Mean = Sum[((Exp-Imp)/(Exp+Imp)) * (Exp+Imp)] / Sum(Exp+Imp)
# = Sum(Exp - Imp) / Sum(Exp + Imp)
# This simplifies to: (SUM(Exports) - SUM(Imports)) / (SUM(Exports) + SUM(Imports)) * 100

# However, the task explicitly asks for SUMPRODUCT approach with coefficients.
# Let's implement exactly as requested: SUMPRODUCT(Coefficients, Total Trade Volume) / SUM(Total Trade Volume)
# Where Total Trade Volume = Exports + Imports for each country/year

# For the weighted mean across all GCC countries and all years:
# We need to calculate for each cell in the coefficient matrix, multiply by corresponding total trade volume
# Then sum all those products and divide by sum of all total trade volumes

# Export range: H12:M17 (6 countries x 6 years)
# Import range: H19:M24 (6 countries x 6 years)  
# Coefficient range: H28:M33 (6 countries x 6 years)

# The formula in M43 should be:
# =SUMPRODUCT(H28:M33,H12:M17+H19:M24)/SUM(H12:M17+H19:M24)*100
# But Excel SUMPRODUCT doesn't support array addition in arguments directly in older versions
# So we use: =SUMPRODUCT(H28:M33,H12:M17)+SUMPRODUCT(H28:M33,H19:M24) divided by SUM(H12:M17)+SUM(H19:M24)
# Actually, since Coefficient = (Exp-Imp)/(Exp+Imp), then Coefficient*(Exp+Imp) = Exp-Imp
# So SUMPRODUCT(Coeff, Exp+Imp) = SUM(Exp-Imp) = SUM(Exp) - SUM(Imp)
# And denominator = SUM(Exp+Imp) = SUM(Exp) + SUM(Imp)

# Let's use the direct simplified formula which is mathematically equivalent:
# =((SUM(H12:M17)-SUM(H19:M24))/(SUM(H12:M17)+SUM(H19:M24)))*100

# But to follow the explicit SUMPRODUCT instruction more closely:
# We'll create a formula that uses SUMPRODUCT properly
# =SUMPRODUCT(H28:M33,(H12:M17+H19:M24))/SUM(H12:M17+H19:M24)*100
# In Excel, we can write this as entering an array formula or using helper calculations
# For compatibility, let's use the expanded form:

task_sheet.cell(row=43, column=13).value = '=SUMPRODUCT(H28:M33,H12:M17)+SUMPRODUCT(H28:M33,H19:M24)'
# This is the numerator part. But we need to divide by sum of total trade volumes.
# Let me recalculate - the proper single formula:

# Actually the cleanest approach following the spec:
# Weighted Mean = [Sum over all cells of (Coefficient * (Exports + Imports))] / [Sum over all cells of (Exports + Imports)]
# = SUMPRODUCT(H28:M33, H12:M17+H19:M24) / SUM(H12:M17+H19:M24)
# Since Excel may not support H12:M17+H19:M24 directly in SUMPRODUCT, we expand:
# Numerator = SUMPRODUCT(H28:M33, H12:M17) + SUMPRODUCT(H28:M33, H19:M24) -- NO, this is wrong
# Because Coefficient * (Exp + Imp) = Coefficient * Exp + Coefficient * Imp
# So SUMPRODUCT(Coeff, Exp+Imp) = SUM(Coeff*Exp + Coeff*Imp) = SUMPRODUCT(Coeff,Exp) + SUMPRODUCT(Coeff,Imp)

# Denominator = SUM(H12:M17) + SUM(H19:M24)

# Final formula:
task_sheet.cell(row=43, column=13).value = '=(SUMPRODUCT(H28:M33,H12:M17)+SUMPRODUCT(H28:M33,H19:M24))/(SUM(H12:M17)+SUM(H19:M24))*100'

wb.save('/root/gdp.xlsx')

# Run recalc.py to evaluate formulas
result = subprocess.run(['python', 'recalc.py', '/root/gdp.xlsx'], capture_output=True, text=True)
recalc_output = json.loads(result.stdout)

# Verify zero errors
if recalc_output.get('status') != 'success' or recalc_output.get('total_errors', 0) > 0:
    raise Exception(f"Formula errors found: {recalc_output}")

# Read the calculated value from the saved file
wb_calc = openpyxl.load_workbook('/root/gdp.xlsx', data_only=True)
task_sheet_calc = wb_calc['Task']
weighted_mean_value = task_sheet_calc.cell(row=43, column=13).value

output = {
    "status": "completed",
    "weighted_mean": round(weighted_mean_value, 1) if weighted_mean_value else None,
    "formula_cell": "M43",
    "formula": "=(SUMPRODUCT(H28:M33,H12:M17)+SUMPRODUCT(H28:M33,H19:M24))/(SUM(H12:M17)+SUM(H19:M24))*100",
    "recalc_status": recalc_output.get('status'),
    "total_errors": recalc_output.get('total_errors', 0)
}

print(json.dumps(output))