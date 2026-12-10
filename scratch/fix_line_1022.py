with open("backend/scripts/curriculum_tasks_fullstack.py", "r", encoding="utf-8") as f:
    text = f.read()

# Fix line 1021-1022
text = text.replace('// Output res.body: "Hello Alice\\"\n\\"\\"\\",', '// Output res.body: \'Hello Alice\'\n        """,')

with open("backend/scripts/curriculum_tasks_fullstack.py", "w", encoding="utf-8") as f:
    f.write(text)

print("Repaired line 1021-1022")
