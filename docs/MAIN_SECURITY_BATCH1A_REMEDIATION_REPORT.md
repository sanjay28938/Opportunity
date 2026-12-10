# OpportunityAI Main — Security Batch 1A: Residual Authorization Remediation Report

**Scope:** OpportunityAI Main (`D:\Opportunity`)  
**Batch:** Security Remediation Batch 1A (Residual Authorization Fixes)  
**Date:** 2026-12-08  
**Branch / HEAD:** `integration/phase1-phase2-mastery` @ `02fa0a1ec81c4631443a82fbafc91ead3b843f70`  

---

## 1. Executive Summary

All three narrowly scoped residual authorization gaps identified during Security Batch 1 Final Verification, along with a `PermissionError` handling defect discovered while writing the requested cross-company HTTP test for `GET /api/talent/jobs/{job_id}`, have been implemented, verified via isolated HTTP regression tests (`32 passed, 0 failed, 0 skipped`), and typechecked on the frontend (`npx tsc --noEmit` exit code `0`).

No live database records, migrations, Git history, or Pilot services (`D:\Opportunity-Pilot`, ports `8001`/`3001`) were modified or disrupted.

---

## 2. Implemented Fixes

### 2.1 Student Recruitment Request IDOR (`SEC-004` Residual)
- **Files Modified:**
  - `D:\Opportunity\backend\app\services\recruitment_service.py`
  - `D:\Opportunity\backend\app\api\recruitment.py`
- **Root Cause:** Student preparation, tailored resume, checklist, topic module, practice submission, project defense, and mock-interview routes under `/recruitment/student/jobs/{request_id}/*` accepted client-supplied `request_id` (and `session_id` for mock interviews) without verifying shortlist membership, shortlist approval status, or student consent. Unshortlisted requests either succeeded or leaked existence via `get_recruitment_request`.
- **Fix Implemented:**
  - Added shared helper `verify_student_shortlist_access(db, student_user, request_id)` in `recruitment_service.py`, enforcing:
    1. Caller has `role == "student"`.
    2. `RecruitmentRequest.id == request_id` exists.
    3. `ShortlistCandidate.student_id == student_user.id` AND `ShortlistCandidate.recruitment_request_id == request_id`.
    4. `ShortlistCandidate.status == "approved"` AND `RecruitmentShortlist.status == "approved"`.
    5. `ShortlistCandidate.student_consent` is either `NULL` or `!= "declined"`.
  - Raises a uniform, non-disclosing `HTTP 404` (`"Recruitment opportunity not found or not authorized."`) across both nonexistent and unauthorized drives to prevent existence oracles.
  - Enforced `verify_student_shortlist_access` across all student preparation service functions (`generate_preparation_roadmap`, `get_or_create_student_preparation`, `update_student_checklist` via prep helper, `generate_jd_tailored_resume`, `get_student_tailored_resume`, `update_student_tailored_resume`, `regenerate_resume_section`, `add_resume_external_item`, `approve_student_resume`, `get_topic_learning_module`, `evaluate_practice_attempt`, `get_project_defense_guide`, `start_mock_interview`, `evaluate_mock_interview_answer`, `get_mock_interview_session`) and router endpoints (`/student/jobs/{request_id}/preparation-roadmap`, `/roadmap/generate`, `/mock-interview/submit`, `/mock-interview/{session_id}`).
  - Updated `evaluate_mock_interview_answer` and `get_mock_interview_session` (plus router callers in `recruitment.py`) to bind `session.recruitment_request_id == request_id` (`request_id` optional parameter preserves backward compatibility for direct service callers).

### 2.2 HR Access Request Listing Least-Privilege (`SEC-004` Residual)
- **Files Modified:**
  - `D:\Opportunity\backend\app\api\recruitment.py`
  - `D:\Opportunity\frontend\src\app\admin\hr-approvals\page.tsx`
- **Root Cause:** `HRAccessRequest` represents platform-wide employer onboarding with no `college_id` column, and approval/rejection routes already required `head_admin`. However, `GET /recruitment/admin/hr-requests` used `require_admin`, and the frontend guard in `admin/hr-approvals/page.tsx` allowed `college_admin`, exposing private recruiter contact details platform-wide to institution-level admins.
- **Fix Implemented:**
  - Restricted `GET /recruitment/admin/hr-requests` in `backend/app/api/recruitment.py` from `require_admin` to `require_head_admin`.
  - Updated the client route guard in `frontend/src/app/admin/hr-approvals/page.tsx` from `user.role !== "head_admin" && user.role !== "college_admin"` to `user.role !== "head_admin"` (consistent with `Navbar.tsx`).

### 2.3 Idea Report Target Consistency (`SEC-007` Residual)
- **Files Modified:**
  - `D:\Opportunity\backend\app\api\idea_board.py`
  - `D:\Opportunity\backend\app\services\idea_board_service.py`
- **Root Cause:** `POST /ideas/{idea_id}/report` forwarded `payload` to `idea_board_service.submit_report` without passing or checking `idea_id`, permitting `payload.target_id != idea_id` or reporting a comment/update attached to a different idea.
- **Fix Implemented:**
  - Passed `idea_id=idea_id` from `submit_report` in `app/api/idea_board.py` into `idea_board_service.submit_report`.
  - Updated `idea_board_service.submit_report` to reject `payload.target_type == "idea"` with `payload.target_id != idea_id` (`HTTP 400`), and for `"comment"` / `"update"` targets to first enforce college scope (`HTTP 404` non-disclosing across colleges) and then reject `target.idea_id != idea_id` (`HTTP 400`) before creating any `Report` row.

### 2.4 Talent Cross-Company Job Read Error Translation (`SEC-001` HTTP Fix)
- **Files Modified:**
  - `D:\Opportunity\backend\app\api\talent.py`
- **Root Cause:** During HTTP regression testing of cross-company `GET /api/talent/jobs/{job_id}`, `get_job` called `TalentDiscoveryService.verify_company_ownership(...)` without catching `PermissionError`, causing an unhandled exception (`500`) instead of `HTTP 403`.
- **Fix Implemented:**
  - Caught `PermissionError` in `get_job` (`app/api/talent.py`) and returned `HTTP 403 Forbidden`.

---

## 3. Isolated Regression Verification

Added `D:\Opportunity\backend\tests\test_security_batch1a.py` using an isolated in-memory SQLite database (`StaticPool`, `AI_MOCK_MODE=True`) without touching `opportunity.db`.

| Test File | Scope | Result |
|---|---|---|
| `tests/test_security_batch1a.py` | 5 HTTP tests covering student recruitment prep IDOR + cross-drive `request_id` isolation, `head_admin`-only `/recruitment/admin/hr-requests`, idea report target consistency, positive `POST /api/talent/companies` + cross-company `GET /api/talent/jobs/{id}` (`403`), and unauthorized `POST /projects/{id}/milestones/{index}/submit` (`403`/`404`) | **5 passed** |
| `tests/test_security_batch1.py` | SEC-001, SEC-003..SEC-007 HTTP authorization suite | **6 passed** |
| `tests/test_student_recruitment_prep.py` | Legitimate shortlisted student 3-JD preparation workflow | **1 passed** |
| `tests/test_recruitment_workflow.py` | End-to-end campus recruitment approval & shortlist workflow | **1 passed** |
| `tests/test_idea_board.py` | Idea board college isolation, nickname privacy, moderation & reporting | **11 passed** |
| `tests/test_talent_discovery_phase6.py` | Talent company/job lifecycle, search, applications, invitations | **4 passed** |
| `tests/test_project_cui_bridge.py` | Project milestone evaluation and CUI evidence ledger | **4 passed** |

**Pytest Summary:** `32 passed, 0 failed, 0 skipped` (`.\.venv\Scripts\python.exe -m pytest -vv -rs ...`).  
**Frontend Typecheck:** `npx tsc --noEmit` in `D:\Opportunity\frontend` exited with code `0` (clean).

---

## 4. Safety & Isolation Checks

- **Main Live Database (`D:\Opportunity\backend\opportunity.db`):**
  - Size: `88,674,304` bytes (unchanged)
  - SHA-256: `248B8042093C4B5C97FBE9EB2B3665490042C09BBF4185BBEE3F7AC5628FB8F1` (unchanged vs pre-Batch 1A baseline)
  - `PRAGMA integrity_check`: `('ok',)`
- **Pre-Remediation Cold Backup:** `D:\Opportunity\backend\backups\opportunity_pre_sec_batch1_20261208_220217.db` (`88,674,304` bytes)
- **Git State:** Uncommitted working tree preserved on `integration/phase1-phase2-mastery` @ `02fa0a1ec81c4631443a82fbafc91ead3b843f70`
- **Pilot Services & Workspace:** Untouched (`127.0.0.1` ports `8000=True, 3000=True, 8001=True, 3001=True`)
- **Next Gate:** Batch 1A is complete; awaiting explicit user approval before starting Batch 2 (`SEC-002`, `SEC-008`..`SEC-016`).
