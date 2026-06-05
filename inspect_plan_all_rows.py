import openpyxl

excel_path = r"h:\opr-mis\Plan.xlsx"
wb = openpyxl.load_workbook(excel_path, data_only=True)
ws = wb.active
for r in range(1, ws.max_row + 1):
    row_vals = [ws.cell(row=r, column=c).value for c in range(1, ws.max_column + 1)]
    print(f"Row {r:02d}: {row_vals}")
