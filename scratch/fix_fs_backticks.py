import re

with open("backend/scripts/curriculum_tasks_fullstack.py", "r", encoding="utf-8") as f:
    content = f.read()

# Replace "expected_output": `...` with "expected_output": """..."""
def repl(m):
    return '"expected_output": """' + m.group(1) + '"""'

new_content = re.sub(r'"expected_output":\s*`([\s\S]*?)`', repl, content)

with open("backend/scripts/curriculum_tasks_fullstack.py", "w", encoding="utf-8") as f:
    f.write(new_content)

print("Replaced backtick expected_output literals")
