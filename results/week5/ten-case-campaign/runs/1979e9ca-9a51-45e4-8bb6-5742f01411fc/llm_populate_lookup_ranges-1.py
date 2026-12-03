import json
from openpyxl import load_workbook

# Load the workbook preserving formulas and formatting
wb = load_workbook('/root/gdp.xlsx')
task_sheet = wb['Task']
data_sheet = wb['Data']

# Define the target ranges for formula insertion
# H12:L17, H19:L24, H26:L31
target_ranges = [
    (12, 17),  # Rows 12-17
    (19, 24),  # Rows 19-24
    (26, 31)   # Rows 26-31
]

# Columns H to L are columns 8 to 12
# Year headers in Task sheet row 10: H10, I10, J10, K10, L10
# These correspond to Data sheet row 10: H10, I10, J10, K10, L10

# For each target row, we need to create a formula that:
# 1. Matches the series code in column D of Task sheet against column D of Data sheet
# 2. Matches the year in row 10 of Task sheet against row 10 of Data sheet

# The Data sheet structure:
# - Column D contains series codes (e.g., BXGS_BP6, BMGS_BP6, NGDPD)
# - Row 10 contains year values (2018, 2019, 2020, 2021, 2022, 2023)
# - Data rows start from row 21 to row 40

# The Task sheet series codes in column D are like "466BXGS_BP6.A"
# We need to extract the base series code (e.g., "BXGS_BP6") from this
# Looking at the Data sheet, column B has full codes like "466BXGS_BP6.A"
# and column D has base codes like "BXGS_BP6"

# Strategy: Use INDEX/MATCH with two criteria:
# 1. Match the base series code from Task!D(row) against Data!D:D
# 2. Match the year from Task!H10 (or I10, J10, etc.) against Data!H10:M10

# Actually, looking more carefully:
# - Task sheet column D has full series codes like "466BXGS_BP6.A"
# - Data sheet column B has the same full series codes
# - Data sheet row 10 (H10:M10) has the year headers
# - Data values are in rows 21-40, columns H-M

# So we need to:
# 1. Find the row in Data sheet where column B matches Task!D(row)
# 2. Find the column in Data sheet where row 10 matches Task!H10 (for column H), etc.
# 3. Return the value at that intersection

# Using INDEX/MATCH combination:
# =INDEX(Data!$H$21:$M$40, MATCH(Task!D12, Data!$B$21:$B$40, 0), MATCH(Task!H$10, Data!$H$10:$M$10, 0))

# But wait, the year matching needs to be dynamic per column.
# For column H in Task, we match against Data!H10
# For column I in Task, we match against Data!I10
# etc.

# Simpler approach: Since the years in row 10 of both sheets align,
# we can use a simpler formula that just matches the series code and uses
# the relative column position.

# Actually, let's use XLOOKUP with MATCH for the column:
# =XLOOKUP($D12, Data!$B$21:$B$40, INDEX(Data!$H$21:$M$40, 0, MATCH(H$10, Data!$H$10:$M$10, 0)))

# Or even simpler with INDEX/MATCH:
# =INDEX(Data!$H$21:$M$40, MATCH($D12, Data!$B$21:$B$40, 0), MATCH(H$10, Data!$H$10:$M$10, 0))

# Let's verify the structure:
# - Data!B21:B40 contains full series codes like "419BXGS_BP6.A"
# - Data!H10:M10 contains year values
# - Data!H21:M40 contains the actual data values

# For Task sheet:
# - D12 contains "466BXGS_BP6.A"
# - H10 contains the year (e.g., 2019)

# Formula for H12:
# =INDEX(Data!$H$21:$M$40, MATCH($D12, Data!$B$21:$B$40, 0), MATCH(H$10, Data!$H$10:$M$10, 0))

# This formula:
# - $D12: Lock column D, allow row to change
# - H$10: Lock row 10, allow column to change
# - Data!$H$21:$M$40: The data range
# - Data!$B$21:$B$40: The series code lookup column
# - Data!$H$10:$M$10: The year header row

# Insert formulas for each target range
for start_row, end_row in target_ranges:
    for row in range(start_row, end_row + 1):
        for col in range(8, 13):  # Columns H(8) to L(12)
            col_letter = chr(64 + col)  # H=72, but we need H=8, so 64+8=72='H'
            
            # Create the formula
            # Using absolute references for the data ranges and mixed references for the lookup values
            formula = f'=INDEX(Data!$H$21:$M$40,MATCH($D{row},Data!$B$21:$B$40,0),MATCH({col_letter}$10,Data!$H$10:$M$10,0))'
            
            # Set the formula in the cell
            cell = task_sheet.cell(row=row, column=col)
            cell.value = formula

# Save the workbook
wb.save('/root/gdp.xlsx')

# Output checkpoint
result = {
    "status": "formulas_inserted",
    "ranges_populated": ["H12:L17", "H19:L24", "H26:L31"],
    "formula_pattern": "=INDEX(Data!$H$21:$M$40,MATCH($D{row},Data!$B$21:$B$40,0),MATCH({col}$10,Data!$H$10:$M$10,0))"
}

print(json.dumps(result))
