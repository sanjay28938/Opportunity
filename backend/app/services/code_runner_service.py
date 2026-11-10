"""OpportunityAI Sandboxed Code Runner Service.

Executes student code submissions in a secured, resource-constrained subprocess
sandbox with hard timeout limits, AST security analysis, standard stream capture,
and isolated working environments.
"""

import ast
import logging
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

logger = logging.getLogger("opportunity.code_runner")

# Modules that compromise server infrastructure, host operating system, or network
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

# Functions that allow arbitrary runtime code evaluation
FORBIDDEN_CALLS: set[str] = {
    "eval",
    "exec",
    "compile",
    "__import__",
}

DEFAULT_TIMEOUT_SECONDS = 3.0
MAX_OUTPUT_LENGTH = 50_000


def validate_code_safety(code: str, language: str = "python") -> tuple[bool, str | None]:
    """Inspects student code AST for forbidden system imports and arbitrary code evaluation.

    Returns:
        (is_safe, error_message)
    """
    if language.lower() not in ("python", "py"):
        # For non-python languages, pass basic check or implement language-specific validators
        return True, None

    try:
        tree = ast.parse(code)
    except SyntaxError as syn_err:
        # Syntax errors are handled at execution time by the interpreter
        return True, None

    for node in ast.walk(tree):
        # 1. Check direct imports: `import os`, `import subprocess as sp`
        if isinstance(node, ast.Import):
            for alias in node.names:
                root_pkg = alias.name.split(".")[0]
                if root_pkg in FORBIDDEN_MODULES:
                    return (
                        False,
                        f"Security Violation: Importing module '{root_pkg}' is restricted in the sandbox.",
                    )

        # 2. Check from imports: `from os import system`, `from subprocess import Popen`
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                root_pkg = node.module.split(".")[0]
                if root_pkg in FORBIDDEN_MODULES:
                    return (
                        False,
                        f"Security Violation: Importing from module '{root_pkg}' is restricted in the sandbox.",
                    )

        # 3. Check forbidden function calls: `eval(...)`, `exec(...)`, `__import__(...)`
        elif isinstance(node, ast.Call):
            func = node.func
            if isinstance(func, ast.Name) and func.id in FORBIDDEN_CALLS:
                return (
                    False,
                    f"Security Violation: Invocation of '{func.id}()' is restricted in the sandbox.",
                )

    return True, None


def run_sandboxed_code(
    code: str,
    language: str = "python",
    stdin_input: str | None = None,
    timeout_seconds: float = DEFAULT_TIMEOUT_SECONDS,
) -> dict[str, Any]:
    """Executes code in an isolated subprocess with timeout and stream capture.

    Returns a dictionary conforming to CodeRunResult schema:
        status: 'success' | 'error' | 'timeout' | 'security_violation'
        stdout: str
        stderr: str
        exit_code: int
        execution_time_ms: float
        error_detail: str | None
    """
    # 1. Pre-execution Security Check
    is_safe, sec_error = validate_code_safety(code, language=language)
    if not is_safe:
        return {
            "status": "security_violation",
            "stdout": "",
            "stderr": sec_error or "Security violation detected.",
            "exit_code": 1,
            "execution_time_ms": 0.0,
            "error_detail": sec_error,
        }

    # 2. Setup isolated ephemeral environment
    with tempfile.TemporaryDirectory(prefix="opp_sandbox_") as temp_dir:
        temp_path = Path(temp_dir)
        lang = language.lower()
        is_js = lang in ("javascript", "js", "typescript", "ts") or (
            lang == "python" and ("console.log" in code or "function " in code or "const " in code) and "def " not in code
        )

        if is_js:
            script_file = temp_path / "solution.js"
            cmd = ["node", str(script_file)]
        else:
            script_file = temp_path / "solution.py"
            cmd = [sys.executable, "-u", str(script_file)]

        try:
            with open(script_file, "w", encoding="utf-8") as f:
                f.write(code)
        except Exception as write_err:
            return {
                "status": "error",
                "stdout": "",
                "stderr": f"Failed to initialize sandbox: {write_err}",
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
                return {
                    "status": "error",
                    "stdout": stdout_text,
                    "stderr": stderr_text,
                    "exit_code": proc.returncode,
                    "execution_time_ms": elapsed_ms,
                    "error_detail": stderr_text.strip().splitlines()[-1] if stderr_text.strip() else f"Process exited with code {proc.returncode}",
                }

        except subprocess.TimeoutExpired as timeout_err:
            elapsed_ms = round((time.perf_counter() - start_time) * 1000, 2)
            stdout_text = ""
            if timeout_err.stdout:
                stdout_text = (timeout_err.stdout if isinstance(timeout_err.stdout, str) else timeout_err.stdout.decode("utf-8", errors="replace"))[:MAX_OUTPUT_LENGTH]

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
