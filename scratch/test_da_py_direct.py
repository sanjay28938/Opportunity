import sys
import subprocess
import tempfile
import os
sys.path.insert(0, '.')
from backend.scripts.curriculum_tasks_data_analyst import DATA_ANALYST_TASKS_DATA

print("=== EXECUTING PYTHON TASKS IN DATA ANALYST ===")

for t in DATA_ANALYST_TASKS_DATA:
    if t["task_type"] in ("data_analysis", "write_code"):
        tid = t["id"]
        ref = t["reference_solution"]
        exp = t.get("expected_output", "")
        with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False, encoding="utf-8") as f:
            f.write(ref)
            p = f.name
        try:
            res = subprocess.run([sys.executable, p], capture_output=True, text=True, timeout=10)
            stdout = res.stdout.strip()
            stderr = res.stderr.strip()
            print(f"Task {tid:3d}: exit={res.returncode}")
            print(f"   STDOUT: {stdout[:100]}")
            print(f"   EXPECT: {exp.strip()[:100]}")
            if stderr:
                print(f"   STDERR: {stderr[:100]}")
        finally:
            if os.path.exists(p):
                os.remove(p)
