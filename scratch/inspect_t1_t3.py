import sys
sys.path.insert(0, '.')
from backend.scripts.curriculum_tasks_python import PYTHON_TASKS_DATA

for t in PYTHON_TASKS_DATA:
    if t["id"] in (1, 3):
        print(f"=== Task {t['id']}: {t['task_type']} ===")
        print("STATEMENT:")
        print(t['statement'][:400])
        print("REFERENCE SOLUTION:")
        print(repr(t['reference_solution']))
        print("EXPECTED OUTPUT:")
        print(repr(t['expected_output']))
