# OpportunityAI Main — Security Audit Preflight Handoff & Prioritised Findings (2026-12-13)

**Status: PREFLIGHT COMPLETE — READ-ONLY. No remediation begun, no code/config/database/Git changes made, no deployment. Written for owner approval before any execution phase.**
**Inputs reconciled:** `docs/OPPORTUNITYAI_MASTER_COMPLETION_REPORT.md` (R2–R9 closure), `docs/MAIN_SECURITY_FINAL_COMPLETION_REPORT.md` (Batch 19 closure, 2026-12-10), `docs/MAIN_SECURITY_AUDIT_REPORT.md` (original audit, 2026-12-08), `docs/MAIN_SECURITY_REMEDIATION_PLAN.md`. Main/Pilot separation preserved throughout (Pilot received only unauthenticated GET health checks; its database was never opened).

## 1. Method & integrity statement
- Read-only techniques only: document reconciliation, `git status/log/ls-files` (read), live DB opened exclusively with `mode=ro`, settings/metadata inspection with secrets redacted (presence/entropy-class only), code symbol greps, prod-config validator execution, live HTTP GET/header probes, fresh online OSV (PyPI lockfile) + `npm audit` queries, `pip check`.
- Authenticated probes used only successful logins + GETs (day payload, checkpoint exam GET). No POST mutations were sent (no hint unlocks, answers, submissions, chats, or approvals exercised).
- **Proof of zero DB modification: live DB SHA-256 before and after preflight = `762dbbf7d68c1b547932617aca9f92434d9ea195497672d48d7bb7f02a0e2747`** (unchanged from Master Completion final state).
- The full pytest suite was **not** re-run in preflight (that is execution-phase S1 work); Dec 10 verdicts below are marked as *re-verified this round* vs *inherited (unchanged code)* accordingly.

## 2. Current application state snapshot (2026-12-13)
- **Git:** branch `integration/phase1-phase2-mastery` @ `af316cf7` ("Complete parallel /api/agents control plane…", 2026-12-11) on top of `8070d1e7` (2026-12-10, local multi-agent assistant). The Dec 10 security fixes are **committed in HEAD** (no security-remediation files appear in the dirty set); 90 dirty entries remain (Phase 1/R-programme code + docs). *Audit target = working tree, not HEAD alone.*
- **Database:** 100,311,040 bytes, SHA `762dbbf7…2747`, `integrity_check=ok`, Alembic `026_agent_system` (code head `026` present in `alembic/versions/` — Dec 10's `025` head was superseded by the Dec 10–11 agent commits).
- **Users (124):** student 71 active · hr 20 · hr_pending 6 · college_admin 3 · **head_admin 24 = 22 deactivated test accounts (all `user_token_states.token_version=2`) + UID 5 (`admin@opportunityai.com`, active, 88 audit_logs) + UID 11 (`admin@opportunity.ai`, active, 18 audit_logs, 45 notifications each)** — SEC-015 sprawl posture unchanged since Dec 10 except UID 5 activity grew (78→88 logs). `revoked_tokens` = 12 rows (was 0 on Dec 10; revocation lifecycle demonstrably exercised since). `project_credentials` = 18 rows, all legacy `key_id='k1'`. All password hashes `$2b$`.
- **Environment (dev, redacted):** `ENVIRONMENT=development`, `AI_MOCK_MODE=True`, `ALLOW_UNSAFE_HOST_EXECUTION=False`, `ALLOW_DRAFT_QUESTIONS=False`, `ALLOW_DRAFT_CONTENT=False`. `SECRET_KEY` is still the known dev fallback (47 chars — deployment gate, SEC-009); `CREDENTIAL_SIGNING_KEY` is set, distinct from `SECRET_KEY`, ID `k2026_cred_v2`, legacy key unset (matches Dec 10); `CHALLENGE_SIGNING_KEY` unset (derived subkey warning). `ALLOWED_ORIGINS` = loopback dev values only; `ALLOWED_APP_ORIGINS`/`NEXT_PUBLIC_API_URL` unset for validator; `TRUST_PROXY_HEADERS=False`. Throttle DB present at `backend/.runtime/auth_throttle.db` (distinct from main DB, outside `%TEMP%`).
- **Config validator:** `validate_production_config.py` exits `1` with `secrets_redacted=true` as designed for dev — **but** it also false-fails database readiness expecting hardcoded alembic `025_auth_token_revocation` while DB/code head is `026_agent_system` (new tooling defect N-05).
- **Services:** Main `:8000`/`:3000` healthy; Pilot `:8001`/`:3001` healthy and untouched. Live headers verified: backend CSP `default-src 'none'` on API, frontend CSP present, `X-Frame-Options: DENY`, `nosniff`, `Permissions-Policy` on both; HSTS absent locally (expected without TLS — SEC-009 deploy gate).
- **Dependencies (fresh this round):** `pip check` clean; **OSV online: 51 lockfile packages, 0 vulns**; **npm online audit: 0 vulns (155 deps)**; `next@16.5.1` pinned, `postcss@^8.4.47`.

## 3. Reconciliation of SEC-001…SEC-016 (Dec 10 verdict → Dec 13 preflight)
Statuses: **Holds** = control re-verified present now; **Inherited** = code unchanged since closure (committed, not dirty) so Dec 10 dynamic evidence stands, with re-test scheduled in S1; **External** = unchanged external/approval gate.

| Finding | Dec 10 | Dec 13 preflight verdict |
|---|---|---|
| SEC-001 Talent RBAC | RESOLVED | **Holds** — `require_hr` present ×7 in `talent.py`; file committed/unchanged |
| SEC-002 CUI forgery | RESOLVED | **Holds** — `403` evidence-rejection present in `understanding.py`; 36 legacy rows still preserved by design |
| SEC-003 Project review collusion | RESOLVED | **Inherited** — unchanged/committed; S1 re-runs focused negative tests |
| SEC-004 Recruitment IDOR/`college_code` | RESOLVED | **Holds** — `college_code` now absent from `app/api/recruitment.py` (0 grep hits) |
| SEC-005 Adaptive IDOR | RESOLVED | **Inherited** — unchanged/committed; S1 re-test |
| SEC-006 Competency IDOR | RESOLVED | **Inherited** — unchanged/committed; S1 re-test |
| SEC-007 Idea-board cross-college | RESOLVED | **Inherited** — unchanged/committed; S1 re-test |
| SEC-008 Runner stub/Docker | PARTIALLY_RESOLVED | **External (unchanged)** — hardened harnesses present (`_JS_HARNESS_SCRIPT`, fail-closed); no Docker host re-probed this round (Dec 10 full probe: none installed); 24 templates/72 milestones still fail-closed pending approved contracts |
| SEC-009 Secrets/JWT revocation | PARTIALLY_RESOLVED | **External (unchanged)** — revocation fully operational (token states/revoked jtis); dev `SECRET_KEY` fallback + unset `CHALLENGE_SIGNING_KEY` + loopback origins remain deploy gates; **validator stale-025 defect added (N-05)** |
| SEC-010 XSS/`Function()` | RESOLVED | **Holds** — `sanitizeExternalUrl` wired in hr-approvals/hr-requests/ideas/recruitment pages; `dangerouslySetInnerHTML` = 0 in `frontend/src`; `Function(` gone from CodePlayground |
| SEC-011 JS safety bypass | RESOLVED | **Inherited** — validator restructured (`_validate_javascript_safety`); S1 re-runs batch5 tests |
| SEC-012 CSV injection | RESOLVED | **Holds** — `csv_utils.write_sanitized_csv` wired into both college exports |
| SEC-013 Headers/CORS/guards | RESOLVED | **Holds with residual → recommend PARTIALLY_RESOLVED**: CSP/XFO/nosniff/Permissions-Policy + `middleware.ts` live-verified; **JWT still stored in localStorage/sessionStorage (`frontend/src/lib/auth.ts`) — HttpOnly-cookie migration (Remediation Plan Batch 4) not done.** Owner decision required (accept residual with CSP, or schedule migration) |
| SEC-014 Throttle/error leaks | RESOLVED | **Holds** — persistent throttle DB file present/distinct; `get_user_token_version` enforced in `deps.py` (tv claim in `auth_service.py`) |
| SEC-015 Admin sprawl/keys/mounts | PARTIALLY_RESOLVED | **External (unchanged, refreshed evidence)** — 22 deactivated + UID5/UID11 active as above; duplicate mounts verified still present (`main.py:169-184`, hidden+deprecated); all 18 credentials still `k1`; rotation tool exists (dry-run only on Dec 10) |
| SEC-016 Hygiene/deps | RESOLVED | **Holds** — `.venv` absent; only `.env.example` tracked (no `.db`/key/.env tracked); fresh OSV + npm online audits = 0 vulns |

**Net reconciliation:** 0 regressions confirmed; 11 inherited/holds clean; SEC-013 downgrade recommended for the token-storage residual only; SEC-008/009/015 external gates exactly as Dec 10 left them. Nothing in R1–R9 development reopened a closed finding (R-programme DB writes were content-only: concepts/QC/hints/exams; no auth/account/schema changes beyond the Dec 10–11 agent commits).

## 4. New / post-audit surfaces — prioritised findings (preliminary evidence; execution = S1)
> None of N-01/N-02 is a *confirmed* vulnerability; both are unaudited-at-closure surfaces with positive preliminary signals. They are P1 because of what they *can* do if authz is wrong.

- **N-01 (P1-verify) `/api/agents` control plane** (added 2026-12-10/11, after the Dec 8 audit; 10 paths: catalog, chat, conversations CRUD, executions, health, knowledge/reindex, approvals/{id}/confirm|cancel). Preliminary: unauthenticated GETs → `401` (verified live ×3); `_require_agent_role` restricts to students/college_admins/head_admins (HR excluded) with per-user chat rate limiting. **Unverified:** per-action authorization (can any student confirm approvals, trigger reindex, read others' conversations/executions? tool-execution consent semantics). S1 must run isolated negative-role tests against a clone DB.
- **N-02 (P1-verify) R-programme learning endpoints.** Preliminary positives (live GETs): student day payload QC objects expose only `id/concept_id/question/options/order_index` (**no correct index/explanation**); `reference_solution` present-but-`null` pre-submit; unauthenticated day GET → `401`; milestone exam GET by non-owner → session-code `400` (no leak). **Unverified in S1:** cross-user hint unlock (`POST /tasks/{id}/hints/{level}`, `get_current_user` + service `user_id` scoping), QC answer submission ownership/published-gating, exam submit ownership — run clone-based negatives; do not exercise on live.
- **N-03 (Confirmed, Low–Medium integrity) D11 enrolment surface.** Unauthenticated `GET /domains` still returns ID 11 `ACTIVE, is_enrollable=true` (re-verified this round) although registry/onboarding is 1–10. Fix aligned with R7 (hide at API layer and/or seeder+spec change) — product decision, listed in §6.
- **N-04 (P2) Backup/clone custody.** `backend/.runtime/` holds 25 DB files / ~1.7 GB (pre-batch backups + clones incl. password hashes), gitignored but unencrypted at rest in the workspace. Deployment gate: custody/encryption/retention + restore-drill decision (Master handoff item 3).
- **N-05 (P3 tooling) Validator stale revision.** `validate_production_config.py:164` hardcodes expected alembic `025_auth_token_revocation`; DB/code head is `026_agent_system`, so the prod gate will false-fail even when correctly configured. One-line expectation fix + test in S2.
- **N-06 (P2 governance) Uncommitted surface.** 90 dirty entries: running code ≠ HEAD for Phase 1 files (`plan_service`, `template_generator`, `domain_registry`, …). Security audit must target the working tree; committing/stabilising the tree is a pre-deployment prerequisite (separate approval — no Git operations in this phase without it).
- **N-07 (P3, deploy-time) Frontend CSP** contains `'unsafe-inline'` (Next.js-typical) and baked `connect-src http://localhost:8000`; resolves with SEC-009 production env/TLS provisioning, noted for the deployment checklist, not a local defect.

## 5. External prerequisites carried over (unchanged, owner/infra actions)
1. **SEC-008:** provision Docker host (`python:3.11-slim`, `node:20-alpine`, `eclipse-temurin:21-jdk-alpine`), supply approved test contracts for the 24 project templates (72 milestones stay fail-closed until then), run `verify_sec008_docker_smoke.py`.
2. **SEC-009:** on the production host only — inject distinct high-entropy `SECRET_KEY`, `CREDENTIAL_SIGNING_KEY`, explicit `CHALLENGE_SIGNING_KEY`; `ENVIRONMENT=production` (+ frontend `NODE_ENV=production`, `ALLOW_UNSAFE_HOST_EXECUTION=false`, `ALLOW_DRAFT_*=false` already false locally); strict HTTPS `ALLOWED_ORIGINS`/`ALLOWED_APP_ORIGINS`/`NEXT_PUBLIC_API_URL`; TLS 1.2+ ingress with correct proxy headers/`TRUSTED_PROXY_IPS`; pass `validate_production_config.py` (exit 0) — see `docs/MAIN_SECURITY_PRODUCTION_DEPLOYMENT_GUIDE.md`.
3. **SEC-015:** decide UID 11 disposition; execute `rotate_admin_password.py --execute` for UID 5 out-of-band before cutover; retire hidden `/api/recruitment` + `/api/admin/pilot` mounts only after ingress-log non-usage confirmation.

## 6. Proposed execution phase (for approval — NOT begun)
- **S1 — Read-only re-audit execution:** re-run security suites (`tests/test_security*.py` ×15 files incl. `test_security_final_audit_complete.py`, frontend `sec010/sec013` tests, then full backend suite); refresh endpoint authorization matrix to the current 252-path OpenAPI (incl. N-01/N-02 negative tests on an isolated clone DB with synthetic users); re-probe Docker availability; live header/CORS/redirect probes. Deliverable: confirmed-findings addendum. *No code/DB changes expected in S1.*
- **S2 — Remediation (only for S1-confirmed issues), clone-first per batch** with verified backups and before/after hashes, following the R-programme safeguards. Predicted candidates: N-05 validator fix; N-01/N-02 fixes if negatives fail; N-03 D11 hide if approved. Each batch stops on unexpected diffs.
- **Explicitly out of scope:** production deployment, TLS/secret provisioning on any host, Pilot changes, Git commits/pushes, destructive account/data actions (UID rotations/deactivations, alias retirement) without the specific owner decisions below.

## 7. Owner decisions requested before execution
1. **Approve S1 execution** (read-only re-audit incl. clone-based negative tests for `/api/agents` and the new curriculum endpoints).
2. **SEC-013 residual:** accept localStorage/sessionStorage JWT storage (documented risk, CSP-compensated) or approve scheduling the HttpOnly-cookie migration in S2?
3. **D11 (N-03/R7):** include the API-layer hide now, or leave for the R7 product decision?
4. **SEC-015:** disposition of UID 11; timing of UID 5 out-of-band rotation; confirm ingress-log review process before any alias retirement.
5. **SEC-008:** provision a Docker host + template contracts, or formally accept fail-closed project milestones for the next release?
6. **Backup custody (N-04):** retention/encryption/location policy for `.runtime/*.db` backups and clones before any deployment.
7. **Tree hygiene (N-06):** approve a stabilisation/commit pass of the 90 dirty entries (separate Git approval) so the deployed artefact equals the audited tree?

*End of preflight handoff. Awaiting approval — no remediation has begun.*
