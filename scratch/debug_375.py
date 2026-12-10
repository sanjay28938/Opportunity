import sys
import subprocess
import tempfile
import os
sys.path.insert(0, '.')
from backend.scripts.curriculum_tasks_data_analyst import DATA_ANALYST_TASKS_DATA

t375 = next(t for t in DATA_ANALYST_TASKS_DATA if t["id"] == 375)
with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False, encoding="utf-8") as f:
    f.write(t375["reference_solution"])
    p = f.name
try:
    res = subprocess.run([sys.executable, p], capture_output=True, text=True, timeout=10)
    print("STDOUT:\n", res.stdout)
    print("STDERR:\n", res.stderr)
finally:
    if os.path.exists(p): os.remove(p)
