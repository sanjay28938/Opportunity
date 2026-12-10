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

all_curriculum = {}

for dname, dom_id, start_day, end_day in domains:
    cur.execute(
        f"""
        SELECT cd.id, cd.week_id, cd.day_number, cd.title, cd.goal, cd.status, cw.week_number
        FROM curriculum_days cd
        JOIN curriculum_weeks cw ON cd.week_id = cw.id
        WHERE cd.id BETWEEN {start_day} AND {end_day}
        ORDER BY cd.id
        """
    )
    days = [dict(r) for r in cur.fetchall()]
    
    for d in days:
        cur.execute(
            """
            SELECT id, title, order_index, difficulty, tier, is_core
            FROM concepts
            WHERE day_id = ? AND status != 'archived'
            ORDER BY order_index
            """,
            (d["id"],)
        )
        d["active_concepts"] = [dict(r) for r in cur.fetchall()]
        
        # Also get existing task(s) for this day
        cur.execute(
            """
            SELECT id, task_key, task_type, title, order_index
            FROM day_tasks
            WHERE day_id = ?
            ORDER BY order_index
            """,
            (d["id"],)
        )
        d["existing_tasks"] = [dict(r) for r in cur.fetchall()]

    all_curriculum[dname] = days

with open("scratch/curriculum_days_and_concepts.json", "w") as f:
    json.dump(all_curriculum, f, indent=2)

print("Saved curriculum days and concepts to scratch/curriculum_days_and_concepts.json")
for dname, days in all_curriculum.items():
    print(f"\n{dname}: {len(days)} days")
    for d in days:
        tasks_str = ", ".join(f"Task {t['id']}:{t['task_key']}" for t in d["existing_tasks"])
        c_count = len(d["active_concepts"])
        print(f"  Day {d['day_number']} (W{d['week_number']}D{d['day_number']}) [ID {d['id']}]: '{d['title']}' | {c_count} concepts | {tasks_str}")

conn.close()
