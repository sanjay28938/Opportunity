"""Isolated Containerized Project Milestone Test Runner (SEC-008 Hardened).

Guarantees:
- Never executes student project code on the host OS (no ALLOW_UNSAFE_HOST_EXECUTION fallback).
- Never uses dummy pass stubs (e.g. sys.exit(0)); requires real template-bound test execution.
- Fails closed (`is_infrastructure_failure=True`, `passed=False`, `functional_score=0.0`) when
  Docker is unavailable, the test suite is missing, execution times out, or runner output is malformed.
- Materializes verified workspace blobs (SHA-256 checked, symlink-free) and read-only test suites
  into separate ephemeral directories mounted `:ro` with `--network none`, `--cap-drop=ALL`,
  `--security-opt=no-new-privileges`, `--read-only`, `--tmpfs`, `--memory=512m`, `--cpus=1.0`,
  and `--pids-limit=64`.
"""

import hashlib
import json
import os
import re
import secrets
import shutil
import subprocess
import tempfile
import uuid
from pathlib import Path
from typing import Any

from sqlalchemy.orm import Session

from app.config import BACKEND_DIR
from app.models.project import ProjectMilestoneAttempt, StudentProject
from app.services.code_runner_service import get_trusted_java_image
from app.services.project_storage_service import validate_safe_relative_path

class ProjectRunnerException(Exception):
    pass


PROJECT_TEST_SUITES_DIR = BACKEND_DIR / "project_test_suites"
SAFE_SLUG_RE = re.compile(r"^[a-zA-Z0-9_\-]+$")
RESULT_PREFIX_BASE = "__OPP_RESULT__"

PYTHON_CONTAINER_IMAGE = "python:3.11-slim"
NODE_CONTAINER_IMAGE = "node:20-alpine"
MAX_STORED_OUTPUT_CHARS = 8192
MAX_RUNNER_TIMEOUT_SECONDS = 120
RESERVED_HARNESS_FILENAMES = frozenset({
    "_opp_runner.py",
    "_opp_js_runner.mjs",
    "milestonetestrunner.java",
})

_PYTHON_HARNESS_SCRIPT = '''import ctypes
import json
import os
import subprocess
import sys

nonce = sys.argv[1]
sys.argv = [sys.argv[0]]

_WS_DIR = "/workspace"
_TESTS_DIR = "/tests"

try:
    if sys.platform.startswith("linux"):
        ctypes.CDLL(None).prctl(4, 0, 0, 0, 0)  # PR_SET_DUMPABLE = 0
except Exception:
    pass

_CHILD_MARKER = "__OPP_CHILD_JSON__:"

_CHILD_CODE = r"""import json
import os
import sys
import traceback
import unittest

ws_dir = os.environ["OPP_WS_DIR"]
tests_dir = os.environ["OPP_TESTS_DIR"]

# Append test and workspace directories after stdlib so workspace files cannot shadow stdlib modules
for extra in (tests_dir, ws_dir):
    if extra not in sys.path:
        sys.path.append(extra)

res = {
    "passed": False,
    "tests_total": 0,
    "tests_passed": 0,
    "tests_failed": 0,
    "tests_errors": 0,
    "error": "",
    "details": [],
}

try:
    loader = unittest.TestLoader()
    suite = loader.discover(tests_dir, pattern="test*.py", top_level_dir=tests_dir)
    cases = []
    def _collect(node):
        for item in node:
            if isinstance(item, unittest.TestSuite):
                _collect(item)
            else:
                cases.append(item)
    _collect(suite)

    res["tests_total"] = len(cases)
    if res["tests_total"] == 0:
        res["tests_errors"] = 1
        res["error"] = "No unittest cases discovered in test directory."
    else:
        for case in cases:
            t_res = unittest.TestResult()
            try:
                case.run(t_res)
                if t_res.wasSuccessful() and not t_res.skipped:
                    res["tests_passed"] += 1
                elif t_res.failures:
                    res["tests_failed"] += 1
                    res["details"].append(str(t_res.failures[0][1])[:400])
                else:
                    res["tests_errors"] += 1
                    err_msg = str(t_res.errors[0][1]) if t_res.errors else "Test did not pass or was skipped."
                    res["details"].append(err_msg[:400])
            except SystemExit as se:
                res["tests_errors"] += 1
                res["details"].append(f"Forbidden SystemExit({se.code}) raised during test execution.")
            except BaseException as be:
                res["tests_errors"] += 1
                res["details"].append(f"Unexpected BaseException: {be}")
        res["passed"] = (
            res["tests_total"] > 0
            and res["tests_failed"] == 0
            and res["tests_errors"] == 0
            and res["tests_passed"] == res["tests_total"]
        )
except SystemExit as se:
    res["tests_total"] = max(1, res["tests_total"])
    res["tests_errors"] += 1
    res["error"] = f"Student code attempted premature SystemExit({se.code})."
except BaseException:
    res["tests_total"] = max(1, res["tests_total"])
    res["tests_errors"] += 1
    res["error"] = traceback.format_exc()[:2000]

print("__OPP_CHILD_JSON__:" + json.dumps(res, separators=(",", ":")), flush=True)
sys.exit(0 if res["passed"] else 1)
"""


def _emit(passed: bool, total: int, passed_c: int, failed_c: int, errors_c: int, error_text: str = "", details: list | None = None):
    payload = {
        "passed": bool(passed),
        "tests_total": int(total),
        "tests_passed": int(passed_c),
        "tests_failed": int(failed_c),
        "tests_errors": int(errors_c),
        "error": (error_text or "")[:2000],
        "details": (details or [])[:20],
    }
    print(f"__OPP_RESULT__{nonce}:{json.dumps(payload, separators=(',', ':'))}", flush=True)


child_env = {
    "PATH": os.environ.get("PATH", "/usr/local/bin:/usr/bin:/bin"),
    "PYTHONDONTWRITEBYTECODE": "1",
    "PYTHONUNBUFFERED": "1",
    "OPP_WS_DIR": _WS_DIR,
    "OPP_TESTS_DIR": _TESTS_DIR,
}
if "SYSTEMROOT" in os.environ:
    child_env["SYSTEMROOT"] = os.environ["SYSTEMROOT"]

proc = subprocess.run(
    [sys.executable, "-B", "-"],
    input=_CHILD_CODE,
    capture_output=True,
    text=True,
    env=child_env,
)

child_lines = [ln for ln in (proc.stdout or "").splitlines() if ln.startswith(_CHILD_MARKER)]
if len(child_lines) != 1:
    err_detail = (proc.stderr or proc.stdout or f"Isolated child terminated unexpectedly (exit={proc.returncode}).")[:1500]
    _emit(False, 1, 0, 0, 1, f"Test runner terminated abnormally: {err_detail}")
    sys.exit(1)

try:
    parsed = json.loads(child_lines[0][len(_CHILD_MARKER):])
except Exception as exc:
    _emit(False, 1, 0, 0, 1, f"Malformed internal runner output: {exc}")
    sys.exit(1)

tests_total = int(parsed.get("tests_total", 0))
tests_passed = int(parsed.get("tests_passed", 0))
tests_failed = int(parsed.get("tests_failed", 0))
tests_errors = int(parsed.get("tests_errors", 0))
overall_passed = bool(
    proc.returncode == 0
    and parsed.get("passed") is True
    and tests_total > 0
    and tests_failed == 0
    and tests_errors == 0
    and tests_passed == tests_total
)
_emit(
    overall_passed,
    max(1, tests_total) if not overall_passed and tests_total == 0 else tests_total,
    tests_passed if overall_passed or tests_total > 0 else 0,
    tests_failed,
    tests_errors if overall_passed or tests_errors > 0 or tests_failed > 0 else 1,
    str(parsed.get("error") or ""),
    list(parsed.get("details") or []),
)
sys.exit(0 if overall_passed else 1)
'''

_JS_HARNESS_SCRIPT = r'''import { spawnSync } from "child_process";
import crypto from "crypto";
import fs from "fs";
import path from "path";

const _WS_DIR = "/workspace";
const _TESTS_DIR = "/tests";
const nonce = process.argv[2];
process.argv = process.argv.slice(0, 2);

const testFiles = fs.readdirSync(_TESTS_DIR)
  .filter((f) => /^test.*\.(js|mjs|cjs)$/i.test(f) && f !== "_opp_js_runner.mjs")
  .sort();

let testsTotal = 0;
let testsPassed = 0;
let testsFailed = 0;
let testsErrors = 0;
const details = [];

if (testFiles.length === 0) {
  const payload = { passed: false, tests_total: 0, tests_passed: 0, tests_failed: 0, tests_errors: 1, error: "No JS test files found." };
  console.log(`__OPP_RESULT__${nonce}:${JSON.stringify(payload)}`);
  process.exit(1);
}

const _JS_CHILD_BOOTSTRAP = `
const { pathToFileURL } = require("url");
const testFile = process.env.OPP_TEST_FILE;
const doneMarker = process.env.OPP_DONE_MARKER;
let failed = false;
let completed = false;
process.on("uncaughtException", (err) => { failed = true; console.error(err && err.stack ? err.stack : String(err)); });
process.on("unhandledRejection", (err) => { failed = true; console.error(err && err.stack ? err.stack : String(err)); });
Object.defineProperty(process, "exit", {
  value: (code) => { throw new Error("Forbidden process.exit(" + code + ") during test execution."); },
  writable: false,
  configurable: false
});
Object.defineProperty(process, "reallyExit", {
  value: (code) => { throw new Error("Forbidden process.reallyExit(" + code + ") during test execution."); },
  writable: false,
  configurable: false
});
process.once("beforeExit", (code) => {
  if (!failed && completed && code === 0) {
    process.stdout.write("\\n" + doneMarker + "\\n");
  } else {
    process.exitCode = 1;
  }
});
(async () => {
  if (/\\.mjs$/i.test(testFile)) {
    await import(pathToFileURL(testFile).href);
  } else {
    require(testFile);
  }
  completed = true;
})().catch((err) => {
  failed = true;
  console.error(err && err.stack ? err.stack : String(err));
  process.exitCode = 1;
});
`;

for (const tf of testFiles) {
  testsTotal += 1;
  const doneMarker = "__OPP_JS_DONE__" + crypto.randomBytes(8).toString("hex");
  const child = spawnSync(process.execPath, ["--no-addons", "--input-type=commonjs", "-"], {
    input: _JS_CHILD_BOOTSTRAP,
    env: {
      ...process.env,
      NODE_PATH: `${_TESTS_DIR}${path.delimiter}${_WS_DIR}`,
      OPP_TEST_FILE: path.join(_TESTS_DIR, tf),
      OPP_DONE_MARKER: doneMarker,
    },
    stdio: ["pipe", "pipe", "pipe"],
    encoding: "utf8",
    timeout: 15000,
  });
  const outLines = (child.stdout || "").split(/\r?\n/).map((s) => s.trim());
  const markerOk = outLines.filter((s) => s === doneMarker).length === 1;
  if (child.status === 0 && !child.error && !child.signal && markerOk) {
    testsPassed += 1;
  } else {
    testsFailed += 1;
    details.push((child.stderr || child.stdout || String(child.error || child.signal || "Test failed without verified completion")).slice(0, 400));
  }
}

const passed = testsTotal > 0 && testsFailed === 0 && testsErrors === 0 && testsPassed === testsTotal;
const payload = { passed, tests_total: testsTotal, tests_passed: testsPassed, tests_failed: testsFailed, tests_errors: testsErrors, details };
console.log(`__OPP_RESULT__${nonce}:${JSON.stringify(payload)}`);
process.exit(passed ? 0 : 1);
'''


def is_docker_available() -> bool:
    docker_bin = shutil.which("docker")
    if not docker_bin:
        return False
    try:
        res = subprocess.run(
            [docker_bin, "info"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=3,
        )
        return res.returncode == 0
    except Exception:
        return False


def _resolve_test_suite_files(
    template: Any,
    milestone_index: int,
    milestone_spec: dict[str, Any],
) -> dict[str, str]:
    """Resolves template-bound executable test files from milestone_spec or trusted disk suites."""
    raw_suite = milestone_spec.get("test_files")
    if raw_suite is None:
        raw_suite = milestone_spec.get("test_suite")

    test_files: dict[str, str] = {}
    if isinstance(raw_suite, dict):
        for rel_path, content in raw_suite.items():
            if not isinstance(rel_path, str) or not isinstance(content, str):
                raise ProjectRunnerException("Malformed template test_files entry.")
            validate_safe_relative_path(rel_path)
            test_files[rel_path] = content
        return test_files

    slug = str(getattr(template, "slug", "") or "")
    if SAFE_SLUG_RE.match(slug):
        suite_dir = PROJECT_TEST_SUITES_DIR / slug / f"m{milestone_index}"
        if suite_dir.is_dir():
            for path_obj in sorted(suite_dir.rglob("*")):
                if path_obj.is_symlink() or not path_obj.is_file():
                    continue
                rel_path = path_obj.relative_to(suite_dir).as_posix()
                validate_safe_relative_path(rel_path)
                test_files[rel_path] = path_obj.read_text(encoding="utf-8")

    return test_files


def _resolve_milestone_runtime(
    milestone_spec: dict[str, Any],
    test_files: dict[str, str],
) -> tuple[str, str] | None:
    """Determines pinned container runtime and image strictly from spec/test extensions."""
    explicit = str(milestone_spec.get("runner") or milestone_spec.get("language") or "").strip().lower()
    deliverables = [str(d).lower() for d in (milestone_spec.get("deliverables") or [])]
    test_names = [k.lower() for k in test_files.keys()]
    all_names = deliverables + test_names

    if explicit in ("python", "py") or any(n.endswith(".py") for n in test_names):
        return ("python", PYTHON_CONTAINER_IMAGE)
    if explicit == "java" or any(n.endswith(".java") for n in test_names):
        return ("java", get_trusted_java_image())
    if explicit in ("javascript", "js", "node") or any(n.endswith((".js", ".mjs", ".cjs")) for n in test_names):
        return ("javascript", NODE_CONTAINER_IMAGE)

    if any(n.endswith(".py") for n in all_names):
        return ("python", PYTHON_CONTAINER_IMAGE)
    if any(n.endswith(".java") for n in all_names):
        return ("java", get_trusted_java_image())
    if any(n.endswith((".js", ".mjs", ".cjs")) for n in all_names):
        return ("javascript", NODE_CONTAINER_IMAGE)

    return None


def _read_verified_blob_files(
    project: StudentProject,
    base_storage_path: Path,
) -> dict[str, bytes]:
    """Reads and SHA-256 verifies all workspace manifest files without exposing .blobs or symlinks."""
    ws_dir = base_storage_path / f"project_{project.id}"
    blobs_dir = ws_dir / ".blobs"
    manifest = project.workspace_manifest or {}
    verified: dict[str, bytes] = {}

    for rel_path, entry in manifest.items():
        validate_safe_relative_path(rel_path)
        if Path(rel_path).name.lower() in RESERVED_HARNESS_FILENAMES:
            raise ProjectRunnerException(f"Workspace file '{rel_path}' collides with reserved test runner filename.")
        if not isinstance(entry, dict) or not entry.get("hash"):
            raise ProjectRunnerException(f"Malformed manifest entry for '{rel_path}'.")
        expected_hash = str(entry["hash"])
        blob_path = blobs_dir / expected_hash
        if not blob_path.exists() or blob_path.is_symlink():
            raise ProjectRunnerException(f"Missing or invalid blob for workspace file '{rel_path}'.")
        data = blob_path.read_bytes()
        if hashlib.sha256(data).hexdigest() != expected_hash:
            raise ProjectRunnerException(f"Blob integrity check failed for '{rel_path}'.")
        verified[rel_path] = data

    return verified


def _stage_directory(target_dir: Path, files_bytes: dict[str, bytes]) -> None:
    for rel_path, data in files_bytes.items():
        validate_safe_relative_path(rel_path)
        dest = target_dir / rel_path
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)


def _prepare_test_harness(
    runtime: str,
    tests_dir: Path,
    test_files: dict[str, str],
    nonce: str,
) -> list[str]:
    """Writes read-only template tests and trusted execution harness, returning the container command."""
    files_bytes: dict[str, bytes] = {}
    for rel_path, content in test_files.items():
        validate_safe_relative_path(rel_path)
        files_bytes[rel_path] = content.encode("utf-8")

    _stage_directory(tests_dir, files_bytes)

    if runtime == "python":
        harness = tests_dir / "_opp_runner.py"
        harness.write_text(_PYTHON_HARNESS_SCRIPT, encoding="utf-8")
        return ["python", "-B", "/tests/_opp_runner.py", nonce]

    if runtime == "javascript":
        harness = tests_dir / "_opp_js_runner.mjs"
        harness.write_text(_JS_HARNESS_SCRIPT, encoding="utf-8")
        return ["node", "--no-addons", "/tests/_opp_js_runner.mjs", nonce]

    if runtime == "java":
        # Compile workspace + read-only tests into /tmp/classes inside --tmpfs and run JUnit-free deterministic runner
        shell_cmd = (
            f"mkdir -p /tmp/classes && "
            f"find /workspace /tests -name '*.java' > /tmp/sources.txt && "
            f"if [ ! -s /tmp/sources.txt ]; then echo 'No Java sources found' >&2; exit 2; fi && "
            f"javac -d /tmp/classes @/tmp/sources.txt && "
            f"java -cp /tmp/classes MilestoneTestRunner {nonce}"
        )
        return ["sh", "-c", shell_cmd]

    raise ProjectRunnerException(f"Unsupported runtime '{runtime}'.")


def _parse_and_validate_runner_output(
    stdout: str,
    stderr: str,
    returncode: int,
    nonce: str,
) -> dict[str, Any]:
    """Strictly validates delimited JSON output against nonce and invariants.

    Never accepts bare exit_code == 0 without an authentic matching runner result marker.
    """
    marker = f"{RESULT_PREFIX_BASE}{nonce}:"
    matches = [line for line in (stdout or "").splitlines() if line.startswith(marker)]

    if len(matches) != 1:
        # Container either used a stub/sys.exit(0), crashed before emitting, or forged duplicate markers
        if returncode in (125, 126, 127) and not matches:
            return {
                "valid": False,
                "infra_failure": True,
                "status": "environment_unavailable",
                "reason": "DOCKER_RUNTIME_STARTUP_FAILED",
                "passed": False,
                "tests_passed": 0,
                "tests_total": 0,
                "error": (stderr or stdout or "Docker container runtime failed to start.")[:MAX_STORED_OUTPUT_CHARS],
            }
        # If returncode != 0 cleanly because of compilation error (without runner marker), treat as test/compile failure unless returncode == 0
        if returncode != 0:
            return {
                "valid": True,
                "infra_failure": False,
                "status": "failed",
                "reason": "EXECUTION_OR_COMPILATION_FAILED",
                "passed": False,
                "tests_passed": 0,
                "tests_total": 1,
                "error": (stderr or stdout or f"Container exited with code {returncode}.")[:MAX_STORED_OUTPUT_CHARS],
            }
        return {
            "valid": False,
            "infra_failure": True,
            "status": "malformed_result",
            "reason": "MISSING_OR_AMBIGUOUS_RUNNER_RESULT",
            "passed": False,
            "tests_passed": 0,
            "tests_total": 0,
            "error": "Execution returned without an authentic verified test report.",
        }

    raw_json = matches[0][len(marker):]
    try:
        parsed = json.loads(raw_json)
    except Exception as exc:
        return {
            "valid": False,
            "infra_failure": True,
            "status": "malformed_result",
            "reason": "INVALID_RUNNER_JSON",
            "passed": False,
            "tests_passed": 0,
            "tests_total": 0,
            "error": f"Malformed runner JSON payload: {exc}",
        }

    if not isinstance(parsed, dict):
        return {
            "valid": False,
            "infra_failure": True,
            "status": "malformed_result",
            "reason": "NON_OBJECT_RUNNER_JSON",
            "passed": False,
            "tests_passed": 0,
            "tests_total": 0,
            "error": "Runner output must be a JSON object.",
        }

    try:
        tests_total = int(parsed.get("tests_total"))
        tests_passed = int(parsed.get("tests_passed"))
        tests_failed = int(parsed.get("tests_failed", 0))
        tests_errors = int(parsed.get("tests_errors", 0))
        reported_passed = parsed.get("passed")
    except (TypeError, ValueError):
        return {
            "valid": False,
            "infra_failure": True,
            "status": "malformed_result",
            "reason": "INVALID_RUNNER_COUNTS",
            "passed": False,
            "tests_passed": 0,
            "tests_total": 0,
            "error": "Runner report missing valid integer test counts.",
        }

    if (
        not isinstance(reported_passed, bool)
        or tests_total <= 0
        or tests_passed < 0
        or tests_failed < 0
        or tests_errors < 0
        or tests_passed > tests_total
    ):
        return {
            "valid": False,
            "infra_failure": True,
            "status": "malformed_result",
            "reason": "INCONSISTENT_RUNNER_COUNTS",
            "passed": False,
            "tests_passed": 0,
            "tests_total": 0,
            "error": "Runner report failed consistency checks.",
        }

    # Invariant: a pass claim with failures/errors or non-zero exit code is malformed/tampered
    if reported_passed and (returncode != 0 or tests_failed > 0 or tests_errors > 0 or tests_passed != tests_total):
        return {
            "valid": False,
            "infra_failure": True,
            "status": "malformed_result",
            "reason": "TAMPERED_OR_INCONSISTENT_PASS_STATUS",
            "passed": False,
            "tests_passed": 0,
            "tests_total": tests_total,
            "error": "Execution report claimed pass despite failing tests or non-zero exit status.",
        }

    verified_pass = bool(
        returncode == 0
        and reported_passed is True
        and tests_total >= 1
        and tests_failed == 0
        and tests_errors == 0
        and tests_passed == tests_total
    )

    return {
        "valid": True,
        "infra_failure": False,
        "status": "passed" if verified_pass else "failed",
        "reason": "ALL_TESTS_PASSED" if verified_pass else "TESTS_FAILED",
        "passed": verified_pass,
        "tests_passed": tests_passed,
        "tests_total": tests_total,
        "error": str(parsed.get("error") or ""),
        "details": parsed.get("details") or [],
    }


def _execute_container_run(
    docker_bin: str,
    ws_dir: Path,
    tests_dir: Path,
    image_name: str,
    runtime_cmd: list[str],
    container_name: str,
    timeout_seconds: int,
    nonce: str,
) -> dict[str, Any]:
    docker_cmd = [
        docker_bin, "run", "--rm",
        "--name", container_name,
        "--network", "none",
        "--cap-drop=ALL",
        "--security-opt=no-new-privileges",
        "--read-only",
        "--tmpfs", "/tmp:rw,noexec,nosuid,size=64m",
        "--memory=512m",
        "--cpus=1.0",
        "--pids-limit=64",
        "-v", f"{ws_dir.resolve()}:/workspace:ro",
        "-v", f"{tests_dir.resolve()}:/tests:ro",
        "-w", "/tmp",
        image_name,
        *runtime_cmd,
    ]
    try:
        proc = subprocess.run(
            docker_cmd,
            capture_output=True,
            text=True,
            timeout=timeout_seconds,
        )
    except subprocess.TimeoutExpired:
        for kill_cmd in ([docker_bin, "kill", container_name], [docker_bin, "rm", "-f", container_name]):
            try:
                subprocess.run(kill_cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=3)
            except Exception:
                pass
        return {
            "valid": False,
            "infra_failure": True,
            "status": "timeout",
            "reason": "CONTAINER_TIMEOUT_EXPIRED",
            "passed": False,
            "tests_passed": 0,
            "tests_total": 0,
            "error": "CONTAINER_TIMEOUT_EXPIRED",
            "stdout": "",
            "stderr": "",
            "returncode": -1,
        }
    except Exception as exc:
        return {
            "valid": False,
            "infra_failure": True,
            "status": "environment_unavailable",
            "reason": "DOCKER_SUBPROCESS_ERROR",
            "passed": False,
            "tests_passed": 0,
            "tests_total": 0,
            "error": str(exc)[:MAX_STORED_OUTPUT_CHARS],
            "stdout": "",
            "stderr": "",
            "returncode": -1,
        }

    parsed = _parse_and_validate_runner_output(
        stdout=proc.stdout or "",
        stderr=proc.stderr or "",
        returncode=proc.returncode,
        nonce=nonce,
    )
    parsed["stdout"] = (proc.stdout or "")[:MAX_STORED_OUTPUT_CHARS]
    parsed["stderr"] = (proc.stderr or "")[:MAX_STORED_OUTPUT_CHARS]
    parsed["returncode"] = proc.returncode
    return parsed


def _record_attempt(
    db: Session,
    *,
    project: StudentProject,
    template: Any,
    milestone_index: int,
    milestone_type: str,
    passed: bool,
    functional_score: float,
    rubric_score: float,
    defect_reproduced_pre_patch: bool,
    defect_repaired_post_patch: bool,
    is_infrastructure_failure: bool,
    hidden_tests_passed: int,
    hidden_tests_total: int,
    test_output: dict[str, Any],
) -> ProjectMilestoneAttempt:
    attempt = ProjectMilestoneAttempt(
        student_project_id=project.id,
        milestone_index=milestone_index,
        milestone_version=template.version,
        test_suite_version=template.test_suite_version,
        milestone_type=milestone_type,
        passed=passed,
        functional_score=functional_score,
        rubric_score=rubric_score,
        hint_level_unlocked=0,
        hint_disqualified_for_cui=False,
        defect_reproduced_pre_patch=defect_reproduced_pre_patch,
        defect_repaired_post_patch=defect_repaired_post_patch,
        is_infrastructure_failure=is_infrastructure_failure,
        hidden_tests_passed=hidden_tests_passed,
        hidden_tests_total=hidden_tests_total,
        test_output=test_output,
    )
    db.add(attempt)
    db.commit()
    return attempt


def execute_milestone_tests_isolated(
    db: Session,
    student_project_id: int,
    milestone_index: int,
    base_storage_path: Path,
    timeout_seconds: int = 30,
) -> ProjectMilestoneAttempt:
    if isinstance(timeout_seconds, bool) or not isinstance(timeout_seconds, int) or timeout_seconds < 1:
        raise ProjectRunnerException("Runner timeout_seconds must be a positive integer.")
    timeout_seconds = min(timeout_seconds, MAX_RUNNER_TIMEOUT_SECONDS)

    project = db.query(StudentProject).filter(StudentProject.id == student_project_id).first()
    if not project:
        raise ProjectRunnerException("Student project not found.")

    template = project.template
    if not template:
        raise ProjectRunnerException("Template not found for project.")

    milestones = template.milestones or []
    if milestone_index < 0 or milestone_index >= len(milestones):
        raise ProjectRunnerException(f"Invalid milestone index {milestone_index}.")

    milestone_spec = milestones[milestone_index]
    milestone_type = milestone_spec.get("milestone_type", "feature_implementation")
    deliverables = list(milestone_spec.get("deliverables") or [])

    # 1. Fail-closed check: require an executable, template-bound test suite
    try:
        test_files = _resolve_test_suite_files(template, milestone_index, milestone_spec)
        runtime_info = _resolve_milestone_runtime(milestone_spec, test_files) if test_files else None
    except Exception as exc:
        return _record_attempt(
            db,
            project=project,
            template=template,
            milestone_index=milestone_index,
            milestone_type=milestone_type,
            passed=False,
            functional_score=0.0,
            rubric_score=0.0,
            defect_reproduced_pre_patch=False,
            defect_repaired_post_patch=False,
            is_infrastructure_failure=True,
            hidden_tests_passed=0,
            hidden_tests_total=0,
            test_output={"status": "test_suite_unavailable", "reason": "INVALID_TEST_SUITE", "verified": False, "error": str(exc)},
        )

    if not test_files or runtime_info is None:
        return _record_attempt(
            db,
            project=project,
            template=template,
            milestone_index=milestone_index,
            milestone_type=milestone_type,
            passed=False,
            functional_score=0.0,
            rubric_score=0.0,
            defect_reproduced_pre_patch=False,
            defect_repaired_post_patch=False,
            is_infrastructure_failure=True,
            hidden_tests_passed=0,
            hidden_tests_total=0,
            test_output={
                "status": "test_suite_unavailable",
                "reason": "NO_EXECUTABLE_TEST_SUITE",
                "verified": False,
                "error": "No verified automated test suite is configured for this milestone.",
            },
        )

    # 2. Fail-closed check: Docker must be reachable (zero host execution fallback)
    if not is_docker_available():
        return _record_attempt(
            db,
            project=project,
            template=template,
            milestone_index=milestone_index,
            milestone_type=milestone_type,
            passed=False,
            functional_score=0.0,
            rubric_score=0.0,
            defect_reproduced_pre_patch=False,
            defect_repaired_post_patch=False,
            is_infrastructure_failure=True,
            hidden_tests_passed=0,
            hidden_tests_total=0,
            test_output={
                "status": "environment_unavailable",
                "reason": "DOCKER_UNAVAILABLE_EXECUTION_SKIPPED",
                "verified": False,
            },
        )

    docker_bin = shutil.which("docker") or "docker"

    # 3. Verify all required deliverables and blob integrity before running container
    manifest = project.workspace_manifest or {}
    missing_deliverables = [d for d in deliverables if d not in manifest]
    if missing_deliverables:
        return _record_attempt(
            db,
            project=project,
            template=template,
            milestone_index=milestone_index,
            milestone_type=milestone_type,
            passed=False,
            functional_score=0.0,
            rubric_score=0.0,
            defect_reproduced_pre_patch=False,
            defect_repaired_post_patch=False,
            is_infrastructure_failure=False,
            hidden_tests_passed=0,
            hidden_tests_total=len(deliverables) or 1,
            test_output={
                "status": "failed",
                "reason": "MISSING_DELIVERABLES",
                "missing_files": missing_deliverables,
                "verified": False,
            },
        )

    try:
        verified_files = _read_verified_blob_files(project, base_storage_path)
    except Exception as exc:
        return _record_attempt(
            db,
            project=project,
            template=template,
            milestone_index=milestone_index,
            milestone_type=milestone_type,
            passed=False,
            functional_score=0.0,
            rubric_score=0.0,
            defect_reproduced_pre_patch=False,
            defect_repaired_post_patch=False,
            is_infrastructure_failure=True,
            hidden_tests_passed=0,
            hidden_tests_total=0,
            test_output={
                "status": "environment_unavailable",
                "reason": "WORKSPACE_VERIFICATION_FAILED",
                "verified": False,
                "error": str(exc),
            },
        )

    runtime, image_name = runtime_info

    # 4. Execute verified tests inside ephemeral read-only container
    with tempfile.TemporaryDirectory(prefix="opp_ws_") as ws_tmp, tempfile.TemporaryDirectory(prefix="opp_tests_") as tests_tmp:
        ws_stage = Path(ws_tmp)
        tests_stage = Path(tests_tmp)
        _stage_directory(ws_stage, verified_files)

        nonce = secrets.token_hex(16)
        runtime_cmd = _prepare_test_harness(runtime, tests_stage, test_files, nonce)
        container_name = f"worker_{project.id}_{uuid.uuid4().hex[:12]}"

        result = _execute_container_run(
            docker_bin=docker_bin,
            ws_dir=ws_stage,
            tests_dir=tests_stage,
            image_name=image_name,
            runtime_cmd=runtime_cmd,
            container_name=container_name,
            timeout_seconds=timeout_seconds,
            nonce=nonce,
        )

    infra_failure = bool(result.get("infra_failure"))
    success = bool(result.get("passed")) and not infra_failure
    tests_total = int(result.get("tests_total") or 0)
    tests_passed = int(result.get("tests_passed") or 0)

    # For fault_repair milestones, never hardcode pre-patch defect reproduction:
    # verify starter baseline fails against the test suite or an earlier non-infra failure exists.
    defect_reproduced = False
    defect_repaired = False
    if milestone_type == "fault_repair" and not infra_failure and success:
        prior_fail = db.query(ProjectMilestoneAttempt).filter(
            ProjectMilestoneAttempt.student_project_id == project.id,
            ProjectMilestoneAttempt.milestone_index == milestone_index,
            ProjectMilestoneAttempt.milestone_version == template.version,
            ProjectMilestoneAttempt.is_infrastructure_failure.is_(False),
            ProjectMilestoneAttempt.passed.is_(False),
        ).first()
        if prior_fail:
            defect_reproduced = True
        elif template.starter_files:
            starter_bytes: dict[str, bytes] = {}
            for rp, content in (template.starter_files or {}).items():
                validate_safe_relative_path(rp)
                starter_bytes[rp] = str(content).encode("utf-8")
            with tempfile.TemporaryDirectory(prefix="opp_pre_") as pre_ws_tmp, tempfile.TemporaryDirectory(prefix="opp_pre_t_") as pre_t_tmp:
                pre_ws = Path(pre_ws_tmp)
                pre_tests = Path(pre_t_tmp)
                _stage_directory(pre_ws, starter_bytes)
                pre_nonce = secrets.token_hex(16)
                pre_cmd = _prepare_test_harness(runtime, pre_tests, test_files, pre_nonce)
                pre_res = _execute_container_run(
                    docker_bin=docker_bin,
                    ws_dir=pre_ws,
                    tests_dir=pre_tests,
                    image_name=image_name,
                    runtime_cmd=pre_cmd,
                    container_name=f"worker_pre_{project.id}_{uuid.uuid4().hex[:10]}",
                    timeout_seconds=timeout_seconds,
                    nonce=pre_nonce,
                )
                if not pre_res.get("infra_failure") and not pre_res.get("passed"):
                    defect_reproduced = True

        defect_repaired = bool(success and defect_reproduced)

    if infra_failure:
        func_score = 0.0
        rubric_score = 0.0
    elif success and tests_total > 0:
        func_score = 1.0
        rubric_score = 0.85
    else:
        raw_ratio = (tests_passed / tests_total) if tests_total > 0 else 0.0
        # Failed attempt never satisfies functional >= 0.80 CUI gate
        func_score = round(min(0.75, raw_ratio), 4)
        rubric_score = 0.0

    test_output_payload = {
        "status": result.get("status"),
        "reason": result.get("reason"),
        "verified": success,
        "tests_passed": tests_passed,
        "tests_total": tests_total,
        "exit_code": result.get("returncode"),
        "stdout": result.get("stdout", ""),
        "stderr": result.get("stderr", ""),
        "error": result.get("error", ""),
        "details": result.get("details", []),
    }

    return _record_attempt(
        db,
        project=project,
        template=template,
        milestone_index=milestone_index,
        milestone_type=milestone_type,
        passed=success,
        functional_score=func_score,
        rubric_score=rubric_score,
        defect_reproduced_pre_patch=defect_reproduced,
        defect_repaired_post_patch=defect_repaired,
        is_infrastructure_failure=infra_failure,
        hidden_tests_passed=tests_passed if not infra_failure else 0,
        hidden_tests_total=tests_total,
        test_output=test_output_payload,
    )
