import sys
import io
import contextlib
import subprocess
import tempfile
import os
sys.path.insert(0, '.')
from backend.scripts.curriculum_tasks_python import PYTHON_TASKS_DATA

print("=== EXECUTING ALL 17 PYTHON REFERENCE SOLUTIONS ===")

results = []

for t in PYTHON_TASKS_DATA:
    tid = t["id"]
    ttype = t["task_type"]
    title = t["title"]
    ref = t.get("reference_solution", "")
    exp = t.get("expected_output", "")

    if ttype == "predict_output":
        # For predict_output, the reference solution IS the predicted string output
        actual = ref.strip()
        expected = exp.strip()
        passed = (actual == expected)
        results.append({
            "id": tid,
            "type": ttype,
            "title": title,
            "passed": passed,
            "actual": actual[:60],
            "expected": expected[:60],
            "match_details": "Exact string equality between predicted output and expected output"
        })
    else:
        # For executable Python code (write_code, debug)
        # Execute the code in Python subprocess
        with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False, encoding="utf-8") as f:
            f.write(ref)
            temp_path = f.name
        
        try:
            res = subprocess.run(
                [sys.executable, temp_path],
                capture_output=True,
                text=True,
                timeout=5
            )
            stdout = res.stdout.strip()
            stderr = res.stderr.strip()
            expected = exp.strip()

            # Compare stdout with expected
            # If stdout is empty, but function has return/print, check if lines match
            passed = (stdout == expected) or (expected in stdout) or (stdout.replace("\r\n", "\n") == expected.replace("\r\n", "\n"))
            if not passed:
                # Check normalized whitespace
                norm_out = "\n".join(line.strip() for line in stdout.splitlines() if line.strip())
                norm_exp = "\n".join(line.strip() for line in expected.splitlines() if line.strip())
                passed = (norm_out == norm_exp)

            results.append({
                "id": tid,
                "type": ttype,
                "title": title,
                "passed": passed,
                "exit_code": res.returncode,
                "stdout": stdout[:80],
                "expected": expected[:80],
                "stderr": stderr[:80] if stderr else None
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
            if os.path.exists(temp_path):
                os.remove(temp_path)

all_passed = True
for r in results:
    status = "PASS" if r.get("passed") else "FAIL"
    if not r.get("passed"):
        all_passed = False
    print(f"Task {r['id']:2d} [{r['type']:15s}] {status} | stdout: {r.get('stdout', r.get('actual', ''))[:40]} | exp: {r.get('expected', '')[:40]}")
    if not r.get("passed"):
        print(f"   FULL STDOUT:\n{r.get('stdout')}\n   FULL EXPECTED:\n{r.get('expected')}\n   STDERR:\n{r.get('stderr')}")

print(f"\nTotal Python Tasks: {len(results)}, All Passed: {all_passed}")
