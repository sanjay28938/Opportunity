import sqlite3
conn = sqlite3.connect("backend/opportunity.db")
cur = conn.cursor()
cur.execute("SELECT id, task_id, hint_level, content FROM task_hints WHERE id BETWEEN 1675 AND 1690")
for r in cur.fetchall():
    print(r)
print("\nCheck if those task_ids exist in day_tasks:")
cur.execute("SELECT id, task_id FROM task_hints WHERE id BETWEEN 1679 AND 1684")
tids = [r[1] for r in cur.fetchall()]
print("task_ids in task_hints:", tids)
cur.execute(f"SELECT id FROM day_tasks WHERE id IN ({','.join(str(t) for t in tids)})")
print("found in day_tasks:", cur.fetchall())
conn.close()
