import sqlite3
import sys
sys.path.insert(0, '.')
from backend.scripts.phase2b_task_remediator import ALL_REMEDIATION_TASKS

conn = sqlite3.connect("backend/opportunity.db")
cur = conn.cursor()

authored_ids = set(t["id"] for t in ALL_REMEDIATION_TASKS)

cur.execute("SELECT id, day_id, task_key, task_type, title FROM day_tasks WHERE task_type != 'write_code'")
non_write = cur.fetchall()

print(f"Total non-'write_code' tasks in DB currently: {len(non_write)}")
for r in non_write:
    is_pilot = r[0] in authored_ids
    print(f"  Task {r[0]} (day {r[1]}): [{r[3]}] {r[4]} {'(TARGET PILOT)' if is_pilot else '(UNRELATED)'}")

conn.close()
