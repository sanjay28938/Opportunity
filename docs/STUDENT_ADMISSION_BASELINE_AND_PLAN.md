# OpportunityAI Main — Student Admission, College Access, Domain Release & Performance Rankings: Baseline & Implementation Plan

**Captured:** 2026-12-13 19:53 IST  
**Scope:** `D:\Opportunity` (Main only; `D:\Opportunity-Pilot` untouched). Separate security-audit programme remains paused.

## 1. Baseline Snapshot

| Artifact | Value |
|---|---|
| Git `HEAD` | `af316cf7ece1bf4217fc24c60b8ad7ba0158c0e1` |
| `backend/opportunity.db` Size | `100,335,616` bytes |
| `backend/opportunity.db` SHA-256 | `274b019f26072f4d90c834c8cda436f0a13e7be66c10027e56444f3e9f843dd8` |
| `PRAGMA integrity_check` | `('ok',)` |
| Current DB `alembic_version` | `026_agent_system` (Repo head: `027_batch_f_refresh_and_reset_tokens`) |
| Registered Colleges | `45` (e.g., `1`: `Demo Institute of Technology` / `CAMPUS-2026`) |
| Career Domains | `11` (`1..11`; all have `26` `curriculum_weeks`, `1..4` have `26` `curriculum_units`) |
| User Role Counts | `student=71`, `head_admin=24`, `hr=20`, `hr_pending=6`, `college_admin=3` (`124` total) |

## 2. Reusable Components Identified

- **Auth & RBAC:** `backend/app/api/auth.py`, `backend/app/services/auth_service.py`, `backend/app/api/deps.py`, `frontend/src/lib/routeSecurity.ts`, `frontend/src/middleware.ts`, `frontend/src/app/api/backend/[...path]/route.ts`.
- **Colleges & Audits:** `backend/app/models/college.py`, `backend/app/models/audit_log.py`, `backend/app/services/audit_service.py`, `backend/app/api/admin_colleges.py`.
- **Curriculum & Sets:** `backend/app/models/curriculum.py`, `backend/app/models/curriculum_engine.py` (`StudentPath`, `StudentPathSet`, `CurriculumUnit`), `backend/app/services/curriculum_service.py`, `backend/app/services/curriculum_splitter_service.py`, `backend/app/api/domains.py`.
- **Understanding (CUI):** `backend/app/models/understanding.py` (`ConceptUnderstandingRecord`), `backend/app/services/understanding_service.py` (authoritative weights: Transfer `0.35`, Debug `0.25`, Prediction `0.20`, Retention `0.20`).
- **Dashboards & UI System:** `DESIGN_SYSTEM.md`, `frontend/src/app/(auth)/signup/page.tsx`, `frontend/src/app/admin/page.tsx`, `frontend/src/app/college/dashboard/page.tsx`, `frontend/src/app/onboarding/page.tsx`, `frontend/src/app/dashboard/page.tsx`.

## 3. Staged Implementation Plan

1. **Stage 1 — Schema, Models & Clone Migration:** Add `User.university_registration_number`, `User.admission_status`, `StudentAdmissionApplication`, `CollegeDomainAccess`, and `CollegeLearningSetRelease` via Alembic `028_student_admission_college_access` (chaining from `027_batch_f_refresh_and_reset_tokens`) and test upgrade/downgrade on a disposable copy of `opportunity.db`.
2. **Stage 2 — Admission Workflow & Strict Gating:** Enforce `PENDING_APPROVAL` on signup, allow status-screen login only for unapproved/rejected/suspended students, block all protected learning/onboarding/diagnostic/project/assessment APIs in `deps.py`, implement atomic/idempotent Head Admin approval, rejection, suspension, reactivation, and college transfer with audit logging, and lock student profile college changes.
3. **Stage 3 — College-Specific Domain & Set Releases:** Implement per-college domain enable/disable and per-college set (`unlocked`/`locked`/`scheduled`) release endpoints + audit history, and enforce both server-side across curriculum, profile domain change, onboarding, and diagnostic flows.
4. **Stage 4 — CUI-Based Performance & Rankings:** Reuse `ConceptUnderstandingRecord` CUI methodology (`0.35`/`0.25`/`0.20`/`0.20`), domain mapping, evidence completeness (`ESTABLISHED`, `PROVISIONAL`, `INSUFFICIENT_EVIDENCE`), and tie-breaking for strictly scoped College Admin rankings and cross-college Head Admin rankings.
5. **Stage 5 — Bright-Only UI Integration:** Update `/signup`, add `/pending-approval`, update `routeSecurity.ts` + `middleware.ts`, and integrate Admission Review, College Domain & Set Releases, and Cross-College Rankings tabs into `/admin` plus Student Performance Rankings into `/college/dashboard` and domain filtering in `/onboarding` + `/dashboard`.
6. **Stage 6 — Comprehensive Testing & Reports:** Add backend and frontend tests, run full verification suites (`pytest`, `node --test`, `tsc --noEmit`, `npm run build`), verify `opportunity.db` untouched, and produce the 5 required reports in `docs/`.
