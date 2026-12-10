with open("backend/scripts/curriculum_tasks_fullstack.py", "r", encoding="utf-8") as f:
    text = f.read()

# Fix `\""""` or `""""` at ends of triple quotes
import re
text = re.sub(r'\"\"\"\"', r'\"\n\"\"\"', text)
# Also fix any SyntaxWarning with raw string or double backslash
text = text.replace(r"/^[^\s@]+@[^\s@]+\.[^\s@]+$/", r"/^[^\\s@]+@[^\\s@]+\\.[^\\s@]+$/")

with open("backend/scripts/curriculum_tasks_fullstack.py", "w", encoding="utf-8") as f:
    f.write(text)

print("Fixed quotes and regex escaping")
