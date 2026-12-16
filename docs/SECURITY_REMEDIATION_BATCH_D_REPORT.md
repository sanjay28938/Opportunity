# Security Remediation — Batch D Report (Assurance Floor, 2026-12-13)

Scope: reproducibility + CI readiness. **No packages installed, no CI enabled on any remote, no live changes.** Local `pip-audit`/SAST installation remains an environment change requiring separate approval (documented below, not performed).

## Delivered

| Item | Evidence |
|---|---|
| Python lockfiles (both apps) | `backend/requirements.lock.txt` generated from each existing venv (`pip freeze`, nothing installed/removed locally): Main 51 pins, Pilot 65 pins, sorted, with regeneration/use header. Ranged `requirements.txt` remains the direct-dependency source; lock = full resolved tree. Generated on Windows — header notes regenerating on the target platform before production use. |
| Frontend lockfiles | Already present both apps (`package-lock.json`); CI draft uses `npm ci`. |
| CI workflow drafts | Main `.github/workflows/security.yml`; Pilot `.github/workflows/security.yml` (activates only after the gated git init). Jobs: pinned backend install → `pip-audit -r requirements.lock.txt` (ephemeral CI install) → remediation-gating pytest suites; frontend `npm ci` → `npm audit --audit-level=high` → node security suites → `tsc --noEmit`; grep gates (Pilot `detail=str(` = 0, `console.error/warn` = 0 — both verified locally this batch: 0 matches). |
| Server-side CSV caps (M-SEC-14/P-SEC-22 completion) | `BlueprintPreviewRequest`/`BlueprintImportRequest.csv_text` now `max_length=2 Mi` in both apps (422 before parsing), mirroring client guards; regression tests added both apps. |

## Explicitly not done (approval-required)

- **Local scanner installs** (`pip-audit`, Bandit, Semgrep, gitleaks…): environment changes. Recommended first step when approved: install `pip-audit` into a throwaway venv/tool venv (never the app venvs), run against both lockfiles, report CVEs. Until then Python CVE status remains **NOT TESTED** (not “clean”).
- **Enabling CI on a remote:** requires a remote/repo decision (Main has a local git repo with a heavily dirty tree + no push performed in remediation; Pilot has no repo until Decisions §5 gate).
- **Pilot full-suite gate:** 131 pre-existing failures (Batch B disclosure) must be triaged in a test-hygiene batch before the full suite can gate CI; drafts gate the security-relevant subsets that are green.

## Tests run in Batch D

- CSV-cap regressions: Main Batch C **4 passed**, Pilot Batch C **8 passed**.
- Grep gates locally: Pilot `detail=str(` in `app/api` = **0**, Pilot `console.error/warn(` in `frontend/src` = **0**.
- Live DB hashes unchanged: Main `762dbbf7…2747`, Pilot `7096f276…`.
