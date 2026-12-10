import sys
sys.path.insert(0, '.')

from backend.scripts.curriculum_tasks_java import JAVA_TASKS_DATA

print(f"Loaded {len(JAVA_TASKS_DATA)} Java tasks")
for t in JAVA_TASKS_DATA:
    assert len(t["hints"]) == 3, f"Task {t['id']} does not have 3 hints"
    assert t["starter_code"] != t["reference_solution"], f"Task {t['id']} has leaked starter code"
    assert "// TODO" in t["starter_code"], f"Task {t['id']} missing // TODO"
    print(f"Task {t['id']} (day_id={t['day_id']}): {t['title']} -> Hints: {len(t['hints'])}")

print("All Java tasks pass basic invariant assertions!")
