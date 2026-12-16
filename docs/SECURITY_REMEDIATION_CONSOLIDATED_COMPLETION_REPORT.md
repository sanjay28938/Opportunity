# OpportunityAI — Consolidated Security Remediation Completion Report (2026-12-13)

Batches A–D executed under `SECURITY_REMEDIATION_EXECUTION_PLAN.md`. Per-batch evidence: `…_BATCH_A_REPORT.md`, `…_BATCH_B_REPORT.md`, `…_BATCH_C_REPORT.md`, `…_BATCH_D_REPORT.md`; decisions/gates: `…_BATCH_C_DECISIONS.md`. **No live secret rotation, DB migration/repair, service restart, deployment, git init, or history rewrite was performed.** Invariants held throughout: `AI_MOCK_MODE=true` / `ALLOW_UNSAFE_HOST_EXECUTION=false` untouched, Main/Pilot separation preserved, live DB hashes re-verified after every suite (Main `762dbbf7…2747`, Pilot `7096f276…` post-cleanup content-identical state).

## Finding disposition — Main (M-SEC-01…20)

| ID | Disposition |
|---|---|
| 01 Signing-key defaults | **Code fixed–Verified; live rotation GATED** (Batch A gate 1; restart will fail-fast until rotated) |
| 02 Seat-claim authz | Fixed–Verified; live data check clean (0 packages/subscriptions — no historical cross-college claims) |
| 03 Completion semantics | **PROPOSED** — product decision (Decisions §2) |
| 04 Prod docs exposure | Fixed |
| 05 Signup enumeration | Fixed |
| 06 Pending-HR activation | Code fixed (new registrations inactive); **live pool disposition gated** (6 legacy `hr_pending`, all still `is_active=1`) |
| 07 Agent error leakage | Fixed |
| 08 Browser token storage | **Interim fixed** (sessionStorage-only + purge); full redesign PROPOSED (ADR §3) |
| 09 BFF session CSRF | Fixed |
| 10 Frontend route table | Fixed (deny-by-default, Batch C) |
| 11 CSP strength | **Partial** — bare `https:` removed; nonce PROPOSED (Decisions §4) |
| 12 Agent route hrefs | Fixed |
| 13 Transport fallback | Fixed |
| 14 CSV upload (client) | Fixed client + server caps (Batch C/D) |
| 15 PII in logs/console | Fixed |
| 16 Privacy/legal | Code fixed (HR consent server-recorded; backup claim corrected); **counsel pending** |
| 17 CORS implicit origins | Fixed |
| 18 Frontend bind | Fixed (scripts pin loopback; re-verify live at restart gate) |
| 19 Token TTL/revocation | **PROPOSED** (ADR §3; interim TTL cut needs approval) |
| 20 Deprecated mounts | Fixed (removed, Batch C) |

## Finding disposition — Pilot (P-SEC-01…25 + carried PSEC-030)

| ID | Disposition |
|---|---|
| 01 HR recruitment BOLA | Fixed–Verified (service-level ownership) |
| 02 Talent enumeration/invite | Fixed–Verified |
| 03 Enumeration/timing/throttle | Fixed (dummy hash + generic signup + persistent IP+email throttle) |
| 04 Session lifetime/revocation | **PROPOSED** (ADR §3; `token_version` exists, no jti/refresh) |
| 05 Password policy | **Partial** — min-12/72-byte/denylist fixed; reset flow remains admin-mediated |
| 06 Exposure/CORS/docs | Fixed (env startup-refusal residual noted) |
| 07 Error leakage | Fixed (0 raw `detail=str(` sites; grep-gated) |
| 08 Audit coverage | Fixed incl. Batch C residuals (task/quick-check/subscription events) |
| 09 Fabricated project passes | Fixed (fail-closed; re-enable needs real-harness product decision) |
| 10 Implicit college_id | Fixed |
| 11 Mass assignment | Fixed |
| 12 Public verify surface | Verified minimal (regression test; no code change needed) |
| 13 Next.js Critical | **Clone-verified fixed; live DEPLOYMENT GATED** (Batch A gate 2) |
| 14 Browser token storage | **Interim fixed**; full redesign PROPOSED (ADR §3) |
| 15 Frontend route gates | **PROPOSED** (middleware after BFF cookie, ADR §3; backend RBAC verified) |
| 16 Frontend headers | Fixed (clone-verified headers, Next-16 build) |
| 17 Deletion promise vs reality | UI implemented in code (re-auth + typed confirm → `DELETE /auth/me`); retention wording corrected; **legal sign-off + live E2E gated on deployment** |
| 18 Transport fallback | Fixed |
| 19 Dynamic hrefs/mailtos | Fixed |
| 20 401 handling | Fixed |
| 21 Console PII | Fixed (0 `console.error/warn` sinks; grep-gated) |
| 22 CSV upload | Fixed client + server caps |
| 23 Repo/clones hygiene | Prep done (`.gitignore` hardened, inventory + init sequence in Decisions §5); **git init + clone purge/encrypt GATED** |
| 24 Script bind/temp passwords | Fixed (script pinning; masked one-time reveal accepted flow) |
| 25 Dead HR surface/consent | **Parked product decision** (Decisions §6) |
| PSEC-030 FK violations | Prevention fixed in code (FK-ON both apps, clone-verified); **live repair PROPOSED** (Decisions §1, Options A/B/C) |

## Independent retest evidence (this remediation programme)

- Main targeted suites across batches: Batch A+B+C + auth + sec015 stages + recruitment/roles/agents/subscriptions — green except the pre-existing environmental `test_live_throttle_db_not_created_by_tests` (live `.runtime` DB legitimately exists). Frontend sec010/sec013 green; `tsc` clean both apps.
- Pilot targeted suites: Batch A+B+C + auth + isolation/journey + recruitment — green (53 in final combined run). Full suite: 436 passed / 131 failed, failures sampled as pre-existing helper drift unrelated to remediation (Batch B disclosure; test-hygiene batch tracked).
- Clone evidence: Pilot Next 16.5.1 audit-clean build/smoke with new headers; FK experiments on DB clone (orphan insert rejected, cascades work); live data read-only checks (hr_pending pool, empty subscription tables, FK counts).

## Production-readiness assessment: **NOT READY** (unchanged from audit)

The *codebase* (both apps, uncommitted working trees) has addressed every finding that can be closed in code. Live instances still run pre-remediation code/secrets, so production readiness cannot be claimed until the owner-approved bundle executes, in suggested order:

1. **Decide** Decisions §1–§7 items (FK repair option, completion semantics, session ADR scheduling or signed residuals, git init + clone disposition, legal retention text).
2. **Rotate** Main signing keys and restart Main backend (invalidates sessions — expected, one-time) — Batch A gate 1/3.
3. **Deploy** Pilot Next 16.5.1 set + restart :3001 bundled frontend — Batch A gate 2 (include Main frontend restart for sessionStorage interim + deny-by-default table).
4. **Repair** (if Option A) Pilot/Main FK orphans in the same window, post-backup, clone-confirmed.
5. **Init** Pilot git repo per Decisions §5; enable CI drafts on remotes when repos exist.
6. **Retest live** (browser/API): login flows, role gates matrix, settings deletion E2E on disposable accounts, header snapshots, `foreign_key_check = 0` if repaired; then reassess.

Until steps 1–3 at minimum are approved and executed, residual risks in Decisions §7 stand. Python CVE status remains NOT TESTED pending approved scanner tooling (Batch D).
