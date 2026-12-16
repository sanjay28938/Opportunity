# OpportunityAI — Security Remediation Execution Plan (2026-12-13)

Authorization: owner approved remediation of all verified findings (Critical→Informational) under controlled, evidence-based batches. **Not authorized by this plan:** live secret rotation, live DB migrations/repairs, clone purges, git history rewrites, deployment/restart of live services, or silent owner decisions. Those stop at batch gates for separate approval.

## Reconciliation (45 findings)

Main M-SEC-01…20 and Pilot P-SEC-01…25 as registered Dec-13, plus Pilot Dec-11 carried items (PSEC-009/010/011/017/020/022/024/030) tracked in Pilot register Appendix A. Status is **not assumed equal**: findings marked Confirmed in code are fixed in code with tests; Suspected/Partial items get targeted verification first; owner-decision items (Main M-SEC-03 semantics, M-SEC-16 legal, Pilot P-SEC-17 implement-vs-correct, P-SEC-09 runner fate, PSEC-030 FK rating) are decided by documented recommendation + explicit gate, never silently.

## Backups (pre-remediation, verified)

- Main DB backup: `backend/backups/security-remediation-2026-12-13/main_pre_remediation.db` (100,311,040 B, integrity ok)
- Pilot DB backup: `backend/backups/security-remediation-2026-12-13/pilot_pre_remediation.db` (8,290,304 B, integrity ok)
- Source snapshots: both apps' `backend/app` + `frontend/src` under `…/security-remediation-2026-12-13/source_pre/`; `.env` pre-copies alongside (values never printed).
- Live DB hashes at plan time: Main `762dbbf7…2747`, Pilot `09a76cdc…810c` (unchanged).
- Rollback = restore DB backup file + source snapshot files; Main additionally has git. No live DB is written by code batches (tests use in-memory DBs).

## Batches (priority: Critical → High → Medium → Low → Info)

- **Batch A — Urgent code fixes (no live secrets/DB/deploy):** Pilot P-SEC-13 Next upgrade in isolated clone (build+audit evidence; deployment gated); Main M-SEC-01 code fix (remove secret defaults, fail-fast outside test mode) + rotation plan (live rotation gated); M-SEC-17 CORS narrowing; M-SEC-04 prod docs gate; Main M-SEC-02 seat-claim college-bind/idempotency; Pilot P-SEC-01 HR ownership, P-SEC-02 talent ownership/consent scope; Pilot P-SEC-09 runner fail-closed.
- **Batch B — Medium/Low local hardening:** session storage interim (sessionStorage-only both apps), BFF Origin check + SameSite=Strict (Main), safe agent errors (M-SEC-07), dummy-hash timing + generic signup (P-SEC-03), password policy P-SEC-05, Pilot CORS prod branch + headers config (P-SEC-06/16), explicit college_id (P-SEC-10), href sanitization (M-SEC-12/P-SEC-19), console PII (P-SEC-21), CSV caps (M-SEC-14/P-SEC-22), 401 handling (P-SEC-20), mass-assignment `extra=forbid` (P-SEC-11), script `-H` pinning (M-SEC-18/P-SEC-24), publish-surface trim check (P-SEC-12).
- **Batch C — Decisions & gated items:** Pilot git init (inspect→backup→init→first commit excluding heavy/private dirs; reported as its own gate); completion-semantics decision doc (M-SEC-03); deletion-flow decision/build (P-SEC-17); FK-657 clone investigation + proposal (PSEC-030, no live repair); legal-text items (M-SEC-16); residual-risk acceptances where a full redesign (refresh tokens, CSP nonces, route-table rewrite) needs an architecture batch approval.
- **Batch D — Assurance floor:** pin Python lockfiles (Pilot has none), document pip-audit install step (no paid tools; install only with approval — environment change), CI workflow files drafted (not enabled on any remote).

## Invariants (checked every batch)

`AI_MOCK_MODE=true` preserved in both live envs · `ALLOW_UNSAFE_HOST_EXECUTION=false` preserved · no secret values in logs/reports (boolean/length checks only) · Main/Pilot separation (edits only in the owning app per batch; cross-app tests never share DBs) · live DB hashes re-checked after every test run · no service restarts/deploys by remediation batches.

## Reporting

One batch report per major batch (`SECURITY_REMEDIATION_BATCH_*.md`), then updated registers + consolidated completion report. A finding is marked **Fixed–Verified** only with: current-code confirmation, regression test, relevant suites green, and (where browser-facing) browser/API verification or an explicit NOT VERIFIED note pending deployment approval. Anything else is **Partial** or **Accepted Residual (pending owner approval)** — never silently closed.
