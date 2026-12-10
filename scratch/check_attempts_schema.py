import sqlite3
conn = sqlite3.connect('backend/opportunity.db')
cur = conn.cursor()
cur.execute("PRAGMA table_info(student_task_attempts)")
for col in cur.fetchall():
    print(col)
conn.close()
