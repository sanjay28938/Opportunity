import sys
import os
import subprocess
import tempfile
import re
sys.path.insert(0, '.')
from backend.scripts.curriculum_tasks_java import JAVA_TASKS_DATA

print("=== EXECUTING ALL 14 JAVA REFERENCE SOLUTIONS ===")

results = []

for t in JAVA_TASKS_DATA:
    tid = t["id"]
    ttype = t["task_type"]
    title = t["title"]
    ref = t.get("reference_solution", "")
    exp = t.get("expected_output", "")

    # Find the public class or class containing main
    # Regex to find class with main or public class name
    public_class_match = re.search(r"public\s+class\s+([A-Za-z0-9_]+)", ref)
    if public_class_match:
        class_name = public_class_match.group(1)
    else:
        # Check non-public class
        class_match = re.search(r"class\s+([A-Za-z0-9_]+)", ref)
        class_name = class_match.group(1) if class_match else "Main"

    # Create a temporary directory for Java compilation
    with tempfile.TemporaryDirectory() as temp_dir:
        java_file = os.path.join(temp_dir, f"{class_name}.java")
        with open(java_file, "w", encoding="utf-8") as f:
            f.write(ref)

        try:
            # In modern Java (Java 11+), single-file source code programs can be executed directly with `java Source.java`
            res = subprocess.run(
                ["java", java_file],
                capture_output=True,
                text=True,
                timeout=10,
                cwd=temp_dir
            )
            stdout = res.stdout.strip()
            stderr = res.stderr.strip()
            expected = exp.strip()

            passed = (stdout == expected) or (expected in stdout) or (stdout.replace("\r\n", "\n") == expected.replace("\r\n", "\n"))
            if not passed:
                norm_out = "\n".join(line.strip() for line in stdout.splitlines() if line.strip())
                norm_exp = "\n".join(line.strip() for line in expected.splitlines() if line.strip())
                passed = (norm_out == norm_exp)

            results.append({
                "id": tid,
                "type": ttype,
                "title": title,
                "class_name": class_name,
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
                "class_name": class_name,
                "passed": False,
                "error": str(e)
            })

all_passed = True
for r in results:
    status = "PASS" if r.get("passed") else "FAIL"
    if not r.get("passed"):
        all_passed = False
    print(f"Task {r['id']:3d} [{r['class_name']:20s}] {status} | stdout: {r.get('stdout', '')[:40].replace(chr(10), ' ')} | exp: {r.get('expected', '')[:40].replace(chr(10), ' ')}")
    if not r.get("passed"):
        print(f"   FULL STDOUT:\n{r.get('stdout')}\n   FULL EXPECTED:\n{r.get('expected')}\n   STDERR:\n{r.get('stderr')}")

print(f"\nTotal Java Tasks: {len(results)}, All Passed: {all_passed}")
