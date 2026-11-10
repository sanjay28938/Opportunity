"""OpportunityAI Auto-Grader Service.

Grades student code drill submissions against task criteria, expected output,
and execution results, returning structured scores, pass/fail status, and
actionable diagnostic feedback.
"""

import logging
from typing import Any
from app.models.curriculum import DayTask
from app.services.code_runner_service import run_sandboxed_code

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
    run_res = run_sandboxed_code(student_code, language=language)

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
    norm_actual = normalize_output(stdout)
    norm_expected = normalize_output(expected_output)

    if expected_output:
        if norm_actual == norm_expected:
            return {
                "status": "passed",
                "passed": True,
                "score": 100.0,
                "stdout": stdout,
                "stderr": stderr,
                "expected_output": expected_output,
                "actual_output": stdout,
                "feedback": "All test assertions passed! Your code produced the exact expected output.",
                "execution_time_ms": exec_time,
            }
        else:
            diff_msg = generate_diff_feedback(norm_expected, norm_actual)
            return {
                "status": "failed",
                "passed": False,
                "score": 0.0,
                "stdout": stdout,
                "stderr": stderr,
                "expected_output": expected_output,
                "actual_output": stdout,
                "feedback": f"Test failed. {diff_msg}",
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
