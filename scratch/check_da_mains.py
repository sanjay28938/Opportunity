import sys
sys.path.insert(0, '.')
from backend.scripts.curriculum_tasks_data_analyst import DATA_ANALYST_TASKS_DATA

for t in DATA_ANALYST_TASKS_DATA:
    if t["task_type"] in ("data_analysis", "write_code"):
        ref = t["reference_solution"]
        has_main = 'if __name__ == "__main__":' in ref
        print(f"Task {t['id']}: has_main={has_main}")
