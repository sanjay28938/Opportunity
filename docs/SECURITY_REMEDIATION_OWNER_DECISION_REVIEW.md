# Security Remediation — Owner Decision Review (2026-12-13)

**Status: PAUSED. No live change has been made in preparing this review, and none will be made until you approve specific decisions below.** No database was modified (all checks read-only, `mode=ro`). No secret rotation, restart, deployment, migration, git init, or history rewrite performed.

Sources reconciled: `SECURITY_REMEDIATION_BATCH_C_DECISIONS.md`, `SECURITY_REMEDIATION_CONSOLIDATED_COMPLETION_REPORT.md`, Batch A–D reports, `MAIN_SECURITY_FINDINGS_REGISTER.md`, `PILOT_SECURITY_FINDINGS_REGISTER.md`, `MAIN_SECURITY_REMEDIATION_ROADMAP.md`, `PILOT_SECURITY_REMEDIATION_ROADMAP.md`.

## Decision index (tick/approve per item; recommendations in §3)

| # | Decision | Findings | Recommended |
|---|---|---|---|
| D1 | Main live signing-key rotation | M-SEC-01 (+ENVIRONMENT) | Approve hard JWT cut + verify-only credential ring |
| D2 | Pilot Next.js 16.5.1 live deployment | P-SEC-13 (+16, 17 UI goes live) | Approve staged deployment |
| D3 | FK orphan live repair + Alembic stamp | PSEC-030, Main task_hints | Option A after clone reachability proof |
| D4 | Completion semantics + backfill stance | M-SEC-03 | Option A (server-derived), no rewrite |
| D5 | Session architecture (15-min + rotating refresh) | M-SEC-08/19, P-SEC-04/14/15 | Schedule as own batch; sign interim residual meanwhile |
| D6 | CSP nonce remainder | M-SEC-11 | Accept residual for local pilot; nonce spike later |
| D7 | Pilot git init + first commit | P-SEC-23a | Approve after D2/D8 inventory |
| D8 | DB clones/backups at rest disposition | P-SEC-23b, M-SEC-16 data | Encrypt/restrict first, purge only verified clones |
| D9 | Privacy/retention legal text final wording | M-SEC-16, P-SEC-17 | Counsel approves periods; code text is interim |
| D10 | Live `hr_pending` pool disposition (6 users) | M-SEC-06 | Deactivate pending individual re-vetting |
| D11 | Pilot HR/recruitment surface fate | P-SEC-25 | Keep parked/stubbed; do not launch yet |
| D12 | Pilot password-reset flow | P-SEC-05 (remainder) | Accept admin-mediated short-term; build reset later |
| D13 | Pilot project grading fate | P-SEC-09 | Keep disabled until real harness exists |
| D14 | Python scanning tool install | Batch D gap (all) | Approve isolated tool venv; pip-audit first |
| D15 | Assurance backlog acceptance | Carried Dec-11 items; 131 Pilot test failures | Schedule hygiene batch; accept gated subset in CI |

---

## 1. Pilot database hash reconciliation (read-only, recomputed for this review)

| Hash (SHA-256) | Meaning |
|---|---|
| `09a76cdc…` | Original audit baseline, recorded pre-remediation (Batch A report §Incident). Full value was recorded in audit logs; reports carry the prefix. |
| `9c0e331a…` | Intermediate hash after the Batch A test-pollution incident (recorded). |
| `3e54ac22…` (full: `3e54ac2280a021d2c07a87ba237084a471c660297448ffeeb6ef294fce3b33d0`) | Pre-remediation backup file `backend/backups/security-remediation-2026-12-13/pilot_pre_remediation.db`, recomputed today. |
| `7096f276…` (full: `7096f276568524f8f8a5251d1177b4f3a277b4472cf43d5c610388e7c80b60d3`) | Live `pilot_live.db` — the Batch C/D baseline. **Recomputed today: unchanged.** |

**Explanation, from recorded evidence plus today's read-only recomputation:**

1. During Batch A, `test_recruitment_workflow.py` (then using live `SessionLocal()`) inserted 39 synthetic rows (4 users, 2 colleges, 1 company, 16 notifications, etc., timestamp-tagged). Hash moved `09a76cdc… → 9c0e331a…`. A read-only diff against the pre-remediation backup showed **only additions and zero modified pre-existing rows**.
2. Exactly those 39 rows were deleted by primary key in one transaction. Logical content was restored; the harness was fixed and re-passed with the live hash unchanged.
3. The file hash settled at `7096f276…` and has been **identical after every suite in Batches B, C and D, and again today**.
4. Today's full-table comparison (live vs pre-remediation backup, read-only): **81 tables, 4,672 rows total, zero count differences, zero per-table content-hash differences (sorted-row SHA-256 per table), `integrity_check = ok` on both.**
5. Physical file difference is expected SQLite page reuse: live = 8,314,880 B / 2,030 pages / 6 freelist pages; backup = 8,290,304 B / 2,024 pages / 0 freelist. Insert-then-delete leaves freelist pages and a grown page count; two files with identical logical content routinely hash differently (page layout, freelist, schema cookie — the backup serialization also resets `schema_version`). **Conclusion: no pre-existing Pilot row was lost or altered by remediation; `09a76cdc… → 7096f276…` is the insert/delete incident's physical footprint, fully content-reconciled.** Caveat stated honestly: the byte-level audit-baseline→backup step was not separately recorded; content equality backup↔live is proven now, and was proven at incident time by the Batch A diff.
6. Main touchstone unchanged throughout: `opportunity.db` = `762dbbf7d68c1b547932617aca9f92434d9ea195497672d48d7bb7f02a0e2747` (prefix `762dbbf7…2747` as recorded).

## 2. Exact Next.js patched version and Pilot deployment procedure (P-SEC-13)

**Exact version: `next 16.5.1` (exact pin, no caret)** — as verified in the isolated clone (`%TEMP%/opencode/pilot-next16/package.json`: `"next": "16.5.1"`, React/React-DOM kept at `^18.3.1`, direct `postcss ^8.4.47`). Live today: `package.json` declares `^14.2.15`, installed **14.2.35**, nested `postcss 8.4.31` (high). Clone evidence: `npm audit` = **0 vulnerabilities total**, `npm run build` exit 0 (routes incl. `/login,/pilot/day/1,/admin/pilot,/signup`), smoke on :3016 all 200, security headers present, no `X-Powered-By`.

**Deployment procedure (requires your D2 approval; nothing installed live yet):**

1. Fresh backup of Pilot `frontend/` (package files, `src`, `next.config.mjs`, current `.next` build renamed aside — never deleted until soak passes) + record `NEXT_PUBLIC_API_URL` value presence (not printed).
2. Stage: copy **current live working tree** (Batches B/C frontend changes included — sessionStorage interim, headers, Settings deletion UI, privacy text) to a staging dir; copy only the clone's verified `package.json` + `package-lock.json` in. Diff-review the two package files before proceeding.
3. In staging: remove `node_modules`/`.next`; `npm ci` (needs registry access or warm npm cache — confirm before window); `npm audit` expect 0 critical/high (clone: 0 total); `npm run build`; `npx tsc --noEmit`; node suites (`adminRouteIsolation`, `safeMarkdown`, `syllabusLessonBlocks`).
4. Smoke staging on spare port (−H 127.0.0.1, e.g. :3016): `/login`, `/signup`, `/pilot/day/1`, `/admin/pilot` → 200; `curl -I` header snapshot (CSP, nosniff, frame, HSTS where HTTPS, no `X-Powered-By`).
5. Stop **only** the Pilot frontend process on :3001 (identify PID→repo→port first; do not touch Pilot backend :8001 or Main anything). Swap in staging `node_modules` + `.next` + package files.
6. Restart via the pinned script (`start_pilot_mode.ps1` / `npm run start -- -p 3001`, script now pins `-H 127.0.0.1`).
7. Live smoke on :3001: login page, student login on a **disposable clone/test account only**, pilot day route, admin route gate, Settings Danger Zone renders (do not delete a real account in smoke), header snapshot.
8. Rollback: restore backed-up frontend dir + previous `.next`, restart :3001, re-smoke. Keep old build until agreed soak period ends.
9. Caveats to accept explicitly: this is a **major** upgrade (14→16) bundled with B/C frontend code activation; React stays 18.x (do not add a React major in this window); `next lint` is deprecated in Next 16 (non-gating); Pilot has no middleware file, so no middleware-convention migration is involved.

## 3. Outstanding decisions (per-decision detail)

### D1 — M-SEC-01: Main live signing-key rotation (+ explicit ENVIRONMENT)
1. **IDs:** M-SEC-01 (High; Critical if network-reachable). Code fixed Batch A; live `.env` keys boolean-verified equal to former shipped defaults, lengths 47/55.
2. **Current verified status:** Code fails fast on missing/weak/default/shared secrets outside test envs (isolated prod-shaped import: docs `None`; dev empty secrets → `ValidationError`). Live process still runs pre-fix code/secrets. **Consequence: any Main backend restart before rotation will fail fast by design.**
3. **Exact decision:** approve generating new distinct `SECRET_KEY` + `CREDENTIAL_SIGNING_KEY`, choosing credential-keyring treatment for historical credentials, setting `ENVIRONMENT` explicitly (absent today — boolean-checked, not printed), and restarting Main backend in a window.
4. **Options:** **R1 (recommended)** new JWT secret (hard cut; all sessions invalidated) + new credential kid (e.g. `k2026_cred_v3`) with the old credential key kept **verify-only** in `CREDENTIAL_SIGNING_KEYS` as `{"k1": old}` so historical credentials still authenticate as historically-signed. **R1-hard:** also discard old credential key — acceptable only because all 18 issued credentials (`key_id=k1`, read-only count today) are **already expired** (issued/expired 2026-11), but expired credentials would then report signature mismatch instead of expired-authentic. **R2:** dual-accept old JWT secret grace period — needs new code, not recommended (24 h max TTL self-expires).
5. **Recommended + reasoning:** R1. JWT forgery with a public default is an immediate auth bypass — hard cut costs one re-login for everyone, once, bundled with D2/FK window. Verify-only ring for `k1` risks little (public verify checks a DB row; issuance signs only with the new active key) and preserves audit semantics for the 18 expired credentials until retention review. Note: `CHALLENGE_SIGNING_KEY` is unset, so challenge tokens derive from the credential key and outstanding short-lived challenges reset — acceptable.
6. **Impact:** Students/admins: forced one-time re-login; in-progress timed challenges reset. Data: none (no DB write; `token_version` untouched because signatures fail). Credentials (project credentials): new issuances sign `v3`; 18 expired `k1` still verify-as-expired under R1.
7. **Reversible:** Technically yes (restore backed-up `.env`, restart) — but rollback reinstates publicly-known keys, so rollback is time-boxed/emergency-only on loopback.
8. **Changes live:** **Credentials YES. Config YES (.env). Data NO. Repo history NO.** Restart also activates all Batch A–C Main backend code (consent-required HR schema, FK-ON, mount removal) — regression scope must be signed off as a bundle.
9. **Backup/rollback:** Encrypted, permission-restricted pre-copy of `.env` (values never logged/printed — generation via local `secrets` module straight into the editor); fresh DB backup + source snapshot before restart; validate new `Settings` in a throwaway process first (env-injected, not written); rollback = restore `.env` + restart, window announced.
10. **Verification:** forged token signed with old defaults → 401; pre-rotation JWT → 401; fresh login → 200; `k1` credential verify → historical/expired (R1); new credential issuance shows new kid and verifies; Batch A/B/C + auth suites green beforehand; browser login smoke (disposable account) after.

### D2 — P-SEC-13: Pilot Next.js live deployment
1. **IDs:** P-SEC-13 (Critical, live half); activates P-SEC-16 headers, P-SEC-17 Settings UI, P-SEC-14 interim sessionStorage.
2. **Status:** Clone-verified fixed (Next 16.5.1, audit 0, build/smoke clean). Live :3001 still Next 14.2.35 with 1 critical + 1 high package (loopback mitigates LAN, not localhost/process threats; GHSA-p293-qw3h-jr36 unauthenticated Windows RCE class).
3. **Decision:** approve the §2 procedure and freeze window.
4. **Options:** **Deploy clone set (recommended).** Stay on 14.2.x with audit-suggested patch line only (register allowed "nearest patched line" — leaves major-version debt; clone already proves 16.5.1 builds/smokes). Defer entirely (accept Critical residual while loopback-only).
5. **Recommended + reasoning:** Deploy 16.5.1 — already built, audited and smoked on a copy of this exact source; every week on 14.2.35 carries known-RCE advisories proxied only by loopback. Doing it staged (staging dir smoke first) bounds the blast radius.
6. **Impact:** Students/admins: brief frontend downtime in window; sessions survive (backend unchanged, same JWTs; frontend sessionStorage interim reads existing tokens). Data: none.
7. **Reversible:** Yes — previous build dir kept aside; rollback = restore + restart (minutes).
8. **Changes live:** **Code/config YES (frontend). Data NO. Credentials NO. History NO.** Pilot backend restart (activating Batch B/C backend) is a separate, separately-approved step — frontend-first is compatible.
9. **Backup/rollback:** §2 steps 1/8. Pre-window: hash-list of live frontend files; keep old `.next` until soak.
10. **Verification:** `npm audit` 0; build 0; staging + live smokes (§2); header snapshot; login/pilot/admin browser checks on disposable accounts; node suites + `tsc` green pre-swap.

### D3 — PSEC-030 (+Main hints): FK orphan live repair and Alembic stamp
1. **IDs:** PSEC-030 (Pilot 657 violations: 656 orphan `quick_check_questions` over 440 missing concept IDs + 1 orphan `diagnostic_tests`); Main 6 orphan `task_hints` (`task_id=732`).
2. **Status:** Clone evidence complete: root cause FK enforcement OFF; FK-ON now coded both apps (effective at restart); clone insert-reject + cascade verified; severity settled **Medium integrity debt** (grading gated by `validate_student_quick_check_access` → orphans expected unreachable, clone reachability confirmation still the pre-step). Only 16/440 missing IDs exist in Pilot curriculum JSON; no authoritative source for the rest. Pilot also has **no `alembic_version`** (26 revision files unreconciled) — the stamp question rides with this decision.
3. **Decision:** choose repair option + whether/when to stamp Alembic.
4. **Options:** **A (recommended if curriculum owner confirms IDs are not intended content):** clone dry-run (unreachable? dependent history keyed by question/concept?) → backup → delete only orphan rows (Pilot two statements; Main hints). **B:** seed 440 concepts from an owner-designated source (blocked today; never fabricate placeholders). **C:** keep orphans, FK-ON prevents recurrence only (signed residual).
5. **Recommended + reasoning:** A, gated on curriculum-owner confirmation + clone reachability proof. Orphans are unreachable through gated paths and mostly sourceless; deletion is small, exact, and verifiable (`foreign_key_check=0`). Alembic stamp: only after schema-vs-revisions reconciliation on a clone — do not stamp blind.
6. **Impact:** Students: none expected (unreachable rows); admins: cleaner integrity scans. Data: **deletes exactly 656+1 Pilot rows, 6 Main rows** (Option A).
7. **Reversible:** Only via pre-repair DB backup restore (whole-file) — hence clone dry-run first, same window as D1/D2 backups.
8. **Changes live:** **Data YES (A). Config NO. Credentials NO. History NO.**
9. **Backup/rollback:** Fresh verified backups (hash + integrity + row-count manifest) immediately before; repair in one transaction; rollback = restore backup file (service down) — rehearse restore on clone first.
10. **Verification:** pre/post `foreign_key_check`, `integrity_check`, row-count diff limited to exactly the orphan sets; Pilot journey smoke; Main task-hint smoke; FK-ON insert-reject regression tests already green.

### D4 — M-SEC-03: Completion semantics (product decision)
1. **IDs:** M-SEC-03 (Medium). Confirmed client-trusted completion in `curriculum_service.py` (unconditional `completed`; `self_check_passed=True` + solution reveal; reflection completes day), `activity_service.py` (any-text), `adaptive.py` (client `latest_score`). Pilot already server-derived.
2. **Status:** Unchanged live semantics; no code written (decision-first by design).
3. **Decision:** pick semantics option + backfill stance, then implementation is scheduled.
4. **Options:** **A (recommended)** server-derived completion (Pilot parity): concept complete only with recorded passing evidence; solution reveal gated on graded attempt; reflection saves only; tier from server history. **B** keep lenient, label "self-reported", exclude from evidence exports. **C** hybrid: gate solution+tier now, flag legacy completions.
5. **Recommended + reasoning:** A — Pilot proves the stricter pattern works in this product; inflated progress otherwise poisons credentials/adaptive recommendations. Backfill: **flag, never rewrite/delete** existing completions without a separate approved data op (any option).
6. **Impact:** Students: stricter progression, possible "you must pass the check first" friction; admins: evidence becomes trustworthy. Data: none unless a flag column is added (separate migration decision).
7. **Reversible:** Code yes (revert feature flag/commit). Student-visible behaviour change is the risk, hence product-owner sign-off.
8. **Changes live:** Config/code when implemented; **data only if backfill approved (recommend NO)**.
9. **Backup/rollback:** Source snapshot + normal release rollback; no data op = no DB backup strictly needed, take one anyway in window.
10. **Verification:** new tests — completion without graded evidence leaves progress unchanged; solution hidden until graded; tier ignores client score; Pilot-parity suite; browser student-journey smoke on disposable account.

### D5 — Session architecture: M-SEC-08 full / M-SEC-19 / P-SEC-04 / P-SEC-14 full / P-SEC-15
1. **IDs:** M-SEC-08+M-SEC-19 (Main), P-SEC-04+P-SEC-14 (Pilot), P-SEC-15 (Pilot middleware gates). All Medium (P-SEC-14 High).
2. **Status:** Interim done both apps (sessionStorage-only + legacy purge; Main BFF hardened Batch B). Still: JS-readable tokens, 24 h TTL (`1440`), Pilot has no `jti`/refresh/`iss`/`aud` (has `token_version`), no Pilot BFF/middleware.
3. **Decision:** schedule the architecture batch now, defer with signed residual, or approve interim TTL cut only.
4. **Options:** **A (recommended)** implement ADR: 15-min access (memory/sessionStorage), opaque rotating refresh hashed at rest in `HttpOnly; Secure; SameSite=Strict` BFF cookie (Pilot: new `/api/auth/session` routes mirroring Main), `revoked_tokens(jti)` + `token_version` kill, refresh-replay revokes family, then Pilot middleware gates (P-SEC-15). **B** defer; sign residual (interim sessionStorage accepted for local pilot). **C** interim-only: `ACCESS_TOKEN_EXPIRE_MINUTES 1440→≤480` (still JS-readable; hourly re-logins if 60).
5. **Recommended + reasoning:** A as its own scheduled batch (bundle cutover re-login with D1/D2 window if timing aligns — one forced re-login total). B acceptable only as a dated, signed residual. C alone is not an endpoint.
6. **Impact:** Students/admins: one forced re-login at cutover; then silent refresh (fewer disruptions than TTL cuts). Data: additive revocation/refresh tables; Pilot needs Alembic-stamp resolution (D3) for migrations.
7. **Reversible:** Code/config yes during dual-accept window (7-day plan in ADR); after cutover, rollback = previous build (sessions re-login again).
8. **Changes live:** **Config YES; data YES (additive tables); credentials: new token types; history NO.**
9. **Backup/rollback:** Fresh DB + source backups; dual-accept window; rollback builds kept until soak.
10. **Verification:** no token in localStorage; stolen/replayed rotated token → 401 + family revoke; sibling device still valid; logout-all kills all; tampered-storage role gets no admin shell (Pilot); SEC-013/Pilot node suites updated.

### D6 — M-SEC-11 remainder: CSP nonces
1. **IDs:** M-SEC-11 (Low, partial). Bare `https:` removed both CSP sources Batch C; `unsafe-inline` remains (Main). Pilot P-SEC-16 headers fixed with D2.
2. **Status:** No XSS sink found in audit; nonce CSP needs middleware-generated nonces + dynamic layout (loses some static prerendering).
3. **Decision:** accept signed residual for local pilot, or schedule nonce spike on clone.
4. **Options:** **Accept residual (recommended for now)** with review date; **spike** on isolated clone (measure prerender/perf cost) then decide; **implement now** bundled with D5 middleware work.
5. **Recommended + reasoning:** Accept for the local/loopback pilot — defence-in-depth gap without a known sink; revisit bundled with D5 (same middleware surface) rather than paying prerender cost twice.
6. **Impact:** None user-visible either way (nonce risks hydration breakage if rushed). Data/credentials/history: none.
7. **Reversible:** Yes (header config).
8. **Changes live:** Config only, when/if implemented.
9. **Backup/rollback:** Config backup; rollback = previous headers.
10. **Verification:** prod header snapshot asserts no `unsafe-inline` in `script-src`; full browser smoke (hydration, login, pilot/admin flows) on clone first.

### D7 — P-SEC-23a: Pilot git initialization + first commit
1. **IDs:** P-SEC-23 first half (Low presence/Medium contents).
2. **Status:** No `.git` (re-verified). `.gitignore` hardened Batch C (`scratch/`, `backend/backups/`, `.runtime/`, `.next-*`, logs, DB sidecars, `.env.*`). Heavy dirs excluded by design: `scratch/` ~132 MB, `backend/backups/` ~76 MB, builds ~661 MB, `node_modules`. Junk for disposition (not deleted): 0-byte `0`, `{r[3]}'`, `powershell.cmd`, `scratch_aud_openapi.json`.
3. **Decision:** approve `git init` + first commit (and junk disposition), or defer relying on snapshots.
4. **Options:** **Init now after D2 inventory (recommended):** fresh snapshot → `git init` → `git status` proof no `*.db/.env/node_modules` staged → secret-pattern scan → first commit → report. **External versioned backup only** (zip snapshots, no repo). **Defer** (snapshots only — current state; every further change unrecoverable except by snapshot).
5. **Recommended + reasoning:** Init — remediation changes currently exist only as uncommitted working trees/snapshots; the repo is prerequisite for CI drafts (D14/D15) and any safe rollback story. Sequence after D2 so the committed tree includes the deployed Next set.
6. **Impact:** None on students/data. Admins gain history/blame/rollback.
7. **Reversible:** Before first commit: delete `.git` (tree untouched). After: normal git ops; no history rewrite without further approval.
8. **Changes live:** **Repository history created YES. Data/config/credentials NO** (scan must prove no secrets staged).
9. **Backup/rollback:** Pre-init snapshot exists (2026-12-13) + take fresh one; rollback pre-commit = remove `.git`.
10. **Verification:** `git status` clean of `.env/*.db/node_modules/scratch`; secret grep list results reported; `git log` shows single initial commit; restore-test clone of repo builds.

### D8 — P-SEC-23b: DB clones/backups at rest (Pilot + Main)
1. **IDs:** P-SEC-23 second half; Main `backend/backups/` (~3.5 GB class) under M-SEC-16.
2. **Status:** Pilot `scratch/` ~132 MB (~18 DB clones, contents deliberately unopened), `backend/backups/` ~76 MB (9 DBs); Main backups similar class. Filesystem-readable bcrypt-hash/PII stores.
3. **Decision:** per-location disposition: purge, encrypt, move offline, or accept.
4. **Options:** **Restrict + encrypt first (recommended):** ACL-tighten + encrypted archive for retained backups; purge only clones proven redundant against the verified 2026-12-13 snapshots. **Purge-all** after verified backup (fastest risk reduction; loses point-in-time history). **Move offline** (detached media). **Accept** (signed residual — not recommended).
5. **Recommended + reasoning:** Inventory first (names/sizes/dates only, no content opening beyond hash/count manifests), then encrypt-and-restrict what retention needs, purge proven-duplicate scratch clones. Never purge the pre-remediation snapshots until D1–D3 windows close.
6. **Impact:** No student/admin functional impact. Data: purge deletes files (backups only, not live DB).
7. **Reversible:** Purge NO (hence inventory + verification first); encryption reversible with key custody.
8. **Changes live:** **Data-at-rest YES (files). Live DB/config/credentials/history NO.**
9. **Backup/rollback:** Hash manifest before any deletion; encrypted copies verified by restore-on-clone before purging originals.
10. **Verification:** post-action disk inventory; restore drill from retained archive on clone; `git status`/repo scan clean (D7).

### D9 — M-SEC-16 / P-SEC-17: privacy & retention legal text
1. **IDs:** M-SEC-16 (Main, Informational), P-SEC-17 retention wording (Pilot, High finding overall).
2. **Status:** Code done: Main HR consent required + persisted (Batch C); both privacy pages corrected (primary-DB deletion + backup expiry/rotation; no more "no undeleted backups" claim); Pilot deletion UI implemented in code (gated live by D2). Still unapproved: actual retention periods, backup expiry schedule, Gemini/data-processing wording, Pilot recruitment-sharing claims vs stubbed HR surface (see D11).
3. **Decision:** counsel/owner approves final retention periods + text, or accepts current draft wording with legal-review banner retained.
4. **Options:** **Counsel-approved text with real periods (recommended).** Keep draft banner indefinitely (honest but unfinished). Revert to absolute claims (not available — false vs backups/clones reality).
5. **Recommended + reasoning:** Counsel sets periods that D8 then enforces mechanically (expiry jobs/rotation); text/UI/code must converge — today they mostly do, periods are the missing specifics.
6. **Impact:** Students: accurate erasure expectations (deletion from primary DB works via UI after D2; backups expire per schedule). Admins: retention duties become operational.
7. **Reversible:** Text yes; data erased under it no (hence periods need counsel, not engineering).
8. **Changes live:** Config/text when published (with D2 deploy); no data change by text alone.
9. **Backup/rollback:** Page snapshots; rollback = previous page build.
10. **Verification:** legal sign-off recorded; Settings deletion E2E on disposable account (clone first, then live post-D2): account/data gone, old token 401; text-vs-behaviour spot check (backup expiry mechanism exists before periods are promised).

### D10 — M-SEC-06: live `hr_pending` pool disposition (6 users)
1. **IDs:** M-SEC-06 (Low/Medium impact). Code fixed Batch B: new HR registrations `is_active=False` until approval.
2. **Status:** Read-only check (Batch C/D): **6 live `hr_pending` users, all still `is_active=1`** (pre-fix registrations); Pilot has 0. Their company rows/`is_verified` defaults also need review.
3. **Decision:** disposition for each of the 6 (and associated companies): deactivate pending re-vetting, approve individually, or delete.
4. **Options:** **Deactivate pending re-vetting (recommended):** `is_active=False` now (reversible), owner verifies each org, approve→activate or reject→remove later. **Approve-all** (if org already verified them offline — evidence needed). **Leave active** (signed residual — not recommended: unvetted accounts keep working access). **Delete** (destructive; only with evidence of fraud/duplicates).
5. **Recommended + reasoning:** Deactivation is reversible within minutes, closes pre-approval access immediately, and forces the verification that should have happened at signup. Deletion is disproportionate without evidence.
6. **Impact:** Those 6 HR users: lose access until re-vetted (admins must notify). Students/data: none.
7. **Reversible:** Yes (reactivate). Deletion option: no.
8. **Changes live:** **Data YES (flags). Config/credentials NO. History NO.**
9. **Backup/rollback:** Row-level before-images in the change ticket; DB backup in window; rollback = restore flag values.
10. **Verification:** 6 accounts cannot authenticate (401/403) post-change; approval path re-activates a test HR; audit event written.

### D11 — P-SEC-25: Pilot HR/recruitment surface fate
1. **IDs:** P-SEC-25 (Informational); interacts P-SEC-01/02 (backend ownership fixed Batch A), P-SEC-17 claims.
2. **Status:** Pilot `hr/*` pages are `PilotRouteFallback` stubs; `recruitmentApi` has no UI caller; no Pilot HR consent flow. Backend ownership/consent fixes exist but nothing wires them to UI.
3. **Decision:** keep parked, remove dead surface, or launch Pilot recruitment (build consent UI first).
4. **Options:** **Keep parked/stubbed (recommended now):** no user-visible promise (privacy text already being corrected D9); launch later as product decision with consent capture + Batch A ownership + audit. **Remove** dead `recruitmentApi`/stub pages (cleaner, loses near-term option). **Launch** (largest scope; needs consent UI, HR approval flow, legal text).
5. **Recommended + reasoning:** Parked — surface is inert today, so risk is near-zero; launching without consent UI would recreate P-SEC-02-class privacy exposure. Removal is fine if product confirms Pilot recruitment is out of scope.
6. **Impact:** None today. Launch path affects HR users + student data sharing (consent).
7. **Reversible:** Park/remove yes; launch consent promises become hard to retract.
8. **Changes live:** None while parked. Launch: code + config + student-data flows.
9. **Backup/rollback:** Source snapshot; parked state is itself the rollback position.
10. **Verification:** route inventory shows stubs only; if launched later: consent-blocked-without-acknowledgement test, cross-HR 403 tests (already green backend), privacy text sign-off (D9).

### D12 — P-SEC-05 remainder: Pilot password reset flow
1. **IDs:** P-SEC-05 (Medium, partial).
2. **Status:** Fixed: min-12 unified, >72-byte rejection, common-password floor denylist. Remaining: **no self-service reset endpoints** — recovery is admin-mediated (documented limitation).
3. **Decision:** accept admin-mediated reset as policy, or build single-use expiring reset flow.
4. **Options:** **Accept admin-mediated short-term (recommended for pilot cohorts)** with documented admin procedure + audit. **Build reset** (email token, single-use, expiring, throttled like P-SEC-03, token_version bump on use).
5. **Recommended + reasoning:** Pilot cohorts are small and admin-provisioned; self-service reset's phishing/account-takeover surface outweighs benefit until email delivery exists. Revisit at general launch.
6. **Impact:** Students: reset via admin (slower). Admins: manual workload, must audit each reset. Data: none.
7. **Reversible:** Policy yes; building later always possible.
8. **Changes live:** None under accept. Build option: code/config, possibly email provider config.
9. **Backup/rollback:** N/A under accept; build follows normal snapshot discipline.
10. **Verification:** under accept — documented procedure + one rehearsed admin reset on disposable account (old tokens 401 via `token_version`). Under build — reset token single-use/expiry/replay tests.

### D13 — P-SEC-09: Pilot project grading fate
1. **IDs:** P-SEC-09 (Medium, dormant). Fabricated passes removed Batch A — runner now fail-closed (`PROJECT_TEST_HARNESS_NOT_CONFIGURED`); `PILOT_PROJECT_GRADING_ENABLED=False` unchanged.
2. **Status:** Safe dormant state; no real harness exists in Pilot.
3. **Decision:** keep disabled indefinitely, build real sandboxed harness, or remove runner code.
4. **Options:** **Keep disabled (recommended)** until a real harness (Main pattern) is built + cross-user/milestone tests (carried PSEC-009/028) pass on clone. **Build harness now** (product programme, sandbox infra). **Remove** runner (deletes future option). **Never:** flip the flag on current code.
5. **Recommended + reasoning:** Disabled — integrity of credentials depends on it; fail-closed behaviour is verified. Build only when Pilot project-grading is a committed product feature.
6. **Impact:** Students: projects ungraded (status shown honestly). Data: none.
7. **Reversible:** Yes (flag, once harness exists).
8. **Changes live:** None under keep-disabled.
9. **Backup/rollback:** N/A; flag flip later requires its own approval + tests.
10. **Verification:** failing/absent harness → never passes (existing monkeypatched-Docker test); flag-off route behaviour smoke.

### D14 — Python dependency scanning prerequisites (Batch D gap)
1. **IDs:** Cross-cutting (M-SEC/P-SEC registers: Python CVE status NOT TESTED; Batch D report).
2. **Status:** No scanners installed (Bandit/Semgrep/Ruff/pip-audit/Safety/gitleaks/Trivy/ZAP all absent). Batch D delivered: pinned lockfiles (Main 51 pins, Pilot 65 pins), CI drafts with **ephemeral** pip-audit steps (not enabled anywhere). `npm audit` works today (Node present) — Python side is the gap.
3. **Decision:** approve installing scanners, and where (isolated tool venv vs CI-only).
4. **Options:** **Isolated tool venv now (recommended):** separate venv (never app venvs), pinned scanner versions, run against both lockfiles, report CVEs; SAST (Bandit/Semgrep) second wave. **CI-only ephemeral:** enable drafts on remotes first (needs D7 + a Main remote decision) — scanners run in CI, zero local installs. **Include gitleaks** before D7 first commit (binary download) or use documented grep-pattern list.
5. **Recommended + reasoning:** Tool-venv pip-audit first — gives a CVE baseline this week with PyPI/OSV network access, zero app-env risk; CI enforcement follows when repos/remotes exist. Paid tools (Safety commercial tier) excluded per no-paid-tools constraint — pip-audit/OSV is free.
6. **Prerequisites (exact):** owner approval to install; Python 3.13 (present); network to PyPI (pip-audit advisory data) or offline wheelhouse; ~50 MB disk for tool venv; pinned versions recorded (`pip-audit==x.y` in a `tools` requirements file); triage owner for findings; lockfiles present (done). SAST adds: Semgrep rules (registry network or vendored local rules), Bandit config policy decision. Secret scan adds: gitleaks binary (GitHub release) or `detect-secrets`.
7. **Reversible:** Yes — delete tool venv; nothing in app envs changes.
8. **Changes live:** **None** (tooling only; reports are findings, fixes are separate decisions).
9. **Backup/rollback:** N/A; keep scan outputs with version/date stamps.
10. **Verification:** `pip-audit -r requirements.lock.txt` exit/report per app recorded honestly as CLEAN-with-tool-version or NOT TESTED until run; CI drafts updated with pinned pip-audit version.

### D15 — Assurance backlog: carried Dec-11 items + Pilot full-suite failures
1. **IDs:** Carried open per Pilot register Appendix A: PSEC-009 (milestone binding), PSEC-010 (empty-output auto-pass, no Docker host), PSEC-017 (legacy `admin` role/scheduler), PSEC-020 (CSV formula injection), PSEC-022 (14-day expiry enforcement), PSEC-024 (`alert()`/dark-mode). Plus: Pilot full suite 436 passed/**131 failed** (sampled pre-existing helper drift, Batch B disclosure); Main environmental throttle test.
2. **Status:** Targeted security suites green in both apps; full Pilot suite red for unrelated helper reasons; carried items NOT VERIFIED (no clone test yet).
3. **Decision:** schedule a test-hygiene/verification batch, or accept these as signed residuals with CI gating only the green subsets (current draft behaviour).
4. **Options:** **Schedule hygiene batch (recommended):** fix signup helpers (missing `university_registration_number`), clone-test each carried item, fix Main throttle-test isolation; then gate CI on full suite. **Accept residuals** with review dates (carried items are mostly dormant-path or cosmetic; PSEC-022 expiry is the most substantive).
5. **Recommended + reasoning:** Schedule it before any production claim — a permanently red full suite trains everyone to ignore CI. PSEC-022 (expiry vs status) should be clone-tested first among carried items.
6. **Impact:** None on live users/data (tests/clone only). Admins/devs: CI becomes trustworthy.
7. **Reversible:** Yes (test-code changes).
8. **Changes live:** None (clone/test code only) unless a carried item proves a live bug — then it becomes its own decision.
9. **Backup/rollback:** Test-file snapshots/git (Main) — Pilot test fixes want D7 repo first ideally.
10. **Verification:** Pilot full suite green (or each remaining failure individually explained); carried-item clone results recorded pass/fail; Main suite green with live server present.

---

## 4. Recommended window order (only after you approve the items you tick)

1. **Decide** D3/D4/D5/D9/D10/D11/D13/D15 stances (paper decisions, no execution).
2. **Backups:** fresh DB + `.env` (encrypted) + source snapshots both apps; verify hashes/restore-on-clone.
3. **D7 git init** (Pilot) after D8 inventory — so all window changes become committable.
4. **D1 rotation + Main restart** (hard JWT cut; R1 ring) → login smoke. **D2 Pilot frontend deploy** → :3001 smoke. Pilot **backend restart** as its own step (activates Batch B/C backend; FK-ON live) → API smoke.
5. **D3 Option A repair** (if approved) in same window post-backup; **D10** deactivations with flags audit.
6. **D14** pip-audit baseline (tool venv) in parallel.
7. **Live retest:** role-gate matrix, forged-token 401, credential verify, Settings deletion on disposable account, header snapshots, `foreign_key_check` result; then reassess production readiness. Until steps 3–5 at minimum execute, production readiness remains **NOT READY** and Decisions §7 residuals stand.

**Stop point:** this review is complete and all live changes remain paused. Awaiting your per-decision approvals (D1–D15) before any execution window is scheduled.
___
