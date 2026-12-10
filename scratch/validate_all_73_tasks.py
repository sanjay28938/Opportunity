import sys
import sqlite3
sys.path.insert(0, '.')

from backend.scripts.curriculum_tasks_python import PYTHON_TASKS_DATA
from backend.scripts.curriculum_tasks_java import JAVA_TASKS_DATA
from backend.scripts.curriculum_tasks_fullstack import FULLSTACK_TASKS_DATA
from backend.scripts.curriculum_tasks_data_analyst import DATA_ANALYST_TASKS_DATA
from backend.scripts.curriculum_tasks_fde import FDE_TASKS_DATA

all_tasks = (
    PYTHON_TASKS_DATA +
    JAVA_TASKS_DATA +
    FULLSTACK_TASKS_DATA +
    DATA_ANALYST_TASKS_DATA +
    FDE_TASKS_DATA
)

print(f"Total tasks authored across 5 domains: {len(all_tasks)}")
assert len(all_tasks) == 73, f"Expected 73 tasks, got {len(all_tasks)}"

conn = sqlite3.connect("backend/opportunity.db")
cur = conn.cursor()

# Check student attempts baseline
cur.execute("SELECT id, user_id, task_id, is_submitted, auto_grade_score FROM student_task_attempts ORDER BY id")
attempts = cur.fetchall()
print(f"Current student task attempts in DB ({len(attempts)}):")
for att in attempts:
    print(f"  Attempt ID {att[0]}: user_id={att[1]}, task_id={att[2]}, is_submitted={att[3]}, score={att[4]}")
assert len(attempts) == 2, f"Expected 2 attempts, got {len(attempts)}"
assert attempts[0][2] == 368, f"Attempt 1 task_id expected 368, got {attempts[0][2]}"
assert attempts[1][2] == 1, f"Attempt 2 task_id expected 1, got {attempts[1][2]}"

# Validate each task against database
errors = []
task_ids = set()

for t in all_tasks:
    tid = t["id"]
    did = t["day_id"]
    tkey = t["task_key"]
    ttype = t["task_type"]
    req_concepts = t["requires_concepts"]

    if tid in task_ids:
        errors.append(f"Duplicate task ID {tid} in task data")
    task_ids.add(tid)

    # 1. Check existing day_tasks record
    cur.execute("SELECT id, day_id, task_key FROM day_tasks WHERE id = ?", (tid,))
    row = cur.fetchone()
    if not row:
        errors.append(f"Task ID {tid} not found in database day_tasks")
        continue

    if row[1] != did:
        errors.append(f"Task ID {tid} day_id mismatch: authored={did}, db={row[1]}")

    # 2. Check day exists and get domain
    cur.execute("""
        SELECT cd.id, cd.day_number, cd.title, cw.domain_id, dom.name
        FROM curriculum_days cd
        JOIN curriculum_weeks cw ON cd.week_id = cw.id
        JOIN domains dom ON cw.domain_id = dom.id
        WHERE cd.id = ?
    """, (did,))
    day_row = cur.fetchone()
    if not day_row:
        errors.append(f"Day ID {did} not found for task {tid}")
        continue
    expected_domain_id = day_row[3]

    # 3. Check requires_concepts: active, domain match, day match
    if not req_concepts:
        errors.append(f"Task ID {tid} has empty requires_concepts")

    for cid in req_concepts:
        cur.execute("""
            SELECT c.id, c.day_id, c.status, cw.domain_id
            FROM concepts c
            JOIN curriculum_days cd ON c.day_id = cd.id
            JOIN curriculum_weeks cw ON cd.week_id = cw.id
            WHERE c.id = ?
        """, (cid,))
        crow = cur.fetchone()
        if not crow:
            errors.append(f"Task {tid} references non-existent concept '{cid}'")
        else:
            c_day = crow[1]
            c_status = crow[2]
            c_dom = crow[3]
            if c_status == 'archived':
                errors.append(f"Task {tid} references ARCHIVED concept '{cid}'")
            if c_day != did:
                errors.append(f"Task {tid} (day_id={did}) references concept '{cid}' belonging to day_id={c_day}")
            if c_dom != expected_domain_id:
                errors.append(f"Task {tid} (domain={expected_domain_id}) references concept '{cid}' belonging to domain={c_dom}")

    # 4. Zero solution leakage
    if t["starter_code"] == t["reference_solution"]:
        errors.append(f"Task {tid} starter_code is identical to reference_solution (LEAKAGE)")

    # 5. Hints check
    hints = t.get("hints", [])
    if len(hints) != 3:
        errors.append(f"Task {tid} has {len(hints)} hints, expected exactly 3")
    else:
        levels = [h["hint_level"] for h in hints]
        if levels != [1, 2, 3]:
            errors.append(f"Task {tid} hint levels are {levels}, expected [1, 2, 3]")

conn.close()

if errors:
    print(f"\nVALIDATION FAILED with {len(errors)} errors:")
    for err in errors:
        print(f"  - {err}")
    sys.exit(1)
else:
    print("\nALL 73 TASKS PASSED ALL INVARIANT CHECKS WITH ZERO ERRORS!")
