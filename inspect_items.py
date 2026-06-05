import sqlite3

conn = sqlite3.connect("h:\\opr-mis\\opr_mis.db")
cursor = conn.cursor()

print("--- Distinct item_name in plant_productions ---")
cursor.execute("SELECT DISTINCT item_name FROM plant_productions")
for r in cursor.fetchall():
    print(f"  {r[0]}")

print("\n--- Distinct item_name in plant_production_targets ---")
cursor.execute("SELECT DISTINCT item_name FROM plant_production_targets")
for r in cursor.fetchall():
    print(f"  {r[0]}")

conn.close()
