import openpyxl

excel_path = r"h:\opr-mis\Plan.xlsx"
wb = openpyxl.load_workbook(excel_path, data_only=True)
print("Sheets in Plan.xlsx:", wb.sheetnames)

for name in wb.sheetnames:
    ws = wb[name]
    print(f"\n--- Sheet: {name} (Rows: {ws.max_row}, Cols: {ws.max_column}) ---")
    # Let's print the first 25 rows and 15 columns of data to see the layout
    for r in range(1, min(ws.max_row + 1, 26)):
        row_vals = [ws.cell(row=r, column=c).value for c in range(1, min(ws.max_column + 1, 16))]
        if any(v is not None for v in row_vals):
            print(f"Row {r:02d}: {row_vals}")
