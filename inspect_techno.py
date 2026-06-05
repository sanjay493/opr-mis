import pandas as pd
import re

excel_path = "technopara APRIL-2026.xlsx"
df = pd.read_excel(excel_path, sheet_name="page 1-8")

# Let's search for parameter names in the first column
# Print all rows that contain "coke rate", "cdi", "fuel rate", "productivity", "energy" case insensitively
search_terms = ["coke rate", "cdi", "coal dust", "fuel rate", "productivity", "energy", "sec", "s.e.c."]

print("=== SEARCHING TECHNO-ECONOMIC PARAMETERS IN page 1-8 ===")
for idx, row in df.iterrows():
    val = str(row.iloc[0])
    if any(term in val.lower() for term in search_terms):
        # Print row index, parameter name, unit (col 1), and first few data columns
        print(f"Row {idx:03d} | {val[:30]:<30} | Unit: {row.iloc[1]} | Apr: {row.iloc[7]}")
