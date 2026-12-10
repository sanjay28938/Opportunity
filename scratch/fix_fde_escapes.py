with open("backend/scripts/curriculum_tasks_fde.py", "r", encoding="utf-8") as f:
    text = f.read()

text = text.replace(r"^FROM\s+", r"^FROM\\s+")
text = text.replace(r"^USER\s+", r"^USER\\s+")
text = text.replace(r"^USER\s+(root|0)\b", r"^USER\\s+(root|0)\\b")
text = text.replace(r"^HEALTHCHECK\s+", r"^HEALTHCHECK\\s+")

with open("backend/scripts/curriculum_tasks_fde.py", "w", encoding="utf-8") as f:
    f.write(text)

print("Fixed escape sequences in FDE file")
