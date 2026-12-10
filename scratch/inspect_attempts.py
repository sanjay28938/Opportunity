import sqlite3

conn = sqlite3.connect("backend/opportunity.db")
conn.row_factory = sqlite3.Row
attempts = conn.execute("SELECT * FROM student_task_attempts").fetchall()
for a in attempts:
    print("Attempt:", dict(a))
    # Check corresponding task
    t = conn.execute("SELECT id, day_id, task_key, title FROM day_tasks WHERE id = ?", (a["task_id"],)).fetchone()
    print("  Task:", dict(t) if t else "Not found")
conn.close()
