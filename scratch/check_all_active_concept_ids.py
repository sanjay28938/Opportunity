import json
import sqlite3

conn = sqlite3.connect("backend/opportunity.db")
conn.row_factory = sqlite3.Row
cur = conn.cursor()

with open("scratch/curriculum_days_and_concepts.json") as f:
    curriculum = json.load(f)

print("Active concept IDs summary per domain:")
for dname, days in curriculum.items():
    print(f"\n=== {dname} ===")
    for d in days:
        c_ids = [c["id"] for c in d["active_concepts"]]
        t_ids = [t["id"] for t in d["existing_tasks"]]
        print(f"  Day {d['day_number']} (day_id={d['id']}, tasks={t_ids}): {', '.join(c_ids)}")

conn.close()
