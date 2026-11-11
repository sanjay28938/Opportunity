"""OpportunityAI Auto-Grader Service.

Grades student code drill submissions against task criteria, expected output,
and execution results for Python, JavaScript, and SQL, returning structured
scores, pass/fail status, and actionable diagnostic feedback.
"""

import json
import logging
import re
from typing import Any
from app.models.curriculum import DayTask
from app.services.code_runner_service import normalize_language, run_sandboxed_code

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

        # Match exact data lines or data lines skipping the column header
        if clean_expected_lines == clean_actual_data or (
            len(clean_actual_data) > 1 and clean_expected_lines == clean_actual_data[1:]
        ):
            return True, "All test assertions passed! SQL query produced matching records."

    diff_msg = generate_diff_feedback(norm_expected, norm_actual)
    return False, f"Test failed. {diff_msg}"


def grade_task_submission(
    task: DayTask,
    student_code: str,
    language: str = "python",
) -> dict[str, Any]:
    """Evaluates student solution against task specification and expected output.

    Returns:
        status: 'passed' | 'failed' | 'error' | 'timeout' | 'security_violation'
        passed: bool
        score: float (0.0 to 100.0)
        stdout: str
        stderr: str
        expected_output: str | None
        actual_output: str | None
        feedback: str
        execution_time_ms: float
    """
    canonical_lang = normalize_language(language)
    run_res = run_sandboxed_code(student_code, language=canonical_lang)

    status = run_res["status"]
    stdout = run_res.get("stdout", "")
    stderr = run_res.get("stderr", "")
    exec_time = run_res.get("execution_time_ms", 0.0)
    expected_output = task.expected_output

    # 1. Security Violation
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

    # 2. Timeout / Infinite Loop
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

    # 3. Runtime Error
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

    # 4. Success Execution - Verify against expected_output if present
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

    # If no expected_output specified on task, successful clean execution is accepted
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

