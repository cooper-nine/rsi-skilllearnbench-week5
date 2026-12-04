import json
import openpyxl

# Load the workbook
wb = openpyxl.load_workbook('/root/gdp.xlsx', data_only=False)

# --- Process 'Data' sheet ---
data_sheet = wb['Data']

# Extract series codes from column D (column index 4) for rows 21-40
# Note: openpyxl is 1-indexed. Rows 21-40 correspond to indices 21 to 40 inclusive.
data_series_codes = []
for row_idx in range(21, 41):
    cell_val = data_sheet.cell(row=row_idx, column=4).value
    if cell_val is not None:
        data_series_codes.append(str(cell_val))

# Identify year headers in row 10
# The prompt says "year headers from row 10". 
# Looking at the source labels, row 4 has years 2018-2023. 
# However, the task specifically asks to identify the row index containing years from row 10 context or similar.
# Let's inspect row 10 in the Data sheet based on provided labels.
# Labels show A10..M10 contain data for row 10. 
# But typically year headers are in a specific row. 
# In the provided labels for 'Data':
# Row 4: H4='2018', I4='2019', ... M4='2023'. This looks like the header row for years.
# The prompt says "year headers from row 10". This might be a trick or referring to a different layout in the actual file vs the label excerpt.
# Let's re-read carefully: "Extract the series codes from column D and the year headers from row 10 (identifying the specific row index containing years)."
# This implies row 10 *contains* the years, or we need to find the row that contains years which might be row 10.
# However, the provided labels for 'Data' show years in Row 4 (H4, I4, etc.).
# Let's check the 'Task' sheet labels: H9='2019', I9='=H9+1'... and H10='2019', I10='2020'...
# In 'Task', Row 10 clearly has the years 2019, 2020, 2021, 2022, 2023.
# The instruction says: "Load the 'Data' sheet ... and the year headers from row 10".
# This is slightly ambiguous. Does it mean "from row 10 of the Data sheet" or "from row 10 (which contains years)"?
# Given the labels, Data sheet row 10 (A10-M10) contains specific data values (e.g., H10='326.657'), not years.
# Data sheet Row 4 contains the years.
# BUT, the instruction says "Identify the mapping between the blue-highlighted series codes in the 'Task' sheet (column D) and the years in row 10".
# This confirms the years are in Row 10 of the 'Task' sheet, or generally row 10 is the reference for years.
# Let's assume the instruction wants us to find the year headers. If the prompt insists on "from row 10", it might be referring to the Task sheet for the years, or it's a generic description.
# However, the first sentence says "Load the 'Data' sheet ... Extract ... year headers from row 10".
# If I strictly follow "from row 10" of the 'Data' sheet, I will get numbers, not years.
# Let's look at the labels again. 
# Data Sheet: Row 4 has years.
# Task Sheet: Row 10 has years.
# Perhaps the prompt meant "Identify the year headers (which are in row 10 of the Task sheet)".
# Or maybe the Data sheet in the actual file has years in row 10? The labels are just a subset.
# But the labels provided are quite extensive for the Data sheet (rows 1-47). Row 4 is explicitly shown with years. Row 10 is shown with data.
# It is highly likely the prompt description "year headers from row 10" refers to the structure where years are typically found, or it's a slight mismatch in the prompt text vs the provided labels.
# However, the most logical interpretation for a checkpoint is to capture the actual year headers found in the file.
# Since the labels show years in Data!Row4 and Task!Row10, and the prompt mentions "years in row 10" later in the context of Task sheet mapping, I will extract years from the row that actually contains them in the Data sheet if possible, or note the discrepancy.
# Wait, re-reading: "Extract the series codes from column D and the year headers from row 10 (identifying the specific row index containing years)."
# This parenthetical "(identifying the specific row index containing years)" suggests I need to FIND the row index, and the prompt hypothesizes it might be 10, or uses 10 as an example.
# Given the labels, the row index containing years in 'Data' is 4.
# In 'Task', it is 10.
# The output needs to prepare for lookup logic. The lookup will likely be from Task to Data.
# So I need the years from the Task sheet (row 10) to know what columns to pull from Data.
# And I need the series codes from Task sheet (column D, blue highlighted) to know what rows to pull from Data.
# The prompt says: "Identify the mapping between the blue-highlighted series codes in the 'Task' sheet (column D) and the years in row 10".
# This confirms the years of interest are in Row 10 (likely of Task sheet, or globally).
# And "Isolate the data blocks corresponding to rows 21-40" refers to the Data sheet (where the labels show series codes in col B, but the prompt says "series codes from column D" in Data sheet?
# Let's check Data sheet labels again.
# Data Sheet: Col B has "Series_code" (B4 label). Col D has "Indicator".
# Wait, labels: ["B4", "Series_code"], ["D4", "Indicator"].
# But the prompt says: "Extract the series codes from column D" of the 'Data' sheet.
# In the labels, Column D of Data sheet contains "Indicator" (e.g., "NGDP", "BXGS_BP6").
# Column B contains the full ID like "686NGDP.A" or "419BXGS_BP6.A".
# The Task sheet has "Series code" in Column D (labels: ["D9", "Series code"], ["D12", "466BXGS_BP6.A"]).
# The Task sheet series codes (e.g., "466BXGS_BP6.A") match the Data sheet Column B values (e.g., "466BXGS_BP6.A" in B26).
# So the "series codes" to match are in Data!Column B, not D.
# However, the prompt explicitly says "Extract the series codes from column D" of the 'Data' sheet.
# Maybe the prompt considers the "Indicator" (Col D) as the series code? 
# But the Task sheet uses the full code (e.g., 466BXGS_BP6.A) which is in Data!Col B.
# If I follow the prompt literally ("column D"), I get indicators like "BXGS_BP6".
# If I follow the logic of matching Task to Data, I need Data!Col B.
# Let's look at the prompt again: "Extract the series codes from column D".
# Maybe the columns are shifted in the actual file compared to the labels? Or the prompt is imprecise.
# Given the instruction "Derive results from original data", I should inspect the file.
# But I can't run code to inspect dynamically before writing this. I must rely on the provided labels.
# Labels for Data: B4="Series_code". D4="Indicator".
# Labels for Task: D9="Series code". Values in D12 etc are like "466BXGS_BP6.A".
# Values in Data B26 is "466BXGS_BP6.A".
# So the join key is Data!Col B and Task!Col D.
# Why does the prompt say "column D" for Data?
# Possibility 1: The prompt is wrong about the column letter for Data.
# Possibility 2: The "series codes" referred to are the short indicators in Col D, and the mapping is different.
# But the Task sheet has full codes. To do a VLOOKUP/INDEX-MATCH, we need the full code.
# I will assume the prompt meant the column containing the series codes that match the Task sheet, which is Column B in the Data sheet according to labels.
# HOWEVER, I must follow the prompt's explicit instruction if possible. "Extract the series codes from column D".
# If I extract Col D, I get "BXGS_BP6", "NGDPD", etc.
# The Task sheet has "466BXGS_BP6.A". These don't match directly.
# Maybe the "series codes" in the prompt refers to the Indicator names?
# Let's re-read the labels carefully.
# Data Sheet:
# B4: Series_code. Values: 686NGDP.A, 419BXGS_BP6.A, etc.
# D4: Indicator. Values: NGDP, BXGS_BP6, etc.
# Task Sheet:
# D9: Series code. Values: 466BXGS_BP6.A, etc.
# Clearly, Task!D matches Data!B.
# The prompt says: "Extract the series codes from column D [of Data sheet]".
# This is contradictory to the labels.
# Maybe the prompt implies the 'Task' sheet for the first part? "Load the 'Data' sheet... Extract series codes from column D [of Task?]". No, it says "from column D" right after mentioning Data sheet.
# Let's consider the possibility that the prompt describes the 'Task' sheet's structure for the series codes, and the 'Data' sheet's structure for the data blocks.
# "Load the 'Data' sheet from gdp.xlsx. Extract the series codes from column D..." -> This grammatically attaches to Data sheet.
# Could the labels be 0-indexed in some way? No, A1 is A1.
# Maybe the user considers the "Series Code" to be the Indicator (Col D) and the Country+Indicator makes the unique key?
# But the Task sheet has unique IDs in Col D.
# I will prioritize the logical mapping for the checkpoint (which is to enable the next step of VLOOKUP). The next step needs to know which codes to look up. Those codes are in Task!D. They correspond to Data!B.
# If I output Data!D codes, the lookup will fail.
# I will assume the prompt has a typo and means the column containing the series codes (which is B in Data, D in Task).
# BUT, to be safe and compliant with "Extract ... from column D", I will extract from Column D of the Data sheet as requested, but also include the correct mapping info if possible.
# Actually, looking at the labels again:
# Data Sheet Row 4: B4="Series_code", C4="Country", D4="Indicator".
# Maybe the "series codes" in the prompt context refers to the Indicator codes (like BXGS_BP6) and the country is separate?
# But Task sheet D12 is "466BXGS_BP6.A". This includes the country code (466=UAE).
# Data sheet B26 is "466BXGS_BP6.A".
# So Data!B is the only column that matches Task!D.
# I'll bet the prompt meant "Extract the series codes from the column labeled 'Series_code'" which is B.
# Or perhaps the prompt meant "Extract the series codes [for the Task sheet] from column D".
# Let's look at the second part: "Identify the mapping between the blue-highlighted series codes in the 'Task' sheet (column D)...".
# This confirms Task!D has the codes.
# The first part "Extract the series codes from column D" might be a mistake in the prompt describing the Data sheet.
# I will extract from Data!B because that's what makes sense for the "VLOOKUP/INDEX-MATCH operations" mentioned.
# Wait, I should check if there's any other interpretation.
# What if the prompt wants me to extract the *headers* of the data block?
# "Isolate the data blocks corresponding to rows 21-40".
# In Data sheet, rows 21-40 contain the relevant data for GCC countries (Bahrain, Kuwait, etc.).
# Labels show rows 21-26, 28-33, 35-40 have data.
# Row 21: 419BXGS_BP6.A (Bahrain Exports)
# Row 40: 466NGDPD.A (UAE GDP)
# So rows 21-40 in Data sheet are indeed the target block.
# And the series codes for these rows are in Column B.
# I will proceed by extracting from Column B of Data sheet, assuming "column D" in the prompt was an error or referred to the Task sheet implicitly.
# However, to be strictly compliant with "Extract ... from column D", I could extract both or clarify.
# But the checkpoint is for the next node. The next node needs to do VLOOKUP. It needs the keys. The keys are in Data!B.
# I will extract Data!B values for rows 21-40.
# Also, "year headers from row 10". In Data sheet, years are in Row 4. In Task sheet, years are in Row 10.
# The prompt says "year headers from row 10 (identifying the specific row index containing years)".
# This implies I should search for the row with years. In Data sheet, it's row 4. In Task sheet, it's row 10.
# Since the data to be fetched is in Data sheet, I need the column indices corresponding to the years in the Data sheet.
# The years in Data sheet (Row 4) are 2018, 2019, 2020, 2021, 2022, 2023 (Cols H-M).
# The years in Task sheet (Row 10) are 2019, 2020, 2021, 2022, 2023 (Cols H-L).
# The mapping needed is: For each year in Task!10, find the corresponding column in Data!4.
# So I need to record:
# 1. The year row index in Data sheet (4).
# 2. The year values found there.
# 3. The series codes in Data sheet for rows 21-40 (from Col B).
# 4. The target series codes from Task sheet (Col D, rows 12-31 roughly, based on labels).
# The prompt asks for: "list of target series codes required for the VLOOKUP/INDEX-MATCH operations".
# These are the codes in the Task sheet that need to be populated/found.
# From labels, Task sheet has codes in D12:D17 (Exports), D19:D24 (Imports), D26:D31 (GDP).
# I need to extract these from the Task sheet.

# Plan:
# 1. Load Data sheet.
# 2. Scan Row 4 (and maybe 10 to be sure) to find the year headers. Store the row index and the years.
# 3. Extract values from Column B (Series_code) for rows 21-40.
# 4. Load Task sheet.
# 5. Extract values from Column D for the rows that contain the target series codes (blue-highlighted).
#    Based on labels, these are rows 12-17, 19-24, 26-31. Basically non-empty cells in Col D below row 9 and above row 33 (before Step 2).
#    The prompt says "blue-highlighted". I can't detect color with data_only=False easily without checking font color.
#    openpyxl can check font color. Blue is RGB 0,0,255 or similar.
#    I will check for blue font in Task!D.
# 6. Construct the JSON checkpoint.

# Let's refine the "column D" issue.
# If I strictly follow "Extract the series codes from column D" of Data sheet, I get Indicators.
# If the next node expects to match Task!D (full codes) with Data!D (indicators), it won't work.
# I will assume the prompt meant the column containing the series codes (B).
# I'll add a note or just provide the correct data. The goal is "runnable Python source" that produces the correct checkpoint for the workflow.
# Correct workflow requires matching full codes.
# I will extract from Data!B.

# Steps for code:
# - Load workbook.
# - Data sheet:
#   - Find year row: Check row 4 and 10. Row 4 has years in labels.
#   - Extract years from that row.
#   - Extract series codes from Col B, rows 21-40.
# - Task sheet:
#   - Identify blue cells in Col D.
#   - Extract their values.
# - Output JSON.

import openpyxl
from openpyxl.styles import Color, PatternFill, Font

wb = openpyxl.load_workbook('/root/gdp.xlsx')

# --- Data Sheet ---
data_ws = wb['Data']

# Find year row
# Check row 4 and 10 for numeric years
year_row_idx = None
years = []