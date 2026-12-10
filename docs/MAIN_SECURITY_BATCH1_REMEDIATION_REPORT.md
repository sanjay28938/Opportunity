# OpportunityAI Main — Security Remediation Batch 1 Report

**Date:** 2026-12-08  
**Scope:** Approved Batch 1 Findings (`SEC-001`, `SEC-003`, `SEC-004`, `SEC-005`, `SEC-006`, `SEC-007`)  
**Workspace:** `D:\Opportunity` (Main only)

---

## 1. Preflight & Integrity Verification

1. **Git State:** Branch `integration/phase1-phase2-mastery` at `HEAD` `02fa0a1ec81c4631443a82fbafc91ead3b843f70`. Pre-existing modified/untracked files preserved; no Git reset, clean, commit, push, merge, or rebase performed.
2. **Database Integrity (Read-Only Reconciliation):**
   - Baseline before Batch 1 edits: `88,674,304` bytes, SHA-256 `248B8042093C4B5C97FBE9EB2B3665490042C09BBF4185BBEE3F7AC5628FB8F1`, `PRAGMA integrity_check` -> `ok`.
   - Verification after Batch 1 edits & tests: `88,674,304` bytes, SHA-256 `248B8042093C4B5C97FBE9EB2B3665490042C09BBF4185BBEE3F7AC5628FB8F1`, `PRAGMA integrity_check` -> `ok` (zero difference).
3. **Cold Backup Created & Verified:**
   - [opportunity_pre_sec_batch1_20261208_220217.db](file:///D:/Opportunity/backend/backups/opportunity_pre_sec_batch1_20261208_220217.db) (`88,674,304` bytes, SHA-256 matched live DB identically).
4. **Main / Pilot Isolation:**
   - Main `.env` verified pointing exclusively to `DATABASE_URL=sqlite:///./opportunity.db`.
   - Pilot (`D:\Opportunity-Pilot`, ports `8001` / `3001`) remained completely untouched.

---

## 2. Findings Fixed & Files Changed

### Files Modified / Added
1. [talent.py](file:///D:/Opportunity/backend/app/api/talent.py) (`SEC-001`)
2. [talent_discovery_service.py](file:///D:/Opportunity/backend/app/services/talent_discovery_service.py) (`SEC-001`)
3. [projects.py](file:///D:/Opportunity/backend/app/api/projects.py) (`SEC-003`)
4. [project_service.py](file:///D:/Opportunity/backend/app/services/project_service.py) (`SEC-003`)
5. [recruitment.py](file:///D:/Opportunity/backend/app/api/recruitment.py) (`SEC-004`)
6. [recruitment_service.py](file:///D:/Opportunity/backend/app/services/recruitment_service.py) (`SEC-004`)
7. [adaptive.py](file:///D:/Opportunity/backend/app/api/adaptive.py) (`SEC-005`)
8. [badges.py](file:///D:/Opportunity/backend/app/api/badges.py) (`SEC-006`)
9. [idea_board_service.py](file:///D:/Opportunity/backend/app/services/idea_board_service.py) (`SEC-007`)
10. [api.ts](file:///D:/Opportunity/frontend/src/lib/api.ts) (`SEC-004` — optional `college_code?: string` type update for `getColleges`)
11. [page.tsx](file:///D:/Opportunity/frontend/src/app/hr/requests/new/page.tsx) (`SEC-004` — removed `[college_code]` display from HR college dropdown)
12. [test_security_batch1.py](file:///D:/Opportunity/backend/tests/test_security_batch1.py) (new isolated security regression suite)

---

## 3. Authorization Rules Implemented & Before / After Behavior

| Finding | Before (Vulnerable) | After (Fixed) |
|---|---|---|
| **`SEC-001` Talent API** | All 9 `/api/talent/*` endpoints used `get_current_user`; students/`hr_pending` could register companies, post jobs under arbitrary `company_id`, search all candidates, and send invitations. | `POST /companies`, `GET /companies`, `POST /jobs`, `POST /invitations` enforce `require_hr` and `TalentDiscoveryService.verify_company_ownership` (`created_by_user_id == current_user.id` unless `head_admin`); `GET /search` enforces `require_hr_or_admin` + institutional scoping for `college_admin`; `POST /jobs/{id}/apply` & `GET /my-applications` enforce `require_student`; `GET /jobs*` blocks `hr_pending` (`403`) and scopes `hr` to own company jobs. |
| **`SEC-003` Project Review** | Any authenticated user except `project.user_id` could submit `review_type="FACULTY"` and `decision="APPROVED"`, immediately setting `StudentProject.status="verified"`. `submit_project_milestone` leaked uncaught `SecurityViolationException` (`500`). | `review_project_submission` restricts `FACULTY`/`ADMIN` reviews strictly to `head_admin` or matching-college `college_admin` (`403` otherwise) and requires `status == "submitted"` for verification. `PEER` reviews are restricted to same-college students and record rubric feedback only without altering `project.status`. `submit_project_milestone` catches `SecurityViolationException` as `403`. |
| **`SEC-004` Recruitment & `college_code`** | `/recruitment/colleges` allowed any authenticated user and exposed `college_code`; competing HRs could read/mutate rival requests, candidates, shortlists, assessments, and interviews; `college_admin` could read cross-college shortlists and portfolios (including `college_code`). | `/recruitment/colleges` requires `require_hr_or_admin`, scopes `college_admin` to own college, and omits `college_code`. Shared `verify_request_access` enforces HR company/`hr_user_id` ownership and `college_admin` institution scoping across `/requests/{id}*`, `/shortlist`, `/assessments`, and `/interviews*`. Shortlist/assessment/interview target students are validated against approved shortlist / college scope. `/admin/shortlists` and `/candidates/{id}/portfolio` enforce college ownership for `college_admin`, approved shortlist ownership for `hr`, and set `college_code=None`. |
| **`SEC-005` Adaptive Profile** | `/api/adaptive/evaluate-tier` and `/spaced-reviews/schedule` checked only `current_user.role == "student"`, letting `hr`, `hr_pending`, and cross-college `college_admin` mutate any `payload.user_id`. | Added `_resolve_target_user_id`: students receive `403` if `payload.user_id != current_user.id`; `college_admin` restricted to `student` targets inside own `college_id`; `head_admin` permitted globally; `hr`/`hr_pending` rejected (`403`). |
| **`SEC-006` Competency Profile** | `GET /api/badges/competency-profile/{user_id}` allowed any authenticated user to read any user's profile. | Permits `user_id == current_user.id`, `head_admin`, same-college `college_admin`, and approved `hr` ONLY if the student is on an approved shortlist for that HR/company; rejects peers, cross-college admins, and `hr_pending` (`403`). |
| **`SEC-007` Idea Board Isolation** | `idea_board_service.py` treated `college_admin` equivalently to `head_admin` across `get_idea_detail`, `update_idea`, moderation, team spaces, and `_build_author_info`, exposing cross-college private/anonymous author details (`real_name`, `real_email`). | Added `_is_college_scoped_admin` and role gate in `_resolve_college_id` (blocking `hr`/`hr_pending` with `403`) across `list_ideas`, `_build_author_info`, `get_idea_detail`, `update_idea`, reactions/comments/join-requests/team-space/updates, `submit_report`, `review_report`, `feature_idea`, and `moderate_idea_status`. Cross-college `college_admin` is rejected (`404`/`403`) while same-college `college_admin` and `head_admin` retain legitimate moderation/anonymity oversight. |

---

## 4. Verification Results

### Backend Isolated Test Suites (`38` passed, `0` failed, `0` skipped)
Executed inside `D:\Opportunity\backend` via `D:\Opportunity\backend\.venv\Scripts\python.exe -m pytest`:
- `tests/test_security_batch1.py`: `6/6` passed (`test_sec001_talent_api_rbac_and_ownership`, `test_sec003_project_review_authorization`, `test_sec004_recruitment_cross_tenant_and_college_code`, `test_sec005_adaptive_profile_user_scoping`, `test_sec006_competency_profile_idor`, `test_sec007_idea_board_college_isolation_and_anonymity`)
- `tests/test_talent_discovery_phase6.py`: `4/4` passed
- `tests/test_recruitment_workflow.py`: `1/1` passed
- `tests/test_badges_and_profiles_phase4.py`: `5/5` passed
- `tests/test_adaptive_learning_phase3e.py`: `7/7` passed
- `tests/test_project_cui_bridge.py`: `4/4` passed
- `tests/test_idea_board.py`: `11/11` passed

### Frontend TypeScript Check
- `npx tsc --noEmit` in `D:\Opportunity\frontend`: exited with code `0` (`0` errors).

---

## 5. Unresolved / Deferred Items (Out of Batch 1 Scope)

- Unapproved findings (`SEC-002`, `SEC-008`, `SEC-009`, `SEC-010`, `SEC-011`, `SEC-012`, `SEC-013`, `SEC-014`, `SEC-015`, `SEC-016`) remain intentionally untouched awaiting separate batch approval.
- Note: [admin/hr-approvals/page.tsx](file:///D:/Opportunity/frontend/src/app/admin/hr-approvals/page.tsx) still lets `college_admin` view the HR approvals UI page (matching existing `require_admin` on `GET /recruitment/admin/hr-requests`), though `approve`/`reject` remain restricted to `head_admin`.
- Work stopped after Batch 1 as instructed; ready for review before proceeding to Batch 2.
