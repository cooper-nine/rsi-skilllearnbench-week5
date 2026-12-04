import openpyxl
import json

wb = openpyxl.load_workbook('/root/gdp.xlsx')
task_sheet = wb['Task']

# Target ranges: H12:L17 (Exports), H19:L24 (Imports), H26:L31 (GDP)
# Data sheet structure:
# Years in row 4 (H4:M4) -> columns 8-13
# Series codes in column B
# Exports: rows 21-26
# Imports: rows 28-33
# GDP: rows 35-40

# Define the blocks
blocks = [
    {"range": "H12:L17", "start_row": 12, "end_row": 17, "data_start": 21, "data_end": 26},
    {"range": "H19:L24", "start_row": 19, "end_row": 24, "data_start": 28, "data_end": 33},
    {"range": "H26:L31", "start_row": 26, "end_row": 31, "data_start": 35, "data_end": 40}
]

for block in blocks:
    start_row = block["start_row"]
    end_row = block["end_row"]
    data_start = block["data_start"]
    data_end = block["data_end"]
    
    for row_offset in range(end_row - start_row + 1):
        task_row = start_row + row_offset
        data_row = data_start + row_offset
        
        # Formula for H12 (first cell of first block):
        # =INDEX(Data!$H$21:$M$26, MATCH($D12, Data!$B$21:$B$26, 0), MATCH(H$9, Data!$H$4:$M$4, 0))
        
        # For each year column (H=8, I=9, J=10, K=11, L=12)
        for col_offset in range(5):
            excel_col = 8 + col_offset  # H=8, I=9, J=10, K=11, L=12
            year_cell = task_sheet.cell(row=9, column=excel_col)
            
            # Build the formula
            # INDEX range: Data!$H${data_start}:$M${data_end}
            # MATCH lookup for series code: $D{task_row} against Data!$B${data_start}:$B${data_end}
            # MATCH lookup for year: {year_cell} against Data!$H$4:$M$4
            
            formula = f'=INDEX(Data!$H${data_start}:$M${data_end}, MATCH($D{task_row}, Data!$B${data_start}:$B${data_end}, 0), MATCH({year_cell.coordinate}, Data!$H$4:$M$4, 0))'
            
            target_cell = task_sheet.cell(row=task_row, column=excel_col)
            target_cell.value = formula

wb.save('/root/gdp.xlsx')

print(json.dumps({"path": "/root/gdp.xlsx"}))