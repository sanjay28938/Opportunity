import sys
sys.path.insert(0, '.')

from backend.scripts.phase2b_task_remediator import ALL_REMEDIATION_TASKS

for t in ALL_REMEDIATION_TASKS:
    starter = t["starter_code"]
    has_action = (
        "TODO" in starter or
        "// TODO" in starter or
        "# TODO" in starter or
        "-- TODO" in starter or
        "/* TODO" in starter or
        "Type your" in starter or
        "Type the exact" in starter
    )
    if not has_action:
        print(f"LACKING ACTION: Task {t['id']} ({t['title']}):\n{starter}\n---")

print("Check finished.")
