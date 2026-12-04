import pandas as pd
import json

# Load the 'Data' sheet from gdp.xlsx
file_path = '/root/gdp.xlsx'
df = pd.read_excel(file_path, sheet_name='Data', header=None)

# Extract numeric year headers from row 4 (columns H to M) - 0-indexed: row 3, cols 7-12
years = df.iloc[3, 7:13].tolist()
years = [int(y) for y in years]

# Extract series codes from column B (0-indexed: col 1)
series_codes = df.iloc[:, 1].tolist()

# Define the data blocks
exports_rows = list(range(20, 26))  # rows 21-26 (0-indexed: 20-25)
imports_rows = list(range(27, 33))  # rows 28-33 (0-indexed: 27-32)
gdp_rows = list(range(34, 40))      # rows 35-40 (0-indexed: 34-39)

# Function to extract data block
def extract_block(row_indices):
    block_data = {}
    for idx in row_indices:
        if idx < len(df):
            series_code = df.iloc[idx, 1]  # Column B
            country = df.iloc[idx, 2]      # Column C
            values = df.iloc[idx, 7:13].tolist()  # Columns H-M
            
            # Convert values to numeric, handling non-numeric cells
            numeric_values = []
            for v in values:
                try:
                    numeric_values.append(float(v))
                except (ValueError, TypeError):
                    numeric_values.append(None)
            
            block_data[str(series_code)] = {
                'country': str(country),
                'years': {str(years[i]): numeric_values[i] for i in range(len(years))}
            }
    return block_data

# Extract each block
exports_data = extract_block(exports_rows)
imports_data = extract_block(imports_rows)
gdp_data = extract_block(gdp_rows)

# Compile the final result
result = {
    'years': years,
    'exports': exports_data,
    'imports': imports_data,
    'gdp': gdp_data
}

# Print the JSON output
print(json.dumps(result))
