import sys
sys.path.insert(0, '.')
from backend.scripts.curriculum_tasks_fullstack import FULLSTACK_TASKS_DATA

for t in FULLSTACK_TASKS_DATA:
    if t["id"] in (189, 190, 191, 192, 194, 195, 197, 198, 199):
        print(f"=== Task {t['id']}: {t['title']} ===")
        print("REF:")
        print(t['reference_solution'][:400])
        print("EXP:")
        print(t.get('expected_output', '')[:200])
        print("-" * 50)
