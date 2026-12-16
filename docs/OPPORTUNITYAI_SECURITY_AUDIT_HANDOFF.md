# OpportunityAI — Security Audit Handoff (2026-12-13)

**Status: AUDIT COMPLETE. STOPPED BEFORE REMEDIATION.** Per the audit brief, no source code, configuration, database, credential, or deployment changes were made in either application. This handoff is the single entry point for the owner decision that follows.

## 1. What was done

Ground-up, read-only security audit of Main (`D:\Opportunity`) and Pilot (`D:\Opportunity-Pilot`) as separate applications, in sequential phases (baseline → Main audit/verification → Pilot audit/verification → cross-app isolation → consolidation → reports). Evidence base: full code review of both backends/frontends, existing test suites run only against in-memory databases, unauthenticated HTTP probes and header captures against the localhost services, SQLite opened read-only (`mode=ro`), `npm audit` in both frontends, and boolean (non-printing) secret-equality checks. No live two-account exploitation, no token minting/replay, no destructive or load testing, no paid services. Anything requiring those is marked **NOT VERIFIED — REQUIRES APPROVAL** in the registers.

## 2. State preserved (verified at close)

| Item | Main | Pilot |
|---|---|---|
| Live DB | `backend/opportunity.db` 100,311,040 B, SHA-256 `762dbbf7…2747` — **unchanged from baseline** | `backend/pilot_live.db` 8,290,304 B, SHA-256 `09a76cdc…810c` — **unchanged from baseline** |
| Services | :8000 backend 200, :3000 frontend 200 | :8001 backend 200, :3001 frontend 200 |
| Version control | Branch `integration/phase1-phase2-mastery` @ `af316cf7`; 137 dirty entries (64 modified / 73 untracked). The +6 untracked vs the 131-entry audit-start baseline are the six new audit reports in `docs/` (4 Main + 2 consolidated) — no other tree changes from this audit | **No git repository** (unchanged). Files added by this audit in `docs/`: Pilot complete report, coverage matrix, roadmap, superseded-register preservation copy; Pilot findings register replaced Dec-13 (Dec-11 text preserved as `PILOT_SECURITY_FINDINGS_REGISTER_2026-12-11_SUPERSEDED.md`) |
| Suites re-run | 246 security-batch tests pass (1 pre-existing environmental failure: live throttle DB exists by design); 33 auth/role tests pass; frontend sec010 6/6, sec013 8/8; `npm audit` 0 vulns | 77 backend security/isolation tests pass; frontend 6/6 + 2/2 + 4/4; `npm audit` **1 critical + 1 high package** |

## 3. Headline verdicts

- **Main — NOT production-ready.** One High: live JWT/credential signing keys equal the hardcoded public dev defaults in source (M-SEC-01) because live `ENVIRONMENT` is unset (development). Production-mode validators correctly reject those defaults but never fire today. Plus Mediums: college seat-claim not college-bound (M-SEC-02), client-trusted learning completion (M-SEC-03), localStorage session model (M-SEC-08) with login-CSRF surface (M-SEC-09). Auth core, sandbox fail-closed behaviour, ownership checks in most services, and header posture are genuinely strong.
- **Pilot — NOT production-ready.** One Critical: `next 14.2.35` carries 26 advisories incl. unauthenticated RCE on Windows-hosted servers (P-SEC-13) in a Windows self-hosted prod server. Two Highs: recruitment HR routes and talent discovery lack per-object ownership/consent (P-SEC-01/02). One High privacy: account-deletion right promised in policy does not exist in UI (P-SEC-17). Pilot's journey security (server-graded gates), live secret hygiene, and admin college-isolation are strong — stronger than Main's equivalents in those specific spots.
- **Isolation:** runtime separation verified (separate DBs/venvs/ports/keys/token contracts; live PID→repo mapping re-checked at close). Weak seam is CORS trust-config in dev (both apps trust sibling ports; Pilot always, with no prod branch) and Pilot's 0-byte decoy DB filename.

## 4. Deliverables (10)

Main — `D:\Opportunity\docs\`: `MAIN_COMPLETE_SECURITY_AUDIT_REPORT.md` · `MAIN_SECURITY_FINDINGS_REGISTER.md` (M-SEC-01…20) · `MAIN_SECURITY_TEST_COVERAGE_MATRIX.md` · `MAIN_SECURITY_REMEDIATION_ROADMAP.md`.
Pilot — `D:\Opportunity-Pilot\docs\`: `PILOT_COMPLETE_SECURITY_AUDIT_REPORT.md` · `PILOT_SECURITY_FINDINGS_REGISTER.md` (P-SEC-01…25 + Appendix A reconciliation to superseded Dec-11 PSEC-001…031, preserved as `PILOT_SECURITY_FINDINGS_REGISTER_2026-12-11_SUPERSEDED.md`) · `PILOT_SECURITY_TEST_COVERAGE_MATRIX.md` · `PILOT_SECURITY_REMEDIATION_ROADMAP.md`.
Consolidated — `D:\Opportunity\docs\`: `OPPORTUNITYAI_MAIN_PILOT_SECURITY_ASSESSMENT.md` · this file, `OPPORTUNITYAI_SECURITY_AUDIT_HANDOFF.md`.

Combined: **45 findings — Critical 1 · High 5 · Medium 17 · Low 18 · Informational 4.** Python CVE status is **NOT TESTED** in both apps (no pip-audit/OSV tooling exists in this environment) — no report in this set claims scanner-clean status anywhere.

## 5. Owner decisions required before any remediation

1. **Pilot first step:** approve Git initialisation + external backup (P-SEC-23). Without it, Pilot changes are unrecoverable and the Next upgrade (P-SEC-13) cannot be done safely.
2. **Main secret window:** approve removing dev secret defaults + rotating both live signing keys (M-SEC-01; all sessions invalidate — expected) and setting explicit `ENVIRONMENT`/secret-manager values.
3. **Main product decisions:** completion-evidence semantics (M-SEC-03, ex-MF-4); disposition of 6 live `hr_pending` accounts and self-verified companies (M-SEC-06); audit of existing subscription seat claims before fixing (M-SEC-02).
4. **Pilot product/legal decisions:** implement deletion flow vs correct privacy text (P-SEC-17); fabricated-pass project runner — real harness or removal, never enable as-is (P-SEC-09); FK-657 severity/repair incl. Alembic stamping (carried PSEC-030, rating disputed Dec-11 HIGH vs Dec-13 integrity-debt — clone test to settle); scratch/backup clone purge-or-encrypt after an inventory step (contents unopened in this audit).
5. **Both:** legal review of privacy pages vs actual backup retention (Main 3.5 GB, Pilot ~194 MB of DB copies); authorise installing pip-audit/secret-scan tooling and adding CI gates; stabilise Main's 137-entry working tree under separate Git approval so audited code equals HEAD.
6. **Active-verification approvals (only if owner wants exploit-confirmation):** isolated clones with disposable multi-role accounts for the BOLA pairs in both registers — never against live data.

## 6. Recommended next-session sequence (after approvals)

Per app roadmap batch order with the standing protocol (isolated clone → backup → smallest fix → regression tests → suites → browser verification → document). Suggested cross-app order: Pilot VCS init → Main P0 secret window → Pilot Next upgrade programme → ownership fixes both apps (clone-verified) → shared-pattern session redesign (separate implementations) → hardening/assurance floor (pip-audit, lockfiles, CI). Production deployment (TLS proxy, managed PostgreSQL, prod env validation) is a separate approved programme after P0/P1 closure in each app.

## 7. Standing gates (unchanged)

R7/R8 destructive data changes still need separate approval. Security remediation begins only after owner approval of the relevant roadmap batch. This audit made no changes beyond creating the 10 reports (and the one preservation copy) listed in §4.
