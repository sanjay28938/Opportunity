with open("backend/scripts/curriculum_tasks_python.py", "r", encoding="utf-8") as f:
    text = f.read()

text = text.replace('========================================",', '=======================================""",')

with open("backend/scripts/curriculum_tasks_python.py", "w", encoding="utf-8") as f:
    f.write(text)

print("Fixed line 1612")
