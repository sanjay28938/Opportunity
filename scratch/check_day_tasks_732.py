import sqlite3
conn = sqlite3.connect("backend/opportunity.db")
cur = conn.cursor()
cur.execute("SELECT id, day_id, title FROM day_tasks WHERE id BETWEEN 725 AND 740")
print(cur.fetchall())
conn.close()
