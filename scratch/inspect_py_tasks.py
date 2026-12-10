import sys
sys.path.insert(0, '.')
from backend.scripts.curriculum_tasks_python import PYTHON_TASKS

for t in PYTHON_TASKS:
    print(f"=== Task {t['id']}: {t['task_type']} | {t['title']} ===")
    print("--- Reference Solution (first 300 chars):")
    print(t['reference_solution'][:300] if t.get('reference_solution') else "NONE")
    print("--- Expected Output (first 150 chars):")
    print(t.get('expected_output', '')[:150])
    print()
