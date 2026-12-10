import sys
sys.path.insert(0, '.')

from backend.scripts.curriculum_tasks_data_analyst import DATA_ANALYST_TASKS_DATA

print(f"Loaded {len(DATA_ANALYST_TASKS_DATA)} Data Analyst tasks")
for t in DATA_ANALYST_TASKS_DATA:
    assert len(t["hints"]) == 3, f"Task {t['id']} does not have 3 hints"
    assert t["starter_code"] != t["reference_solution"], f"Task {t['id']} has leaked starter code"
    assert "# TODO" in t["starter_code"] or "-- TODO" in t["starter_code"] or "//" in t["starter_code"] or "#" in t["starter_code"], f"Task {t['id']} missing action points"
    print(f"Task {t['id']} (day_id={t['day_id']}): [{t['task_type']}] {t['title']} -> Hints: {len(t['hints'])}")

print("All Data Analyst tasks pass basic invariant assertions!")
