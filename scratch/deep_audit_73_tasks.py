import sqlite3
import json
import io
import sys
from contextlib import redirect_stdout, redirect_stderr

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

# Fetch active concepts for each day
cur.execute(
    f"""
    SELECT id, day_id, title, order_index
    FROM concepts
    WHERE day_id IN ({','.join(map(str, all_pilot_day_ids))}) AND status != 'archived'
    ORDER BY day_id, order_index
    """
)
day_active_concepts = {}
for row in cur.fetchall():
    day_active_concepts.setdefault(row["day_id"], []).append({
        "id": row["id"],
        "title": row["title"],
        "order_index": row["order_index"],
    })

# Fetch tasks
cur.execute(
    f"""
    SELECT dt.*, cd.day_number, cd.title as day_title, cw.domain_id, d.name as domain_name, cw.week_number
    FROM day_tasks dt
    JOIN curriculum_days cd ON dt.day_id = cd.id
    JOIN curriculum_weeks cw ON cd.week_id = cw.id
    JOIN domains d ON cw.domain_id = d.id
    WHERE dt.day_id IN ({','.join(map(str, all_pilot_day_ids))})
    ORDER BY cw.domain_id, dt.day_id, dt.order_index
    """
)
tasks = [dict(r) for r in cur.fetchall()]

# Fetch hints
cur.execute(
    f"""
    SELECT * FROM task_hints
    WHERE task_id IN ({','.join(str(t['id']) for t in tasks)})
    ORDER BY task_id, hint_level
    """
)
task_hints = {}
for r in cur.fetchall():
    task_hints.setdefault(r["task_id"], []).append(dict(r))

# Fetch attempts
cur.execute(
    f"""
    SELECT * FROM student_task_attempts
    WHERE task_id IN ({','.join(str(t['id']) for t in tasks)})
    """
)
task_attempts = {}
for r in cur.fetchall():
    task_attempts.setdefault(r["task_id"], []).append(dict(r))

audit_results = []

for t in tasks:
    tid = t["id"]
    day_id = t["day_id"]
    active_concepts = day_active_concepts.get(day_id, [])
    hints = task_hints.get(tid, [])
    attempts = task_attempts.get(tid, [])

    # Parse requires_concepts
    req_raw = t["requires_concepts"]
    try:
        req_concepts = json.loads(req_raw) if req_raw else []
    except Exception:
        req_concepts = [req_raw]

    statement = t["statement"] or ""
    starter_code = t["starter_code"] or ""
    reference_solution = t["reference_solution"] or ""
    expected_output = t["expected_output"] or ""
    verification_criteria = t["verification_criteria"] or ""

    issues = []

    # 1. Statement quality check
    is_boilerplate_statement = (
        "Implement an end-to-end" in statement and "Review the concepts, write verified code" in statement
    ) or (len(statement) < 120 and "implement" in statement.lower())
    if is_boilerplate_statement:
        issues.append("Boilerplate statement lacking realistic scenario and detailed requirements")

    # 2. Requires concepts mapping check
    active_cids = {c["id"] for c in active_concepts}
    active_titles = {c["title"].lower() for c in active_concepts}
    matched_reqs = []
    unmatched_reqs = []
    for rc in req_concepts:
        if rc in active_cids or rc.lower() in active_titles:
            matched_reqs.append(rc)
        else:
            unmatched_reqs.append(rc)
    if unmatched_reqs:
        issues.append(f"Requires concepts contains legacy or unmatched concepts: {unmatched_reqs}")
    if not req_concepts:
        issues.append("Missing requires_concepts list")

    # 3. Starter code & solution leakage check
    if not starter_code or not starter_code.strip():
        issues.append("Missing starter code")
    else:
        # Check if starter code gives away full solution
        if starter_code.strip() == reference_solution.strip():
            issues.append("Starter code is identical to reference solution (solution leaked completely)")
        elif len(starter_code.strip()) > 50 and "pass" not in starter_code and "TODO" not in starter_code and "# Write your code" not in starter_code and "..." not in starter_code:
            # Check if starter code already has a full working program
            issues.append("Starter code contains full implementation without student action points (TODO / pass)")

    # 4. Expected output check
    if not expected_output or not expected_output.strip():
        issues.append("Missing expected output")

    # 5. Verification criteria check
    if "Verify complete execution of" in verification_criteria or len(verification_criteria) < 50:
        issues.append("Generic verification criteria")

    # 6. Hints check
    if len(hints) == 0:
        issues.append("Missing hints entirely")
    elif len(hints) < 3:
        issues.append(f"Only {len(hints)} hints (expected progressive 3 levels: Concept, Strategy, Implementation clue)")

    audit_results.append({
        "id": tid,
        "day_id": day_id,
        "domain_name": t["domain_name"],
        "week_number": t["week_number"],
        "day_number": t["day_number"],
        "day_title": t["day_title"],
        "task_key": t["task_key"],
        "title": t["title"],
        "task_type": t["task_type"],
        "order_index": t["order_index"],
        "active_concepts": [f"{c['id']} ({c['title']})" for c in active_concepts],
        "requires_concepts": req_concepts,
        "statement_preview": statement[:150] + ("..." if len(statement) > 150 else ""),
        "statement_length": len(statement),
        "has_starter_code": bool(starter_code.strip()),
        "has_reference_solution": bool(reference_solution.strip()),
        "has_expected_output": bool(expected_output.strip()),
        "hints_count": len(hints),
        "attempts_count": len(attempts),
        "issues": issues,
    })

# Summary statistics
print("=" * 80)
print(f"PILOT PRACTICAL TASKS AUDIT (Total: {len(audit_results)})")
print("=" * 80)

domain_summary = {}
issue_frequency = {}

for r in audit_results:
    dname = r["domain_name"]
    domain_summary.setdefault(dname, {"total": 0, "issues_count": 0, "clean": 0})
    domain_summary[dname]["total"] += 1
    if r["issues"]:
        domain_summary[dname]["issues_count"] += 1
    else:
        domain_summary[dname]["clean"] += 1

    for iss in r["issues"]:
        # normalize
        key = iss.split(":")[0]
        issue_frequency[key] = issue_frequency.get(key, 0) + 1

print("\n--- DOMAIN BREAKDOWN ---")
for dname, stats in domain_summary.items():
    print(f"{dname}: {stats['total']} tasks (with deficiencies: {stats['issues_count']}, clean: {stats['clean']})")

print("\n--- ISSUE FREQUENCY ---")
for iss, count in sorted(issue_frequency.items(), key=lambda x: -x[1]):
    print(f"  {iss}: {count} tasks")

# Output detailed JSON for review
with open("scratch/task_audit_results.json", "w") as f:
    json.dump(audit_results, f, indent=2)

print("\nDetailed audit saved to scratch/task_audit_results.json")
conn.close()
