# OpportunityAI Main — Security Remediation Handover Document

**Target Workspace:** `D:\Opportunity`  
**Date:** 2026-12-09  
**Git Branch / HEAD:** `integration/phase1-phase2-mastery` @ `02fa0a1ec81c4631443a82fbafc91ead3b843f70` *(uncommitted working-tree fixes preserved)*  
**Main Database Baseline:** `D:\Opportunity\backend\opportunity.db` (`88,674,304` bytes, SHA-256 `248B8042093C4B5C97FBE9EB2B3665490042C09BBF4185BBEE3F7AC5628FB8F1`, `PRAGMA integrity_check == ('ok',)`)  
**Pre-Remediation Cold Backup:** `D:\Opportunity\backend\backups\opportunity_pre_sec_batch1_20261208_220217.db` (`88,674,304` bytes)  

---

## 1. Operational Governance Rule (Mandatory)

> **STRICT BOUNDARY:** Both the **Main live database** (`D:\Opportunity\backend\opportunity.db`) and the **Pilot workspace/database/services** (`D:\Opportunity-Pilot`, ports `8001` and `3001`) **MUST NOT be modified, migrated, written to, or interfered with without explicit prior approval.**
>
> All security verification must run against isolated in-memory (`sqlite:///:memory:`) or disposable `tmp_path` databases, keeping `AI_MOCK_MODE=True` and `ALLOW_UNSAFE_HOST_EXECUTION=False`. Future Alembic migrations (such as `users.token_version` for `SEC-009` or credential/data remediation) require explicit sign-off and cold backups before execution.

---

## 2. Status Matrix: Confirmed Findings `SEC-001` Through `SEC-016`

Of the `16` confirmed findings in [MAIN_SECURITY_AUDIT_REPORT.md](file:///D:/Opportunity/docs/MAIN_SECURITY_AUDIT_REPORT.md), **`8` findings are reported remediated** (`4` Critical, `4` High) and **`8` findings remain unremediated** (`1` High, `5` Medium, `2` Low).

| ID | Severity | Finding Summary | Status | Source Report |
|---|---|---|---|---|
| `SEC-001` | Critical | Unscoped `/api/talent/*` RBAC, company ownership & cross-company job access | **Reported Remediated** *(Batch 1 + Batch 1A HTTP fix)* | [Batch 1](file:///D:/Opportunity/docs/MAIN_SECURITY_BATCH1_REMEDIATION_REPORT.md), [Batch 1A](file:///D:/Opportunity/docs/MAIN_SECURITY_BATCH1A_REMEDIATION_REPORT.md) |
| `SEC-002` | Critical | Client-trusted CUI mastery evidence & legacy raw-score spaced review bypass | **Reported Remediated** *(Batch 2)* | [Batch 2](file:///D:/Opportunity/docs/MAIN_SECURITY_BATCH2_REMEDIATION_REPORT.md) |
| `SEC-003` | Critical | Arbitrary project review collusion (`FACULTY`/`ADMIN`) & uncaught milestone `500` | **Reported Remediated** *(Batch 1 + Batch 1A)* | [Batch 1](file:///D:/Opportunity/docs/MAIN_SECURITY_BATCH1_REMEDIATION_REPORT.md), [Batch 1A](file:///D:/Opportunity/docs/MAIN_SECURITY_BATCH1A_REMEDIATION_REPORT.md) |
| `SEC-004` | Critical | Cross-tenant HR IDOR, cross-college shortlist/portfolio access, `college_code` leak, student prep IDOR, `college_admin` HR-requests read | **Reported Remediated** *(Batch 1 + Batch 1A)* | [Batch 1](file:///D:/Opportunity/docs/MAIN_SECURITY_BATCH1_REMEDIATION_REPORT.md), [Batch 1A](file:///D:/Opportunity/docs/MAIN_SECURITY_BATCH1A_REMEDIATION_REPORT.md) |
| `SEC-005` | High | Arbitrary `user_id` adaptive tier & spaced-review mutation via `/api/adaptive/*` | **Reported Remediated** *(Batch 1 + Batch 2 student guard)* | [Batch 1](file:///D:/Opportunity/docs/MAIN_SECURITY_BATCH1_REMEDIATION_REPORT.md), [Batch 2](file:///D:/Opportunity/docs/MAIN_SECURITY_BATCH2_REMEDIATION_REPORT.md) |
| `SEC-006` | High | Cross-user competency profile IDOR (`/api/badges/competency-profile/{user_id}`) | **Reported Remediated** *(Batch 1)* | [Batch 1](file:///D:/Opportunity/docs/MAIN_SECURITY_BATCH1_REMEDIATION_REPORT.md) |
| `SEC-007` | High | Cross-college Idea Board admin IDOR, deanonymization & report `target_id` consistency | **Reported Remediated** *(Batch 1 + Batch 1A)* | [Batch 1](file:///D:/Opportunity/docs/MAIN_SECURITY_BATCH1_REMEDIATION_REPORT.md), [Batch 1A](file:///D:/Opportunity/docs/MAIN_SECURITY_BATCH1A_REMEDIATION_REPORT.md) |
| `SEC-008` | High | Containerized project runner dummy `sys.exit(0)` pass stub (`project_runner_service.py`) | **Reported Remediated (Host Docker Mocked)** *(Batch 3)* | [Batch 3 SEC-008](file:///D:/Opportunity/docs/MAIN_SECURITY_BATCH3_SEC008_REMEDIATION_REPORT.md) |
| `SEC-009` | High | Production default `SECRET_KEY` fallback, shared JWT/credential signing key, no JWT revocation or `/auth/logout` | **Unremediated** | [Audit Report](file:///D:/Opportunity/docs/MAIN_SECURITY_AUDIT_REPORT.md), [Remediation Plan](file:///D:/Opportunity/docs/MAIN_SECURITY_REMEDIATION_PLAN.md) |
| `SEC-010` | Medium | Stored `javascript:` URI XSS sinks (`company_website`, `external_url`, `meeting_link_or_location`, Idea links) & `CodePlayground.tsx` `Function()` eval | **Unremediated** | [Audit Report](file:///D:/Opportunity/docs/MAIN_SECURITY_AUDIT_REPORT.md) |
| `SEC-011` | Medium | JavaScript pre-execution `validate_code_safety` single-match `re.search` multi-import bypass | **Unremediated** | [Audit Report](file:///D:/Opportunity/docs/MAIN_SECURITY_AUDIT_REPORT.md) |
| `SEC-012` | Medium | CSV formula injection (`=`, `+`, `-`, `@`, `\t`, `\r`) in college/all-college student CSV exports | **Unremediated** | [Audit Report](file:///D:/Opportunity/docs/MAIN_SECURITY_AUDIT_REPORT.md) |
| `SEC-013` | Medium | Production CORS `localhost` origins, missing CSP/HSTS/Permissions-Policy headers, client-only route guards & `localStorage` JWTs | **Unremediated** | [Audit Report](file:///D:/Opportunity/docs/MAIN_SECURITY_AUDIT_REPORT.md) |
| `SEC-014` | Medium | Single-worker in-memory login rate limiter, 6-char `HRRegisterRequest` password floor, account enumeration & raw `str(e)` exception leaks (`31` catches) | **Unremediated** | [Audit Report](file:///D:/Opportunity/docs/MAIN_SECURITY_AUDIT_REPORT.md) |
| `SEC-015` | Low | Privileged account sprawl (`24` active `head_admin` users), single `k1` credential signing key tied to JWT `SECRET_KEY`, duplicate router mounts | **Unremediated** | [Audit Report](file:///D:/Opportunity/docs/MAIN_SECURITY_AUDIT_REPORT.md) |
| `SEC-016` | Low | Workspace leftover files (`0`-byte root `opportunity.db`, malformed `backend/` scratch files, `.bak` DBs) & unpinned `requirements.txt` ranges | **Unremediated** | [Audit Report](file:///D:/Opportunity/docs/MAIN_SECURITY_AUDIT_REPORT.md) |

---

## 3. Reported Remediations & Recorded Test Results

All tests ran against isolated `:memory:` or `tmp_path` SQLite test databases without touching `opportunity.db`.

1. **Batch 1 (`SEC-001`, `SEC-003`, `SEC-004`, `SEC-005`, `SEC-006`, `SEC-007`):**
   - Verified in [MAIN_SECURITY_BATCH1_FINAL_VERIFICATION.md](file:///D:/Opportunity/docs/MAIN_SECURITY_BATCH1_FINAL_VERIFICATION.md): **`38 passed, 0 failed, 0 skipped`** across 7 suites (`test_security_batch1.py` [`6`], `test_talent_discovery_phase6.py` [`4`], `test_recruitment_workflow.py` [`1`], `test_badges_and_profiles_phase4.py` [`5`], `test_adaptive_learning_phase3e.py` [`7`], `test_project_cui_bridge.py` [`4`], `test_idea_board.py` [`11`]); `npx tsc --noEmit` exited with code `0`.
2. **Batch 1A (Residual Authorization Fixes for `SEC-001`, `SEC-003`, `SEC-004`, `SEC-007`):**
   - Reported in [MAIN_SECURITY_BATCH1A_REMEDIATION_REPORT.md](file:///D:/Opportunity/docs/MAIN_SECURITY_BATCH1A_REMEDIATION_REPORT.md): added `verify_student_shortlist_access` + session binding across all student prep/mock-interview endpoints, restricted `GET /recruitment/admin/hr-requests` and `admin/hr-approvals/page.tsx` to `head_admin`, enforced `idea_id` target consistency on `POST /ideas/{idea_id}/report`, and caught `PermissionError` -> `HTTP 403` on `GET /api/talent/jobs/{job_id}`.
   - Pytest (`7` suites): **`32 passed, 0 failed, 0 skipped`** (`test_security_batch1a.py` [`5`], `test_security_batch1.py` [`6`], `test_student_recruitment_prep.py` [`1`], `test_recruitment_workflow.py` [`1`], `test_idea_board.py` [`11`], `test_talent_discovery_phase6.py` [`4`], `test_project_cui_bridge.py` [`4`]); `npx tsc --noEmit` exited with code `0`.
3. **Batch 2 (`SEC-002` — CUI and Mastery Integrity):**
   - Reported in [MAIN_SECURITY_BATCH2_REMEDIATION_REPORT.md](file:///D:/Opportunity/docs/MAIN_SECURITY_BATCH2_REMEDIATION_REPORT.md): rejected client-submitted scores/mastery on `POST /curriculum/understanding/evidence` (`403`), removed the legacy raw-score bypass from `submit_spaced_review` (`400`), whitelisted `evaluation_mode == "objective_server_graded"` for retention evidence, blocked student `recall_score` submissions/scheduling on `/api/adaptive/spaced-reviews/*` (`403`), and removed untrusted frontend `/evidence` calls from `TaskCard.tsx` and `ConceptReader.tsx`.
   - Pytest (`12` suites): **`98 passed, 0 failed, 0 skipped`** (`test_security_batch2_sec002.py` [`4`], `test_understanding_engine_phase2.py` [`20`], `test_security_batch1.py` [`6`], `test_security_batch1a.py` [`5`], `test_phase3a_integrity.py` [`26`], `test_multi_vector_tasks.py` [`7`], `test_quick_check_concurrency.py` [`8`], `test_confidence_calibration.py` [`4`], `test_adaptive_learning_phase3e.py` [`7`], `test_project_cui_bridge.py` [`4`], `test_r14_batch_a_safety.py` [`4`], `test_zero_paid_ai_compliance.py` [`3`]); `npx tsc --noEmit` exited with code `0`.
4. **Batch 3 (`SEC-008` — Project Runner Integrity):**
   - Reported in [MAIN_SECURITY_BATCH3_SEC008_REMEDIATION_REPORT.md](file:///D:/Opportunity/docs/MAIN_SECURITY_BATCH3_SEC008_REMEDIATION_REPORT.md): replaced `sys.exit(0)` stub with nonce-authenticated read-only test execution, fail-closed missing test suite (`test_suite_unavailable`) and missing Docker (`environment_unavailable`) handling, SHA-256 `.blobs` verification, hardened `docker run` flags, timeout container kill/rm cleanup, real pre-patch defect checking on `fault_repair`, and `not attempt.is_infrastructure_failure` guard in `projects.py`.
   - Pytest (`8` suites): **`59 passed, 0 failed, 0 skipped`** (`test_security_batch3_sec008.py` [`6`], `test_project_cui_bridge.py` [`4`], `test_project_storage.py` [`6`], `test_project_registry.py` [`2`], `test_security_batch1.py` [`6`], `test_security_batch1a.py` [`5`], `test_security_batch2_sec002.py` [`4`], `test_phase3a_integrity.py` [`26`]). No frontend files changed in Batch 3.

---

## 4. `SEC-008` Docker Runtime Limitation & Required Smoke Test

Because `docker` is **not installed** on the current Windows development host, live Docker container execution was **not run** during either the audit or Batch 3 remediation:
- Python test-harness execution (`_PYTHON_HARNESS_SCRIPT`: pass, fail, syntax error, `sys.exit(0)` interception) ran in an isolated Python subprocess via mocked `subprocess.run` interception of `docker run` mounts and nonce arguments.
- Container startup errors (`125`), timeouts (`docker kill`/`docker rm -f`), and malformed/tampered stdout parsing were tested using `unittest.mock.patch` on `subprocess.run`.

**Required Real-Container Smoke Test (Docker-Enabled Linux/CI Host):**
Before enabling containerized project grading in staging or production, execute `execute_milestone_tests_isolated` against a real Docker daemon with pinned images (`python:3.11-slim`, `eclipse-temurin:21-jdk-alpine` / `openjdk:21-slim`, `node:20-alpine`) and verify:
1. Container networking (`--network none`), capability drop (`--cap-drop=ALL`, `--security-opt=no-new-privileges`), `--read-only` root filesystem with `--tmpfs /tmp:rw,noexec,nosuid,size=64m`, and resource limits (`--memory=512m`, `--cpus=1.0`, `--pids-limit=64`) succeed on real runtimes (`python -B`, `javac`/`java`, `node --no-addons`).
2. Note specifically: confirm `--tmpfs /tmp:rw,noexec,nosuid` permits `javac -d /tmp/classes` and JVM classloading / Python execution without `Permission denied` or `Operation not permitted` on `eclipse-temurin:21-jdk-alpine`, `python:3.11-slim`, and `node:20-alpine`.
3. Passing code passes (`passed=True`), failing/infinite-loop code fails or times out with container removal, and student `sys.exit(0)` / `System.exit(0)` fails closed.

---

## 5. Known Testing Gaps & Unresolved Risks

- **Catalog Project Test Suites Not Yet Authored:** All `24` project templates in `project_registry.py` define prose test criteria only and do not yet supply executable `test_files` or `project_test_suites/` harnesses. Until executable suites are authored, `execute_milestone_tests_isolated` intentionally fails closed (`test_suite_unavailable`), blocking automated milestone completion.
- **Unmodified Historical Database Records (`SEC-002` / `SEC-015`):** Historical `ConceptUnderstandingRecord` / `UnderstandingAttemptHistory` rows and `24` active `head_admin` accounts in `opportunity.db` remain untouched. Any cleanup or recomputation requires a separately approved offline script/migration.
- **Full-Repo Pytest & Offline Dependency Limitations:** Security suites were executed as targeted batches (`38`, `32`, `98`, `59` passing cases across security and domain suites) rather than one single full-directory run of all repository tests; `conftest.py` also flips `ALLOW_UNSAFE_HOST_EXECUTION=True` in-memory during pytest (`backend/.env` remains `False`). Additionally, `pip-audit` was absent from `.venv` and `npm audit --offline` checked local cache only (live advisory lookup for `next@14.2.35` and Python packages remains pending).
- **Unremediated Critical/High/Medium Exposure Until Completion:** Production `SECRET_KEY` fallback and non-revoked JWTs (`SEC-009`), stored XSS links & `CodePlayground` `Function()` (`SEC-010`), JS AST bypass (`SEC-011`), CSV formula injection (`SEC-012`), production localhost CORS + client-side `localStorage` auth (`SEC-013`), and single-worker login throttling / raw exception strings (`SEC-014`) remain live risks in `SEC-009`–`SEC-016`.
- **Uncommitted Working Tree:** All Batch 1, 1A, 2, and 3 edits remain uncommitted in `D:\Opportunity` per safety constraints.

---

## 6. Recommended Order for Future Remediation

Following the risk/dependency ordering in [MAIN_SECURITY_REMEDIATION_PLAN.md](file:///D:/Opportunity/docs/MAIN_SECURITY_REMEDIATION_PLAN.md):

1. **`SEC-009` (High — Auth, Key Separation & Token Revocation):** Reject default `SECRET_KEY` in `production`/`prod`/`staging`, separate `CREDENTIAL_SIGNING_KEYS` from JWT `SECRET_KEY`, and add `User.token_version` (via approved migration) + `/auth/logout` and password-change invalidation.
2. **Real-Docker Smoke Test (`SEC-008` Follow-up) + `SEC-011` (Medium — JS Multi-Import AST/Regex Fix):** Validate real container execution (`python`, `java`, `node`) on a Docker-capable host and fix `validate_code_safety` `re.finditer` / multi-import checks in `code_runner_service.py`.
3. **`SEC-010` & `SEC-012` (Medium — Input/Output Sanitization):** Enforce `http`/`https` schemes on backend schemas and frontend external `<a href>` sinks, replace `Function()` in `CodePlayground.tsx`, and neutralize CSV formula triggers (`=`, `+`, `-`, `@`, `\t`, `\r`) in `college_service.py`.
4. **`SEC-013` & `SEC-014` (Medium — HTTP Hardening, Throttling & Error Hygiene):** Remove localhost CORS wildcards in production, add `Content-Security-Policy` / HSTS / `Permissions-Policy`, align `HRRegisterRequest` password minimum (`>=8`), move login rate limiting to shared/bounded storage, sanitize `31` raw `str(e)` handlers, and plan `HttpOnly` cookie + Next.js `middleware.ts` migration.
5. **`SEC-015` & `SEC-016` (Low — Governance & Hygiene):** With explicit DB approval, purge unneeded `head_admin` accounts before deployment, rotate credential signing keys (`key_id`), consolidate duplicate router prefixes, remove leftover `0`-byte/malformed scratch files, pin dependency lockfiles, and run online `pip-audit` + `npm audit`.
