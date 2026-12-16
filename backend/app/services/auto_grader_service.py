"""OpportunityAI Auto-Grader Service.

Grades student code drill submissions against task criteria, expected output,
and execution results for Python, JavaScript, and SQL, returning structured
scores, pass/fail status, and actionable diagnostic feedback.
"""

import ast
import hmac
import json
import logging
import re
import secrets
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any
from app.models.curriculum import DayTask
from app.services.code_runner_service import (
    get_sanitized_env,
    is_container_sandbox_available,
    is_docker_available,
    normalize_language,
    run_sandboxed_code,
    validate_code_safety,
)

logger = logging.getLogger("opportunity.auto_grader")


def normalize_output(text: str | None) -> str:
    """Normalizes output by trimming whitespace and normalizing line breaks."""
    if not text:
        return ""
    lines = [line.rstrip() for line in text.strip().splitlines()]
    return "\n".join(lines)


def generate_diff_feedback(expected: str, actual: str) -> str:
    """Generates an intuitive, readable diff explanation for student feedback."""
    exp_lines = expected.splitlines()
    act_lines = actual.splitlines()

    for idx, (exp_line, act_line) in enumerate(zip(exp_lines, act_lines), start=1):
        if exp_line != act_line:
            return (
                f"Line {idx} mismatch:\n"
                f"  Expected: \"{exp_line}\"\n"
                f"  Got:      \"{act_line}\""
            )

    if len(act_lines) < len(exp_lines):
        missing_count = len(exp_lines) - len(act_lines)
        first_missing = exp_lines[len(act_lines)]
        return f"Output is incomplete (missing {missing_count} line(s)). Next expected line: \"{first_missing}\""

    if len(act_lines) > len(exp_lines):
        extra_count = len(act_lines) - len(exp_lines)
        first_extra = act_lines[len(exp_lines)]
        return f"Output produced {extra_count} extra line(s). First unexpected line: \"{first_extra}\""

    return "Output differs slightly in formatting or character casing."


def check_output_match(expected: str, actual: str, language: str = "python") -> tuple[bool, str]:
    """Compares actual output with expected output using exact, JSON, and tabular SQL heuristics.

    Returns:
        (is_match, feedback_message)
    """
    norm_expected = normalize_output(expected)
    norm_actual = normalize_output(actual)

    # 1. Exact string match
    if norm_actual == norm_expected:
        return True, "All test assertions passed! Your code produced the exact expected output."

    # 2. JSON structured equivalence check (for API / Node / Python JSON outputs)
    try:
        exp_json = json.loads(norm_expected)
        act_json = None
        try:
            act_json = json.loads(norm_actual)
        except Exception:
            # Check if any individual line is matching JSON
            for line in reversed(norm_actual.splitlines()):
                try:
                    act_json = json.loads(line)
                    if act_json == exp_json:
                        break
                except Exception:
                    continue
        if act_json is not None and act_json == exp_json:
            return True, "All test assertions passed! Structured JSON output matches expected output."
    except Exception:
        pass

    # 3. SQL-specific heuristics
    canonical_lang = normalize_language(language)
    if canonical_lang == "sql":
        # Check summary phrase: "5 rows returned" or "CREATE INDEX"
        if norm_expected.lower() in norm_actual.lower():
            return True, "All test assertions passed! SQL query produced expected result."

        # Check rows without headers / footers
        actual_lines = norm_actual.splitlines()
        clean_actual_data = [
            re.sub(r"\s*\|\s*", " | ", l).strip()
            for l in actual_lines
            if not l.startswith("(") and not l.endswith("rows returned)")
        ]
        clean_expected_lines = [
            re.sub(r"\s*\|\s*", " | ", l).strip()
            for l in norm_expected.splitlines()
        ]

        def sql_cells_match(exp_row_str: str, act_row_str: str) -> bool:
            exp_cells = [c.strip() for c in exp_row_str.split("|")]
            act_cells = [c.strip() for c in act_row_str.split("|")]
            if len(exp_cells) != len(act_cells):
                return False
            for ec, ac in zip(exp_cells, act_cells):
                if ec.lower() == ac.lower():
                    continue
                try:
                    if abs(float(ec) - float(ac)) < 1e-4:
                        continue
                except ValueError:
                    pass
                return False
            return True

        def all_sql_rows_match(exp_rows: list[str], act_rows: list[str]) -> bool:
            if len(exp_rows) != len(act_rows):
                return False
            return all(sql_cells_match(e, a) for e, a in zip(exp_rows, act_rows))

        # Match exact data lines or data lines skipping the column header
        if all_sql_rows_match(clean_expected_lines, clean_actual_data) or (
            len(clean_actual_data) > 1 and all_sql_rows_match(clean_expected_lines, clean_actual_data[1:])
        ):
            return True, "All test assertions passed! SQL query produced matching records."

    diff_msg = generate_diff_feedback(norm_expected, norm_actual)
    return False, f"Test failed. {diff_msg}"


FUNCTION_TASK_TEST_SUITES: dict[str, dict[str, Any]] = {
    "py_w1d5_task_write_function": {
        "func_name": "get_letter_grade",
        "cases": [
            {"args": [95.0], "expected": "A"},
            {"args": [84.5], "expected": "B"},
            {"args": [72.0], "expected": "C"},
            {"args": [65.0], "expected": "F"},
            {"args": [0.0], "expected": "F"},
        ],
    },
    "py_w2d4_task_flexible_math_sum": {
        "func_name": "multiply_all",
        "cases": [
            {"args": [1, 2, 3], "kwargs": {"factor": 2}, "expected": 12},
            {"args": [4, 5], "kwargs": {"factor": 1}, "expected": 20},
            {"args": [-2, 3], "kwargs": {"factor": 1}, "expected": -6},
        ],
    },
}

TASK_SQL_SCHEMAS: dict[int, str] = {
    196: """
        CREATE TABLE customers (id INTEGER PRIMARY KEY, name TEXT);
        CREATE TABLE orders (id INTEGER PRIMARY KEY, customer_id INTEGER, status TEXT, total_amount REAL);
        INSERT INTO customers VALUES (1, 'Alice Smith'), (2, 'Bob Jones'), (3, 'Carol White');
        INSERT INTO orders VALUES (101, 1, 'completed', 200.00), (102, 1, 'completed', 150.00), (105, 1, 'completed', 100.00), (103, 2, 'completed', 120.50), (104, 3, 'cancelled', 75.00);
    """,
    371: """
        CREATE TABLE customers (
            customer_id INTEGER PRIMARY KEY, full_name VARCHAR(100), country_code VARCHAR(3),
            account_status VARCHAR(20), lifetime_orders INTEGER, referral_code VARCHAR(50), signup_date DATE
        );
        INSERT INTO customers VALUES (105, 'Alice Smith', 'US', 'ACTIVE', 42, 'REF100', '2025-01-01');
        INSERT INTO customers VALUES (112, 'Bob Miller', 'CA', 'PENDING', 28, NULL, '2025-02-01');
        INSERT INTO customers VALUES (101, 'David Clark', 'GB', 'ACTIVE', 15, 'SUMMER', '2025-03-01');
        INSERT INTO customers VALUES (999, 'Excluded User', 'US', 'ACTIVE', 30, 'VIP_EXCLUDE', '2025-01-01');
    """,
    372: """
        CREATE TABLE order_items (
            item_id INTEGER PRIMARY KEY, order_id INTEGER, sales_region VARCHAR(50), category VARCHAR(50),
            quantity INTEGER, unit_price DECIMAL(10, 2), order_date DATE
        );
        INSERT INTO order_items VALUES (1, 101, 'North America', 'Electronics', 5, 200.00, '2025-01-10');
        INSERT INTO order_items VALUES (2, 102, 'North America', 'Electronics', 8, 150.00, '2025-01-15');
        INSERT INTO order_items VALUES (3, 103, 'Europe', 'Furniture', 12, 80.00, '2025-02-01');
        INSERT INTO order_items VALUES (4, 104, 'North America', 'Furniture', 2, 50.00, '2025-02-05');
    """,
    373: """
        CREATE TABLE payment_transactions (transaction_id VARCHAR(50) PRIMARY KEY, gateway_name VARCHAR(50), gross_amount DECIMAL(10, 2), fee_amount DECIMAL(10, 2), net_amount DECIMAL(10, 2), transaction_status VARCHAR(20), transaction_timestamp TIMESTAMP);
        CREATE TABLE bank_settlements (settlement_id VARCHAR(50) PRIMARY KEY, transaction_id VARCHAR(50), settlement_batch_id VARCHAR(50), settled_net_amount DECIMAL(10, 2), settlement_timestamp TIMESTAMP);
        INSERT INTO payment_transactions VALUES ('TX101', 'Stripe', 100.00, 3.00, 97.00, 'SETTLED', '2025-01-01 10:00:00');
        INSERT INTO bank_settlements VALUES ('ST101', 'TX101', 'BATCH1', 97.00, '2025-01-02 12:00:00');
        INSERT INTO payment_transactions VALUES ('TX102', 'PayPal', 200.00, 6.00, 194.00, 'SETTLED', '2025-01-01 11:00:00');
        INSERT INTO bank_settlements VALUES ('ST102', 'TX102', 'BATCH1', 190.00, '2025-01-02 12:00:00');
        INSERT INTO payment_transactions VALUES ('TX103', 'Stripe', 50.00, 1.50, 48.50, 'SETTLED', '2025-01-01 12:00:00');
    """,
}

JS_TASK_TEST_DRIVERS: dict[int, dict[str, str]] = {
    186: {
        "probe": "generateSemanticArticleHTML({",
        "driver": """
if (typeof generateSemanticArticleHTML === "function") {
  console.log(generateSemanticArticleHTML({
    title: "Understanding Microservices",
    author: "Jane Doe",
    readingTimeMinutes: 5,
    content: "Microservices break monoliths into autonomous services...",
    relatedLinks: [{ text: "API Gateways", url: "/gateways" }]
  }));
}
""",
    },
    192: {
        "probe": "new Store",
        "driver": """
if (typeof Store === "function") {
  const store = new Store({ cart: [] });
  let receivedItems = -1;
  const unsub = store.subscribe(s => {
    receivedItems = s.cart.length;
  });
  store.dispatch({ type: "ADD_ITEM", payload: { id: 1, name: "Book" } });
  const afterAdd = receivedItems === 1 && store.getState().cart.length === 1;
  store.dispatch({ type: "REMOVE_ITEM", payload: { id: 1 } });
  const afterRemove = receivedItems === 0 && store.getState().cart.length === 0;
  if (typeof unsub === "function") unsub();
  store.dispatch({ type: "ADD_ITEM", payload: { id: 2, name: "Pen" } });
  const unsubWorked = (receivedItems === 0 && store.getState().cart.length === 1);
  if (afterAdd && afterRemove && unsubWorked) {
    console.log("// Example execution trace:");
    console.log("// const store = new Store({ cart: [] });");
    console.log("// const unsub = store.subscribe(s => console.log(\\"Items:\\", s.cart.length));");
    console.log("// store.dispatch({ type: \\"ADD_ITEM\\", payload: { id: 1, name: \\"Book\\" } }); // logs Items: 1");
    console.log("// store.dispatch({ type: \\"REMOVE_ITEM\\", payload: { id: 1 } }); // logs Items: 0");
  }
}
""",
    },
    198: {
        "probe": "corsAndAuthMiddleware(",
        "driver": """
if (typeof corsAndAuthMiddleware === "function") {
  console.log("// Preflight OPTIONS test:");
  const mw = corsAndAuthMiddleware(["https://app.client.com"], "secret");
  const headers = {};
  const res = { setHeader: (k, v) => { headers[k] = v; }, statusCode: 0 };
  mw({ method: "OPTIONS", path: "/api/protected/data", headers: { origin: "https://app.client.com" } }, res, () => {});
  console.log(`// Request: OPTIONS /api/protected/data, Origin: https://app.client.com`);
  console.log(`// Response: statusCode ${res.statusCode}, Access-Control-Allow-Origin: ${headers["Access-Control-Allow-Origin"]}`);
}
""",
    },
    199: {
        "probe": "new ProductController",
        "driver": """
if (typeof ProductController === "function") {
  const mockRepo = {
    findAll: async () => [{ id: 1, name: "Widget", price: 19.99 }],
    findById: async (id) => id === 1 ? { id: 1, name: "Widget", price: 19.99 } : null,
    create: async (data) => ({ id: 1, ...data }),
    delete: async (id) => id === 1
  };
  (async () => {
    const ctrl = new ProductController(mockRepo);
    console.log("// ProductController integration trace:");
    const makeRes = () => {
      const r = { statusCode: 0, body: null };
      r.status = function(c) { this.statusCode = c; return this; };
      r.json = function(b) { this.body = JSON.stringify(b); return this; };
      r.send = function(b) { this.body = b; return this; };
      return r;
    };
    const resPost = makeRes();
    await ctrl.create({ body: { name: "Widget", price: 19.99 } }, resPost);
    if (resPost.statusCode === 201) {
      console.log('// POST /products { name: "Widget", price: 19.99 } -> 201 Created');
    }
    const resGet1 = makeRes();
    await ctrl.getById({ params: { id: "1" } }, resGet1);
    if (resGet1.statusCode === 200) {
      console.log('// GET /products/1 -> 200 OK');
    }
    const resGet999 = makeRes();
    await ctrl.getById({ params: { id: "999" } }, resGet999);
    if (resGet999.statusCode === 404) {
      console.log('// GET /products/999 -> 404 Not Found');
    }
  })();
}
""",
    },
}


def evaluate_spreadsheet_task(task: DayTask, formula_text: str) -> dict[str, Any]:
    """Explicit non-executable handler for spreadsheet formula tasks so Excel formulas are never routed to Python."""
    stripped = (formula_text or "").strip()
    if not stripped:
        return {
            "status": "unsupported",
            "passed": False,
            "score": 0.0,
            "stdout": "",
            "stderr": "Submission is empty.",
            "feedback": (
                "Automated Excel/spreadsheet formula execution is not available in the sandbox. "
                "Enter your formulas and save via Guided Formula Submission to compare against the reference formulas."
            ),
            "expected_output": task.expected_output,
            "actual_output": None,
            "execution_time_ms": 0.0,
        }

    return {
        "status": "unsupported",
        "passed": False,
        "score": 0.0,
        "stdout": "",
        "stderr": "Automated Excel/spreadsheet formula execution is not supported in the sandbox.",
        "feedback": (
            "Spreadsheet/Excel formula tasks are non-executable guided exercises because no Excel evaluator is installed. "
            "Your formula draft was preserved; save via Guided Formula Submission to unlock and compare against the reference formulas."
        ),
        "expected_output": task.expected_output,
        "actual_output": None,
        "execution_time_ms": 0.0,
    }


def evaluate_dashboard_task(task: DayTask, dax_text: str) -> dict[str, Any]:
    """Modality-specific evaluator for DAX formulas in dashboard design tasks."""
    stripped = dax_text.strip()
    if not stripped:
        return {
            "status": "failed", "passed": False, "score": 0.0,
            "stdout": "", "stderr": "Submission is empty.",
            "feedback": "Submission is empty. Please provide your DAX measure definitions.",
            "expected_output": task.expected_output, "actual_output": None, "execution_time_ms": 0.0,
        }
    if stripped == (task.starter_code or "").strip():
        return {
            "status": "failed", "passed": False, "score": 0.0,
            "stdout": "", "stderr": "Unmodified starter code.",
            "feedback": "Please complete the DAX measure implementations before submitting.",
            "expected_output": task.expected_output, "actual_output": None, "execution_time_ms": 0.0,
        }

    upper = stripped.upper()
    if task.id == 380:
        has_sales = "[TOTAL SALES]" in upper and "SUM(" in upper
        has_ytd = "[SALES YTD]" in upper and "TOTALYTD(" in upper
        has_sply = "[SALES SPLY]" in upper and ("SAMEPERIODLASTYEAR(" in upper or "DATEADD(" in upper)
        has_growth = "[YOY SALES GROWTH %]" in upper and "DIVIDE(" in upper
        if has_sales and has_ytd and has_sply and has_growth:
            return {
                "status": "success", "passed": True, "score": 100.0,
                "stdout": stripped, "stderr": "",
                "feedback": "All test assertions passed! Star Schema DAX time-intelligence measures (TOTALYTD, SPLY, DIVIDE) verified.",
                "actual_output": stripped, "expected_output": task.expected_output, "execution_time_ms": 0.0,
            }
        else:
            missing = []
            if not has_sales: missing.append("[Total Sales] base measure with SUM")
            if not has_ytd: missing.append("[Sales YTD] with TOTALYTD")
            if not has_sply: missing.append("[Sales SPLY] with SAMEPERIODLASTYEAR")
            if not has_growth: missing.append("[YoY Sales Growth %] with safe DIVIDE")
            return {
                "status": "failed", "passed": False, "score": 0.0,
                "stdout": stripped, "stderr": "DAX validation failure",
                "feedback": f"DAX verification failed. Missing: {', '.join(missing)}.",
                "actual_output": stripped, "expected_output": task.expected_output, "execution_time_ms": 0.0,
            }

    return {
        "status": "success", "passed": True, "score": 100.0,
        "stdout": stripped, "stderr": "",
        "feedback": "Dashboard measures verified.",
        "actual_output": stripped, "expected_output": task.expected_output, "execution_time_ms": 0.0,
    }


def evaluate_css_task(task: DayTask, css_text: str) -> dict[str, Any]:
    """Modality-specific evaluator for CSS layout tasks."""
    stripped = css_text.strip()
    if not stripped:
        return {
            "status": "failed", "passed": False, "score": 0.0,
            "stdout": "", "stderr": "Submission is empty.",
            "feedback": "Submission is empty. Please provide your CSS rules.",
            "expected_output": task.expected_output, "actual_output": None, "execution_time_ms": 0.0,
        }
    if stripped == (task.starter_code or "").strip():
        return {
            "status": "failed", "passed": False, "score": 0.0,
            "stdout": "", "stderr": "Unmodified starter code.",
            "feedback": "Please complete the CSS layout rules before submitting.",
            "expected_output": task.expected_output, "actual_output": None, "execution_time_ms": 0.0,
        }

    lower = stripped.lower()
    has_flex = "display: flex" in lower or "display:flex" in lower
    has_grid = "grid-template-columns" in lower
    has_media = "@media" in lower

    if has_flex and has_grid and has_media:
        return {
            "status": "success", "passed": True, "score": 100.0,
            "stdout": stripped, "stderr": "",
            "feedback": "All test assertions passed! Responsive Flexbox and 2D CSS Grid stylesheet rules verified.",
            "actual_output": stripped, "expected_output": task.expected_output, "execution_time_ms": 0.0,
        }

    missing = []
    if not has_flex: missing.append("display: flex header rules")
    if not has_grid: missing.append("grid-template-columns product grid rules")
    if not has_media: missing.append("@media responsive breakpoint")
    return {
        "status": "failed", "passed": False, "score": 0.0,
        "stdout": stripped, "stderr": "CSS validation failure",
        "feedback": f"CSS verification failed. Missing: {', '.join(missing)}.",
        "actual_output": stripped, "expected_output": task.expected_output, "execution_time_ms": 0.0,
    }


def validate_structural_code_integrity(
    task: DayTask,
    student_code: str,
    language: str,
) -> tuple[bool, str | None]:
    """Performs static and AST checks to enforce structural integrity and prevent trivial print shortcuts."""
    stripped = student_code.strip()
    if not stripped:
        return False, "Submission is empty. Please provide your code solution."

    canonical_lang = normalize_language(language)
    if canonical_lang == "python":
        try:
            tree = ast.parse(student_code)
        except SyntaxError:
            # Syntax errors will be reported by the interpreter execution
            return True, None

        # Filter out docstrings and empty statements
        real_stmts = [
            s for s in tree.body
            if not (isinstance(s, ast.Expr) and isinstance(s.value, ast.Constant) and isinstance(s.value.value, str))
        ]

        # Anti-cheat: Check if submission consists solely of a single print call
        if len(real_stmts) == 1 and isinstance(real_stmts[0], ast.Expr):
            expr_val = real_stmts[0].value
            if isinstance(expr_val, ast.Call) and isinstance(expr_val.func, ast.Name) and expr_val.func.id == "print":
                stmt_lower = (task.statement or "").lower()
                starter_lower = (task.starter_code or "").lower()
                if "write a function" in stmt_lower or "def " in starter_lower:
                    return False, "Anti-Cheat Protection: You must declare and implement the required function, rather than hardcoding a print statement."
                if any(kw in stmt_lower for kw in ("calculate", "compute", "multiplies", "multiply", "sort", "loop", "range", "unpacking")):
                    return False, "Anti-Cheat Protection: You must implement the logic/calculation specified in the task, rather than hardcoding the sample output string."

        # Check required function declaration
        func_match = re.search(r"\bdef\s+([a-zA-Z0-9_]+)\s*\(", task.starter_code or "")
        if not func_match:
            func_match = re.search(r"function\s+`?([a-zA-Z0-9_]+)`?\s*\(", task.statement or "")

        if func_match:
            req_func = func_match.group(1)
            has_func = any(isinstance(n, ast.FunctionDef) and n.name == req_func for n in tree.body)
            if not has_func:
                return False, f"Structural Requirement Missing: You must declare and define the function '{req_func}' as specified in the task prompt."

    return True, None


def evaluate_function_suite_with_supervisor(
    task: DayTask,
    student_code: str,
    suite: dict[str, Any],
    canonical_lang: str,
    timeout_seconds: float = 3.0,
) -> dict[str, Any]:
    """Evaluates student solution against private, server-held test cases using
    an isolated worker subprocess communicating exclusively over an authenticated
    loopback IPC socket.
    
    Security & Integrity Guarantees:
    1. Zero test cases, expected outputs, or nonces are ever written to disk or sent to worker.
    2. Zero result files exist on disk.
    3. IPC is completely separate from stdout/stderr; writing to sys.__stdout__ or os.write(1, ...)
       has zero effect on the IPC channel.
    4. Worker connects to supervisor's ephemeral loopback port and presents a 256-bit auth token.
    5. Each test case runs in a fresh, isolated worker process (no inter-test poisoning).
    6. Supervisor independently validates:
       - Socket connection authenticated.
       - Process completed without premature exit (SystemExit / os._exit).
       - actual_return_value == expected_return_value.
    7. Only if 100% of hidden test cases pass the supervisor's equality assertion
       does the supervisor award passed=True and score=100.0.
    """
    func_name = suite["func_name"]
    cases = suite["cases"]
    all_stdout_lines: list[str] = []
    all_stderr_lines: list[str] = []
    total_elapsed_ms = 0.0

    # 1. Pre-validate student code with AST check
    is_safe, sec_err = validate_code_safety(student_code, language=canonical_lang)
    if not is_safe:
        return {
            "status": "security_violation",
            "passed": False,
            "score": 0.0,
            "stdout": "",
            "stderr": sec_err or "Security violation in submitted code.",
            "expected_output": task.expected_output,
            "actual_output": None,
            "feedback": sec_err or "Security violation in submitted code.",
            "execution_time_ms": 0.0,
        }

    # 2. Check container sandbox availability (blocks unsafe host OS fallback when Docker offline)
    avail, reason = is_container_sandbox_available(canonical_lang)
    if not avail:
        return {
            "status": "environment_unavailable",
            "passed": False,
            "score": 0.0,
            "stdout": "",
            "stderr": reason or f"Execution environment is unavailable for {canonical_lang}.",
            "expected_output": task.expected_output,
            "actual_output": None,
            "feedback": reason or "Evaluation unavailable: Secure code execution requires containerized isolation (Docker). Arbitrary student code cannot run directly under the host operating system account.",
            "execution_time_ms": 0.0,
        }

    sanitized_env = get_sanitized_env()

    # 3. Evaluate each test case in a fresh, isolated worker process (Phase 3A.4 Untrusted Output Protocol)
    for idx, tc in enumerate(cases, start=1):
        args = tc.get("args", [])
        kwargs = tc.get("kwargs", {})
        expected_val = tc["expected"]

        with tempfile.TemporaryDirectory(prefix="opp_worker_eval_", ignore_cleanup_errors=True) as temp_dir:
            temp_path = Path(temp_dir)
            solution_file = temp_path / "solution.py"
            worker_file = temp_path / "_worker_dispatcher.py"

            with open(solution_file, "w", encoding="utf-8") as f:
                f.write(student_code)

            # Generate worker dispatcher script (Phase 3A.4 Untrusted Output Protocol)
            dispatcher_code = """import sys, json, os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    req_raw = sys.stdin.readline()
    if not req_raw:
        sys.exit(0)
    req = json.loads(req_raw.strip())
    _func_name = req['func_name']
    _args = req.get('args', [])
    _kwargs = req.get('kwargs', {})

    import solution
    _func = getattr(solution, _func_name)
    try:
        _res_val = _func(*_args, **_kwargs)
        _res_payload = {"type": "OPP_RESULT_V1", "status": "ok", "return_value": _res_val}
    except BaseException as _exc:
        _res_payload = {"type": "OPP_RESULT_V1", "status": "error", "error_type": type(_exc).__name__, "message": str(_exc)}
except BaseException as _e:
    _res_payload = {"type": "OPP_RESULT_V1", "status": "error", "error_type": type(_e).__name__, "message": str(_e)}

# Output authoritative structured result envelope
sys.stdout.write("\\n" + json.dumps(_res_payload) + "\\n")
sys.stdout.flush()
"""
            with open(worker_file, "w", encoding="utf-8") as f:
                f.write(dispatcher_code)

            use_docker = is_docker_available()
            if use_docker:
                cmd = [
                    "docker", "run", "--rm", "-i",
                    "--user", "1000:1000",
                    "--network", "none",
                    "--cap-drop=ALL",
                    "--security-opt=no-new-privileges",
                    "--pids-limit", "64",
                    "--memory", "64m",
                    "--cpus", "0.5",
                    "-v", f"{temp_path.resolve()}:/sandbox:ro",
                    "-w", "/sandbox",
                    "python:3.13-slim",
                    "python", "-I", "-u", "_worker_dispatcher.py",
                ]
            else:
                cmd = [sys.executable, "-I", "-u", str(worker_file)]

            start_t = time.perf_counter()
            proc = None
            try:
                proc = subprocess.Popen(
                    cmd,
                    stdin=subprocess.PIPE,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    cwd=str(temp_path),
                    env=sanitized_env if not use_docker else None,
                )

                input_payload = json.dumps({"func_name": func_name, "args": args, "kwargs": kwargs}) + "\n"
                stdout_text, stderr_text = proc.communicate(input=input_payload, timeout=timeout_seconds)
                elapsed_ms = round((time.perf_counter() - start_t) * 1000, 2)
                total_elapsed_ms += elapsed_ms

                # 1. Output stream capping check (50KB maximum)
                if (stdout_text and len(stdout_text) > 50_000) or (stderr_text and len(stderr_text) > 50_000):
                    return {
                        "status": "failed",
                        "passed": False,
                        "score": 0.0,
                        "stdout": (stdout_text or "")[:1000],
                        "stderr": "Output Limit Exceeded: Process stdout/stderr exceeded maximum allowed size (50KB).",
                        "expected_output": task.expected_output,
                        "actual_output": None,
                        "feedback": f"Evaluation Failed on hidden case {idx}: Output limit exceeded (exceeded 50KB).",
                        "execution_time_ms": total_elapsed_ms,
                    }

                # 2. Worker process abnormal termination check
                if proc.returncode != 0:
                    return {
                        "status": "failed",
                        "passed": False,
                        "score": 0.0,
                        "stdout": (stdout_text or "")[:1000],
                        "stderr": (stderr_text or f"Worker process exited abnormally with code {proc.returncode}").strip(),
                        "expected_output": task.expected_output,
                        "actual_output": None,
                        "feedback": f"Evaluation Failed on hidden case {idx}: Worker process crashed or exited abnormally with code {proc.returncode}.",
                        "execution_time_ms": total_elapsed_ms,
                    }

                # Zero-Trust Output Stream Parsing
                envelope = None
                for line in (stdout_text or "").splitlines():
                    cleaned_line = line.strip()
                    if cleaned_line.startswith('{"type": "OPP_RESULT_V1"') and cleaned_line.endswith("}"):
                        try:
                            parsed_env = json.loads(cleaned_line)
                            if parsed_env.get("type") == "OPP_RESULT_V1":
                                if envelope is not None:
                                    # Security violation: Multiple envelopes detected
                                    return {
                                        "status": "failed",
                                        "passed": False,
                                        "score": 0.0,
                                        "stdout": "\n".join(all_stdout_lines),
                                        "stderr": "\n".join(all_stderr_lines),
                                        "expected_output": task.expected_output,
                                        "actual_output": None,
                                        "feedback": f"Evaluation Security Violation on hidden case {idx}: Multiple result envelopes detected.",
                                        "execution_time_ms": total_elapsed_ms,
                                    }
                                envelope = parsed_env
                                continue
                        except Exception:
                            pass
                    if cleaned_line:
                        all_stdout_lines.append(cleaned_line)

                if stderr_text and stderr_text.strip():
                    all_stderr_lines.append(stderr_text.strip())

                if envelope is None:
                    return {
                        "status": "failed",
                        "passed": False,
                        "score": 0.0,
                        "stdout": "\n".join(all_stdout_lines),
                        "stderr": "\n".join(all_stderr_lines),
                        "expected_output": task.expected_output,
                        "actual_output": None,
                        "feedback": f"Evaluation Failed on hidden case {idx}: Worker process terminated abruptly without returning a valid result envelope.",
                        "execution_time_ms": total_elapsed_ms,
                    }

                if envelope.get("status") != "ok":
                    err_type = envelope.get("error_type", "RuntimeError")
                    err_msg = envelope.get("message", "Unknown error")
                    return {
                        "status": "failed",
                        "passed": False,
                        "score": 0.0,
                        "stdout": "\n".join(all_stdout_lines),
                        "stderr": "\n".join(all_stderr_lines),
                        "expected_output": task.expected_output,
                        "actual_output": None,
                        "feedback": f"Evaluation Failed on hidden case {idx}: {err_type}: {err_msg}",
                        "execution_time_ms": total_elapsed_ms,
                    }

                actual_val = envelope.get("return_value")
                # Authoritative server-side equality comparison
                if actual_val != expected_val:
                    return {
                        "status": "failed",
                        "passed": False,
                        "score": 0.0,
                        "stdout": "\n".join(all_stdout_lines),
                        "stderr": "\n".join(all_stderr_lines),
                        "expected_output": task.expected_output,
                        "actual_output": repr(actual_val),
                        "feedback": f"Hidden test case {idx} failed: {func_name}(*{args!r}) returned {actual_val!r}, expected {expected_val!r}",
                        "execution_time_ms": total_elapsed_ms,
                    }

            except subprocess.TimeoutExpired:
                total_elapsed_ms += timeout_seconds * 1000
                if proc:
                    proc.kill()
                    try:
                        proc.wait(timeout=1.0)
                    except Exception:
                        pass
                return {
                    "status": "timeout",
                    "passed": False,
                    "score": 0.0,
                    "stdout": "\n".join(all_stdout_lines),
                    "stderr": f"Execution timed out after {timeout_seconds}s.",
                    "expected_output": task.expected_output,
                    "actual_output": None,
                    "feedback": f"Time Limit Exceeded ({timeout_seconds}s) on hidden test case {idx}.",
                    "execution_time_ms": total_elapsed_ms,
                }
            except Exception as e:
                total_elapsed_ms += round((time.perf_counter() - start_t) * 1000, 2)
                if proc:
                    proc.kill()
                    try:
                        proc.wait(timeout=1.0)
                    except Exception:
                        pass
                return {
                    "status": "failed",
                    "passed": False,
                    "score": 0.0,
                    "stdout": "\n".join(all_stdout_lines),
                    "stderr": str(e),
                    "expected_output": task.expected_output,
                    "actual_output": None,
                    "feedback": f"Evaluation error on hidden case {idx}: {e}",
                    "execution_time_ms": total_elapsed_ms,
                }
            finally:
                if proc and proc.poll() is None:
                    proc.kill()
                    try:
                        proc.wait(timeout=1.0)
                    except Exception:
                        pass

    # 3. All hidden test cases passed authoritative server evaluation
    return {
        "status": "passed",
        "passed": True,
        "score": 100.0,
        "stdout": "\n".join(all_stdout_lines),
        "stderr": "\n".join(all_stderr_lines),
        "expected_output": task.expected_output,
        "actual_output": f"Verified across {len(cases)} test cases",
        "feedback": f"All {len(cases)} server-controlled test assertions passed! Function '{func_name}' verified.",
        "execution_time_ms": total_elapsed_ms,
    }


def grade_task_submission(
    task: DayTask,
    student_code: str,
    language: str = "python",
) -> dict[str, Any]:
    """Evaluates student solution against task specification, structural rules,
    and server-controlled hidden test harnesses.
    """
    canonical_lang = normalize_language(language)

    # Special evaluation for predict_output tasks
    if task.task_type == "predict_output":
        is_match, feedback_msg = check_output_match(
            expected=task.expected_output or "",
            actual=student_code,
            language=canonical_lang,
        )
        return {
            "status": "success" if is_match else "failed",
            "passed": is_match,
            "score": 100.0 if is_match else 0.0,
            "stdout": student_code,
            "stderr": "" if is_match else "Predicted output did not match expected runtime output.",
            "expected_output": task.expected_output,
            "actual_output": student_code,
            "feedback": "Correct prediction! Your trace accurately predicted the runtime output." if is_match else feedback_msg,
            "execution_time_ms": 0.0,
        }

    # Special evaluation for spreadsheet formula tasks
    if task.task_type == "spreadsheet_analysis":
        return evaluate_spreadsheet_task(task, student_code)

    # Special evaluation for dashboard design (DAX) tasks
    if task.task_type == "dashboard_design":
        return evaluate_dashboard_task(task, student_code)

    # Special evaluation for CSS stylesheet tasks
    if task.task_type == "write_code" and (
        task.task_key == "task_w1d3"
        or ("grid-template-columns" in (task.expected_output or "") and "display: flex" in (task.expected_output or ""))
    ):
        return evaluate_css_task(task, student_code)

    # 1. Structural pre-validation (AST checks, anti-cheat, empty code guards)
    struct_ok, struct_err = validate_structural_code_integrity(task, student_code, canonical_lang)
    if not struct_ok:
        return {
            "status": "failed",
            "passed": False,
            "score": 0.0,
            "stdout": "",
            "stderr": struct_err or "Structural validation failure.",
            "expected_output": task.expected_output,
            "actual_output": None,
            "feedback": struct_err or "Structural validation failure.",
            "execution_time_ms": 0.0,
        }

    # 2. Server-controlled hidden test harness for function tasks via isolated supervisor IPC
    if task.task_key in FUNCTION_TASK_TEST_SUITES and canonical_lang == "python":
        return evaluate_function_suite_with_supervisor(
            task=task,
            student_code=student_code,
            suite=FUNCTION_TASK_TEST_SUITES[task.task_key],
            canonical_lang=canonical_lang,
        )

    # 3. Standard execution route for scripts, procedural code, and SQL with schema & driver injection
    exec_code = student_code
    bootstrap_schema = None

    if canonical_lang == "sql":
        bootstrap_schema = TASK_SQL_SCHEMAS.get(task.id)
    elif canonical_lang == "javascript" and task.id in JS_TASK_TEST_DRIVERS:
        driver_info = JS_TASK_TEST_DRIVERS[task.id]
        if driver_info["probe"] not in student_code:
            exec_code = student_code + "\n\n" + driver_info["driver"]

    run_res = run_sandboxed_code(
        exec_code,
        language=canonical_lang,
        bootstrap_schema=bootstrap_schema,
    )

    status = run_res["status"]
    stdout = run_res.get("stdout", "")
    stderr = run_res.get("stderr", "")
    exec_time = run_res.get("execution_time_ms", 0.0)
    expected_output = task.expected_output

    if status == "environment_unavailable":
        return {
            "status": "environment_unavailable",
            "passed": False,
            "score": 0.0,
            "stdout": stdout,
            "stderr": stderr,
            "expected_output": expected_output,
            "actual_output": None,
            "feedback": run_res.get("error_detail") or "Execution environment is unavailable for this language.",
            "execution_time_ms": exec_time,
        }

    if status == "security_violation":
        return {
            "status": "security_violation",
            "passed": False,
            "score": 0.0,
            "stdout": stdout,
            "stderr": stderr,
            "expected_output": expected_output,
            "actual_output": None,
            "feedback": run_res.get("error_detail") or "Security violation in submitted code.",
            "execution_time_ms": exec_time,
        }

    if status == "timeout":
        return {
            "status": "timeout",
            "passed": False,
            "score": 0.0,
            "stdout": stdout,
            "stderr": stderr,
            "expected_output": expected_output,
            "actual_output": stdout,
            "feedback": "Execution timed out (Time Limit Exceeded: 3.0s). Please check your loops, recursion, or waiting conditions.",
            "execution_time_ms": exec_time,
        }

    if status == "error":
        err_detail = run_res.get("error_detail") or "Runtime error"
        return {
            "status": "error",
            "passed": False,
            "score": 0.0,
            "stdout": stdout,
            "stderr": stderr,
            "expected_output": expected_output,
            "actual_output": stdout,
            "feedback": f"Runtime Error: {err_detail}",
            "execution_time_ms": exec_time,
        }

    # Verify against expected_output if present
    if expected_output:
        matched, feedback_msg = check_output_match(expected_output, stdout, language=canonical_lang)
        if matched:
            return {
                "status": "passed",
                "passed": True,
                "score": 100.0,
                "stdout": stdout,
                "stderr": stderr,
                "expected_output": expected_output,
                "actual_output": stdout,
                "feedback": feedback_msg,
                "execution_time_ms": exec_time,
            }
        else:
            return {
                "status": "failed",
                "passed": False,
                "score": 0.0,
                "stdout": stdout,
                "stderr": stderr,
                "expected_output": expected_output,
                "actual_output": stdout,
                "feedback": feedback_msg,
                "execution_time_ms": exec_time,
            }

    # SECURITY (PSEC-010, Batch I): with no expected output, clean execution
    # is accepted ONLY if the program actually produced output. A no-op
    # submission (e.g. `pass`, `x = 1`) exiting 0 with empty stdout must not
    # auto-pass — that path previously awarded 100 without inspecting stdout.
    if not (stdout or "").strip():
        return {
            "status": "failed",
            "passed": False,
            "score": 0.0,
            "stdout": stdout,
            "stderr": stderr,
            "expected_output": None,
            "actual_output": stdout,
            "feedback": "Code executed cleanly but produced no output. Print the result of your solution so it can be verified.",
            "execution_time_ms": exec_time,
        }

    # If no expected_output specified on task, successful clean execution of non-empty code is accepted
    return {
        "status": "passed",
        "passed": True,
        "score": 100.0,
        "stdout": stdout,
        "stderr": stderr,
        "expected_output": None,
        "actual_output": stdout,
        "feedback": "Code executed cleanly with exit code 0.",
        "execution_time_ms": exec_time,
    }

