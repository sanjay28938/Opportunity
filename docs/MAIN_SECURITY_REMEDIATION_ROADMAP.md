# OpportunityAI Main — Security Remediation Roadmap (2026-12-13)

**This roadmap is a plan, not authorisation.** No item below is implemented. Each batch follows the standing protocol: isolated clone → backup → smallest fix → regression tests → relevant suites → browser verification → document. Nothing deploys without separate approval.

## Priority batches

### P0 — Secrets & trust config (≈½ day + rotation window) — *owner approval required*
| Item | Action | Verification |
|---|---|---|
| M-SEC-01 | Remove hardcoded signing-key defaults (`config.py:129-130`); fail-fast `Settings()` when secrets unset/default in **all** modes except ephemeral tests; set live `ENVIRONMENT`, strong distinct `SECRET_KEY`/`CREDENTIAL_SIGNING_KEY` via env/secret manager; **rotate both keys** (all sessions invalidated — expected) | Forged-default token → 401; validator CLI passes; security batches + auth suites green; login smoke in browser |
| M-SEC-17 | `cors_origins`: stop auto-appending `:3001/:3002` dev origins (env-explicit only) | Unit assert dev origins == configured list; OPTIONS preflight from :3001 → no `Access-Control-Allow-Origin` |
| M-SEC-13 | Production build/start fails unless API URL is HTTPS (loopback allowed only outside prod) | Prod build with unset/http URL fails; https build succeeds |

### P1 — Authorization & session integrity (≈2–4 days) — *approval: product semantics for M-SEC-03*
| Item | Action | Verification |
|---|---|---|
| M-SEC-02 | College-bind seat claim; idempotent claim; atomic seat increment; hashed high-entropy package codes; audit existing claims before changing data | Cross-college → 403; double-claim seat-stable (isolated DB tests) |
| M-SEC-03 | **Decision first** (completion semantics, ex-MF-4): derive completion from graded evidence; gate reference solutions; server-side tier scores. Then implement + `needs_revision` status decision | Ungraded completion → no progress change; solution hidden until attempt graded |
| M-SEC-08 + M-SEC-19 | Browser session redesign: short-lived memory-only access token + HttpOnly rotating refresh via BFF (or cookie-only proxy); localStorage token/user removed | Login leaves no token in web storage; replay after rotation → 401; SEC-013 frontend suite updated |
| M-SEC-09 | BFF session route: trusted-Origin + custom-header/CSRF requirement; SameSite=Strict; Secure forced in prod | Cross-origin POST → 403/no cookie; same-origin login still works (browser) |

### P2 — Exposure & hardening (≈2 days) — *local fixes*
| Item | Action | Verification |
|---|---|---|
| M-SEC-04 | Disable/gate `/docs,/redoc,/openapi.json` outside dev | Prod-config smoke → 404 |
| M-SEC-05 | Uniform signup responses (student + HR + admin-provisioning paths) | Existing-vs-new email indistinguishable |
| M-SEC-06 | `hr_pending` inactive/pending-scoped until approval; central role gate; `is_verified=False` default (needs owner disposition of 6 live pending accounts + company rows) | Pending-HR → 403 generic routes; new company unverified |
| M-SEC-07 | Agents API through `safe_http_exception` everywhere | Fault-injection test, static public detail |
| M-SEC-10/11/12 | Deny-by-default frontend route×role table; single nonce CSP; `sanitizeHref` on agent suggested routes | sec013-style matrix; prod header snapshot; payload inertness |
| M-SEC-14/15 | CSV size/type caps client+server; log user IDs not emails; prod console stripping + grep gates | Oversized CSV rejected pre-read; grep clean |
| M-SEC-18 | Bind dev frontend loopback (`-H 127.0.0.1`); document prod proxy binding | netstat loopback-only |

### P3 — Assurance & hygiene (parallelisable)
- Install pip-audit (and optionally gitleaks) → first Python CVE baseline; add CI workflows: pytest security batches, frontend node suites, `npm audit`, pip-audit, secret scan, tsc. (M-SEC-18/J gaps)
- Remove hidden duplicate mounts M-SEC-20 after caller grep; fix `test_live_throttle_db_not_created_by_tests` to isolate throttle path (env assumption) so the suite is green with a live server present.
- Legal review: privacy-page text vs backup retention (M-SEC-16); HR consent capture; backup encryption/retention policy for `backend/backups` (3.5 GB) — organisational control, not code.
- Stabilise the 131-entry working tree (separate Git approval) so audited code == HEAD; then deployment programme (TLS reverse proxy, managed PostgreSQL, prod env validation) as its own approved phase.

## Explicitly approval-gated (never in a routine batch)
Secret rotation window (P0) · completion-semantics change (M-SEC-03) · pending-HR/company data disposition (M-SEC-06) · any DB data migration · privacy legal text (M-SEC-16) · tree stabilisation commit · deployment.
