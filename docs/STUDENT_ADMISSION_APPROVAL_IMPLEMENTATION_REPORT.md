# Student Admission & College Approval Implementation Report

**Scope:** OpportunityAI Main (`D:\Opportunity`)  
**Status:** Feature Code, Clone Migration Validation, Backend/Frontend Regression Tests, and Production Build Complete (Live DB Migration & Live Service Activation Pending Owner Approval)  
**Baseline Date:** 2026-12-13  

---

## 1. Executive Summary

Student registration, Head Admin admission review, verified campus-code resolution, atomic/idempotent approval, status-based access gating, and audited college transfers have been implemented end-to-end across FastAPI (`backend/`) and Next.js (`frontend/`), preserving all existing student records and Main/Pilot isolation.

Key guarantees implemented:
1. Students registering through `/signup` (`POST /auth/signup`) must provide Full Name, Email, **University Registration Number**, **College/Campus Code**, Password, and Consent.
2. Newly registered students are created with `admission_status = "PENDING_APPROVAL"` and `college_id = None`, alongside an authoritative `StudentAdmissionApplication` record (`student_admission_applications`). Knowing a valid campus code never auto-approves a student.
3. Unapproved students (`PENDING_APPROVAL`, `REJECTED`, `SUSPENDED`) can sign in only to view `/pending-approval` (`GET /admission/status`). Both Next.js middleware (`frontend/src/middleware.ts` + `frontend/src/lib/routeSecurity.ts`) and FastAPI dependencies (`backend/app/api/deps.py`) block unapproved students (`HTTP 403`) from onboarding, diagnostics, lessons, plans, projects, AI assistant, and learning APIs.
4. Only a `head_admin` can approve, reject, suspend/revoke, reactivate, or transfer a student's verified college assignment (`POST /admin/admissions/{application_id}/approve`, `.../reject`, `.../suspend`, `.../reactivate`, `POST /admin/students/{student_id}/transfer-college`).
5. Students cannot change their `college_id` or `Profile.college_name` through self-service profile updates (`PUT /profile`).

---

## 2. Database Schema & Alembic Migration (`028_student_admission_college_access`)

- **Model Updates:**
  - [user.py](file:///d:/Opportunity/backend/app/models/user.py): Added `university_registration_number` (`String(64) | None`, indexed) and `admission_status` (`String(30)`, `server_default="APPROVED"`, indexed).
  - [admission.py](file:///d:/Opportunity/backend/app/models/admission.py): Added:
    - `StudentAdmissionApplication` (`student_admission_applications`): `user_id` (unique FK `users.id`), `submitted_full_name`, `submitted_email`, `university_registration_number`, `submitted_college_code`, `status`, `assigned_college_id` (FK `colleges.id`), `reviewed_by_user_id` (FK `users.id`), `reviewed_at`, `decision_reason`, `validation_note`, timestamps.
    - `CollegeDomainAccess` (`college_domain_access`) and `CollegeLearningSetRelease` (`college_learning_set_releases`).
  - [__init__.py](file:///d:/Opportunity/backend/app/models/__init__.py): Exported all three admission/access models.
- **Migration:** [028_student_admission_college_access.py](file:///d:/Opportunity/backend/alembic/versions/028_student_admission_college_access.py) (`revision = "028_student_admission_college_access"`, `down_revision = "027_batch_f_refresh_and_reset_tokens"`).
- **Safe Backwards Compatibility:** Setting `users.admission_status` `server_default="APPROVED"` ensures all 124 existing live users (`student=71`, `head_admin=24`, `hr=20`, `hr_pending=6`, `college_admin=3`) retain their historical access untouched once migrated, while `create_user()` explicitly assigns `admission_status="PENDING_APPROVAL"` and `college_id=None` to every newly registered student.

---

## 3. Backend Implementation

### 3.1 Campus Code Validation & Lifecycle Service
Implemented in [admission_service.py](file:///d:/Opportunity/backend/app/services/admission_service.py):
- `normalize_registration_number`: Normalizes whitespace and enforces uppercase alphanumeric registration numbers (`2`–`63` characters, `/`, `-`, `_` allowed).
- `resolve_campus_code_for_admission`: Validates submitted campus code against `colleges` and classifies into:
  - `matched_active` — uniquely resolves to an active college (`College.status == "active"`).
  - `unmapped` — does not match any college.
  - `inactive_college` — college exists but is inactive.
  - `ambiguous` — matches multiple college rows.
- `create_application_for_signup`: Persists the pending application and logs audit action `student_application_submitted`.
- `approve_student_application`:
  - Re-validates the submitted campus code; refuses `unmapped`, `inactive_college`, or `ambiguous` codes (`HTTP 400`), keeps status pending, and never assigns a fallback college.
  - Idempotent when already `APPROVED` with matching `college_id`.
  - Sets `User.college_id`, `User.admission_status = "APPROVED"`, updates `Profile.college_name` if a profile exists, records approving `reviewed_by_user_id` and `reviewed_at`, and logs `student_admission_approved`.
- `reject_student_application`, `suspend_student_application`, `reactivate_student_application`:
  - Record reviewer, timestamp, and reason; `suspend_student_application` revokes active refresh tokens via `invalidate_user_tokens()`.
  - Audit actions logged: `student_admission_rejected`, `student_admission_suspended`, `student_admission_reapproved`.
- `transfer_student_college`:
  - Head Admin-only endpoint (`POST /admin/students/{student_id}/transfer-college`) that validates an active target college (`target_college_id` or `college_code`), updates `User.college_id`, `StudentAdmissionApplication.assigned_college_id`, and `Profile.college_name`, and writes an immutable `student_college_transferred` audit entry capturing previous and target colleges plus reason.

### 3.2 Authentication, Profile Lock & API Endpoints
- [schemas/auth.py](file:///d:/Opportunity/backend/app/schemas/auth.py), [services/auth_service.py](file:///d:/Opportunity/backend/app/services/auth_service.py), [api/auth.py](file:///d:/Opportunity/backend/app/api/auth.py): `SignupRequest` requires `university_registration_number`; `UserResponse` & `TokenResponse` expose `admission_status` and `university_registration_number`; `/auth/login` allows pending/rejected/suspended students to authenticate cleanly solely to view their admission status.
- [api/deps.py](file:///d:/Opportunity/backend/app/api/deps.py): Enforces `admission_status == "APPROVED"` across protected endpoints for `student` accounts, allowing only `/auth/me`, `/auth/logout`, `/auth/refresh`, `/auth/change-password`, and `/admission/status` before approval.
- [services/profile_service.py](file:///d:/Opportunity/backend/app/services/profile_service.py): Prevents students from spoofing `Profile.college_name` when `user.college_id` is assigned by resolving the authoritative `College.name` server-side.
- [api/admission.py](file:///d:/Opportunity/backend/app/api/admission.py) & [main.py](file:///d:/Opportunity/backend/app/main.py): Exposed and registered:
  - `GET /admission/status`
  - `GET /admin/admissions`
  - `POST /admin/admissions/{application_id}/approve`
  - `POST /admin/admissions/{application_id}/reject`
  - `POST /admin/admissions/{application_id}/suspend`
  - `POST /admin/admissions/{application_id}/reactivate`
  - `POST /admin/students/{student_id}/transfer-college`

---

## 4. Frontend Integration (Bright-Only UI)

- **Registration & Status Experience:**
  - [signup/page.tsx](file:///d:/Opportunity/frontend/src/app/(auth)/signup/page.tsx): Added required **University Registration Number** field and routes registered students to `/pending-approval`.
  - [login/page.tsx](file:///d:/Opportunity/frontend/src/app/(auth)/login/page.tsx): Routes authenticated students whose `admission_status !== "APPROVED"` directly to `/pending-approval`.
  - [pending-approval/page.tsx](file:///d:/Opportunity/frontend/src/app/pending-approval/page.tsx): Dedicated bright-mode screen showing exact admission status (`PENDING_APPROVAL`, `REJECTED`, `SUSPENDED`, or `APPROVED` continue action), submitted university registration number, campus code/college verification state, rejection/suspension reason, refresh status button, and sign out.
- **Navigation & Route Protection:**
  - [routeSecurity.ts](file:///d:/Opportunity/frontend/src/lib/routeSecurity.ts) & [middleware.ts](file:///d:/Opportunity/frontend/src/middleware.ts): Verified session check includes `admission_status`; `evaluateRouteAccess()` redirects unapproved students attempting to visit `/dashboard`, `/onboarding`, `/diagnostic`, `/my-learning`, `/curriculum`, `/projects`, `/plans`, etc. back to `/pending-approval`.
  - [Navbar.tsx](file:///d:/Opportunity/frontend/src/components/Navbar.tsx) & [AgentDockButton.tsx](file:///d:/Opportunity/frontend/src/components/agents/AgentDockButton.tsx): Hide learning links and Agent Console dock when `user.role === "student" && user.admission_status !== "APPROVED"`.
- **Head Admin Admission Review (Reusing `/admin`):**
  - [AdmissionsReviewSection.tsx](file:///d:/Opportunity/frontend/src/components/admin/AdmissionsReviewSection.tsx) & [admin/page.tsx](file:///d:/Opportunity/frontend/src/app/admin/page.tsx): Integrated **Student Admissions & Transfers** tab into the existing Head Admin dashboard with search (name, email, reg number, campus code), status filter pills (`PENDING_APPROVAL`, `APPROVED`, `REJECTED`, `SUSPENDED`), campus-code resolution badges, Approve / Reject / Suspend / Reactivate workflows, and verified College Transfer modal.
- **Locked Onboarding College:**
  - [onboarding/page.tsx](file:///d:/Opportunity/frontend/src/app/onboarding/page.tsx): Displays assigned college read-only based on verified backend assignment instead of editable campus input.
