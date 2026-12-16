# OpportunityAI Main — Complete Security Audit Report (2026-12-13)

**Mode:** read-only ground-up audit. No remediation, no code/config/DB changes, no deploys. Live DB untouched (SHA verified before/after). Companion files: `MAIN_SECURITY_FINDINGS_REGISTER.md`, `MAIN_SECURITY_TEST_COVERAGE_MATRIX.md`, `MAIN_SECURITY_REMEDIATION_ROADMAP.md`. Pilot was not touched during the Main phase.

## 1. Executive summary

Main is a mature FastAPI + Next.js application with genuinely strong authentication/session machinery (bcrypt with timing equalisation, pinned-algorithm JWT with required claims + `jti` revocation + token-version, persistent fail-closed login throttling, forced-password-change gate, server-derived ownership checks in most services, fail-closed Docker code execution, no `UploadFile`/SQL-concatenation/`dangerouslySetInnerHTML` anywhere). A 246-test security-batch suite plus auth/role suites pass against in-memory DBs.

The material exceptions are configuration and trust-boundary defects, not exotic bugs:

1. **Live signing secrets equal publicly-known source-code development defaults** (M-SEC-01, High, conditional) — the production validator would reject them, but the live instance runs with `ENVIRONMENT` unset (development).
2. **College subscription seat claim is not bound to the claimant's college and burns a seat on every repeat call** (M-SEC-02, Medium).
3. **Learning completion/self-check/adaptive tier evidence is substantially client-trusted** (M-SEC-03, Medium) — the same defect recorded as MF-4 in the Unslop audit, now security-classified.
4. Browser session tokens persist in `localStorage` (M-SEC-08, Medium) — the standing SEC-013 downgrade ground; the login-CSRF surface of the session-cookie BFF route has no Origin/CSRF check (M-SEC-09, Medium).

**Production readiness: NOT READY** until M-SEC-01 (secret removal/rotation) and the §19 items are closed. Localhost development readiness: acceptable with the loopback-only backend binding noted in §18.

## 2. Audit scope

`D:\Opportunity` complete tracked + relevant untracked application code: `backend/app` (187 py files, 30 api files, 44 services incl. `__init__`, 27 models, 26 schemas, agents/assistant/ai/curriculum/seeds), `alembic/versions` 001–026, `backend/scripts`, `backend/tests` (80 files), `frontend/src` (51 pages + 1 route), `frontend/tests`, configs (`.env*` key-level only, `next.config.mjs`, `package.json`/lock, requirements + lock), start/stop scripts, DB schema/content counts (read-only). Excluded, with reason: `venv/`/`node_modules/` internals (versions inventoried via lockfiles/`pip list`), `.agents/skills` dump (skill references only), binary build artifacts, 3.5 GB `backend/backups` contents (inventoried as data-at-rest risk, §16), historical scratch clones.

## 3. Architecture and attack-surface inventory

```
Browser ── Next 16.5.1 (:3000, 0.0.0.0, dev server) ──► FastAPI (:8000, 127.0.0.1)
              │  session BFF route /api/auth/session      │ 29 routers, 281 ops (252 paths)
              │  middleware verifies cookie via /auth/me  │ SQLite opportunity.db (95 tables incl. FTS)
              └  Bearer JWT also in browser storage        Docker (absent locally → fail-closed)
```

- **Public surface:** `POST /auth/signup|login`, `GET /domains*`, `GET /projects/catalog*`, `GET /portfolio/verify/{id}`, `POST /recruitment/hr-signup`, `GET /health`, `/docs|/redoc|/openapi.json` (all 200 unauthenticated — M-SEC-04).
- **Admin surface:** `/admin/*` head_admin (colleges, syllabus 39 ops, test-sets, milestones), college_admin own-college routes, hidden deprecated aliases `/api/recruitment`, `/api/admin/pilot` (`main.py:171,184`, `include_in_schema=False` — M-SEC-20).
- **Execution surface:** `code_runner_service.py` (1,653 l.) + project runner (989 l.) + auto-grader; Docker CLI **absent** on this host → fail-closed (no host fallback while `ALLOW_UNSAFE_HOST_EXECUTION=False`, live-verified).
- **Agents surface:** `/api/agents` (10 ops) + `/assistant` (11 ops), local-LLM/embedding tools with loopback-validated base URL.
- **No** WebSocket routes, background workers, or upload endpoints found in `backend/app` (0 `UploadFile`).

## 4. Skills and tools used (honest inventory)

- **Harness skills:** Browser/OpenCode/Report only — no security skill is harness-loaded. **Repo-local references read:** `.agents/skills/.../security-auditor/SKILL.md` (full), `top-web-vulnerabilities/SKILL.md` (full; its detailed-guide/offensive probes **not** executed — this audit is read-only by owner instruction), `api-security-best-practices/SKILL.md` (full), headings of backend/frontend-security-coder, threat-modeling-expert, cc-skill-security-review. Main local dump contains 12,053 skill dirs (incl. ECC-named); searched by keyword, selectively read — not treated as loaded tools.
- **Tools actually run:** Python 3.13.7, pytest 9.2.0 (in-memory suites), Node 22.19.0 / npm 10.9.3 `npm audit --json` (**0 vulns**, 155 deps), `tsc` (prior phase), curl header/status probes, SQLite `mode=ro` queries, grep-based SAST-style sweeps.
- **Tools missing (gap, not pretended):** Bandit, Semgrep, Ruff, pip-audit, Safety, OSV-Scanner, Gitleaks, Trivy, Checkov, detect-secrets, ZAP, Playwright — absent from PATH and both venvs. Python-dependency CVE status is therefore **NOT TESTED** (§14); no scanner-clean claim is made anywhere in this report.

## 5. Standards and frameworks assessed

OWASP Top 10 (2021), OWASP API Security Top 10, OWASP ASVS (selected chapters: auth/session, access control, validation, logging), CWE Top 25 mappings per finding, MITRE ATT&CK (recon/credential-access tactics only — mapping aid, not claimed coverage), NIST CSF/SSDF (process gaps: no CI security gates, §17). Each control below is mapped to code, config, tests, or observed behaviour; absence is stated as absence.

## 6. Methodology

Phase 0 baseline (git/DB/process/env with secrets redacted) → Phase 1 code review (two scoped sub-agents: backend/API/authz and frontend/config/deps, Main-only) → main-agent re-verification of every load-bearing claim (source reads, boolean secret-equality checks without printing values, header/401 probes, `mode=ro` DB census) → Phase 2 safe verification (existing suites on in-memory DBs; unauthenticated GET probes only; **no** live two-account exploitation — marked NOT VERIFIED where that would be required).

## 7. Findings and evidence

Full register with reproduction, impact, prerequisites, fix, and regression test per finding: `MAIN_SECURITY_FINDINGS_REGISTER.md`. Headline severities: **Critical 0 · High 1 · Medium 5 · Low 11 · Informational 3** (20 findings M-SEC-01…20).

## 8. Severity distribution

| Severity | Count | IDs |
|---|---|---|
| Critical | 0 | — |
| High | 1 | M-SEC-01 |
| Medium | 5 | M-SEC-02, 03, 08, 09, 19(binding) |
| Low | 11 | M-SEC-04, 05, 06, 07, 10, 11, 12, 13, 14, 15, 17 |
| Informational | 3 | M-SEC-16(privacy text), 18(CI absence), 20(hidden mounts) |

## 9. Passed security checks (evidenced)

Authentication core (`deps.py:19-88`: Bearer + pinned alg + required claims `sub/exp/iat/jti/tv` + revocation + token-version + inactive/deleted rejection + forced-change gate); bcrypt + dummy-hash timing equalisation (`auth_service.py:229-243`); persistent fail-closed login throttle 503 (`auth.py:62-86`); no privilege mass-assignment (`SignupRequest` has no role field, `create_user` hardcodes `student`); ownership checks spot-verified in badges/diagnostic/community/recruitment/talent/college-intelligence/projects services; SQL injection: no concatenated SQL execution in `app/` (`text()` parameterised); code execution fail-closed without Docker, `--network none --cap-drop=ALL` when Docker present; file storage `O_EXCL|O_NOFOLLOW` blobs + tar link/device/bomb rejection; no SSRF fetchers (loopback-validated agent base URL); backend headers nosniff/DENY/CSP-frame-ancestors/Permissions-Policy + prod HSTS; frontend: 0 `dangerouslySetInnerHTML`, sanitised markdown/links (`safeUrl.ts`), no open-redirect consumer, no third-party scripts, `NEXT_PUBLIC_*` carries no secret-named vars; secrets scan of frontend/src + scripts: no real keys (educational samples only); `.env*` correctly git-ignored and untracked.

## 10. Failed security checks

M-SEC-01…20 as registered. In OWASP terms: A02/A07 (hardcoded dev secrets), A01 (seat claim, client-trusted evidence, pending-HR scope), A07 (enumeration, storage), A05 (docs exposure, error leakage), A03 (CSP weakening, unsanitised agent links), A09 (PII in logs), A04 (unsafe HTTP fallback).

## 11. Not-tested and blocked checks

Live two-account BOLA/IDOR pairs (would mutate state — **NOT VERIFIED — REQUIRES APPROVAL**; conclusions are code-read + existing-test backed); Docker-escape/resource-exhaustion under load; throttle behaviour in multi-worker deployment (single-process assumption); Python CVE scan (pip-audit/OSV tooling absent); deployed-TLS/proxy `x-forwarded-*` trust; full axe/browser click-through of authenticated flows (headers/probes only this phase).

## 12. Coverage matrix

See `MAIN_SECURITY_TEST_COVERAGE_MATRIX.md` (areas A–P × status PASS/FAIL/PARTIAL/NOT TESTED/N-A with evidence pointers).

## 13. Main/Pilot isolation

Consolidated in `OPPORTUNITYAI_MAIN_PILOT_SECURITY_ASSESSMENT.md` §5. Main-side facts: backend binds `127.0.0.1:8000`, DB `opportunity.db` only (Alembic `026_agent_system`); frontend `NEXT_PUBLIC_API_URL=http://localhost:8000`; token signing keys differ from Pilot's (boolean-verified) and claim contracts differ (`tv`+`jti` vs Pilot `ver`) → cross-app token acceptance fails signature verification first; dev CORS property nevertheless trusts Pilot origins `:3001/:3002` (M-SEC-17); Main root `start_pilot_mode.ps1` is misnamed but self-scoped to Main ports/venv (hash differs from Pilot's script).

## 14. Dependency and CVE inventory

- **Python** (requirements.txt ranges + requirements.lock 51 pins, installed = lock): fastapi 0.166.0, starlette 1.10.0, uvicorn 0.56.0, pydantic 2.14.4, sqlalchemy 2.1.10, alembic 1.20.1, bcrypt 4.3.0, PyJWT 2.15.1, cryptography 51.0.1, httpx 0.29.0, google-genai 2.34.0, dnspython 2.9.2 / opentelemetry-api 1.46.1 / pyasn1 0.6.5 (explicit OSV-patched floors). **CVE status: NOT TESTED** — no pip-audit/OSV/Safety binary exists in this environment; versions are inventoried, advisories are not asserted either way.
- **Node:** next 16.5.1 (pinned), react 18.3.1, lucide-react 0.453.0, clsx, tailwind-merge; dev typescript 5.6.3 etc. Lockfile present (156 entries). **`npm audit`: 0 vulnerabilities** (155 deps, run 2026-12-13). React 18 under Next 16 is a compatibility note, not a CVE claim.
- No Dockerfile/base images exist to scan; no CI to pin.

## 15. Secrets and configuration assessment (no values)

Live `backend/.env` keys present: `DATABASE_URL, SECRET_KEY(47), ALGORITHM, ACCESS_TOKEN_EXPIRE_MINUTES(1440), ALLOWED_ORIGINS, GEMINI_API_KEY(empty), GEMINI_MODEL/FALLBACK, GEMINI_TIMEOUT_SECONDS, AI_MOCK_MODE(true), ALLOW_UNSAFE_HOST_EXECUTION(false)`. **Absent:** `ENVIRONMENT` (→ development default, `config.py:127`), `CREDENTIAL_SIGNING_KEY` (→ source default). Boolean-verified: effective `SECRET_KEY` and `CREDENTIAL_SIGNING_KEY` **equal the hardcoded source defaults** (`config.py:129-130`, values redacted) — M-SEC-01. Production-mode validation (`config.py:246-305`) rejects those defaults and key-reuse *if* `ENVIRONMENT=production|prod|staging`; it constructs correctly today only because live mode is development. `.env.example` (33 keys) uses placeholders; `HEAD_ADMIN_*` seeding keys exist in example only. Frontend `.env.local` exposes only `NEXT_PUBLIC_API_URL`. No secret was printed in this audit; equality was boolean-checked in-process.

## 16. Database and data-protection assessment

SQLite file `backend/opportunity.db` 100,311,040 B, `integrity_check=ok`, journal `delete`, Alembic `026_agent_system`, 95 tables incl. FTS shadow tables (90 logical). 124 users (71 student / 24 head_admin / 20 hr / 6 hr_pending / 3 college_admin; 22 inactive), all 124 passwords bcrypt. `revoked_tokens` present (12 rows); `user_token_states` enforces token-version; `audit_logs` 149 rows (actor/action/target schema). FK violations: exactly 6 pre-existing orphan `task_hints` (ids 1679–1684) — integrity debt, not a security exposure. PII columns inventoried (36 name/email/phone-ish across HR requests, audit actor_email, profiles). **Data-at-rest risk:** `backend/backups` = 3.5 GB of DB copies and `.runtime` pre-change backups — filesystem-readable credential stores (bcrypt hashes + PII) with no application-layer encryption; access depends entirely on host file ACLs. SQLite file permissions inherit the Windows user profile; no WAL files present at audit time. Queries are ORM/parameterised; no DB exposure via API beyond scoped services. Retention/deletion: typed-confirm account deletion exists (`DELETE /auth/me`); backup-retention reality contradicts the privacy page's "no retained shadows" wording (M-SEC-16).

## 17. Code-execution and sandbox assessment

**PASS (fail-closed), with the M-SEC-19 binding note.** `code_runner_service.py:407-431`: without Docker, host execution only if non-production **and** `ALLOW_UNSAFE_HOST_EXECUTION` — live value `False`, and a field validator force-disables it in prod/staging (`config.py:180-183`). Docker path: `--network none`, `--cap-drop=ALL`, memory/CPU caps, 50 KB output caps, timeouts, env stripping, AST/import blocklists for Python/JS. Project runner: explicitly no host fallback, infra-failure results are `passed=False` (no false success). Docker CLI is absent on this host, so student code execution currently **refuses safely** rather than running — correct behaviour, functional limitation. Auto-grader gates on Docker availability before any consideration of fallback. No `shell=True` execution of user input found.

## 18. Production-readiness assessment

**Not production-ready.** Blockers: M-SEC-01 (remove hardcoded secret defaults; rotate; fail-fast in all modes), M-SEC-04/11 (docs + CSP hardening for prod), M-SEC-13 (HTTPS API URL enforcement), M-SEC-19 (frontend dev server binds `0.0.0.0:3000` — production `next start` must bind explicitly behind a reverse proxy with TLS; HSTS middleware only engages prod+HTTPS+non-loopback), token TTL 24 h with localStorage persistence (M-SEC-08), SQLite single-file store (README itself flags managed PostgreSQL as the prod path). **DevOps gaps:** no `.github/workflows`, no pre-commit, no SAST/dependency gates, no Dockerfile — every security control is local/manual. Logging exists (audit_logs + app logs) but emails are logged in plaintext at ~19 sites (M-SEC-15) and there is no alerting/tamper-evidence story for `audit_logs` (application-writable table).

## 19. Remediation priorities

See `MAIN_SECURITY_REMEDIATION_ROADMAP.md`: P0 = M-SEC-01 (+M-SEC-17 CORS narrowing); P1 = M-SEC-02, 03, 08, 09; P2 = M-SEC-04–07, 10–15; P3 = hygiene/CI/test-integrity.

## 20. External prerequisites

Secret rotation requires owner window (invalidates all sessions — expected); HTTPS/proxy deployment requires infrastructure decision; pip-audit/OSV tooling must be installed before Python CVE closure can be claimed; legal review of privacy page (M-SEC-16) is organisational, not code.

## 21. Residual risks

Even after roadmap P0–P2: localStorage-token model remains until session redesign (M-SEC-08 fix is architectural); SQLite file-level confidentiality depends on host ACLs/backups handling; `hr_pending` population (6 accounts) needs an owner disposition decision; the 131-entry uncommitted tree means deployed code ≠ audited HEAD until stabilised.

## 22. Exact next steps

1. Owner approval of roadmap batches (each batch: isolated clone → backup → smallest fix → regression tests → browser verify, per standing protocol).
2. Rotate/remove dev secrets (M-SEC-01) in a maintenance window; set `ENVIRONMENT`, strong distinct keys via secret manager/env, restart, re-verify `GET /auth/me` rejects forged-default tokens.
3. Decide M-SEC-03 completion semantics (product decision carried from Unslop MF-4) before touching curriculum completion.
4. Authorise Python CVE tooling install (pip-audit) and re-run; then production-target review (TLS/proxy/Postgres) as a separate deployment programme.
