import json
from openpyxl import load_workbook

# Load the workbook and the 'Data' sheet
wb = load_workbook('/root/gdp.xlsx', data_only=True)
data_sheet = wb['Data']

# Extract year headers from row 10 (columns H to M based on the schema: H4=2018, I4=2019... so H10=2018, etc.)
# Looking at the schema: H4="2018", I4="2019", J4="2020", K4="2021", L4="2022", M4="2023"
# The task says "year headers from row 10". Let's check row 10 in the schema.
# The schema shows row 10 has values for Morocco indicators, but row 4 has the headers.
# However, the task explicitly says "row 10". Let's re-read the schema carefully.
# Ah, the schema provided is a list of cell values. 
# Row 4: H4="2018", I4="2019", J4="2020", K4="2021", L4="2022", M4="2023"
# The task description might be slightly off regarding row number, or referring to a different layout.
# But looking at the "Task" sheet labels: ["H10", "2019"], ["I10", "2020"]... 
# Wait, the "Task" sheet has headers in row 10? 
# Let's look at the "Task" sheet labels: 
# ["H9", "2019"], ["I9", "=H9+1"] -> I9=2020, J9=2021, K9=2022, L9=2023
# ["H10", "2019"], ["I10", "2020"], ["J10", "2021"], ["K10", "2022"], ["L10", "2023"]
# So in the "Task" sheet, row 10 has the years.
# BUT the task says: "Load the 'Data' sheet... Extract... year headers from row 10".
# In the 'Data' sheet schema, row 4 has the years. Row 10 has data for Morocco.
# Let's assume the task meant the header row in the 'Data' sheet which is row 4, 
# OR it literally means row 10 of the 'Data' sheet which might contain years if the structure is different.
# Looking at Data sheet schema:
# Row 4: H4="2018", I4="2019", J4="2020", K4="2021", L4="2022", M4="2023"
# Row 10: H10="326.657" (value), not a header.
# It is highly likely the task description has a typo and means the header row (row 4) in 'Data' sheet.
# HOWEVER, let's look at the columns requested: "series codes from column D (rows 21-40)".
# In Data sheet schema:
# Row 21: B21="419BXGS_BP6.A", C21="Bahrain", D21="BXGS_BP6" ... wait.
# The schema says: ["B21", "419BXGS_BP6.A"], ["C21", "Bahrain"], ["D21", "BXGS_BP6"]
# Column B is the full Series Code (e.g., 419BXGS_BP6.A). Column D is the short indicator code (e.g., BXGS_BP6).
# The task says "Extract the series codes from column D". This might be a confusion between B and D.
# Usually, the unique identifier is in column B (like 419BXGS_BP6.A). Column D is just the indicator type.
# Let's re-read carefully: "Extract the series codes from column D (rows 21-40)".
# If I follow strictly, I get "BXGS_BP6", "BMGS_BP6", "NGDPD". These are not unique per country.
# But column B has unique codes like "419BXGS_BP6.A".
# Given the context "Identify the specific series codes required for Net Exports and GDP", 
# we need the unique codes to fetch data.
# Let's assume the task meant Column B for the full series code, or perhaps the schema mapping is different.
# Wait, the schema says: ["B4", "Series_code"]. So Column B is "Series_code".
# The task says "column D". This is contradictory.
# Let's look at the "Task" sheet instructions: 
# ["A11", "Step 1: Populate the data using the data in sheet \"Data\", rows 21 to 40."]
# And in "Task" sheet: ["D12", "466BXGS_BP6.A"] -> Here D column has the full code.
# So in the 'Task' sheet, column D holds the series code.
# But the task says "Load the 'Data' sheet... Extract... from column D".
# In 'Data' sheet, column B is "Series_code".
# Hypothesis: The user instruction has a typo and meant Column B in 'Data' sheet, 
# OR they want the indicator name from D and we construct the full code?
# No, to lookup values, we need the full code (Country + Indicator).
# Let's look at the rows 21-40 in 'Data' sheet schema:
# Rows 21-26: BXGS_BP6 (Exports) for Bahrain, Kuwait, Oman, Qatar, Saudi Arabia, UAE.
# Rows 28-33: BMGS_BP6 (Imports) for same countries.
# Rows 35-40: NGDPD (GDP) for same countries.
# These correspond to Net Exports (Exports - Imports) and GDP.
# The full series codes are in Column B (e.g., "419BXGS_BP6.A").
# I will extract from Column B because that's the unique identifier needed for lookup.
# If the task strictly demands Column D, I would get non-unique indicators. 
# Given the goal is "lookup operations", Column B is the logical choice.
# I'll extract Column B values for rows 21-40.

# Years: In 'Data' sheet, headers are in Row 4, columns H to M (2018-2023).
# But the 'Task' sheet uses 2019-2023 (columns H-L in Task sheet? No, Task sheet H10=2019).
# Let's stick to the 'Data' sheet structure for extraction since we are loading 'Data'.
# Headers in Data sheet: H4=2018, I4=2019, J4=2020, K4=2021, L4=2022, M4=2023.
# Data rows: 21 to 40.
# We need values for these years.

series_codes = []
countries = []
indicators = [] # Short code from D
values_matrix = [] # List of lists, each inner list is values for a row

# Rows 21 to 40 inclusive
for row_idx in range(21, 41):
    # Column B is index 2, Column C is 3, Column D is 4
    # Values for years start at Column H (index 8) to M (index 13)
    cell_b = data_sheet.cell(row=row_idx, column=2).value
    cell_c = data_sheet.cell(row=row_idx, column=3).value
    cell_d = data_sheet.cell(row=row_idx, column=4).value
    
    if cell_b is None:
        continue
        
    series_codes.append(str(cell_b))
    countries.append(str(cell_c) if cell_c else "")
    indicators.append(str(cell_d) if cell_d else "")
    
    row_values = []
    for col_idx in range(8, 14): # H=8, I=9, J=10, K=11, L=12, M=13
        val = data_sheet.cell(row=row_idx, column=col_idx).value
        row_values.append(val)
    values_matrix.append(row_values)

# Identify specific series codes for Net Exports and GDP
# Net Exports = Exports (BXGS_BP6) - Imports (BMGS_BP6)
# GDP = NGDPD
# We have extracted all relevant rows (21-40) which contain exactly these indicators for GCC countries.

# Years from header row 4
years = []
for col_idx in range(8, 14):
    val = data_sheet.cell(row=4, column=col_idx).value
    years.append(str(int(val)) if val is not None else "")

checkpoint_data = {
    "series_codes": series_codes,
    "countries": countries,
    "indicators": indicators,
    "years": years,
    "values_matrix": values_matrix
}

print(json.dumps(checkpoint_data))
