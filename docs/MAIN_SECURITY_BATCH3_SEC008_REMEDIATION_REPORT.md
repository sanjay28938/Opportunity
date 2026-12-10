# OpportunityAI Main — Security Batch 3: SEC-008 (Project Runner Integrity) Remediation Report

**Scope:** OpportunityAI Main (`D:\Opportunity`)  
**Finding Remediated:** `SEC-008` ONLY (from `MAIN_SECURITY_AUDIT_REPORT.md`)  
**Date:** 2026-12-08  
**Branch / HEAD:** `integration/phase1-phase2-mastery` @ `02fa0a1ec81c4631443a82fbafc91ead3b843f70`  

---

## 1. Executive Summary

`SEC-008` in [project_runner_service.py](file:///D:/Opportunity/backend/app/services/project_runner_service.py) has been remediated so containerized milestone grading no longer executes the dummy `sys.exit(0)` pass stub or relies on bare exit codes.

- Replaced the dummy `python -c "import sys; print('Worker execution ready'); sys.exit(0)"` command with deterministic, read-only, nonce-authenticated test execution against template-bound test suites.
- Enforced strict fail-closed gates: missing Docker daemon (`environment_unavailable`), missing executable test suites (`test_suite_unavailable`), missing required deliverables (`MISSING_DELIVERABLES`), container timeouts (`timeout` + `docker kill`/`rm -f`), and malformed/missing/tampered runner output (`malformed_result`) all return `passed=False`, `functional_score=0.0`, `rubric_score=0.0`, and never advance `current_milestone_index` or emit CUI evidence.
- Preserved `ALLOW_UNSAFE_HOST_EXECUTION=False`, `AI_MOCK_MODE=True`, and zero host execution fallback.

---

## 2. Files Changed & Root Cause

### Modified / Added Files
1. **`D:\Opportunity\backend\app\services\project_runner_service.py`**
   - Removed the `sys.exit(0)` stub in `execute_milestone_tests_isolated`.
   - Added template test suite resolution (`milestone_spec["test_files"]` / `test_suite` or `backend/project_test_suites/<slug>/m<index>`) with `validate_safe_relative_path` checks and fail-closed `test_suite_unavailable` when absent.
   - Added deliverable presence checking against `project.workspace_manifest` and SHA-256 verification of `.blobs` (`_read_verified_blob_files`) into a clean ephemeral workspace staging directory (`ws_stage`) mounted `:ro` alongside a separate read-only `/tests:ro` directory (never exposing `.blobs` or symlinks).
   - Hardened `docker run` invocation with `--network none`, `--cap-drop=ALL`, `--security-opt=no-new-privileges`, `--read-only`, `--tmpfs /tmp:rw,noexec,nosuid,size=64m`, `--memory=512m`, `--cpus=1.0`, `--pids-limit=64`, `-w /tmp`, and pinned container images (`python:3.11-slim`, `get_trusted_java_image()`, `node:20-alpine`).
   - Added per-run cryptographic `nonce` (`__OPP_RESULT__<nonce>:<json>`) and strict validation (`_parse_and_validate_runner_output`) rejecting missing/duplicate/corrupt markers, inconsistent counts, non-zero exit codes, or `SystemExit` attempts by student code (`_PYTHON_HARNESS_SCRIPT` catches `SystemExit`/`BaseException`).
   - Replaced hardcoded `defect_reproduced = (milestone_type == "fault_repair")` with actual pre-patch failure verification (prior non-infrastructure failed attempt in DB or running starter baseline against the test suite).
2. **`D:\Opportunity\backend\app\api\projects.py`**
   - Updated line 261 (`submit_project_milestone`) from `if attempt.passed and ...` to `if attempt.passed and not attempt.is_infrastructure_failure and index == project.current_milestone_index:` as defense-in-depth so infrastructure failures can never advance milestone progression.
3. **`D:\Opportunity\backend\tests\test_security_batch3_sec008.py`** (Added)
   - Added 6 isolated tests using `:memory:` SQLite (`StaticPool`) and `tmp_path` blob storage.

---

## 3. Behavior Before vs. After

| Scenario | Before (`SEC-008`) | After Remediation |
|---|---|---|
| **Docker available, any template** | Executed `python -c "import sys; print('Worker execution ready'); sys.exit(0)"`; unconditionally marked `passed=True`, `functional_score=1.0`, `rubric_score=0.85`, `5/5` hidden tests regardless of code/language | Fails closed (`test_suite_unavailable`, `passed=False`, `is_infrastructure_failure=True`, `0.0`) unless an executable test suite exists; runs real tests when present |
| **Student code calls `sys.exit(0)`** | Container exited `0`; marked `passed=True` | Python harness catches `SystemExit(0)` as test error (`passed=False`), and host rejects any exit `0` lacking an authentic single `__OPP_RESULT__<nonce>:` pass report (`malformed_result`) |
| **Failing code / compile error** | Ignored; stub returned `passed=True` | Fails with `passed=False`, `functional_score <= 0.75` (`0.0` on compile/syntax error), `rubric_score=0.0`; cannot advance milestone or emit CUI |
| **Missing required deliverables** | Not checked prior to container run; stub passed | Immediately fails (`MISSING_DELIVERABLES`, `passed=False`, `0.0`) without starting container |
| **Docker unavailable** | Returned `SKIPPED` / `is_infrastructure_failure=True` | Returns `status="environment_unavailable"`, `passed=False`, `functional_score=0.0`, `is_infrastructure_failure=True`; zero host fallback even if in-memory `ALLOW_UNSAFE_HOST_EXECUTION` differs |
| **Timeout** | Ran `docker kill` | Kills and force-removes container (`docker kill`, `docker rm -f`), returns `status="timeout"`, `passed=False`, `is_infrastructure_failure=True`, temp dirs cleaned |
| **Malformed / tampered stdout** | Checked `proc.returncode == 0` only | Missing/corrupt/duplicate/wrong-nonce/inconsistent JSON rejected (`malformed_result`, `passed=False`, `is_infrastructure_failure=True`, `0.0`) |
| **`fault_repair` pre-patch defect** | Hardcoded `defect_reproduced = (milestone_type == "fault_repair")` | Verified via prior failed attempt or failing starter-code test execution before marking `defect_repaired_post_patch=True` |

---

## 4. Test Execution Results (`59 passed, 0 failed, 0 skipped`)

Executed `.\.venv\Scripts\python.exe -m pytest -vv -rs` across 8 test suites in isolated in-memory / `tmp_path` environments (`59 passed, 1 warning in 52.79s`):

| Test File | Passed | Verified Coverage |
|---|---|---|
| `tests/test_security_batch3_sec008.py` | **6** | `test_sec008_missing_docker_returns_environment_unavailable_and_blocks_cui`, `test_sec008_missing_test_suite_fails_closed_even_when_docker_available`, `test_sec008_missing_deliverables_fails_without_container_pass`, `test_sec008_rejects_legacy_sys_exit_zero_stub_and_tampered_stdout`, `test_sec008_genuine_passing_failing_and_compile_error_execution` (real Python harness execution + `fault_repair`), `test_sec008_timeout_cleanup_and_malformed_result_variants` |
| `tests/test_project_cui_bridge.py` | **4** | Feature transfer evidence, fault-repair dual gate, infra-failure zero CUI, version mismatch |
| `tests/test_project_storage.py` | **6** | Safe path validation, atomic blob staging, CAS autosave, concurrency & quota guards |
| `tests/test_project_registry.py` | **2** | 24 project templates 11-gate validation and DB sync |
| `tests/test_security_batch1.py` | **6** | SEC-001, SEC-003..SEC-007 authorization suite |
| `tests/test_security_batch1a.py` | **5** | Batch 1A residual authorization checks |
| `tests/test_security_batch2_sec002.py` | **4** | SEC-002 CUI & mastery integrity |
| `tests/test_phase3a_integrity.py` | **26** | Challenge tokens, Java Docker sandbox checks, AST anti-cheat, infra failure guards |

*Frontend TypeScript check:* No frontend files were modified in Batch 3.

---

## 5. Remaining Risks & Host Environment Limitations

- **Live Docker Daemon Not Installed on Host:** Running `docker --version` confirmed Docker is not installed on this Windows host. Therefore:
  - Container CLI arguments (`--network none`, `--cap-drop=ALL`, `--security-opt=no-new-privileges`, `--read-only`, `--tmpfs`, `--memory=512m`, `--cpus=1.0`, `--pids-limit=64`), timeout cleanup, malformed outputs, and Python test-harness execution against staged workspaces were verified via `unittest.mock.patch` on `subprocess.run` (with real Python subprocess harness execution for passing/failing/syntax-error/`sys.exit(0)` student code).
  - Live Linux container runtime behavior inside a real Docker daemon (including Java `eclipse-temurin:21-jdk-alpine` / `node:20-alpine` image execution) **could not be executed on this host** and should be smoke-tested in a Docker-enabled CI/staging runner before enabling container grading in production.
- **Template Executable Test Suites Not Yet Authored in Catalog:** The 24 existing templates in `project_registry.py` store prose criteria without executable `test_files` or `project_test_suites/` bundles yet. Under fail-closed remediation, milestones without executable test suites return `test_suite_unavailable` (`is_infrastructure_failure=True`, `passed=False`) rather than fabricating passes until template-bound test suites are authored and deployed.
- **Unremediated Findings:** `SEC-009` through `SEC-016` remain untouched pending explicit approval.

---

## 6. Database, Git & Pilot Isolation Verification

- **Main Live Database (`D:\Opportunity\backend\opportunity.db`):**
  - Size: `88,674,304` bytes (unchanged)
  - SHA-256: `248B8042093C4B5C97FBE9EB2B3665490042C09BBF4185BBEE3F7AC5628FB8F1` (unchanged)
  - `PRAGMA integrity_check`: `('ok',)`
- **Environment Config (`backend/.env`):** `AI_MOCK_MODE=True`, `ALLOW_UNSAFE_HOST_EXECUTION=False`, `GEMINI_KEY_SET=False`
- **Git State:** `integration/phase1-phase2-mastery` @ `02fa0a1ec81c4631443a82fbafc91ead3b843f70` preserved (no reset/clean/commit/push/merge)
- **Pilot Workspace & Services:** Untouched (`127.0.0.1` ports `8000=True, 3000=True, 8001=True, 3001=True`)
