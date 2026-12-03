import pandas as pd
import json

# Read the Excel file
input_file = '/root/gdp.xlsx'

# Load all sheets to inspect structure
all_sheets = pd.read_excel(input_file, sheet_name=None)

# Extract data from 'Data' sheet
data_sheet = all_sheets['Data']

# Extract series codes from column D (rows 21-40, which are indices 20-39 in 0-based)
# Column D is index 3
series_codes = data_sheet.iloc[20:40, 3].tolist()

# Extract year headers from row 10 (index 9)
# Based on the schema, row 10 contains years starting from column H (index 7)
row_10 = data_sheet.iloc[9].tolist()
year_headers = [str(int(float(x))) if pd.notna(x) and isinstance(x, (int, float)) else str(x) for x in row_10[7:]]

# Load 'Task' sheet
task_sheet = all_sheets['Task']

# Extract target lookup coordinates from Task sheet
# The task mentions blue highlighted conditions - we need to identify the mapping
# From the sources, we can see the Task sheet has specific cells with formulas and values
# We need to extract the lookup requirements

# Extract the task definitions (rows 12-17, 19-24, 26-31 for Step 1)
# These define the Code, Country, Series code mappings needed for VLOOKUP

task_data = []

# Step 1: Exports (rows 12-17, indices 11-16)
for idx in range(11, 17):
    row = task_sheet.iloc[idx]
    task_data.append({
        'step': 'Step 1',
        'type': 'Exports',
        'code': int(row.iloc[1]) if pd.notna(row.iloc[1]) else None,
        'country': row.iloc[2],
        'series_code': row.iloc[3],
        'indicator_name': row.iloc[4],
        'units': row.iloc[5],
        'scale': row.iloc[6]
    })

# Step 1: Imports (rows 19-24, indices 18-23)
for idx in range(18, 24):
    row = task_sheet.iloc[idx]
    task_data.append({
        'step': 'Step 1',
        'type': 'Imports',
        'code': int(row.iloc[1]) if pd.notna(row.iloc[1]) else None,
        'country': row.iloc[2],
        'series_code': row.iloc[3],
        'indicator_name': row.iloc[4],
        'units': row.iloc[5],
        'scale': row.iloc[6]
    })

# Step 1: GDP (rows 26-31, indices 25-30)
for idx in range(25, 31):
    row = task_sheet.iloc[idx]
    task_data.append({
        'step': 'Step 1',
        'type': 'GDP',
        'code': int(row.iloc[1]) if pd.notna(row.iloc[1]) else None,
        'country': row.iloc[2],
        'series_code': row.iloc[3],
        'indicator_name': row.iloc[4],
        'units': row.iloc[5],
        'scale': row.iloc[6]
    })

# Step 2: Calculate rows (rows 35-40, indices 34-39)
calc_rows = []
for idx in range(34, 40):
    row = task_sheet.iloc[idx]
    calc_rows.append({
        'step': 'Step 2',
        'code_ref': row.iloc[1],  # Formula reference like =B12
        'country_ref': row.iloc[2],
        'indicator': row.iloc[4],
        'units': row.iloc[5],
        'scale': row.iloc[6]
    })

# Step 3 summary stats (rows 42-47, indices 41-46)
summary_stats = []
for idx in range(41, 47):
    row = task_sheet.iloc[idx]
    summary_stats.append({
        'step': 'Step 3',
        'region': row.iloc[2],
        'statistic': row.iloc[4]
    })

# Weighted mean (row 50, index 49)
weighted_mean = {
    'step': 'Step 3',
    'region': task_sheet.iloc[49, 2],
    'statistic': task_sheet.iloc[49, 4]
}

# Create the checkpoint output
checkpoint = {
    'series_codes_from_data_sheet': series_codes,
    'year_headers': year_headers,
    'task_lookup_mappings': task_data,
    'calculation_rows': calc_rows,
    'summary_statistics': summary_stats,
    'weighted_mean': weighted_mean,
    'data_sheet_columns': list(data_sheet.columns),
    'task_sheet_columns': list(task_sheet.columns)
}

print(json.dumps(checkpoint))
