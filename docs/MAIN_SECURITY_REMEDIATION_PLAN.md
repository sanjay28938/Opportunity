# OpportunityAI Main — Security Remediation Plan

**Baseline Report:** [MAIN_SECURITY_AUDIT_REPORT.md](file:///D:/Opportunity/docs/MAIN_SECURITY_AUDIT_REPORT.md)  
**Target Workspace:** `D:\Opportunity`  
**Strategy:** Small, independently testable repair batches ordered strictly by exploitability and blast radius (**Batch 1: Critical -> Batch 2: High -> Batch 3: Medium -> Batch 4: Low & Hygiene**), preserving all existing student records, curriculum progress, and API contracts for valid clients.

---

## Batch 1 — Critical Authorization & Academic Integrity Fixes (Immediate Blockers)

**Goal:** Eliminate unauthenticated/cross-role abuse of hiring workflows, fake CUI mastery forging, fraudulent project approvals, and cross-tenant recruitment data exposure.

### 1.1 (`SEC-001`) Lock Down `/api/talent/*` RBAC & Company Ownership
- **Target Files:** `D:\Opportunity\backend\app\api\talent.py`, `D:\Opportunity\backend\app\services\talent_discovery_service.py`
- **Planned Changes:**
  - Replace `get_current_user` with `require_hr` (or `require_hr_or_admin` where appropriate) on `POST /companies`, `POST /jobs`, `GET /search`, and `POST /invitations`.
  - Enforce that `hr` callers can only create `JobPosting` records or send `CandidateInvitation` records for a `Company` owned/associated with `current_user.id` (never arbitrary `company_id` query param without ownership verification).
  - Restrict `GET /jobs` / `POST /jobs/{id}/apply` to active students (`require_student`) for viewing/applying, and redact/gate `GET /search` PII behind verified enterprise/HR role checks.
- **Verification:** Positive tests for approved HR on own company and student applying to active job; negative `403` tests for `student`, `hr_pending`, and cross-company `hr`.

### 1.2 (`SEC-002`) Eliminate Client-Trusted CUI Evidence Forgery
- **Target Files:** `D:\Opportunity\backend\app\api\understanding.py` (`submit_understanding_evidence`), `D:\Opportunity\backend\app\services\understanding_service.py`
- **Planned Changes:**
  - Disallow arbitrary student-submitted `score` and `passed` values on `POST /curriculum/understanding/evidence` (require server-side grading challenge/evaluation or restrict direct evidence overrides to `head_admin`).
  - Route student transfer/debug/prediction assessments through server-controlled evaluation endpoints (e.g., `auto_grader_service` or signed server challenge tokens) that compute `score` and `passed` exclusively on the backend before calling `record_understanding_evidence`.
- **Verification:** Confirm `student` calling `POST /curriculum/understanding/evidence` with self-asserted `score=1.0` returns `403` (or requires valid server evaluation), while verified server-graded tasks/challenges still advance CUI cleanly.

### 1.3 (`SEC-003`) Enforce Reviewer Authority & Peer Eligibility on Project Reviews
- **Target Files:** `D:\Opportunity\backend\app\api\projects.py` (`review_project`, `submit_project_milestone`), `D:\Opportunity\backend\app\services\project_service.py`
- **Planned Changes:**
  - Restrict `review_type in ("FACULTY", "ADMIN")` strictly to `head_admin` or `college_admin` belonging to `project.user.college_id` (`403` otherwise).
  - Restrict `review_type == "PEER"` to `student` accounts matching peer-review eligibility rules, and prevent `PEER` reviews alone from flipping `StudentProject.status` directly to `"verified"` (require server-verified milestone/defense completion + authorized verification).
  - Catch `SecurityViolationException` in `submit_project_milestone` and return `403` cleanly instead of `500`.
- **Verification:** Confirm `hr_pending` and unauthorized `student` get `403` on `/projects/{id}/review` with `FACULTY`; confirm cross-college `college_admin` gets `403`.

### 1.4 (`SEC-004`) Enforce Multi-Tenant Isolation & Secret Hygiene in Recruitment
- **Target Files:** `D:\Opportunity\backend\app\api\recruitment.py`, `D:\Opportunity\backend\app\services\recruitment_service.py`
- **Planned Changes:**
  - Strip `college_code` from `GET /recruitment/colleges` (return only `id`, `name`, `city`, `status`) and omit `college_code` / `hmac_signature` substrings from `get_candidate_portfolio_for_hr`; restrict `/recruitment/colleges` to approved `hr`/`admin` roles (`require_hr_or_admin`).
  - Enforce `rec_req.hr_user_id == current_user.id` (or matching verified `company_id`) for `hr` on `get_recruitment_request`, `match_candidates`, `submit_shortlist`, `get_request_shortlist`, `create_assessment`, `list_assessments`, `schedule_interview`, `update_interview`, and `list_interviews`.
  - Enforce `college_admin` college scoping on `/admin/shortlists` (only shortlists targeting their college or students from their college) and on `get_candidate_portfolio_for_hr` (`student.college_id == current_user.college_id`), while restricting `hr` portfolio access only to shortlisted/consented candidates under that HR's active recruitment request.
- **Verification:** Cross-company HR isolation tests (`403`/`404`) and cross-college `college_admin` isolation tests across all `/recruitment/*` routes + payload assertions confirming absence of `college_code`.

---

## Batch 2 — High-Severity Cross-Tenant IDOR, Runner Integrity & Auth Hardening

**Goal:** Close remaining cross-user/cross-college IDORs, fix containerized project test grading, and harden signing/session lifecycle.

### 2.1 (`SEC-005`, `SEC-006`, `SEC-007`) Close Remaining Adaptive, Badge, and Idea Board IDORs
- **Target Files:** `D:\Opportunity\backend\app\api\adaptive.py`, `D:\Opportunity\backend\app\api\badges.py`, `D:\Opportunity\backend\app\services\idea_board_service.py`
- **Planned Changes:**
  - `adaptive.py`: Restrict `evaluate_tier` and `schedule_spaced_review` to `current_user.id` for `student`, `target_student.college_id == current_user.college_id` for `college_admin`, and global for `head_admin`; block `hr` and `hr_pending` (`403`).
  - `badges.py`: Guard `GET /api/badges/competency-profile/{user_id}` to `user_id == current_user.id`, `head_admin`, or same-college `college_admin` (`403` for peers / unauthorized HR).
  - `idea_board_service.py`: Require `idea.college_id == user.college_id` when `user.role == "college_admin"` in `get_idea_detail`, `update_idea`, and all `college_ideas` handlers.
- **Verification:** Isolated `TestClient` matrix checking same-college vs cross-college vs `hr_pending` across all three endpoints.

### 2.2 (`SEC-008`) Replace Dummy Docker Pass Stub in `project_runner_service.py`
- **Target Files:** `D:\Opportunity\backend\app\services\project_runner_service.py`
- **Planned Changes:**
  - Replace the `sys.exit(0)` container stub with template-driven server-controlled test suite execution (mounted `:ro`) inside `--network none --cap-drop=ALL --security-opt=no-new-privileges`, failing closed (`passed=False`) whenever no authoritative test suite exists for the milestone.
- **Verification:** Unit tests mocking container exit codes and verifying failing user code fails grading deterministically.

### 2.3 (`SEC-009`) Production `SECRET_KEY` Guard, Key Separation & Token Revocation
- **Target Files:** `D:\Opportunity\backend\app\config.py`, `D:\Opportunity\backend\app\services\auth_service.py`, `D:\Opportunity\backend\app\api\auth.py`, `D:\Opportunity\backend\app\api\deps.py`, `D:\Opportunity\backend\app\api\portfolio.py`, `D:\Opportunity\backend\app\services\portfolio_verification_service.py`, Alembic migration (`users.token_version`)
- **Planned Changes:**
  - Add `@model_validator` in `Settings` rejecting startup when `ENVIRONMENT` is `production`/`prod`/`staging` and `SECRET_KEY` equals the dev default or is `< 32` characters.
  - Separate `CREDENTIAL_SIGNING_KEYS` (mapped by `key_id`, preserving `"k1"` fallback only for legacy migration compatibility or dedicated migration re-signing) from JWT `SECRET_KEY`.
  - Add `token_version` (integer, default `1`) to `User` (via an isolated future migration) and encode `tv` claim in JWTs; increment `token_version` on `/auth/change-password`, `/auth/logout` (new endpoint), and admin deactivation/password reset; verify `tv == user.token_version` in `get_current_user`.
- **Verification:** Confirm `Settings(ENVIRONMENT="production")` fails validation with default key; confirm pre-change and pre-logout JWTs immediately return `401`.

---

## Batch 3 — Medium-Severity Defense-in-Depth (XSS, Sandbox, CSV, Headers & CORS)

**Goal:** Neutralize client/spreadsheet injection surfaces, tighten sandbox static validation, and enforce production HTTP/CORS controls.

### 3.1 (`SEC-010`) Validate URL Schemes (`http`/`https`) & Remove `Function()` Eval Sink
- **Target Files:** `D:\Opportunity\backend\app\schemas\recruitment.py`, `D:\Opportunity\backend\app\schemas\idea_board.py`, shared frontend URL helper + `hr-approvals/page.tsx`, `recruitment/page.tsx`, `hr/requests/[id]/page.tsx`, `ideas/[id]/page.tsx`, `frontend/src/components/curriculum/examples/CodePlayground.tsx`
- **Planned Changes:**
  - Validate `company_website`, `external_url`, `meeting_link_or_location` (when `mode == "online"` or URL-like), and team-space `links[].url` strictly against `http://` and `https://` on the backend.
  - Add a frontend `sanitizeExternalUrl(url)` helper returning `#` or non-link text for non-HTTP(S) schemes on all external `<a>` tags.
  - Replace `Function(...)` in `CodePlayground.tsx` with a safe literal/arithmetic evaluator or backend sandbox `/run` call.
- **Verification:** Backend tests rejecting `javascript:alert(1)` (`422`); frontend unit tests verifying `sanitizeExternalUrl("javascript:alert(1)") === null`.

### 3.2 (`SEC-011`, `SEC-012`) Fix JS Regex Multi-Import Bypass & CSV Formula Escaping
- **Target Files:** `D:\Opportunity\backend\app\services\code_runner_service.py`, `D:\Opportunity\backend\app\services\college_service.py`
- **Planned Changes:**
  - Replace `re.search` with `re.finditer` in `validate_code_safety` for JS `require`/`import` checks.
  - Add a shared `_sanitize_csv_cell(val)` helper prefixing leading `=`, `+`, `-`, `@`, `\t`, `\r` with `'` in `generate_college_students_csv` and `generate_all_colleges_students_csv`.
- **Verification:** Unit tests confirming multi-require bypass (`lodash` + `fs`) is rejected and `=CMD(...)` / `=HYPERLINK(...)` CSV cells are prefixed `'=`.

### 3.3 (`SEC-013`, `SEC-014`) Harden CORS, Security Headers, Rate Limiting & Error Handling
- **Target Files:** `D:\Opportunity\backend\app\config.py`, `D:\Opportunity\backend\app\main.py`, `D:\Opportunity\backend\app\api\auth.py`, `D:\Opportunity\backend\app\schemas\recruitment.py` (`HRRegisterRequest`), plus API error handlers
- **Planned Changes:**
  - Conditionally include `localhost:3000/3001/3002` in `Settings.cors_origins` **only** when `ENVIRONMENT` is non-production; restrict `allow_methods` and `allow_headers` explicitly rather than `"*"`.
  - Add `Content-Security-Policy`, `Permissions-Policy`, and conditional `Strict-Transport-Security` in `main.py` middleware.
  - Enforce `min_length=8` on `HRRegisterRequest.password` consistently with student signup; prevent signup email enumeration if desired by product policy; replace raw `str(e)` HTTP details with safe domain error codes and move login throttling to a bounded/shared backend limiter.
- **Verification:** Test `Settings(ENVIRONMENT="production").cors_origins` excludes localhost; test HTTP security headers; test HR signup rejects 6-char password (`422`).

---

## Batch 4 — Low-Severity Hygiene, Key Governance & Session Architecture

**Goal:** Clean operational clutter, lock dependencies, and align session architecture for production deployment.

### 4.1 (`SEC-015`, `SEC-016`) Account/Router Cleanup, Dependency Locking & Cookie Auth Migration Path
- **Planned Actions:**
  - Remove duplicate router mounts in `main.py` after verifying frontend path consistency (`/api/...` vs root).
  - Audit and deactivate unused seeded `head_admin` accounts (`24` currently present) prior to staging/production rollout.
  - Separate `ProjectCredential` verification keys (`CREDENTIAL_SIGNING_KEYS` / asymmetric migration plan) from JWT signing keys.
  - Remove leftover `0`-byte root `D:\Opportunity\opportunity.db` and malformed `backend/` scratch files (`0])`, `15).all()])`, `2')`), and generate pinned dependency lockfiles alongside an online `pip-audit` + `npm audit` CI gate.
  - Plan migration of browser session storage (`localStorage`/`sessionStorage`) to `HttpOnly; Secure; SameSite=Lax` auth cookies paired with Next.js `middleware.ts` server-side route checks.
- **Verification:** Clean workspace file audit, online dependency vulnerability scan (`0` High/Critical), and E2E Playwright auth/role test suite passing across student, college admin, HR, and head admin journeys.
