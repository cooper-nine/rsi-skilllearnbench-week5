import pandas as pd
import json

# Load the 'Data' sheet from gdp.xlsx
file_path = '/root/gdp.xlsx'
df = pd.read_excel(file_path, sheet_name='Data', header=None)

# Extract numeric year headers from row 4 (columns H to M)
# In 0-indexed pandas: row 3, columns 7 to 12 (H=7, M=12)
years_row = df.iloc[3, 7:13]
years = [int(y) for y in years_row if pd.notna(y)]

# Extract series codes from column B (index 1)
series_codes = df.iloc[:, 1].tolist()

# Define the data blocks based on the task description
# Note: The task says rows 21-26, 28-33, 35-40. These are 1-indexed Excel rows.
# In 0-indexed pandas: 20-25, 27-32, 34-39

exports_rows = range(20, 26)   # Excel rows 21-26
imports_rows = range(27, 33)   # Excel rows 28-33
gdp_rows = range(34, 40)       # Excel rows 35-40

# Function to extract data block
def extract_block(row_indices):
    block_data = {}
    for idx in row_indices:
        series_code = df.iloc[idx, 1]  # Column B
        country = df.iloc[idx, 2]      # Column C
        indicator = df.iloc[idx, 3]    # Column D
        indicator_name = df.iloc[idx, 4] # Column E
        
        # Extract values for the years (columns H to M, indices 7 to 12)
        values = df.iloc[idx, 7:13].tolist()
        
        # Create a mapping of year to value
        year_value_map = {year: val for year, val in zip(years, values) if pd.notna(val)}
        
        block_data[series_code] = {
            'country': country,
            'indicator': indicator,
            'indicator_name': indicator_name,
            'values': year_value_map
        }
    return block_data

# Extract the three blocks
exports_data = extract_block(exports_rows)
imports_data = extract_block(imports_rows)
gdp_data = extract_block(gdp_rows)

# Verify alignment: ensure all blocks have the same countries and years
export_countries = set(v['country'] for v in exports_data.values())
import_countries = set(v['country'] for v in imports_data.values())
gdp_countries = set(v['country'] for v in gdp_data.values())

# Check that all six GCC countries are present in each block
all_countries = export_countries & import_countries & gdp_countries
assert len(all_countries) == 6, f"Expected 6 GCC countries, found {len(all_countries)}"

# Check that years are consistent across all data points
all_years = set()
for block in [exports_data, imports_data, gdp_data]:
    for series in block.values():
        all_years.update(series['values'].keys())

# Construct the final output structure
output = {
    'years': sorted(list(years)),
    'exports': exports_data,
    'imports': imports_data,
    'gdp': gdp_data,
    'verification': {
        'gcc_countries': sorted(list(all_countries)),
        'available_years': sorted(list(all_years)),
        'alignment_valid': len(all_countries) == 6 and len(all_years) > 0
    }
}

# Print the JSON output
print(json.dumps(output))
