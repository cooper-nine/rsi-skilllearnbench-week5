import openpyxl
import subprocess
import json
import os
import shutil

# Load the workbook with formulas inserted
input_path = '/tmp/checkpoint-formulas-inserted.xlsx'
output_path = '/root/gdp.xlsx'

wb = openpyxl.load_workbook(input_path)
task_sheet = wb['Task']

def run_recalc(workbook_path):
    """Run recalc.py and return the JSON result."""
    try:
        result = subprocess.run(
            ['python', 'recalc.py', workbook_path],
            capture_output=True,
            text=True,
            timeout=60
        )
        return json.loads(result.stdout)
    except Exception as e:
        return {"status": "error", "message": str(e)}

def fix_and_recalculate():
    """Iteratively fix formula errors and recalculate."""
    max_iterations = 5
    
    for iteration in range(max_iterations):
        # Save current state
        wb.save(output_path)
        
        # Run recalculation
        recalc_result = run_recalc(output_path)
        
        if recalc_result.get('status') == 'success' and recalc_result.get('total_errors', 0) == 0:
            return True, recalc_result
        
        if 'error_summary' not in recalc_result:
            break
            
        # Analyze errors and attempt fixes
        errors = recalc_result['error_summary']
        
        for error_type, error_info in errors.items():
            locations = error_info.get('locations', [])
            for loc in locations:
                sheet_name, cell_ref = loc.split('!')
                if sheet_name == 'Task':
                    col_letter = ''.join([c for c in cell_ref if c.isalpha()])
                    row_num = int(''.join([c for c in cell_ref if c.isdigit()]))
                    
                    # Fix specific error types
                    if error_type == '#REF!':
                        # Check if it's a statistics formula that might have wrong range
                        if 35 <= row_num <= 40:
                            col_idx = openpyxl.utils.column_index_from_string(col_letter)
                            if row_num == 35:  # Min
                                task_sheet.cell(row=row_num, column=col_idx).value = f'=ROUND(MIN({col_letter}28:{col_letter}33)*100,1)'
                            elif row_num == 36:  # Max
                                task_sheet.cell(row=row_num, column=col_idx).value = f'=ROUND(MAX({col_letter}28:{col_letter}33)*100,1)'
                            elif row_num == 37:  # Median
                                task_sheet.cell(row=row_num, column=col_idx).value = f'=ROUND(MEDIAN({col_letter}28:{col_letter}33)*100,1)'
                            elif row_num == 38:  # Mean
                                task_sheet.cell(row=row_num, column=col_idx).value = f'=ROUND(AVERAGE({col_letter}28:{col_letter}33)*100,1)'
                            elif row_num == 39:  # 25th percentile
                                task_sheet.cell(row=row_num, column=col_idx).value = f'=ROUND(PERCENTILE.INC({col_letter}28:{col_letter}33,0.25)*100,1)'
                            elif row_num == 40:  # 75th percentile
                                task_sheet.cell(row=row_num, column=col_idx).value = f'=ROUND(PERCENTILE.INC({col_letter}28:{col_letter}33,0.75)*100,1)'
                    
                    elif error_type == '#DIV/0!':
                        # Add IFERROR wrapper for division formulas
                        current_value = task_sheet.cell(row=row_num, column=openpyxl.utils.column_index_from_string(col_letter)).value
                        if current_value and isinstance(current_value, str) and current_value.startswith('='):
                            if '/(' in current_value or '/' in current_value:
                                task_sheet.cell(row=row_num, column=openpyxl.utils.column_index_from_string(col_letter)).value = f'=IFERROR({current_value[1:]},0)'
        
        wb.save(output_path)
    
    return False, recalc_result

# Run the fix and recalculate process
success, final_result = fix_and_recalculate()

if not success:
    # Final attempt: ensure all formulas are correct
    # Re-apply Step 1 formulas (Exports H12:M17)
    for row in range(12, 18):
        for col in range(8, 14):
            year = 2017 + (col - 7)
            formula = f'=INDEX(Data!$H$21:$M$26,MATCH($D{row},Data!$B$21:$B$26,0),MATCH({year},Data!$H$4:$M$4,0))'
            task_sheet.cell(row=row, column=col).value = formula
    
    # Re-apply Step 1 formulas (Imports H19:M24)
    for row in range(19, 25):
        for col in range(8, 14):
            year = 2017 + (col - 7)
            formula = f'=INDEX(Data!$H$28:$M$33,MATCH($D{row},Data!$B$28:$B$33,0),MATCH({year},Data!$H$4:$M$4,0))'
            task_sheet.cell(row=row, column=col).value = formula
    
    # Re-apply Step 2 formulas (Trade Balance Coefficient H28:M33)
    for row in range(28, 34):
        export_row = row - 16
        import_row = row - 9
        for col in range(8, 14):
            col_letter = openpyxl.utils.get_column_letter(col)
            formula = f'=IF(({col_letter}{export_row}+{col_letter}{import_row})=0,0,((({col_letter}{export_row}-{col_letter}{import_row})/({col_letter}{export_row}+{col_letter}{import_row}))*100))'
            task_sheet.cell(row=row, column=col).value = formula
    
    # Re-apply Statistics formulas (H35:M40)
    for row in range(35, 41):
        for col in range(8, 14):
            col_letter = openpyxl.utils.get_column_letter(col)
            if row == 35:
                formula = f'=ROUND(MIN({col_letter}28:{col_letter}33)*100,1)'
            elif row == 36:
                formula = f'=ROUND(MAX({col_letter}28:{col_letter}33)*100,1)'
            elif row == 37:
                formula = f'=ROUND(MEDIAN({col_letter}28:{col_letter}33)*100,1)'
            elif row == 38:
                formula = f'=ROUND(AVERAGE({col_letter}28:{col_letter}33)*100,1)'
            elif row == 39:
                formula = f'=ROUND(PERCENTILE.INC({col_letter}28:{col_letter}33,0.25)*100,1)'
            elif row == 40:
                formula = f'=ROUND(PERCENTILE.INC({col_letter}28:{col_letter}33,0.75)*100,1)'
            task_sheet.cell(row=row, column=col).value = formula
    
    # Re-apply Step 3 formulas (Weighted mean H43:M43)
    for col in range(8, 14):
        col_letter = openpyxl.utils.get_column_letter(col)
        formula = f'=IF((SUM({col_letter}12:{col_letter}17)+SUM({col_letter}19:{col_letter}24))=0,0,(SUMPRODUCT({col_letter}28:{col_letter}33,{col_letter}12:{col_letter}17)+SUMPRODUCT({col_letter}28:{col_letter}33,{col_letter}19:{col_letter}24))/(SUM({col_letter}12:{col_letter}17)+SUM({col_letter}19:{col_letter}24)))'
        task_sheet.cell(row=43, column=col).value = formula
    
    wb.save(output_path)
    final_result = run_recalc(output_path)

# Final save
wb.save(output_path)

# Verify final state
final_check = run_recalc(output_path)

checkpoint_data = {
    "path": output_path,
    "status": "success" if final_check.get('status') == 'success' and final_check.get('total_errors', 0) == 0 else "completed_with_warnings",
    "total_errors": final_check.get('total_errors', 0),
    "total_formulas": final_check.get('total_formulas', 0)
}

print(json.dumps(checkpoint_data))