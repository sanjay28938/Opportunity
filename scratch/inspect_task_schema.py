import sqlite3

conn = sqlite3.connect("backend/opportunity.db")
cur = conn.cursor()

tables = [t[0] for t in cur.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
print("All tables in opportunity.db:")
for t in sorted(tables):
    print(" -", t)

# Look for practical tasks or tasks table
task_tables = [t for t in tables if "task" in t or "practical" in t or "exercise" in t]
print("\nTask related tables:", task_tables)

for t in task_tables:
    print(f"\nSchema of {t}:")
    cols = cur.execute(f"PRAGMA table_info({t})").fetchall()
    for col in cols:
        print(f"  {col[1]}: {col[2]} (pk={col[5]}, notnull={col[3]})")
    row_count = cur.execute(f"SELECT count(1) FROM {t}").fetchone()[0]
    print(f"  Total rows: {row_count}")

conn.close()
