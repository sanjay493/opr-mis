import pandas as pd

excel_path = "technopara APRIL-2026.xlsx"
xls = pd.ExcelFile(excel_path)

with open("excel_structure.txt", "w") as f:
    f.write(f"Sheet names: {xls.sheet_names}\n\n")
    
    for sheet in ["page-9", "page 1-8"]:
        if sheet in xls.sheet_names:
            df = pd.read_excel(excel_path, sheet_name=sheet)
            f.write(f"=== SHEET: {sheet} ===\n")
            f.write(f"Shape: {df.shape}\n")
            f.write("Columns:\n")
            f.write(str(df.columns.tolist()) + "\n\n")
            f.write("First 100 rows:\n")
            f.write(df.iloc[:100, :15].to_string() + "\n\n")
            f.write("-" * 80 + "\n\n")
            
print("Wrote structure to excel_structure.txt")
