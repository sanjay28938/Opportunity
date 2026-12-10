import sqlite3
conn = sqlite3.connect('backend/opportunity.db')
cur = conn.cursor()
cur.execute("PRAGMA table_info(task_hints)")
for col in cur.fetchall():
    print(col)
conn.close()
