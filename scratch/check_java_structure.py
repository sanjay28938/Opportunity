import sys
sys.path.insert(0, '.')
from backend.scripts.curriculum_tasks_java import JAVA_TASKS_DATA

for t in JAVA_TASKS_DATA:
    print(f"Task {t['id']} (Day {t['day_id']}): {t['task_type']} | {t['title']}")
    ref = t['reference_solution']
    first_line = ref.strip().splitlines()[0] if ref else ""
    print(f"  First line: {first_line}")
    has_main = "public static void main" in (ref or "")
    has_class = "class " in (ref or "")
    print(f"  has_class: {has_class}, has_main: {has_main}, len: {len(ref or '')}")
