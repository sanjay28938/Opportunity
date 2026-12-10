import sys
sys.path.insert(0, '.')
from backend.scripts.curriculum_tasks_data_analyst import DATA_ANALYST_TASKS_DATA
from backend.scripts.curriculum_tasks_fde import FDE_TASKS_DATA

print("=== DATA ANALYST TASKS ===")
for t in DATA_ANALYST_TASKS_DATA:
    print(f"Task {t['id']} (Day {t['day_id']}): {t['task_type']} | {t['title']}")
    ref = t.get('reference_solution', '')
    exp = t.get('expected_output', '')
    first_ref = ref.strip().splitlines()[0] if ref else ""
    first_exp = exp.strip().splitlines()[0] if exp else ""
    print(f"  Ref len: {len(ref)} | First ref: {first_ref[:60]}")
    print(f"  Exp len: {len(exp)} | First exp: {first_exp[:60]}")

print("\n=== FDE TASKS ===")
for t in FDE_TASKS_DATA:
    print(f"Task {t['id']} (Day {t['day_id']}): {t['task_type']} | {t['title']}")
    ref = t.get('reference_solution', '')
    exp = t.get('expected_output', '')
    first_ref = ref.strip().splitlines()[0] if ref else ""
    first_exp = exp.strip().splitlines()[0] if exp else ""
    print(f"  Ref len: {len(ref)} | First ref: {first_ref[:60]}")
    print(f"  Exp len: {len(exp)} | First exp: {first_exp[:60]}")
