with open("backend/scripts/curriculum_tasks_data_analyst.py", "r", encoding="utf-8") as f:
    text = f.read()

# Task 369
text = text.replace(
    '        "starter_code": """# Enter your Excel formulas below starting with \'=\':',
    '        "starter_code": """# TODO: Type your Excel formulas below starting with \'=\':'
)

# Task 370
text = text.replace(
    '        "starter_code": """# Enter your lookup formulas below starting with \'=\':',
    '        "starter_code": """# TODO: Type your lookup formulas below starting with \'=\':'
)

# Task 380
text = text.replace(
    '        "starter_code": """// Write your 4 DAX Measure definitions below:',
    '        "starter_code": """// TODO: Write your 4 DAX Measure definitions below:'
)

with open("backend/scripts/curriculum_tasks_data_analyst.py", "w", encoding="utf-8") as f:
    f.write(text)

print("Updated starter code action points in DA tasks 369, 370, 380")
