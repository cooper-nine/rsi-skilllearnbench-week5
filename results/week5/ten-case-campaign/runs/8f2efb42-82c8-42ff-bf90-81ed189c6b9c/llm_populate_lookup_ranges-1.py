import json
import openpyxl
from openpyxl.utils import get_column_letter

# Load the workbook
wb = openpyxl.load_workbook('/root/gdp.xlsx')
data_sheet = wb['Data']
task_sheet = wb['Task']

# From inspection: Data sheet has year headers in row 4 (H4=2018, I4=2019, etc.)
# Series codes are in column B (column index 2)
# Data blocks:
#   Exports (BXGS_BP6): rows 21-26
#   Imports (BMGS_BP6): rows 28-33
#   GDP (NGDPD): rows 35-40

# Year header row in Data sheet
year_header_row = 4
# Series code column in Data sheet (column B)
series_code_col = 2

# Define the three target ranges and their corresponding data blocks
# Range 1: H12:L17 -> Exports block (rows 21-26 in Data)
# Range 2: H19:L24 -> Imports block (rows 28-33 in Data)
# Range 3: H26:L31 -> GDP block (rows 35-40 in Data)

ranges_config = [
    {"start_row": 12, "end_row": 17, "data_start": 21, "data_end": 26},
    {"start_row": 19, "end_row": 24, "data_start": 28, "data_end": 33},
    {"start_row": 26, "end_row": 31, "data_start": 35, "data_end": 40},
]

# Columns H=8, I=9, J=10, K=11, L=12
# In Task sheet, row 10 has years: H10=2019, I10=2020, etc.
# We need to match the year from row 10 against the header row (row 4) in Data sheet

for config in ranges_config:
    start_row = config["start_row"]
    end_row = config["end_row"]
    data_start = config["data_start"]
    data_end = config["data_end"]
    
    for row in range(start_row, end_row + 1):
        # Column D contains the series code to match
        # For each year column (H=8 through L=12)
        for col in range(8, 13):  # H=8, I=9, J=10, K=11, L=12
            cell_ref = f"{get_column_letter(col)}{row}"
            
            # Get the year from row 10 of the same column
            year_cell_ref = f"{get_column_letter(col)}10"
            
            # Build INDEX/MATCH formula:
            # =INDEX(Data!$H$21:$L$26, MATCH($D12, Data!$B$21:$B$26, 0), MATCH(H$10, Data!$H$4:$L$4, 0))
            # The series code is in column D of the current row
            # The year is in row 10 of the current column
            
            # Data range for values: columns H-L (8-12), rows data_start to data_end
            # Series code match range: column B (2), rows data_start to data_end
            # Year match range: columns H-L (8-12), row year_header_row (4)
            
            formula = (
                f'=INDEX(Data!${get_column_letter(8)}${data_start}:${get_column_letter(12)}${data_end},'
                f'MATCH(${get_column_letter(4)}{row}, Data!${get_column_letter(series_code_col)}${data_start}:${get_column_letter(series_code_col)}${data_end}, 0),'
                f'MATCH({year_cell_ref}, Data!${get_column_letter(8)}${year_header_row}:${get_column_letter(12)}${year_header_row}, 0))'
            )
            
            task_sheet[cell_ref] = formula

# Save the modified workbook
output_path = '/tmp/gdp_filled.xlsx'
wb.save(output_path)

# Recalculate formulas using LibreOffice
import subprocess
result = subprocess.run(['python', 'recalc.py', output_path], capture_output=True, text=True)
recalc_output = result.stdout

# Check for errors
recalc_result = json.loads(recalc_output)
if recalc_result.get('status') == 'errors_found':
    print(json.dumps({"error": "Formula errors found", "details": recalc_result}))
else:
    # Output the checkpoint with the path to the filled file
    print(json.dumps({"path": output_path}))
