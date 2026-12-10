import sqlite3
import json

conn = sqlite3.connect("backend/opportunity.db")
conn.row_factory = sqlite3.Row
cur = conn.cursor()

domains = [
    ("Python Developer", 2, 1, 14),
    ("Java Developer", 1, 547, 560),
    ("Full Stack Web Developer", 3, 183, 196),
    ("Data Analyst", 4, 365, 378),
    ("Forward Deployed Engineer", 5, 729, 742),
]

all_pilot_day_ids = []
for name, dom_id, start_id, end_id in domains:
    all_pilot_day_ids.extend(range(start_id, end_id + 1))

print(f"Total pilot days: {len(all_pilot_day_ids)}")

# Query tasks for these day IDs
tasks = cur.execute(
    f"""
    SELECT dt.*, cd.day_number, cd.title as day_title, cw.domain_id, d.name as domain_name, cw.week_number
    FROM day_tasks dt
    JOIN curriculum_days cd ON dt.day_id = cd.id
    JOIN curriculum_weeks cw ON cd.week_id = cw.id
    JOIN domains d ON cw.domain_id = d.id
    WHERE dt.day_id IN ({','.join(map(str, all_pilot_day_ids))})
    ORDER BY cw.domain_id, dt.day_id, dt.order_index
    """
).fetchall()

print(f"Total tasks found in pilot days: {len(tasks)}")

domain_tasks = {}
for t in tasks:
    dname = t["domain_name"]
    domain_tasks.setdefault(dname, []).append(dict(t))

for dname, dtasks in domain_tasks.items():
    print(f"\n{dname}: {len(dtasks)} tasks across 14 days")
    days_with_tasks = set(t["day_id"] for t in dtasks)
    print(f"  Days covered: {len(days_with_tasks)} / 14")
    # check tasks per day
    day_counts = {}
    for t in dtasks:
        day_counts[t["day_id"]] = day_counts.get(t["day_id"], 0) + 1
    print(f"  Tasks per day distribution: {sorted(day_counts.items())}")

# Check task hints
task_ids = [t["id"] for t in tasks]
hints = cur.execute(
    f"SELECT * FROM task_hints WHERE task_id IN ({','.join(map(str, task_ids))}) ORDER BY task_id, hint_level"
).fetchall()
print(f"\nTotal hints for pilot tasks: {len(hints)}")

# Check student task attempts
attempts = cur.execute(
    f"SELECT * FROM student_task_attempts WHERE task_id IN ({','.join(map(str, task_ids))})"
).fetchall()
print(f"Total student task attempts on pilot tasks: {len(attempts)}")
for a in attempts:
    print(f"  Attempt ID {a['id']}: user_id={a['user_id']}, task_id={a['task_id']}, is_submitted={a['is_submitted']}, score={a['auto_grade_score']}")

conn.close()
