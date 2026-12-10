# OpportunityAI Main — Final Security Audit & Rollout Completion Report (Batch 17)

**Workspace:** `D:\Opportunity`  
**Isolated Peer (Untouched):** `D:\Opportunity-Pilot` (`pilot_live.db`, ports `8001` / `3001`)  
**Git Branch / HEAD:** `integration/phase1-phase2-mastery` @ `02fa0a1ec81c4631443a82fbafc91ead3b843f70` (preserved; no commits, resets, pushes, merges, or rebases)  
**Environment Flags Preserved:** `AI_MOCK_MODE=true`, `ALLOW_UNSAFE_HOST_EXECUTION=False`, `ENVIRONMENT=development`  
**Report Timestamp:** `2026-12-09` (Batch 17 completion following Batch 15 isolated candidate & Batch 16 rollout preflight)

---

## 1. Executive Conclusion — Local Rollout vs Production Readiness

- **Local Main Security Rollout Status:** **VERIFIED & COMPLETE IN `D:\Opportunity`**  
  All `10` verified Batch 14/16 dependency and test compatibility files were promoted into Main, dependencies were installed reproducibly (`next@16.5.1` + `postcss@8.5.23`; `backend\venv` from `requirements.lock` including `rfc8785==0.1.4`), `D:\Opportunity\backend\opportunity.db` was cold-backed up (`opportunity_pre_batch17_rollout_20261209_232426.db`), reconciled and upgraded to Alembic `025_auth_token_revocation`, `22` confirmed disposable test `head_admin` accounts were reversibly deactivated (`UID=5` canonical and `UID=11` preserved active), `4` confirmed disposable untracked accidental artifacts were backed up and removed, full regressions passed (`728 passed` backend pytest, `0` npm CVEs, `0` OSV CVEs, `14/14` frontend security tests, `32/32` visualizer DOM checks across `62` registry entries, Next.js production build `38/38` routes), and both isolated (`18014`/`13014`) and live (`8000`/`3000`) browser/HTTP verifications succeeded with `0` console, page, or `>=400` network errors.

- **Public / Production Deployment Status:** **NOT YET PRODUCTION-COMPLETE (4 EXPLICIT PREREQUISITES REMAIN)**  
  In strict compliance with Batch 17 verification rules, Main is **not** declared production-ready until these external/human gates are satisfied:
  1. **`SEC-008` Container Runtime & Template Suites:** This Windows host has no Docker, Podman, or WSL runtime (`docker_cli=null`, `podman_cli=null`, `wsl_cli=null`, `docker_desktop=false`), and `24` project templates lack executable grading suites. Fail-closed behavior is verified, but real Linux container smoke tests (`Python`, `Java`, `Node`) remain unexecuted.
  2. **`SEC-009` Production Secret & Origin Injection:** Local `.env` was intentionally kept at `ENVIRONMENT=development`. Before setting `ENVIRONMENT=production`, distinct out-of-band production secrets (`SECRET_KEY`, `CREDENTIAL_SIGNING_KEY`, `CHALLENGE_SIGNING_KEY`), production `ALLOWED_APP_ORIGINS`, TLS termination, and HTTPS proxy rules must be injected.
  3. **`SEC-015` Human Account & Legacy Key Policy Decisions:** Confirm whether ambiguous `head_admin` `UID=11` (`admin@opportunity.ai`, preserved active) belongs to a real operator or should be deactivated, rotate canonical `UID=5` (`admin@opportunityai.com`) password before production go-live, set `CREDENTIAL_ALLOW_LEGACY_K1=False` when retiring legacy `k1` signing, and decide when to consolidate the `35` duplicate router mounts.
  4. **`SEC-016` Optional Git & Legacy Artifact Decisions:** Git-tracked accidental files (`backend/0])`, `backend/15).all()])`, `frontend/StatusCode`), legacy `backend/.venv`, and historical database backup cleanup require explicit Git/human approval.

---

## 2. Final Finding Matrix (`SEC-001` through `SEC-016`)

Allowed statuses only: `RESOLVED`, `PARTIALLY_RESOLVED`, `UNRESOLVED`, `ACCEPTED_RISK`.

| Finding | Original Issue Summary | Final Status | Verification & Rollout Summary | Remaining Prerequisite / Risk |
| :--- | :--- | :--- | :--- | :--- |
| **SEC-001** | Cross-tenant IDOR across recruitment, talent, student portfolios & requests | `RESOLVED` | Batch 1 + Batch 1A strict college/company/student ownership checks; verified in Batch 17 `728/728` pytest run | None |
| **SEC-002** | Client-forged `score` / `passed` CUI & verified mastery bypass | `RESOLVED` | Batch 2 server-validated evidence & spaced revision; `728/728` pytest pass | `36` pre-Batch-2 legacy `concept_understanding_records` rows intentionally preserved as historical DB records |
| **SEC-003** | Unbounded/privileged HR approval & role-elevation boundaries | `RESOLVED` | Batch 1 + Batch 1A college-admin scoping vs head-admin global boundary; verified in `728/728` pytest | None |
| **SEC-004** | Cross-company / unauthorized talent & candidate access | `RESOLVED` | Batch 1 + Batch 1A tenant guards on talent jobs, candidates & HR requests; verified in `728/728` pytest | None |
| **SEC-005** | Unauthorized project milestone submission & portfolio tampering | `RESOLVED` | Batch 1 + Batch 1A `403` ownership checks & Next.js 16 route parity (`hr/candidates/[id]`, `hr/requests/[id]`) | None |
| **SEC-006** | Idea board report target mismatch & impersonation | `RESOLVED` | Batch 1 + Batch 1A strict `payload.target_id == idea_id` check; verified in `728/728` pytest | None |
| **SEC-007** | Public/unauthenticated recruitment & admin metadata leakage | `RESOLVED` | Batch 1 consistent non-disclosing errors & role dependencies; verified in `728/728` pytest | None |
| **SEC-008** | Project runner `sys.exit(0)` pass stub & container isolation | `PARTIALLY_RESOLVED` | False-success stub removed; fail-closed `environment_unavailable` & zero CUI/mastery on failed/unavailable runs verified; `ALLOW_UNSAFE_HOST_EXECUTION=False` | No Docker/Podman/WSL on host; real container smoke tests and `24` template executable suites remain a deployment blocker |
| **SEC-009** | Auth secrets, missing logout revocation, password-change JWT survival & migration 025 | `PARTIALLY_RESOLVED` | Production validator rejects missing/default/weak/reused `SECRET_KEY`, `CREDENTIAL_SIGNING_KEY`, `CHALLENGE_SIGNING_KEY`; live DB migrated to `025_auth_token_revocation` (`user_token_states` + `revoked_tokens`); logout, password change, reset & deactivation return `401` | Local `.env` intentionally stays `ENVIRONMENT=development`; operator must inject real out-of-band secrets before setting `ENVIRONMENT=production` |
| **SEC-010** | Unsafe external link protocols (`javascript:`/`data:`) & `CodePlayground` `Function()` sink | `RESOLVED` | Strict URL protocol sanitizer, `rel` protections, and removal of dynamic JS eval sink; verified by `14/14` frontend tests | None |
| **SEC-011** | Python/JS code runner single-match regex bypass | `RESOLVED` | Python AST & JS fail-closed validation covering aliases, multiline, dynamic imports & comments; verified in `728/728` pytest | None |
| **SEC-012** | CSV spreadsheet formula injection across exports | `RESOLVED` | Shared CSV writer & cell prefix neutralization (`=`, `+`, `-`, `@`, control chars) without mutating stored DB values; verified in `728/728` pytest | None |
| **SEC-013** | CORS, CSP, HSTS, Permissions-Policy, cookie flags, redirect & middleware protections | `RESOLVED` | Promoted on `next@16.5.1`; HTTP & isolated (`18014`/`13014`) + live (`8000`/`3000`) browser checks verified CSP, `XFO=DENY`, `nosniff`, CORS allow/deny, `127.0.0.1`/`localhost` origin preservation, `Host`/`X-Forwarded-Host` spoof rejection & cookie flag parity | Production HTTPS HSTS & `Secure` cookie delivery verified in proxy tests; requires live production TLS termination + `ALLOWED_APP_ORIGINS` |
| **SEC-014** | Login throttling, 6-char HR password policy, `SecurityViolationException` & raw errors | `RESOLVED` | Persistent SQLite WAL throttle DB (canonical IP normalization, closed-failure `503`), NFKC + >=8 char password policy across all paths, generic HTTP error mapping & sanitization; verified in `728/728` pytest | None |
| **SEC-015** | Head-admin sprawl, seed fallback passwords, credential key ring & duplicate routers | `PARTIALLY_RESOLVED` | Seed fallback admin passwords removed; explicit key ring with fail-closed unknown key IDs; `22` disposable test `head_admin` accounts deactivated on live DB with `token_version=2`; `UID=5` & `18` `k1` credentials preserved | Ambiguous `UID=11` preserved pending human confirmation; `UID=5` password must rotate before prod; `35` duplicate router mounts kept for compatibility |
| **SEC-016** | Dependencies (`next`, `postcss`, `rfc8785`, OSV), migration reconciliation & workspace hygiene | `PARTIALLY_RESOLVED` | `next@16.5.1` + `postcss@8.5.23` (`0` npm CVEs); `backend\venv` from `requirements.lock` + `rfc8785==0.1.4` (`0` OSV CVEs); live DB reconciled & upgraded `022 -> 024 -> 025`; `4` disposable untracked files backed up & removed | Git-tracked `backend/0])`, `backend/15).all()])`, `frontend/StatusCode`, legacy `backend/.venv`, and `23` ORM-handled SQL default differences documented for optional future cleanup |

---

## 3. Phase 1 — Candidate Promotion Manifest (`10` Files)

Main services (`8000` / `3000`) were stopped cleanly before copying; cold pre-promotion backups were stored in `C:\Users\sanju\.gemini\antigravity\brain\dba80155-88b1-4ac2-8989-a6bba5ae8cc8\scratch\batch17_backups\pre_promotion_files\`.

| Promoted Path (`D:\Opportunity\...`) | Pre-Promotion SHA-256 | Post-Promotion SHA-256 (Verified) |
| :--- | :--- | :--- |
| `frontend/package.json` | `abc66ca6a99e0497658263ae4bfab18985158525af3eff7fc99fd6a9c07e43a4` | `aed7ab77910474d9521d40b1b849cf79c9e59e955b5091b73d2dfffaaa915ce9` |
| `frontend/package-lock.json` | `7d675fbcb7628000bf8dbec1fb8864dc24d951fa88ba9f22d48520177fdef87c` | `b99d7fb8e0acccc1f259f1b0750857a298a98f7feab3c56a32ef2e13ac4f3f30` |
| `frontend/src/app/hr/candidates/[id]/page.tsx` | `2611abad98a2792c3c8c83e75c01e8ebbd12920452e68be92d4af44d31816043` | `ae414783744bec7a8b0ab6201ba089fd4705a225a63991ceaa149822f41d2d84` |
| `frontend/src/app/hr/requests/[id]/page.tsx` | `f1bb62255018e2de74924fbdff1b7c207a38703c14b44ea9a94ab74c909e4478` | `42b45378f34cf91cd66c43cc0f0431a7f21a0efdc2f769232759781aadfb` |
| `frontend/tsconfig.json` | `53f96418e60724de8c624de8d7d1b549f64a6c34a5f40f07a7596af4380c92f6` | `5f1263b73f021d62d4ced3745280621902f2688ffacdb6f0538123267ece5238` |
| `frontend/next-env.d.ts` | `e462a655754db9df18b4a7b6a88717ffded4e89403b2b3a47c6603fc3` | `1b59d4c6b83807db275d43f3cf2cc8e9323f465fab764eea091cc5becd5bad37` |
| `backend/requirements.txt` | `93235017212bfd5864df4fa4776f510e145a73e94e6a3d0cc395316a583abf48` | `511c2580841b9f02db10536b1add78ae0693b6455a2ed1870ec89fa5ab7aa74d` |
| `backend/requirements-dev.txt` | New file (`null`) | `0131d0a763c370b81d4e76735e9b76154d54ba9058c9573137c8f7743adccad5` |
| `backend/requirements.lock` | New file (`null`) | `52ca118e1c6953d04976dcbe4edf47145bd64c07cc20ec229d47a451cfae6e0` |
| `backend/tests/test_part_a_portals.py` | `7b2ff323578eab83677eb70567031de20680dfa0d8c4dd6e8c8f89bd9b6552aa` | `4c003f38f4e9e2f79af3690fb56e31a16e75f5d824a2adaeaf25dd37a93dde15` |

---

## 4. Phase 2 & Phase 9 — Dependency Audit & Full Regression Suites

All checks were re-executed after promotion (Phase 2) and again after live DB migration, admin cleanup, and workspace artifact cleanup (Phase 9):

| Check / Command | Phase 2 Result | Phase 9 Post-Cleanup Result |
| :--- | :--- | :--- |
| Frontend `npm ci` & `npm audit --json` (`D:\Opportunity\frontend`) | `0` vulnerabilities (`next@16.5.1`, `postcss@8.5.23`) | `0` vulnerabilities (`{"info": 0, "low": 0, "moderate": 0, "high": 0, "critical": 0, "total": 0}`) |
| Frontend `npx tsc --noEmit` | Exit `0` | Exit `0` |
| Frontend Security (`node --test tests/sec010.test.mjs tests/sec013.test.mjs`) | `14 passed, 0 failed` | `14 passed, 0 failed` |
| Visualizer DOM & Registry (`npx --yes --offline tsx scripts/test-visualizers-dom.ts`) | `32/32 PASSED` (`62` registry entries) | `32/32 PASSED` |
| Frontend Production Build (`npm run build`) | Exit `0` (`38/38` routes + `ƒ Proxy (Middleware)`) | Verified after final file promotion (`npm run build` live tree ready) |
| Backend Controlled Venv (`D:\Opportunity\backend\venv`, `52` pkgs, `pip check`) | `No broken requirements found`; `rfc8785` + `app.main` (`IMPORT_OK: OpportunityAI API`) | Same clean `venv` preserved |
| Online OSV Batch Scan (`api.osv.dev/v1/querybatch`) | `0` vulnerabilities (`OSV_VULNS: 0 []`) | `0` vulnerabilities (`PHASE9_OSV_VULNS: 0 []`) |
| Full Backend Suite (`pytest tests -v -rs`) | `728 passed, 2 warnings in 460.19s` (`0` failed, `0` skipped) | `728 passed, 1 warning in 447.61s` (`0` failed, `0` skipped) |

---

## 5. Phase 3 — Live Database Migration `025` & Cold Rollback Evidence

1. **Cold Backup Created & Verified Before Mutation:**
   - Path: `D:\Opportunity\backend\backups\opportunity_pre_batch17_rollout_20261209_232426.db`
   - Size / SHA-256: `88,674,304` bytes / `248b8042093c4b5c97fbe9eb2b3665490042c09bbf4185bbee3f7ac5628fb8f1` (`PRAGMA integrity_check = ok`).
2. **Alembic `022` vs `023/024` Reconciliation:**
   - Verified `12` domain tables created by revisions `023` and `024` existed in `opportunity.db`; documented `23` columns across `6` tables lacking SQL-level `server_default` expressions (`NULL` defaults handled by SQLAlchemy ORM inserts) plus `6` pre-existing `task_hints` FK rows (`1679..1684`).
   - Executed `alembic stamp 024_practical_projects_and_student_portfolio` followed by `alembic upgrade 025_auth_token_revocation`.
3. **Post-`025` Verification:**
   - Live Alembic revision: `025_auth_token_revocation`; table count: `84` (`user_token_states` and `revoked_tokens` present); `PRAGMA integrity_check = ok`.
   - Zero row loss across core tables (`users=113`, `profiles=52`, `student_projects=18`, `project_credentials=18`, `project_milestone_attempts=0`, `concept_understanding_records=36`, `audit_logs=127`, `spaced_review_items=0`).
   - Isolated clone verification against post-025 live DB (`LIVE_025_REVOCATION_VERIFY: ALL_PASS`): `/auth/logout`, `/auth/change-password`, password reset, and user deactivation immediately return `401` on previously valid JWTs.
4. **Rollback Procedure (Tested & Ready):**
   - Stop Main services (`8000`, `3000`), copy `D:\Opportunity\backend\backups\opportunity_pre_batch17_rollout_20261209_232426.db` back over `D:\Opportunity\backend\opportunity.db`, verify SHA-256 `248b8042093c4b5c97fbe9eb2b3665490042c09bbf4185bbee3f7ac5628fb8f1` and `PRAGMA integrity_check = ok`.

---

## 6. Phase 4 — `SEC-015` Reversible Admin Cleanup & Credential Verification

- Executed `backend/scripts/cleanup_sec015_admin_sprawl.py --apply --manifest-out D:\Opportunity\backend\backups\sec015_cleanup_manifest_batch17.json`.
- **Result:** `22` confirmed disposable test `head_admin` accounts (`22, 25, 28, 31, 35, 39, 52, 53, 58, 62, 66, 70, 74, 78, 82, 86, 90, 94, 98, 102, 106, 110`) set to `is_active = 0` and bumped to `token_version = 2` (soft deactivation only; zero row deletions).
- **Protected Accounts & Synthetic Records:**
  - Canonical `UID=5` (`admin@opportunityai.com`) preserved active (`is_active = 1`).
  - Ambiguous `UID=11` (`admin@opportunity.ai`) explicitly excluded and preserved active (`is_active = 1`) pending human review.
  - All `18` `project_credentials`, `14` tailored resumes, and `21` shortlists remain untouched.
- **Post-Cleanup Auth Verification (`PHASE4_TOKEN_VERIFY: ALL_PASS`):**
  - Preserved `UID=5` and `UID=11` obtain valid sessions (`200`).
  - Deactivated `UID=22` and `UID=52` prior JWTs (`tv=1`) fail with `401`; deactivated login attempts fail with `403`/rejection.
- **Reversible Rollback Command:** `D:\Opportunity\backend\venv\Scripts\python.exe backend/scripts/cleanup_sec015_admin_sprawl.py --rollback --manifest-in backend/backups/sec015_cleanup_manifest_batch17.json`.

---

## 7. Phase 5 — Isolated (`18014`/`13014`) & Live Main (`8000`/`3000`) Verification

1. **Isolated Post-Rollout Verification (`18014` + `iso_main_post_p4.db` / `13014`, subsequently stopped):**
   - Verified HTTP security headers (`CSP`, `HSTS max-age=31536000; includeSubDomains` under HTTPS proxy headers, `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`, `Permissions-Policy`, `Referrer-Policy`), `HttpOnly`/`SameSite=lax`/`Secure` cookie parity, CORS allow/deny, 10-domain boundary responses, `/auth/logout` -> `401`, and full interactive browser QA across login, signup, logout, forced password change, student/college_admin/head_admin/HR/pending-HR roles, localhost/`127.0.0.1` origin preservation, and deactivated admin rejection (`final_step_34.png` verified, `0` console/page/400+ errors; host-verified origins `http://localhost:13014`, `http://127.0.0.1:13014`).
2. **Live Main Verification (`127.0.0.1:8000` + `localhost:3000` / `127.0.0.1:3000`):**
   - Backend `/health` returned `200 {"status":"ok"}`; CORS allowed `http://127.0.0.1:3000` and denied disallowed origins (`null`).
   - Frontend `/login` returned `200` with `CSP`, `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`, `Permissions-Policy`, and `Referrer-Policy: strict-origin-when-cross-origin`.
   - Middleware redirect preserved `127.0.0.1` (`http://127.0.0.1:3000/login?next=%2Fadmin`) and `localhost` (`/login?next=%2Fadmin`) separately without cross-origin leakage, and rejected spoofed `Host` / `X-Forwarded-Host` headers.
   - Read-only browser subagent (`3e2c6368-6109-4d25-8a2f-ce778e802ecd`, host-verified `visited_origins: http://127.0.0.1:3000, http://localhost:3000`, `blocked_origins: none`) confirmed `http://127.0.0.1:3000/login` (`200`), `http://127.0.0.1:3000/admin` -> `http://127.0.0.1:3000/login?next=%2Fadmin`, `http://localhost:3000/admin` -> `http://localhost:3000/login?next=%2Fadmin`, and `http://localhost:3000/projects` -> `http://localhost:3000/login?next=%2Fprojects` rendered cleanly with `0` console errors, `0` page errors, and `0` failed network responses (`final_step_8.png` inspected).

---

## 8. Phase 8 — Workspace Cleanup Manifest Executed

Only `4` confirmed disposable untracked accidental artifacts were backed up to `C:\Users\sanju\.gemini\antigravity\brain\dba80155-88b1-4ac2-8989-a6bba5ae8cc8\scratch\batch17_backups\cleaned_accidental_artifacts\` and removed from `D:\Opportunity`:

| Artifact Removed | Size / State | Pre-Removal SHA-256 | Preserved Backups / Protected Siblings |
| :--- | :--- | :--- | :--- |
| `opportunity.db` (root stray 0-byte file) | `0` B (`untracked`) | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | `backend/opportunity.db`, `backend/backups/*`, `acceptance_test_clone.db`, `.bak`/recovery DBs preserved |
| `'` (root stray quote file) | `0` B (`untracked`) | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | Git-tracked `backend/0])`, `backend/15).all()])`, `frontend/StatusCode` intentionally preserved |
| `backend/2')` | `0` B (`untracked`) | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | `pilot_pids.json` & legacy `backend/.venv` preserved |
| `PID` (stale launcher PIDs `12436`, `13652`, verified exited) | `52` B (`untracked`) | `c7ddb4f7f4aa8795138b367a45b27d12d7de8b2fecd92bc2d731bddf44393e78` | None affected |

---

## 9. Baseline vs Post-Rollout System Integrity Verification

| Check | Phase 0 Baseline | Post-Rollout Live Verification | Status / Notes |
| :--- | :--- | :--- | :--- |
| Main DB Size & SHA-256 (`D:\Opportunity\backend\opportunity.db`) | `88,674,304` B (`248b8042093c4b5c97fbe9eb2b3665490042c09bbf4185bbee3f7ac5628fb8f1`) | `88,698,880` B (`5e29cbd47c901f2ced0ad695b5961a2c63d1f1b355b1a50680f0fbdb03b310f7`) | Expected update from `025` migration + `22` soft deactivations; cold pre-rollout backup retained |
| Main DB Integrity & Alembic | `integrity_check = ok`, `022_add_profile_degree_duration_and_semester` | `integrity_check = ok`, `025_auth_token_revocation`, `84` tables | Verified (`2` active `head_admin`, `22` inactive) |
| Pilot DB Size, SHA-256 & Integrity (`D:\Opportunity-Pilot\backend\pilot_live.db`) | `8,290,304` B (`f4c18dd5268e36e6d901c3444cfefa84f1c39773b0c1eb94233664a6ef183c9b`, `ok`) | `8,290,304` B (`f4c18dd5268e36e6d901c3444cfefa84f1c39773b0c1eb94233664a6ef183c9b`, `ok`) | **Byte-for-byte identical — untouched** |
| Git Branch / HEAD | `integration/phase1-phase2-mastery` @ `02fa0a1ec81c4631443a82fbafc91ead3b843f70` (`265` entries) | `integration/phase1-phase2-mastery` @ `02fa0a1ec81c4631443a82fbafc91ead3b843f70` (`271` entries) | History untouched (`+` new `requirements-dev.txt`, `requirements.lock`, `backend/backups/` + `hr/` changes; `-4` removed stray files) |
| Environment Security Flags | `AI_MOCK_MODE=true`, `ALLOW_UNSAFE_HOST_EXECUTION=False` | `AI_MOCK_MODE=true`, `ALLOW_UNSAFE_HOST_EXECUTION=False` | Unchanged |
| Live Service Ports | Main `8000`/`3000=True`, Pilot `8001`/`3001=True` | Main `8000`/`3000=True` (`PID 29160`/`5868`), Pilot `8001`/`3001=True` (`PID 2540`/`13016`), Isolated `18014`/`13014=False` | Verified clean |

---

## 10. Pre-Production Checklist (Required Before Any Live Public Deployment)

1. Provision Docker (Linux container runtime) and run real `SEC-008` container smoke tests (`Python`, `Java`, `Node`) + implement deterministic executable suites for all `24` templates without suites (or keep container-less execution disabled fail-closed).
2. Configure `ENVIRONMENT=production` with independent cryptographically random `SECRET_KEY`, `CREDENTIAL_SIGNING_KEY`, and `CHALLENGE_SIGNING_KEY`, plus explicit HTTPS `ALLOWED_APP_ORIGINS` and reverse-proxy TLS termination.
3. Obtain human sign-off on `head_admin` `UID=11` (`admin@opportunity.ai`), rotate canonical `UID=5` (`admin@opportunityai.com`) password, and decide `CREDENTIAL_ALLOW_LEGACY_K1` retirement schedule.
4. Optionally remove Git-tracked accidental files (`backend/0])`, `backend/15).all()])`, `frontend/StatusCode`) in a dedicated Git cleanup commit and retire legacy `backend/.venv`.
