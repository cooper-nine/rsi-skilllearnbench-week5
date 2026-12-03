import pandas as pd
import json

# Load the Data sheet from gdp.xlsx
df = pd.read_excel('/root/gdp.xlsx', sheet_name='Data', header=None)

# Extract year headers from row 10 (index 9). Years start from column H (index 7) based on the schema.
# Schema shows: H4=2018, I4=2019, J4=2020, K4=2021, L4=2022, M4=2023
# Row 10 contains the actual year values for the data section.
year_row = df.iloc[9]
years = []
for col in range(7, 13):  # Columns H to M (indices 7 to 12)
    val = year_row[col]
    if pd.notna(val):
        years.append(str(int(val)) if isinstance(val, (int, float)) else str(val))

# Extract series codes from column D (index 3) for rows 21-40 (indices 20-39)
# Note: The prompt says "rows 21-40", which in 1-based Excel indexing corresponds to indices 20-39 in 0-based Python.
series_codes = []
countries = []
indicators = []
full_series_codes = [] # Column B contains the full code like "419BXGS_BP6.A"

for idx in range(20, 40):
    if idx < len(df):
        row = df.iloc[idx]
        # Column D (index 3) is the short series code (e.g., "BXGS_BP6")
        short_code = row[3]
        # Column B (index 1) is the full series code (e.g., "419BXGS_BP6.A")
        full_code = row[1]
        country = row[2]
        indicator = row[4] # Indicator Name
        
        if pd.notna(short_code):
            series_codes.append(str(short_code))
            full_series_codes.append(str(full_code))
            countries.append(str(country) if pd.notna(country) else "")
            indicators.append(str(indicator) if pd.notna(indicator) else "")

# Identify specific series codes for Net Exports and GDP
# Net Exports = Exports - Imports
# Exports Indicator: "Balance of Payments, Current Account, Goods and Services, Credit (BPM6)" -> Code: BXGS_BP6
# Imports Indicator: "Balance of Payments, Current Account, Goods and Services, Debit (BPM6)" -> Code: BMGS_BP6
# GDP Indicator: "Gross domestic product in US dollars" -> Code: NGDPD

target_exports_code = "BXGS_BP6"
target_imports_code = "BMGS_BP6"
target_gdp_code = "NGDPD"

exports_full_codes = []
imports_full_codes = []
gdp_full_codes = []

for i, code in enumerate(series_codes):
    if code == target_exports_code:
        exports_full_codes.append(full_series_codes[i])
    elif code == target_imports_code:
        imports_full_codes.append(full_series_codes[i])
    elif code == target_gdp_code:
        gdp_full_codes.append(full_series_codes[i])

# Extract the values matrix for rows 21-40, columns H-M (indices 7-12)
values_matrix = []
for idx in range(20, 40):
    if idx < len(df):
        row_vals = []
        for col in range(7, 13):
            val = df.iloc[idx, col]
            if pd.isna(val):
                row_vals.append(None)
            else:
                # Try to convert to float if possible, else keep as string
                try:
                    row_vals.append(float(val))
                except (ValueError, TypeError):
                    row_vals.append(str(val))
        values_matrix.append(row_vals)

checkpoint = {
    "years": years,
    "series_codes_short": series_codes,
    "series_codes_full": full_series_codes,
    "countries": countries,
    "indicators": indicators,
    "values_matrix": values_matrix,
    "required_codes": {
        "exports": target_exports_code,
        "imports": target_imports_code,
        "gdp": target_gdp_code
    },
    "identified_full_codes": {
        "exports": exports_full_codes,
        "imports": imports_full_codes,
        "gdp": gdp_full_codes
    }
}

print(json.dumps(checkpoint))