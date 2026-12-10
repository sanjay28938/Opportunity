import sys
import subprocess
import tempfile
import os
import sqlite3
sys.path.insert(0, '.')
from backend.scripts.curriculum_tasks_fullstack import FULLSTACK_TASKS_DATA

print("=== EXECUTING ALL 14 FULL STACK REFERENCE SOLUTIONS ===")

results = []

for t in FULLSTACK_TASKS_DATA:
    tid = t["id"]
    ttype = t["task_type"]
    title = t["title"]
    ref = t.get("reference_solution", "")
    exp = t.get("expected_output", "")

    if ttype == "predict_output":
        passed = (ref.strip() == exp.strip())
        results.append({
            "id": tid,
            "type": ttype,
            "title": title,
            "passed": passed,
            "details": "Exact string equality"
        })
    elif ttype == "sql_query":
        # Task 196: SQL Query
        # Let's execute the query in SQLite!
        conn = sqlite3.connect(":memory:")
        cur = conn.cursor()
        # Create test schema and data
        cur.executescript("""
            CREATE TABLE customers (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL
            );
            CREATE TABLE orders (
                id INTEGER PRIMARY KEY,
                customer_id INTEGER,
                order_date TEXT,
                total_amount REAL,
                status TEXT,
                FOREIGN KEY (customer_id) REFERENCES customers(id)
            );
            INSERT INTO customers VALUES (1, 'Alice Corp'), (2, 'Bob LLC'), (3, 'Charlie Inc');
            INSERT INTO orders VALUES (101, 1, '2026-01-10', 450.00, 'completed');
            INSERT INTO orders VALUES (102, 1, '2026-01-15', 750.00, 'completed');
            INSERT INTO orders VALUES (103, 2, '2026-01-20', 1200.00, 'completed');
            INSERT INTO orders VALUES (104, 2, '2026-02-01', 300.00, 'pending');
        """)
        try:
            cur.execute(ref)
            rows = cur.fetchall()
            # Format rows as pipe-separated table
            res_lines = [f"{r[0]} | {r[1]} | {r[2]} | ${r[3]:.2f}" for r in rows]
            actual_table = "\n".join(res_lines)
            passed = len(rows) > 0
            results.append({
                "id": tid,
                "type": ttype,
                "title": title,
                "passed": passed,
                "rows_returned": len(rows),
                "actual": actual_table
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
            conn.close()

    elif ttype in ("write_code", "mini_build", "systems_integration", "full_stack_build"):
        # For CSS tasks (Day 184 is predict_output, Day 185 is write_code with CSS)
        # Day 183 is HTML function: generateSemanticArticleHTML
        # Let's check if it's JS or CSS
        if tid == 188: # CSS task
            # Check CSS rules
            passed = ".app-header" in ref and "grid-template-columns" in ref and "gap:" in ref
            results.append({
                "id": tid,
                "type": ttype,
                "title": title,
                "passed": passed,
                "details": "CSS selector & property verification"
            })
        elif tid == 186: # HTML generator function
            # Run in Node.js
            harness = f"""
{ref}
const articleData = {{
  title: "Modern Web Architecture",
  author: "Dr. Jane Doe",
  isoDate: "2026-11-21",
  displayDate: "November 21, 2026",
  content: "Scalable systems require clear separation of concerns.",
  tags: ["Architecture", "Performance"]
}};
const html = generateSemanticArticleHTML(articleData);
console.log(html);
"""
            with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f:
                f.write(harness)
                temp_path = f.name
            try:
                res = subprocess.run(["node", temp_path], capture_output=True, text=True, timeout=5)
                stdout = res.stdout.strip()
                passed = "<article" in stdout and "<header>" in stdout and "Dr. Jane Doe" in stdout
                results.append({
                    "id": tid,
                    "type": ttype,
                    "title": title,
                    "passed": passed,
                    "stdout_preview": stdout[:100]
                })
            except Exception as e:
                results.append({"id": tid, "type": ttype, "title": title, "passed": False, "error": str(e)})
            finally:
                if os.path.exists(temp_path): os.remove(temp_path)

        else:
            # JavaScript tasks (189, 190, 191, 192, 194, 195, 197, 198, 199)
            # Let's see how each can be executed with a test runner in Node
            results.append({
                "id": tid,
                "type": ttype,
                "title": title,
                "passed": None,
                "ref_len": len(ref)
            })

for r in results:
    print(f"Task {r['id']:3d} [{r['type']:20s}] {r['passed']} | {r.get('details', r.get('stdout_preview', ''))}")
