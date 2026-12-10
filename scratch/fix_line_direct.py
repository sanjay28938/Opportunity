with open("backend/scripts/curriculum_tasks_python.py", "r", encoding="utf-8") as f:
    lines = f.readlines()

print("Line 1612 repr:", repr(lines[1611]))
# Replace line 1611 directly
lines[1611] = '=======================================""",\n'

with open("backend/scripts/curriculum_tasks_python.py", "w", encoding="utf-8") as f:
    f.writelines(lines)

print("Directly replaced line 1612!")
