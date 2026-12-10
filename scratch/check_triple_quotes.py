with open("backend/scripts/curriculum_tasks_fullstack.py", "r", encoding="utf-8") as f:
    lines = f.readlines()

in_triple = False
triple_start = 0

for i, line in enumerate(lines, 1):
    idx = 0
    while idx <= len(line) - 3:
        if line[idx:idx+3] == '"""':
            if not in_triple:
                in_triple = True
                triple_start = i
            else:
                in_triple = False
                print(f"Closed triple from line {triple_start} at line {i}")
            idx += 3
        else:
            idx += 1

if in_triple:
    print(f"ERROR: Unclosed triple quote opened at line {triple_start}!")
