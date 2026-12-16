# OpportunityAI Main — Security Test Coverage Matrix (2026-12-13)

Status legend: **PASS** evidenced control · **FAIL** confirmed defect · **PARTIAL** control exists with gaps · **NOT TESTED** · **N/A** not applicable. "Suite" = existing automated coverage; Q = this audit's targeted verification runs.

## Execution record (this audit)

| Run | Command scope | Result |
|---|---|---|
| Backend targeted | `tests/test_security_final_audit_complete.py tests/test_auth.py tests/test_roles_and_colleges.py` (in-memory DB) | **33 passed** |
| Backend security batches | 15 files `test_security_batch*.py` + `test_archive_security.py` (in-memory DB) | **246 passed, 1 failed** — `test_live_throttle_db_not_created_by_tests` fails because the *live* backend legitimately creates `.runtime/auth_throttle.db` (mtime predates run); test-environment assumption, not a product defect. Live `opportunity.db` SHA unchanged after all runs |
| Frontend node | `tests/sec010.test.mjs`, `tests/sec013.test.mjs` | **6/6, 8/8 pass** |
| Dependencies (Node) | `npm audit --json` | **0 vulnerabilities** (155 deps) |
| Dependencies (Python) | — | **NOT TESTED** (pip-audit/OSV absent) |
| Live probes | Unauthenticated GETs + headers on :8000/:3000 | `/docs,/redoc,/openapi.json` 200 (M-SEC-04); protected samples 401; backend/frontend headers captured |

## Area matrix (A–P)

| # | Area | Status | Evidence / gap | Existing tests | Missing tests to add |
|---|---|---|---|---|---|
| A | Architecture & attack surface | PARTIAL | Full inventory §3 of audit report; docs exposure M-SEC-04; hidden mounts M-SEC-20; frontend `0.0.0.0` bind M-SEC-18 | route/header assertions in batch suites | Prod-config docs-404 test; bind-address assertion |
| B | Authentication | PARTIAL | Core PASS (bcrypt+dummy timing, JWT claims/revocation/token-version, throttle fail-closed, forced-change gate). FAIL: M-SEC-01 dev secrets, M-SEC-05 enumeration | `test_auth.py`, SEC-002/009/013/014/015 batches, frontend sec010/sec013 | Default-secret startup rejection; enumeration-uniformity; forged-default token → 401 |
| C | Authorization / RBAC | PARTIAL | Route matrix: every protected route repeats a dependency (no router-level deps); ownership spot-verified in services. FAIL: M-SEC-02 seat claim, M-SEC-06 hr_pending scope | `test_roles_and_colleges.py`, batch11 SEC-015 admin-sprawl suites | Cross-college seat claim; pending-HR denial; per-router negative matrix (student→admin routes) |
| D | Multi-tenancy / college isolation | PARTIAL | College-admin routes force own `college_id`; CSV exports college-scoped+sanitised; **live cross-tenant pairs NOT VERIFIED** (needs isolated accounts) | college isolation tests in roles/batch suites (in-memory) | Two-college live-clone BOLA pair tests per §8 repros |
| E | Backend/API security | PARTIAL | No SQLi sinks, no uploads, no SSRF fetchers; FAIL: M-SEC-07 error leakage (agents only), M-SEC-04 docs | batch suites (headers, quotas, validation) | Agent fault-injection detail test; mass-assignment fuzz (`role` field → ignored/422 asserted) |
| F | Frontend security | PARTIAL | PASS: 0 HTML sinks, sanitised markdown/URLs, no open-redirect consumer, no third-party scripts. FAIL: M-SEC-08 storage, 09 BFF CSRF, 11 CSP, 12 agent links, 13 http fallback | sec010 (safeUrl/markdown/eval gates), sec013 (route/session/CSP) | Storage-absence assertion; cross-origin BFF POST → 403; prod CSP snapshot |
| G | Database security | PARTIAL | integrity ok; bcrypt 124/124; parameterised ORM; audit_logs 149. Gaps: 3.5 GB plaintext backup copies (§16 audit), 6 FK orphans, audit table app-writable | archive security suite; integrity checks in batches | Backup-encryption/retention test (org); FK-cleanup verification after approved repair |
| H | File upload/download | N/A→PARTIAL | No `UploadFile`/`FileResponse` in backend; only CSV-blueprint JSON intake (M-SEC-14 client-side) + project JSON storage with quotas/manifests/tar guards (PASS, no in-app tar callers) | `test_project_storage.py`, archive suite | Oversized-CSV server-side rejection test |
| I | Code execution / sandbox | **PASS** | Docker-absent → fail-closed; `--network none --cap-drop=ALL`; host fallback gated + live `False` + prod force-off validator; project runner no false success | batch3 SEC-008 (10 tests) within 246-run | Docker-present smoke (host lacks Docker CLI — `verify_sec008_docker_smoke.py` unrunnable here) |
| J | Dependencies / supply chain | PARTIAL | Node: npm audit 0. Python: **NOT TESTED** (no pip-audit/OSV). No CI gates, no lockfile signing | none automated in CI (no CI exists) | Install pip-audit; CI: npm+pip audit, lockfile diff review |
| K | Secrets & configuration | **FAIL** | M-SEC-01 (live defaults), M-SEC-13/17 config defaults; `.env` untracked+ignored (PASS); no secret values in code beyond dev defaults (grep) | batch4 SEC-009 validator tests (incl. new head-tracking test) | CI secret-scan (gitleaks/detect-secrets); startup-fail test (M-SEC-01) |
| L | Infrastructure / deployment | PARTIAL | Loopback backends; frontend 0.0.0.0 dev bind (M-SEC-18); no TLS/proxy/Docker/CI artefacts in repo; prod validator script exists (`validate_production_config.py`, now head-tracking) | SEC-009 validator suite | Prod smoke: docs 404, HSTS present, Secure cookie forced |
| M | Privacy / student data | PARTIAL | Consent on student signup (PASS); typed-confirm deletion (PASS); FAIL: M-SEC-16 policy/backup mismatch + HR consent gap; PII in logs M-SEC-15 | onboarding/consent tests (functional) | HR consent persistence test; log PII grep gate |
| N | Business logic / abuse | **FAIL** | M-SEC-03 client-trusted completion/tier; M-SEC-02 seat abuse; self-check→solution reveal | quick-check concurrency, milestone governance suites (server-graded paths PASS) | Ungraded-completion rejection tests per register |
| O | Logging / monitoring / IR | PARTIAL | audit_logs service+UI exist; security-violation handler generic; gaps: email logging (M-SEC-15), no alerting, audit table mutable by app, no IR runbook in repo | audit assertions in batch suites | Audit-coverage assertions for admin mutations; log-redaction test |
| P | Test coverage overall | PARTIAL | 80 files / ~631 tests; security batches 246 pass (1 env-assumption failure); frontend 14 node tests pass. Gaps = register "missing tests" column | — | CI execution of all above on every change |

**Reading rule (per brief):** no area above is PASS merely because a scanner or suite is silent — Python CVE (J/K), live tenant pairs (D), and Docker-present paths (I) remain explicitly NOT TESTED.
