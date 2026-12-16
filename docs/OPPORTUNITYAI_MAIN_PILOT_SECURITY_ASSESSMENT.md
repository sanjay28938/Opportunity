# OpportunityAI — Main + Pilot Consolidated Security Assessment (2026-12-13)

**Scope of this document:** consolidation of two independent read-only audits (`MAIN_*` and `PILOT_*` report sets, Dec-13). No remediation was performed in either application. Main and Pilot were audited in separate phases and never tested against each other's data, accounts, or databases.

## 1. Verified live mapping (re-checked at close of audit)

| Process (live PID) | Repo path in command line | Port | Bind | Backend DB (live) |
|---|---|---|---|---|
| `D:\Opportunity\backend\venv\Scripts\python.exe -m uvicorn app.main:app` | Main | 8000 | `127.0.0.1` | `backend/opportunity.db` (100,311,040 B, Alembic `026_agent_system`) |
| `D:\Opportunity-Pilot\backend\.venv\Scripts\python.exe -m uvicorn app.main:app --no-access-log` | Pilot | 8001 | `127.0.0.1` | `backend/pilot_live.db` (8,290,304 B, **no** `alembic_version`) |
| Node `D:\Opportunity\frontend\node_modules\next\...start-server.js` | Main frontend | 3000 | `::` all interfaces (dev server) | — (API base `http://localhost:8000`) |
| Node `D:\Opportunity-Pilot\frontend\...\next start -p 3001 -H 127.0.0.1` | Pilot frontend | 3001 | `127.0.0.1` (explicit `-H` on running process) | — (API base `http://localhost:8001`) |

All four responded HTTP 200 at audit close (`/health` backends, `/login` frontends). DB SHA-256 at close, unchanged from baseline: Main `762dbbf7…2747`, Pilot `09a76cdc…810c`.

## 2. Severity totals (both apps, Dec-13 registers)

| App | Critical | High | Medium | Low | Informational | Total | Headline |
|---|---|---|---|---|---|---|---|
| Main (M-SEC-01…20) | 0 | 1 | 5 | 11 | 3 | 20 | Live signing keys equal source-code dev defaults (M-SEC-01) |
| Pilot (P-SEC-01…25) | 1 | 4 | 12 | 7 | 1 | 25 | `next 14.2.35` critical supply chain (P-SEC-13); HR/talent BOLA (P-SEC-01/02) |
| **Combined** | **1** | **5** | **17** | **18** | **4** | **45** | — |

## 3. Cross-app isolation verdict

**Isolation holds at runtime; it is weakened at the trust-config layer.**

- **Databases:** each backend opens only its own SQLite file. Pilot's 0-byte `backend/opportunity.db` decoy is not the live DB (`DATABASE_URL` → `pilot_live.db`; `config.py:100-104` even rewrites a literal `sqlite:///opportunity.db` default to the decoy's absolute path only if that default is ever used — worth removing, but not live). Main never references Pilot paths in shipped code except a **defensive deny-pattern** in `backend/app/agents/safety.py:18` (regex blocking `pilot_live.db|D:\Opportunity-Pilot` from agent tools — isolation-positive). Pilot shipped code contains no Main path references (grep-verified).
- **Signing keys:** Main and Pilot effective `SECRET_KEY`s are distinct (boolean-verified, values never printed), lengths 47 vs 49. Pilot's three keys are distinct from each other and from source defaults; **Main's effective `SECRET_KEY` and `CREDENTIAL_SIGNING_KEY` both equal their hardcoded source defaults** (M-SEC-01) — Pilot cannot forge Main tokens with its keys, but anyone with Main source can.
- **Token contracts differ:** Main requires `sub/exp/iat/jti/tv` with revocation table; Pilot issues `sub/exp/iat/ver` with no jti. Cross-app token replay fails signature verification before claim checks in both directions (keys differ) — defense confirmed by construction, **not** by live replay test (would require minted forged tokens; left NOT VERIFIED per read-only rules).
- **CORS (the weak seam):** both apps trust each other's origins in development. Pilot `cors_origins` **always** appends `:3000` (Main) with no production branch (P-SEC-06). Main's non-prod property always appends `:3001/:3002` (Pilot) regardless of env (M-SEC-17); Main production mode correctly excludes loopback. Net effect today: any local app on the sibling ports receives credentialed CORS — tokens still required, but the browser trust boundary between the apps is porous by design in dev mode, and Pilot's has no prod off-ramp.
- **Browser side:** Main has an HttpOnly session-cookie BFF + verifying middleware (cookie name `opportunity_ai_session`); Pilot has **no** middleware and **no** BFF route — no cookie-name collision surface, but also no server-side page gating (P-SEC-15). Both persist Bearer JWTs in `localStorage` (M-SEC-08 / P-SEC-14).
- **Scripts/venvs:** fully separate (`venv` vs `.venv`, own start/stop scripts, own ports/PIDs). Main's root `start_pilot_mode.ps1` is misnamed but self-scoped to Main :8000/:3000 + Main venv (hash differs from Pilot's script) — a naming hazard, not cross-talk. Pilot's running frontend carries explicit `-H 127.0.0.1`; its script text does not pin `-H` (P-SEC-24).
- **Frontend API URLs (live):** Main → `localhost:8000`, Pilot → `localhost:8001` (Pilot fallback fixed to :8001 in Unslop PL-1; both still http-fallback when env unset — M-SEC-13 / P-SEC-18).

## 4. Shared strengths (evidenced in both apps)

bcrypt everywhere (Main 124/124, Pilot 17/17) · pinned HS256 (no alg confusion) · `token_version` revocation concept · forced-password-change gates · parameterised ORM (no SQL-concatenation execution found) · fail-closed Docker code execution with `--network none --cap-drop=ALL` (host fallback flag-off live in both) · zero `dangerouslySetInnerHTML` and sanitised markdown in both frontends · student signup consent enforced in both · no real secrets in frontend source (grep) · `.env` files untracked/ignored (Main) / never versioned (Pilot, no VCS) · existing security suites pass on in-memory DBs (Main 246 + 33; Pilot 77 + 12 node).

## 5. Shared weaknesses (themes, both apps)

1. **Browser token storage** — `localStorage` persistence of 24 h Bearer tokens (M-SEC-08/19, P-SEC-14/04).
2. **Unauthenticated API docs** — `/docs,/redoc,/openapi.json` 200 on both (M-SEC-04, P-SEC-06).
3. **Dev-default trust config** — `ENVIRONMENT=development` effective in both; CORS auto-trust of sibling ports (above).
4. **Error leakage** — `detail=str(exc)` (Main agents-only, 5 sites, M-SEC-07; Pilot widespread, 52 sites, P-SEC-07).
5. **PII in logs** — emails in backend logs (Main ~19 sites, M-SEC-15), names/IDs in Pilot consoles (P-SEC-21).
6. **No security tooling floor** — no Bandit/Semgrep/pip-audit/OSV/Gitleaks/ZAP/Playwright in either environment; **Python CVE status NOT TESTED in both apps** (inventory only). No CI anywhere; no Dockerfile in either repo.
7. **Plaintext DB copies at rest** — Main `backend/backups` ≈3.5 GB; Pilot `scratch/` ≈132 MB (~18 clones) + `backend/backups` ≈62 MB (9 DBs). Contents of Pilot clones deliberately not opened.
8. **Audit-log thinness/mutability** — Main 149 rows but app-writable table; Pilot only 27 rows with student/pilot/recruitment actions largely unaudited (P-SEC-08).

## 6. App-specific critical contrasts

| Dimension | Main | Pilot | Assessment |
|---|---|---|---|
| Secrets at rest | **Live keys = public source defaults (M-SEC-01, High)** | Live keys distinct ≥32, ≠ defaults (passed) | Pilot better today; Main prod validator exists but inert in dev mode |
| Framework CVE | Next 16.5.1, `npm audit` **0** | Next 14.2.35, **26 advisories incl. Windows RCE (P-SEC-13, Critical)** | Pilot requires major-upgrade programme |
| Learning-evidence trust | Client-trusted completion/self-check/tier (M-SEC-03, Medium) | Server-graded quick-check + ≥80 gate (passed) | Pilot's newer journey is the stronger model — Main's MF-4 lineage is older |
| Recruitment/talent authz | Ownership checks spot-verified in services (passed); residual = pending-HR scope (M-SEC-06) + seat claim (M-SEC-02) | **No per-object HR ownership (P-SEC-01/02, High)** | Same feature area, opposite generations of hardening |
| Revocation granularity | Per-token `jti` denylist + `tv` (strong; residual is storage/TTL) | Version-bump only, no jti (P-SEC-04) | Main ahead |
| Frontend page gating | Middleware verifies cookie vs `/auth/me` every request (gaps M-SEC-10) | Client-only guards, tamperable role JSON (P-SEC-15) | Main ahead |
| Headers/CSP | Present both layers (weakened by `unsafe-inline`, M-SEC-11) | **Absent entirely** (P-SEC-16) | Main ahead |
| Execution integrity | Project runner fail-closed, no false success (passed) | Code runner passed; **project runner fabricates passes, dormant** (P-SEC-09) | Main ahead; Pilot trap is flag-gated |
| Privacy deletion | Typed-confirm `DELETE /auth/me` exists (passed; text mismatch M-SEC-16) | **Promised in policy, stub in UI (P-SEC-17, High)** | Main ahead |
| Repo hygiene | Git repo; 137 dirty entries at audit close (64 modified/73 untracked incl. 6 new audit reports in Main docs) | **No git at all**; junk files, triple build dirs, decoy DB (P-SEC-23) | Main ahead; Pilot step-zero = VCS init |

## 7. Production readiness

**Both applications: NOT PRODUCTION-READY.** Localhost-only pilot/dev operation is coherent in both cases (loopback backends; Pilot frontend loopback; Main frontend dev server on all interfaces is the exception, M-SEC-18).

- **Main blockers:** M-SEC-01 secret removal/rotation + fail-fast in all modes; M-SEC-04/11/13 prod exposure & transport; M-SEC-08/19 session redesign; deployment programme (TLS proxy, managed PostgreSQL per README) not yet existent.
- **Pilot blockers:** P-SEC-13 Next upgrade programme; P-SEC-01/02 ownership; P-SEC-16 headers; P-SEC-06 prod gates; P-SEC-17 deletion decision; VCS init prerequisite to everything.

## 8. Consolidated NOT TESTED / NOT VERIFIED (explicit, both apps)

Live two-account BOLA/IDOR pairs (all such findings are code-read + in-memory-suite backed) · cross-app forged-token replay · Docker-present execution/escape/load behaviour (no Docker CLI on host) · Python dependency CVEs (no pip-audit/OSV/Safety installed) · SAST beyond grep sweeps (no Bandit/Semgrep/Ruff) · secret-history scanning (no Gitleaks/detect-secrets) · browser click-through of authenticated flows (headers/probes + harnessed suites used instead; no demo passwords documented for Pilot) · Pilot scratch-clone DB contents and carried Dec-11 items PSEC-009/010/017/020/022/024 (see Pilot register Appendix A) · deployed TLS/proxy `x-forwarded-*` trust · CSV formula injection (both apps).

## 9. Remediation priority order (summary — detail in app roadmaps)

1. **Pilot step zero:** initialise Git + external backup (P-SEC-23) — prerequisite for any safe Pilot change.
2. **Main P0:** remove dev secret defaults + rotation window (M-SEC-01); narrow CORS (M-SEC-17); HTTPS-URL build gate (M-SEC-13).
3. **Pilot P0:** Next 14→16 upgrade programme (P-SEC-13); recruitment/talent ownership (P-SEC-01/02) verified on clones.
4. **Both P1:** browser session redesign (storage/TTL/revocation — shared pattern, separate implementations); docs/headers prod gates.
5. **Decisions needed from owner:** Main completion semantics (M-SEC-03) and pending-HR disposition (M-SEC-06); Pilot deletion-flow-vs-policy-text (P-SEC-17), fabricated-runner fate (P-SEC-09), FK-657 rating/repair (PSEC-030 carried), scratch-clone purge/encryption; legal review of both privacy pages.
6. **Assurance floor (both):** install pip-audit (+secret scan), pin Python lockfiles (Pilot has none), CI gates — before any "CVE-clean" claim is made anywhere.

## 10. Report inventory (10 deliverables)

Main (`D:\Opportunity\docs\`): `MAIN_COMPLETE_SECURITY_AUDIT_REPORT.md`, `MAIN_SECURITY_FINDINGS_REGISTER.md`, `MAIN_SECURITY_TEST_COVERAGE_MATRIX.md`, `MAIN_SECURITY_REMEDIATION_ROADMAP.md`. Pilot (`D:\Opportunity-Pilot\docs\`): `PILOT_COMPLETE_SECURITY_AUDIT_REPORT.md`, `PILOT_SECURITY_FINDINGS_REGISTER.md` (supersedes Dec-11 PSEC register — prior version preserved as `PILOT_SECURITY_FINDINGS_REGISTER_2026-12-11_SUPERSEDED.md`, reconciled in Appendix A), `PILOT_SECURITY_TEST_COVERAGE_MATRIX.md`, `PILOT_SECURITY_REMEDIATION_ROADMAP.md`. Consolidated (this folder): `OPPORTUNITYAI_MAIN_PILOT_SECURITY_ASSESSMENT.md`, `OPPORTUNITYAI_SECURITY_AUDIT_HANDOFF.md`.
