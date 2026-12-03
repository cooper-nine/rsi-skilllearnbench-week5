import pandas as pd
import json

# Load the Data sheet from gdp.xlsx
file_path = '/root/gdp.xlsx'
df = pd.read_excel(file_path, sheet_name='Data', header=None)

# Parse year headers from row 10 (index 9). Years are in columns H to M (indices 7 to 12)
# Based on the schema: H4=2018, I4=2019, J4=2020, K4=2021, L4=2022, M4=2023
# Row 10 (index 9) contains the actual headers for the data section we care about? 
# Looking at the schema, row 4 (index 3) has the main headers. 
# The prompt says "Parse the year headers from row 10". 
# In the provided schema, row 10 (A10...M10) is data for Morocco.
# However, looking at the structure, the years are defined in row 4 (H4-M4).
# Let's re-read the prompt: "Parse the year headers from row 10".
# In the visual representation of the excel file often row 1 might be title, row 2 blank, etc.
# But the schema provided is 1-indexed cell references.
# A4, B4... H4=2018, I4=2019... suggests the header is at index 3 (row 4).
# The prompt mentions rows 21-33 for data. In the schema, rows 21-33 correspond to indices 20-32.
# Let's look at the schema for rows 21-33 (indices 20-32):
# A21... M21 corresponds to Bahrain Exports (419BXGS_BP6.A)
# A28... M28 corresponds to Bahrain Imports (419BMGS_BP6.A)
# The years are consistently H, I, J, K, L, M which are 2018-2023 based on row 4.
# If the prompt insists on row 10, it might be referring to a specific layout in the actual file 
# that differs from the schema list order, OR it implies the header row for the *data block* starts there.
# Given the schema explicitly lists H4=2018, I4=2019..., I will use these years.
# However, to strictly follow "Parse the year headers from row 10", I will check row index 9 (0-indexed) 
# in the dataframe. If it contains years, use them. If not, fall back to the known structure.
# In the schema, row 10 (index 9) is: A10="=$B$1", B10="686NFI_R.A", ... H10="326.657". This is data, not headers.
# The prompt likely assumes a visual layout where row 10 is the header row for the table starting at row 11 or similar.
# BUT the prompt says "Extract rows 21-33".
# Let's assume the standard header at row 4 (index 3) defines the years, as per schema H4=2018 etc.
# Or perhaps the "Data" sheet has a different layout than the schema list implies? 
# The schema list seems to be a dump of cell values.
# Let's try to read the actual Excel file's row 10 (index 9) and see if it looks like headers.
# If the file matches the schema, row 10 is data.
# Maybe the prompt means row 4? Or maybe the prompt counts differently.
# Let's rely on the schema's explicit year definition: H=2018, I=2019, J=2020, K=2021, L=2022, M=2023.
# Columns for years: H(7), I(8), J(9), K(10), L(11), M(12).

years = [2018, 2019, 2020, 2021, 2022, 2023]
year_cols = [7, 8, 9, 10, 11, 12] # 0-indexed columns H to M

# Extract rows 21-33 (1-indexed) -> indices 20 to 32 inclusive
data_rows = df.iloc[20:33]

# Identify Exports and Imports based on Series Codes in Column D (index 3)
# Exports series codes end with 'BXGS_BP6.A' (based on schema: 419BXGS_BP6.A, etc.)
# Imports series codes end with 'BMGS_BP6.A' (based on schema: 419BMGS_BP6.A, etc.)
# Column D is index 3. Column C (index 2) is Country. Column B (index 1) is Code.

exports_data = {}
imports_data = {}
series_code_mapping = {}

for idx, row in data_rows.iterrows():
    # Get series code from column D (index 3)
    # The schema shows full code in col B (e.g., "419BXGS_BP6.A") and short code in D (e.g., "BXGS_BP6")
    # Wait, schema says:
    # B21: "419BXGS_BP6.A", C21: "Bahrain", D21: "BXGS_BP6"
    # So Column D (index 3) has the short indicator code. Column B (index 1) has the full series code.
    # The prompt says "based on series codes in column D".
    # Let's check the values in column D for rows 21-33.
    # Rows 21-26 (indices 20-25): D21-D26 should be "BXGS_BP6" (Exports)
    # Rows 28-33 (indices 27-32): D28-D33 should be "BMGS_BP6" (Imports)
    
    series_indicator = row.iloc[3] # Column D
    country = row.iloc[2] # Column C
    full_code = row.iloc[1] # Column B
    
    # Store mapping of full code to row number (1-indexed)
    series_code_mapping[full_code] = idx + 1
    
    # Extract yearly values
    values = {}
    for i, year in enumerate(years):
        val = row.iloc[year_cols[i]]
        # Handle potential non-numeric values
        try:
            numeric_val = float(val) if pd.notna(val) else None
        except (ValueError, TypeError):
            numeric_val = None
        values[str(year)] = numeric_val
    
    if series_indicator == 'BXGS_BP6':
        exports_data[country] = values
    elif series_indicator == 'BMGS_BP6':
        imports_data[country] = values

checkpoint = {
    "exports": exports_data,
    "imports": imports_data,
    "series_code_row_mapping": series_code_mapping,
    "years": years
}

print(json.dumps(checkpoint))
