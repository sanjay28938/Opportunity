import sys
import subprocess
import tempfile
import os
sys.path.insert(0, '.')
from backend.scripts.curriculum_tasks_fde import FDE_TASKS_DATA

print("=== EXECUTING ALL 14 FDE REFERENCE SOLUTIONS ===")

results = []

for t in FDE_TASKS_DATA:
    tid = t["id"]
    ttype = t["task_type"]
    title = t["title"]
    ref = t["reference_solution"]
    exp = t.get("expected_output", "")

    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False, encoding="utf-8") as f:
        f.write(ref)
        p = f.name
    try:
        res = subprocess.run([sys.executable, p], capture_output=True, text=True, timeout=10)
        stdout = res.stdout.strip()
        stderr = res.stderr.strip()
        expected = exp.strip()

        passed = (stdout == expected) or (expected in stdout) or (stdout.replace("\r\n", "\n") == expected.replace("\r\n", "\n"))
        if not passed:
            # normalized lines
            norm_out = "\n".join(l.strip() for l in stdout.splitlines() if l.strip())
            norm_exp = "\n".join(l.strip() for l in expected.splitlines() if l.strip())
            passed = (norm_out == norm_exp)

        results.append({
            "id": tid,
            "type": ttype,
            "title": title,
            "passed": passed,
            "exit_code": res.returncode,
            "stdout": stdout,
            "expected": expected,
            "stderr": stderr if stderr else None
        })
    except Exception as e:
        results.append({
            "id": tid,
            "type": ttype,
            "title": title,
            "passed": False,
            "error": str(e)
        })
    finally:
        if os.path.exists(p): os.remove(p)

all_passed = True
for r in results:
    status = "PASS" if r.get("passed") else "FAIL"
    if not r.get("passed"):
        all_passed = False
    print(f"Task {r['id']:4d} [{r['type']:20s}] {status} | stdout: {r.get('stdout', '')[:40].replace(chr(10), ' ')} | exp: {r.get('expected', '')[:40].replace(chr(10), ' ')}")
    if not r.get("passed"):
        print(f"   FULL STDOUT:\n{r.get('stdout')}\n   FULL EXPECTED:\n{r.get('expected')}\n   STDERR:\n{r.get('stderr')}")

print(f"\nTotal FDE Tasks: {len(results)}, All Passed: {all_passed}")
