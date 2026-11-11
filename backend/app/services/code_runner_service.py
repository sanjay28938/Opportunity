"""OpportunityAI Multi-Language Sandboxed Code Runner Service.

Executes student code submissions in a secured, resource-constrained sandbox
supporting Python, JavaScript (Node.js), and SQL (SQLite) with:
1. Docker-based container isolation where available (--network none, --memory 64m, --cpus 0.5).
2. Hardened host runner fallback with scrubbed environment variables (secrets/keys purged).
3. Pre-execution static and AST security analysis.
4. SQLite in-memory isolation with authorizer blocking external database attachments.
5. Hard execution timeouts, output stream capping (50KB), and safe ephemeral cleanup.
"""

import ast
import logging
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

logger = logging.getLogger("opportunity.code_runner")

# ============================================================================
# CONSTANTS & SECURITY POLICIES
# ============================================================================

DEFAULT_TIMEOUT_SECONDS = 3.0
MAX_OUTPUT_LENGTH = 50_000

# Python modules that compromise server infrastructure, host operating system, or network
FORBIDDEN_MODULES: set[str] = {
    "os",
    "sys",
    "subprocess",
    "socket",
    "pty",
    "ctypes",
    "multiprocessing",
    "threading",
    "_thread",
    "paramiko",
    "telnetlib",
    "http",
    "urllib",
    "requests",
    "httpx",
    "aiohttp",
    "shutil",
    "posix",
    "nt",
    "importlib",
    "builtins",
    "signal",
    "resource",
}

# Python runtime calls allowing arbitrary code execution
FORBIDDEN_CALLS: set[str] = {
    "eval",
    "exec",
    "compile",
    "__import__",
}

# JavaScript / Node.js core modules compromising host infrastructure or network
FORBIDDEN_JS_MODULES: set[str] = {
    "child_process",
    "cluster",
    "dgram",
    "dns",
    "fs",
    "http",
    "http2",
    "https",
    "net",
    "tls",
    "v8",
    "vm",
    "worker_threads",
}

# Environment variable name substrings that must be stripped before subprocess execution
BLOCKED_ENV_SUBSTRINGS: tuple[str, ...] = (
    "SECRET",
    "KEY",
    "DATABASE",
    "GEMINI",
    "TOKEN",
    "PASSWORD",
    "API",
    "AUTH",
    "CREDENTIAL",
    "POSTGRES",
    "SQLALCHEMY",
    "REDIS",
    "JWT",
    "ADMIN",
    "PRIVATE",
)

# Allowed host environment variables for basic runtime execution
ALLOWED_ENV_VARS_WIN: set[str] = {
    "SYSTEMROOT",
    "SYSTEMDRIVE",
    "WINDIR",
    "PATHEXT",
    "COMSPEC",
    "TEMP",
    "TMP",
    "LOCALAPPDATA",
    "APPDATA",
    "USERPROFILE",
    "HOMEDRIVE",
    "HOMEPATH",
    "NUMBER_OF_PROCESSORS",
    "PROCESSOR_ARCHITECTURE",
    "PATH",
}

ALLOWED_ENV_VARS_POSIX: set[str] = {
    "PATH",
    "HOME",
    "LANG",
    "LC_ALL",
    "TMPDIR",
    "TEMP",
    "TMP",
}

# SQL Bootstrap schema for curriculum queries (customers, orders, products)
SQL_BOOTSTRAP_SCHEMA: str = """
CREATE TABLE IF NOT EXISTS customers (
    id INTEGER PRIMARY KEY,
    full_name TEXT,
    email TEXT,
    is_active INTEGER DEFAULT 1,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY,
    customer_id INTEGER,
    total_amount REAL,
    status TEXT DEFAULT 'completed',
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY,
    name TEXT,
    category TEXT,
    price REAL,
    stock INTEGER
);

INSERT OR IGNORE INTO customers (id, full_name, email, is_active) VALUES
    (1, 'Alice Smith', 'alice@example.com', 1),
    (2, 'Bob Jones', 'bob@example.com', 1),
    (3, 'Carol White', 'carol@example.com', 1),
    (4, 'David Brown', 'david@example.com', 1),
    (5, 'Eve Black', 'eve@example.com', 1),
    (6, 'Frank Green', 'frank@example.com', 0),
    (7, 'Grace Lee', 'grace@example.com', 1),
    (8, 'Heidi Miller', 'heidi@example.com', 1),
    (9, 'Ivan Davis', 'ivan@example.com', 0),
    (10, 'Judy Wilson', 'judy@example.com', 1);

INSERT OR IGNORE INTO orders (id, customer_id, total_amount, status) VALUES
    (101, 1, 99.50, 'completed'),
    (102, 1, 45.00, 'completed'),
    (103, 2, 120.00, 'completed'),
    (104, 3, 30.00, 'completed'),
    (105, 4, 210.00, 'completed'),
    (106, 5, 85.00, 'completed'),
    (107, 7, 150.00, 'completed'),
    (108, 8, 60.00, 'completed'),
    (109, 10, 199.99, 'completed'),
    (110, 1, 15.00, 'completed');

INSERT OR IGNORE INTO products (id, name, category, price, stock) VALUES
    (1, 'Standard Laptop', 'Electronics', 899.99, 45),
    (2, 'Ergonomic Mouse', 'Electronics', 49.99, 120),
    (3, 'Mechanical Keyboard', 'Electronics', 119.50, 75);
"""

# Cached Docker availability
_docker_available_cache: bool | None = None


# ============================================================================
# ENVIRONMENT & DOCKER HELPERS
# ============================================================================

def is_docker_available() -> bool:
    """Checks whether the Docker CLI and daemon are reachable on this host."""
    global _docker_available_cache
    if _docker_available_cache is not None:
        return _docker_available_cache

    docker_bin = shutil.which("docker")
    if not docker_bin:
        _docker_available_cache = False
        return False

    try:
        proc = subprocess.run(
            [docker_bin, "info"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=1.5,
        )
        _docker_available_cache = (proc.returncode == 0)
    except Exception:
        _docker_available_cache = False

    return _docker_available_cache


def get_sanitized_env() -> dict[str, str]:
    """Generates a scrubbed environment dictionary stripping secrets, keys, and tokens."""
    sanitized: dict[str, str] = {}
    is_win = sys.platform.startswith("win")
    allowed_keys = ALLOWED_ENV_VARS_WIN if is_win else ALLOWED_ENV_VARS_POSIX

    for k, v in os.environ.items():
        k_upper = k.upper()
        # Verify whitelist
        if k_upper in allowed_keys:
            # Verify no secret keywords in key name
            if not any(blocked in k_upper for blocked in BLOCKED_ENV_SUBSTRINGS):
                sanitized[k] = v

    # Set hardened runtime flags
    sanitized["PYTHONUNBUFFERED"] = "1"
    sanitized["PYTHONDONTWRITEBYTECODE"] = "1"
    sanitized["NODE_OPTIONS"] = "--no-addons --disallow-code-generation-from-strings"

    return sanitized


def normalize_language(lang: str) -> str:
    """Normalizes language aliases into canonical language identifiers."""
    cleaned = (lang or "python").strip().lower()
    if cleaned in ("python", "py", "python3"):
        return "python"
    if cleaned in ("javascript", "js", "node", "nodejs", "typescript", "ts"):
        return "javascript"
    if cleaned in ("sql", "sqlite", "sqlite3"):
        return "sql"
    return cleaned


# ============================================================================
# SECURITY VALIDATION
# ============================================================================

def validate_code_safety(code: str, language: str = "python") -> tuple[bool, str | None]:
    """Validates code safety according to language-specific security policies.

    Returns:
        (is_safe, error_message)
    """
    canonical_lang = normalize_language(language)

    if canonical_lang not in ("python", "javascript", "sql"):
        return False, f"Unsupported language '{language}'. Supported languages are: python, javascript, sql."

    # 1. PYTHON SECURITY VALIDATION
    if canonical_lang == "python":
        try:
            tree = ast.parse(code)
        except SyntaxError:
            # Syntax errors are handled at execution time by the interpreter
            return True, None

        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    root_pkg = alias.name.split(".")[0]
                    if root_pkg in FORBIDDEN_MODULES:
                        return (
                            False,
                            f"Security Violation: Importing module '{root_pkg}' is restricted in the sandbox.",
                        )
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    root_pkg = node.module.split(".")[0]
                    if root_pkg in FORBIDDEN_MODULES:
                        return (
                            False,
                            f"Security Violation: Importing from module '{root_pkg}' is restricted in the sandbox.",
                        )
            elif isinstance(node, ast.Call):
                func = node.func
                if isinstance(func, ast.Name) and func.id in FORBIDDEN_CALLS:
                    return (
                        False,
                        f"Security Violation: Invocation of '{func.id}()' is restricted in the sandbox.",
                    )

    # 2. JAVASCRIPT SECURITY VALIDATION
    elif canonical_lang == "javascript":
        # Check forbidden modules via require(...)
        require_match = re.search(r'''require\s*\(\s*['"]([^'"]+)['"]\s*\)''', code)
        if require_match:
            mod_name = require_match.group(1).split("/")[0]
            if mod_name in FORBIDDEN_JS_MODULES:
                return (
                    False,
                    f"Security Violation: Importing module '{mod_name}' is restricted in the sandbox.",
                )

        # Check forbidden modules via dynamic import(...) or static import
        import_match = re.search(r'''(?:import\s+.*?\s+from\s+|import\s*\()\s*['"]([^'"]+)['"]''', code)
        if import_match:
            mod_name = import_match.group(1).split("/")[0]
            if mod_name in FORBIDDEN_JS_MODULES:
                return (
                    False,
                    f"Security Violation: Importing module '{mod_name}' is restricted in the sandbox.",
                )

        # Check process manipulation
        if re.search(r'''\bprocess\.(exit|kill|abort)\b''', code):
            return (
                False,
                "Security Violation: Process termination methods are restricted in the sandbox.",
            )

    # 3. SQL SECURITY VALIDATION
    elif canonical_lang == "sql":
        upper_code = code.upper()
        if re.search(r'''\bATTACH\s+(?:DATABASE\s+)?''', upper_code):
            return (
                False,
                "Security Violation: ATTACH DATABASE is restricted in the sandbox.",
            )
        if re.search(r'''\bDETACH\s+(?:DATABASE\s+)?''', upper_code):
            return (
                False,
                "Security Violation: DETACH DATABASE is restricted in the sandbox.",
            )
        if re.search(r'''\bPRAGMA\b''', upper_code):
            return (
                False,
                "Security Violation: PRAGMA statements are restricted in the sandbox.",
            )

    return True, None


# ============================================================================
# SQL SCRIPT EXECUTION ENGINE
# ============================================================================

def _split_sql_statements(sql: str) -> list[str]:
    """Splits a multi-statement SQL script into individual executable statements."""
    statements: list[str] = []
    buffer: list[str] = []
    for line in sql.splitlines():
        buffer.append(line)
        candidate = "\n".join(buffer).strip()
        if candidate and sqlite3.complete_statement(candidate):
            statements.append(candidate)
            buffer = []
    if buffer:
        remainder = "\n".join(buffer).strip()
        if remainder:
            statements.append(remainder if remainder.endswith(";") else remainder + ";")
    return statements


def execute_sql_in_sandbox(
    sql_code: str,
    timeout_seconds: float = DEFAULT_TIMEOUT_SECONDS,
) -> dict[str, Any]:
    """Executes SQL queries against an isolated in-memory SQLite sandbox.

    Features:
    - Pre-seeded educational schema (customers, orders, products).
    - Hardened authorizer blocking external file or database attachments.
    - Progress handler timeout killer.
    - Clean tabular formatted output.
    """
    start_time = time.perf_counter()
    conn = sqlite3.connect(":memory:")

    # 1. Authorizer to forbid ATTACH, DETACH, PRAGMA
    def _authorizer(action: int, p1: Any, p2: Any, dbname: Any, trigger_name: Any) -> int:
        if action in (sqlite3.SQLITE_ATTACH, sqlite3.SQLITE_DETACH, sqlite3.SQLITE_PRAGMA):
            return sqlite3.SQLITE_DENY
        return sqlite3.SQLITE_OK

    conn.set_authorizer(_authorizer)

    # 2. Progress handler to catch infinite execution / recursive CTEs
    def _progress_handler() -> int:
        if (time.perf_counter() - start_time) > timeout_seconds:
            return 1  # Interrupts SQLite query execution
        return 0

    conn.set_progress_handler(_progress_handler, 1000)

    try:
        # 3. Bootstrap standard curriculum schema
        conn.cursor().executescript(SQL_BOOTSTRAP_SCHEMA)

        # 4. Parse student statements
        statements = _split_sql_statements(sql_code)
        if not statements:
            elapsed_ms = round((time.perf_counter() - start_time) * 1000, 2)
            return {
                "status": "success",
                "stdout": "Query executed successfully (0 statements).",
                "stderr": "",
                "exit_code": 0,
                "execution_time_ms": elapsed_ms,
                "error_detail": None,
            }

        cur = conn.cursor()
        outputs: list[str] = []

        for stmt in statements:
            # Check if timeout exceeded before executing next statement
            if (time.perf_counter() - start_time) > timeout_seconds:
                raise sqlite3.OperationalError("interrupted")

            stripped = stmt.strip()
            # Skip empty or pure comment statements
            non_comment = "\n".join([
                line for line in stripped.splitlines()
                if not line.strip().startswith("--") and not line.strip().startswith("/*")
            ]).strip()
            if not non_comment:
                continue

            cur.execute(stmt)

            if cur.description:
                # Query statement (SELECT / EXPLAIN / PRAGMA)
                cols = [d[0] for d in cur.description]
                rows = cur.fetchall()
                outputs.append(" | ".join(cols))
                for row in rows:
                    outputs.append(" | ".join(str(v) if v is not None else "NULL" for v in row))
                outputs.append(f"({len(rows)} rows returned)")
            else:
                # DDL / DML statement
                upper_stmt = stmt.upper()
                if "CREATE INDEX" in upper_stmt:
                    outputs.append("CREATE INDEX")
                elif "CREATE TABLE" in upper_stmt:
                    outputs.append("CREATE TABLE")
                elif "INSERT" in upper_stmt:
                    outputs.append(f"INSERT ({cur.rowcount} row(s) affected)" if cur.rowcount >= 0 else "INSERT OK")
                elif "UPDATE" in upper_stmt:
                    outputs.append(f"UPDATE ({cur.rowcount} row(s) affected)" if cur.rowcount >= 0 else "UPDATE OK")
                elif "DELETE" in upper_stmt:
                    outputs.append(f"DELETE ({cur.rowcount} row(s) affected)" if cur.rowcount >= 0 else "DELETE OK")

        elapsed_ms = round((time.perf_counter() - start_time) * 1000, 2)
        stdout_text = ("\n".join(outputs) if outputs else "Query executed successfully.")[:MAX_OUTPUT_LENGTH]

        return {
            "status": "success",
            "stdout": stdout_text,
            "stderr": "",
            "exit_code": 0,
            "execution_time_ms": elapsed_ms,
            "error_detail": None,
        }

    except sqlite3.OperationalError as op_err:
        elapsed_ms = round((time.perf_counter() - start_time) * 1000, 2)
        if "interrupted" in str(op_err).lower():
            return {
                "status": "timeout",
                "stdout": "",
                "stderr": f"Execution timed out after {timeout_seconds} seconds (infinite recursive query or heavy join detected).",
                "exit_code": 124,
                "execution_time_ms": elapsed_ms,
                "error_detail": f"Time Limit Exceeded ({timeout_seconds}s)",
            }
        return {
            "status": "error",
            "stdout": "",
            "stderr": f"SQLite Operational Error: {op_err}",
            "exit_code": 1,
            "execution_time_ms": elapsed_ms,
            "error_detail": str(op_err),
        }
    except sqlite3.DatabaseError as db_err:
        elapsed_ms = round((time.perf_counter() - start_time) * 1000, 2)
        return {
            "status": "error",
            "stdout": "",
            "stderr": f"SQLite Database Error: {db_err}",
            "exit_code": 1,
            "execution_time_ms": elapsed_ms,
            "error_detail": str(db_err),
        }
    except Exception as exc:
        elapsed_ms = round((time.perf_counter() - start_time) * 1000, 2)
        return {
            "status": "error",
            "stdout": "",
            "stderr": f"SQL Execution Failure: {exc}",
            "exit_code": 1,
            "execution_time_ms": elapsed_ms,
            "error_detail": str(exc),
        }
    finally:
        try:
            conn.close()
        except Exception:
            pass


# ============================================================================
# MAIN CODE RUNNER
# ============================================================================

def run_sandboxed_code(
    code: str,
    language: str = "python",
    stdin_input: str | None = None,
    timeout_seconds: float = DEFAULT_TIMEOUT_SECONDS,
) -> dict[str, Any]:
    """Executes student code in a multi-language sandbox with timeout and stream capture.

    Returns a dictionary conforming to CodeRunResult schema:
        status: 'success' | 'error' | 'timeout' | 'security_violation'
        stdout: str
        stderr: str
        exit_code: int
        execution_time_ms: float
        error_detail: str | None
    """
    canonical_lang = normalize_language(language)

    # 1. Pre-execution Security Check
    is_safe, sec_error = validate_code_safety(code, language=canonical_lang)
    if not is_safe:
        return {
            "status": "security_violation",
            "stdout": "",
            "stderr": sec_error or "Security violation detected.",
            "exit_code": 1,
            "execution_time_ms": 0.0,
            "error_detail": sec_error,
        }

    # 2. SQL execution route
    if canonical_lang == "sql":
        return execute_sql_in_sandbox(code, timeout_seconds=timeout_seconds)

    # 3. Setup isolated ephemeral environment for Python / JavaScript
    sanitized_env = get_sanitized_env()

    with tempfile.TemporaryDirectory(prefix="opp_sandbox_") as temp_dir:
        temp_path = Path(temp_dir)
        use_docker = is_docker_available()

        if canonical_lang == "javascript":
            script_file = temp_path / "solution.js"
            if use_docker:
                # Docker command for JavaScript
                cmd = [
                    "docker", "run", "--rm",
                    "--network", "none",
                    "--memory", "64m",
                    "--cpus", "0.5",
                    "-v", f"{temp_path.resolve()}:/sandbox:rw",
                    "-w", "/sandbox",
                    "node:22-alpine",
                    "node", "--no-addons", "--disallow-code-generation-from-strings", "solution.js",
                ]
            else:
                node_bin = shutil.which("node") or "node"
                cmd = [node_bin, "--no-addons", "--disallow-code-generation-from-strings", str(script_file)]
        else:
            # Python runner
            script_file = temp_path / "solution.py"
            if use_docker:
                # Docker command for Python
                cmd = [
                    "docker", "run", "--rm",
                    "--network", "none",
                    "--memory", "64m",
                    "--cpus", "0.5",
                    "-v", f"{temp_path.resolve()}:/sandbox:rw",
                    "-w", "/sandbox",
                    "python:3.13-slim",
                    "python", "-I", "-u", "solution.py",
                ]
            else:
                cmd = [sys.executable, "-I", "-u", str(script_file)]

        try:
            with open(script_file, "w", encoding="utf-8") as f:
                f.write(code)
        except Exception as write_err:
            return {
                "status": "error",
                "stdout": "",
                "stderr": f"Failed to initialize sandbox environment: {write_err}",
                "exit_code": 1,
                "execution_time_ms": 0.0,
                "error_detail": str(write_err),
            }

        start_time = time.perf_counter()
        try:
            proc = subprocess.run(
                cmd,
                input=stdin_input or "",
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=timeout_seconds,
                cwd=str(temp_path),
                env=sanitized_env if not use_docker else None,
            )
            elapsed_ms = round((time.perf_counter() - start_time) * 1000, 2)

            stdout_text = (proc.stdout or "")[:MAX_OUTPUT_LENGTH]
            stderr_text = (proc.stderr or "")[:MAX_OUTPUT_LENGTH]

            if proc.returncode == 0:
                return {
                    "status": "success",
                    "stdout": stdout_text,
                    "stderr": stderr_text,
                    "exit_code": 0,
                    "execution_time_ms": elapsed_ms,
                    "error_detail": None,
                }
            else:
                err_detail = None
                if stderr_text.strip():
                    err_detail = stderr_text.strip().splitlines()[-1]
                else:
                    err_detail = f"Process exited with code {proc.returncode}"

                return {
                    "status": "error",
                    "stdout": stdout_text,
                    "stderr": stderr_text,
                    "exit_code": proc.returncode,
                    "execution_time_ms": elapsed_ms,
                    "error_detail": err_detail,
                }

        except subprocess.TimeoutExpired as timeout_err:
            elapsed_ms = round((time.perf_counter() - start_time) * 1000, 2)
            stdout_text = ""
            if timeout_err.stdout:
                stdout_text = (
                    timeout_err.stdout
                    if isinstance(timeout_err.stdout, str)
                    else timeout_err.stdout.decode("utf-8", errors="replace")
                )[:MAX_OUTPUT_LENGTH]

            return {
                "status": "timeout",
                "stdout": stdout_text,
                "stderr": f"Execution timed out after {timeout_seconds} seconds (infinite loop or high latency detected).",
                "exit_code": 124,
                "execution_time_ms": elapsed_ms,
                "error_detail": f"Time Limit Exceeded ({timeout_seconds}s)",
            }
        except Exception as exc:
            elapsed_ms = round((time.perf_counter() - start_time) * 1000, 2)
            return {
                "status": "error",
                "stdout": "",
                "stderr": f"Sandbox execution failure: {exc}",
                "exit_code": 1,
                "execution_time_ms": elapsed_ms,
                "error_detail": str(exc),
            }

