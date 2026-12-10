import sys
sys.path.insert(0, '.')
from backend.scripts.phase2b_task_remediator import ALL_REMEDIATION_TASKS

print(f"Total authored tasks: {len(ALL_REMEDIATION_TASKS)}")

domains = {}
for t in ALL_REMEDIATION_TASKS:
    dom = t["day_id"] // 100 # roughly, or let's classify by ID range
    # Python: 1-17
    # FS: 186-199
    # DA: 368-381
    # Java: 550-563
    # FDE: 1824-1837
    if 1 <= t["id"] <= 17:
        dname = "Python"
    elif 186 <= t["id"] <= 199:
        dname = "Full Stack"
    elif 368 <= t["id"] <= 381:
        dname = "Data Analyst"
    elif 550 <= t["id"] <= 563:
        dname = "Java"
    elif 1824 <= t["id"] <= 1837:
        dname = "FDE"
    else:
        dname = "Unknown"
    domains.setdefault(dname, []).append(t)

for dname, tasks in domains.items():
    print(f"\n--- Domain: {dname} ({len(tasks)} tasks) ---")
    for t in tasks:
        has_ref = bool(t.get("reference_solution"))
        has_exp = bool(t.get("expected_output"))
        has_starter = bool(t.get("starter_code"))
        ttype = t.get("task_type")
        ref_len = len(t.get("reference_solution", ""))
        exp_preview = (t.get("expected_output", "") or "").replace('\n', ' ')[:40]
        print(f"ID {t['id']:4d} | Day {t['day_id']:4d} | Type: {ttype:20s} | Ref: {ref_len:4d} chars | Exp: {exp_preview}")
