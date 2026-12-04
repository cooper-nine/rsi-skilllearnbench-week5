import pandas as pd
import json

# Load the 'Data' sheet from gdp.xlsx
df = pd.read_excel('/root/gdp.xlsx', sheet_name='Data', header=None)

# Extract numeric year headers from row 4 (columns H to M, which are indices 7 to 12)
years = [int(df.iloc[3, col]) for col in range(7, 13)]

# Extract series codes from column B (index 1)
# Export values are in rows 21-26 (indices 20-25)
export_series_codes = df.iloc[20:26, 1].tolist()

# Import values are in rows 28-33 (indices 27-32)
import_series_codes = df.iloc[27:33, 1].tolist()

# Extract Export values (rows 21-26, columns H-M)
export_values = []
for row_idx in range(20, 26):
    row_data = df.iloc[row_idx, 7:13].tolist()
    export_values.append(row_data)

# Extract Import values (rows 28-33, columns H-M)
import_values = []
for row_idx in range(27, 33):
    row_data = df.iloc[row_idx, 7:13].tolist()
    import_values.append(row_data)

# Create the checkpoint dictionary
checkpoint = {
    "years": years,
    "export_series_codes": export_series_codes,
    "import_series_codes": import_series_codes,
    "exports": export_values,
    "imports": import_values
}

# Print the JSON checkpoint
print(json.dumps(checkpoint))
