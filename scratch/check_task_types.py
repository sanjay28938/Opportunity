import sqlite3
import sys
from collections import Counter
sys.path.insert(0, '.')

from backend.scripts.phase2b_task_remediator import ALL_REMEDIATION_TASKS

# 1. Authored 73 tasks task_type counts
authored_counts = Counter(t["task_type"] for t in ALL_REMEDIATION_TASKS)
print("Authored 73 tasks task_type counts:")
for ttype, count in sorted(authored_counts.items()):
    print(f"  {ttype}: {count}")
print(f"  TOTAL: {sum(authored_counts.values())}")

# 2. Database distinct task_types
conn = sqlite3.connect("backend/opportunity.db")
cur = conn.cursor()
cur.execute("SELECT task_type, COUNT(*) FROM day_tasks GROUP BY task_type")
db_counts = cur.fetchall()
print("\nDatabase (live) day_tasks task_type counts:")
for ttype, count in db_counts:
    print(f"  {ttype}: {count}")

# Check current task_types of the 73 pilot tasks in DB
authored_ids = [t["id"] for t in ALL_REMEDIATION_TASKS]
cur.execute(f"SELECT task_type, COUNT(*) FROM day_tasks WHERE id IN ({','.join('?' for _ in authored_ids)}) GROUP BY task_type", authored_ids)
pilot_db_counts = cur.fetchall()
print("\nCurrent DB task_type counts for the 73 pilot tasks:")
for ttype, count in pilot_db_counts:
    print(f"  {ttype}: {count}")

conn.close()
