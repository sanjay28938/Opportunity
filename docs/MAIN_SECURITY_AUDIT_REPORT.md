# OpportunityAI Main — Comprehensive Security Audit Report

**Audit Type:** Strictly Read-Only Comprehensive Security Audit (No code, configuration, database, or Git modifications performed)  
**Target Workspace:** `D:\Opportunity`  
**Audit Date:** 2026-12-08  
**Git Branch & HEAD:** `integration/phase1-phase2-mastery` @ `02fa0a1ec81c4631443a82fbafc91ead3b843f70`  
**Database Integrity Verified (Before & End of Audit):**
- `D:\Opportunity\backend\opportunity.db`: `88,674,304` bytes, SHA-256 `248B8042093C4B5C97FBE9EB2B3665490042C09BBF4185BBEE3F7AC5628FB8F1` (unchanged)
- Pilot workspace (`D:\Opportunity-Pilot`) and Pilot services (`8001`, `3001`): untouched
- Main servers observed active on ports `8000` (backend) and `3000` (frontend): untouched

---

## 1. Executive Summary

A read-only source audit, static analysis scan, read-only SQLite metadata inspection (`?mode=ro`), frontend XSS/auth-storage inspection, and isolated in-memory (`sqlite:///:memory:`) FastAPI `TestClient` reproduction suite were performed across the OpportunityAI Main backend (`27` router modules, `262` endpoint handlers) and frontend (`47` Next.js pages).

The platform includes several strong foundational controls (SQLAlchemy ORM parameterized queries, `$2b$` `bcrypt` password hashing across all `113` database users, an in-memory SQLite authorizer blocking `PRAGMA`/`ATTACH`/`DETACH`, fail-closed host code execution when `ALLOW_UNSAFE_HOST_EXECUTION=False` and Docker is offline, strict project file traversal checks with `O_CREAT|O_EXCL|O_NOFOLLOW`, RFC 8785 + HMAC-SHA256 credential signatures, and React JSX rendering without `dangerouslySetInnerHTML`).

However, the audit **confirmed critical and high authorization, integrity, and multi-tenant isolation vulnerabilities**, most notably:
- **4 Critical findings:** Completely unscoped `/api/talent/*` hiring/candidate-discovery APIs (`SEC-001`), client-asserted CUI mastery score forgery in `/curriculum/understanding/evidence` (`SEC-002`), arbitrary peer/accomplice approval of projects (`status="verified"`) with spoofable `FACULTY` review type (`SEC-003`), and cross-tenant HR / cross-college admin IDOR + `college_code` secret leakage across `/api/recruitment/*` (`SEC-004`).
- **5 High findings:** Arbitrary user mutation via `/api/adaptive/*` (`SEC-005`), cross-user competency/CUI IDOR in `/api/badges/competency-profile/{user_id}` (`SEC-006`), cross-college `college_admin` access and author deanonymization on `/ideas/{idea_id}` (`SEC-007`), dummy `sys.exit(0)` container test stub in `project_runner_service.py` (`SEC-008`), and unguarded production `SECRET_KEY` fallback + non-revoked JWTs across password changes and missing logout (`SEC-009`).
- **5 Medium findings** and **2 Low/Governance findings** covering `javascript:` URI XSS sinks + frontend `Function()` evaluation, JS AST/regex bypass in `code_runner_service.py`, CSV formula injection in student exports, forced localhost CORS origins in production + missing CSP/HSTS/server middleware, single-worker in-memory login rate limiting + exception detail leaks, and operational account/artifact hygiene.

---

## 2. Positive Controls Verified

| Control Area | Verified Implementation |
|---|---|
| **SQL Injection Resistance** | ORM `select(...)` used across API/services; `text()` queries (`14` matches in backend static scan) use bound parameters (`:id`, `:uid`, `:cid`, `:manifest`, `:new_ver`) or static `BEGIN IMMEDIATE`. Zero dynamic SQL string concatenation vulnerabilities found. |
| **Password Hashing** | `backend/app/services/auth_service.py` uses `bcrypt.gensalt()` and `bcrypt.hashpw` with UTF-8 72-byte truncation. Read-only DB check confirms all `113` users store `$2b$` hashes and `0` empty hashes. |
| **Code Execution Fail-Closed Gate** | `backend/app/services/code_runner_service.py` (`is_container_sandbox_available`) denies host Python/JS execution when Docker is unavailable and `ALLOW_UNSAFE_HOST_EXECUTION=False` (confirmed returning `status='environment_unavailable'`). Java runs strictly in Docker pinned to `eclipse-temurin:21-jdk-alpine` / `openjdk:21-slim` with `--network none`, `--cap-drop=ALL`, `--security-opt=no-new-privileges`, `--pids-limit 64`. |
| **SQL Sandbox Isolation** | `execute_sql_in_sandbox` runs in ephemeral `:memory:` SQLite with `set_authorizer` denying `SQLITE_ATTACH`, `SQLITE_DETACH`, and `SQLITE_PRAGMA` plus a `set_progress_handler` timeout interrupt (confirmed denying `PRAGMA table_info(customers);` with `not authorized`). |
| **Project Workspace Path Safety** | `backend/app/services/project_storage_service.py` enforces `SAFE_PATH_PATTERN` (`^[a-zA-Z0-9_\-\.]+(/[a-zA-Z0-9_\-\.]+)*$`) and `O_CREAT|O_EXCL|O_NOFOLLOW` to block path traversal and symlink escapes. |
| **React Markdown XSS Protection** | `frontend/src/components/MarkdownRenderer.tsx` parses inline/block markdown into React elements; frontend scan confirmed `0` uses of `dangerouslySetInnerHTML`, `innerHTML`, or `document.cookie`. |
| **Credential Signing & Canonicalization** | `backend/app/services/portfolio_verification_service.py` applies RFC 8785 canonical JSON (`rfc8785.dumps`), rejects duplicate JSON keys and `NaN`/`Infinity`, and verifies signatures via `hmac.compare_digest`. |
| **Repository Secret Tracking** | `git ls-files` (`330` tracked files) contains zero `.db`, `.bak`, key, or live `.env` files (`.gitignore` excludes `.env`, `.env.local`, `*.db`, `*.bak`). |

---

## 3. Complete Endpoint Authorization Matrix (27 Routers / 262 Handlers)

> Note: `recruitment_router` and `admin_pilot_router` are registered twice in `backend/app/main.py` (at root and `/api`). Both paths behave identically.

| Router Module | Endpoint Group & Count | Auth Dependency | Role / Scope Enforcement Status |
|---|---|---|---|
| `auth.py` (`5`) | `/auth/signup`, `/auth/login`, `/auth/change-password`, `/auth/me`, `DELETE /auth/me` | Public (`signup`, `login`); `get_current_user` (others) | Enforces `consent_given` + active `college_code`, forces `role="student"` on signup. **Gaps:** no `/auth/logout`, no JWT revocation on password change (`SEC-009`), in-memory rate limit (`SEC-014`). |
| `domains.py` (`3`) | `/domains/registry/all`, `/domains`, `/domains/{domain_id}` | Public catalog (`get_db` only) | Intentional public domain catalog; read-only. |
| `profiles.py` (`4`) | `/profile*` | `get_current_user` | Scoped cleanly to `current_user.id`. |
| `diagnostic.py` (`8`) | `/diagnostic/*` | `get_current_user` | Scoped to `current_user.id`; enforces `is_domain_enrollable` / `curriculum_ready`; excludes correct answers during active test. |
| `plans.py` (`8`) | `/plans*`, `/plan-steps/*` | `get_current_user` / `check_plan_generation_rate_limit` | Ownership scoped to `current_user.id`. |
| `activities.py` (`2`) | `/plan-steps/{step_id}/submit-task`, `/activities/streak` | `get_current_user` | Ownership scoped to `current_user.id`; passes raw `str(e)` on error (`SEC-014`). |
| `checkpoints.py` (`4`) | `/plans/{plan_id}/checkpoints/*` | `get_current_user` | Ownership scoped via `plan.user_id == current_user.id`; passes raw `str(e)` (`SEC-014`). |
| `curriculum.py` (`19`) | `/curriculum/*` | `get_current_user` | Enforces `is_concept_published_for_student` and `current_user.id`; **Gap:** `project_runner_service` stub when Docker enabled (`SEC-008`). |
| `understanding.py` (`11`) | `/curriculum/understanding/*` | `get_current_user` | Enforces concept publication, **CRITICAL GAP:** `POST /evidence` trusts client `score` & `passed` directly (`SEC-002`). |
| `adaptive.py` (`6`) | `/api/adaptive/*` | `get_current_user` | **HIGH GAP:** `/evaluate-tier` and `/spaced-reviews/schedule` trust `payload.user_id` for any non-`"student"` role including `hr`, `hr_pending`, cross-college `college_admin` (`SEC-005`). |
| `badges.py` (`5`) | `/api/badges/*` | `get_current_user` | `award-admin` checks role (`403` confirmed for student). **HIGH GAP:** `/competency-profile/{user_id}` has no caller authorization (`SEC-006`). |
| `projects.py` (`11`) | `/projects/*` | Public catalog (`2`); `get_current_user` (`9`) | Workspace autosave/file fetch enforces `user_id` and `SAFE_PATH_PATTERN`. **CRITICAL GAP:** `POST /projects/{id}/review` lets any non-owner (`hr_pending`, another student) approve and mark project `"verified"` (`SEC-003`). Uncaught exception on milestone submit (`SEC-014`). |
| `portfolio.py` (`3`) | `/portfolio/me`, `/portfolio/credentials/issue/{project_id}`, `/portfolio/verify/{credential_id}` | `get_current_user` (`2`); Public verifier (`1`) | Public verification uses non-PII `user_public_id` hash; signing depends on `settings.SECRET_KEY` fallback risk (`SEC-009`). |
| `subscriptions.py` (`5`) | `/api/subscriptions/*` | `get_current_user` | `/assign` and `/college-packages` check `role not in ("head_admin", "admin")` inside handler; `/claim-college-seat` scoped to `current_user.id`. |
| `community.py` (`5`) | `/community/problems*`, `/community/solutions*` | `get_current_user` | Scoped to `current_user.college_id` inside `community_service`; raw `str(e)` details (`SEC-014`). |
| `idea_board.py` (`12`) | `/ideas*` | `get_current_user` | **HIGH GAP:** `get_idea_detail` and `update_idea` treat `college_admin` like `head_admin`, enabling cross-college read/edit & real-author PII disclosure (`SEC-007`). `links[].url` lacks scheme validation (`SEC-010`). |
| `college_ideas.py` (`5`) | `/college/ideas/*` | `require_admin` | Scoped to `college_id` inside `idea_board_service`; admin-only moderation. |
| `college_intelligence.py` (`4`) | `/api/college-intelligence/{college_id}/*` | `get_current_user` + `_verify_college_access` | Enforces `head_admin`/`admin` or matching `college_admin.college_id`. |
| `cohorts.py` (`17`) | `/college-admin/cohorts/*`, `/admin/cohorts/*`, `/admin/approvals/checkpoints*`, `/cohorts/*`, `/student/active-checkpoints`, `/admin/scheduler/run` | `require_college_admin`, `require_head_admin`, `require_admin`, `get_current_user` | Properly role-separated; `verify-session-code` scopes to `current_user.college_id`. |
| `admin_colleges.py` (`22`) | `/admin/colleges*`, `/admin/audit-logs`, `/admin/dashboard/*`, `/admin/export/*`, `/college-admin/*` | `require_head_admin`, `require_college_admin`, `require_admin` | `get_enriched_student_detail` enforces `college_admin` match. **MEDIUM GAP:** CSV export endpoints lack formula-injection neutralization (`SEC-012`). |
| `admin_milestones.py` (`6`) | `/admin/milestones*` | `require_head_admin` | Strictly restricted to `head_admin`. |
| `admin_test_sets.py` (`6`) | `/admin/test-sets*`, `/admin/questions/*` | `require_head_admin` | Strictly restricted to `head_admin`. |
| `admin_syllabus.py` (`39`) | `/admin/syllabus/*` | `require_head_admin` | Strictly restricted to `head_admin`. |
| `admin_pilot.py` (`1`) | `/admin/pilot/cohort-overview` | `require_admin` | Note: registered at both `/admin/pilot/...` and `/api/admin/pilot/...`; `require_admin` permits both `college_admin` and `head_admin`. |
| `notifications.py` (`3`) | `/notifications*` | `get_current_user` | Scoped to `current_user.id`. |
| `talent.py` (`9`) | `/api/talent/*` | `get_current_user` (ALL routes!) | **CRITICAL GAP:** Zero `require_hr` / company-ownership / enrollment scoping across company creation, job posting, platform-wide candidate search, and candidate invitations (`SEC-001`). |
| `recruitment.py` (`36`) | `/recruitment/*` & `/api/recruitment/*` | Public (`hr-signup`); mixed `get_current_user`, `require_student`, `require_hr`, `require_hr_or_admin`, `require_admin`, `require_head_admin` | **CRITICAL GAPS:** HR-to-HR IDOR on requests/shortlists/candidates/assessments/interviews; `college_admin` cross-college shortlist & portfolio access; `/colleges` leaks `college_code` (`SEC-004`). Missing URL scheme check (`SEC-010`). |

---

## 4. Security Findings (Grouped by Severity)

### CRITICAL FINDINGS

#### `SEC-001` — Unscoped Talent Discovery, Company Creation, and Job Posting APIs
- **Severity & Confidence:** Critical | Confirmed
- **Location:** `D:\Opportunity\backend\app\api\talent.py:L25-188` (`create_company`, `list_companies`, `create_job`, `list_jobs`, `get_job`, `search_candidates`, `invite_candidate`); `D:\Opportunity\backend\app\services\talent_discovery_service.py`
- **Description:** Every route in `talent.py` relies solely on `Depends(get_current_user)` with zero role enforcement (`require_hr` or `require_head_admin`) and zero ownership validation on `company_id`. Any authenticated `student` or `hr_pending` account can register companies, publish jobs under arbitrary `company_id` query parameters, enumerate all students across all colleges with PII and CUI metrics, and send corporate candidate invitations.
- **Evidence / Safe Isolated Repro:** Isolated `TestClient` checks:
  - `POST /api/talent/companies` as `student` (`s1`): HTTP `201`
  - `POST /api/talent/jobs?company_id=1` as `student` (`s1`, under Acme Corp): HTTP `201`
  - `GET /api/talent/search` as `hr_pending`: HTTP `200`, returned `count=2` cross-college student records (`Alpha College`, `Beta College`).
- **Impact:** Unauthorized corporate impersonation, platform-wide student PII scraping (full names, emails, colleges, CUI scores), spam/phishing invitations from fake or hijacked company records, and bypass of HR approval workflow (`hr_pending` -> `hr`).
- **Exploit Prerequisites:** Any valid user JWT (including self-registered student or unapproved `hr_pending` signup).
- **Remediation:** Require `require_hr` (or `require_head_admin`) on `create_company`, `create_job`, `search_candidates`, and `invite_candidate`; bind `hr` users explicitly to their approved `Company` (`created_by_user_id` or company membership table) and validate `company_id` ownership; require enterprise/partner entitlement before returning candidate PII.
- **Regression Tests Required:** Negative RBAC tests verifying `403` for `student`, `hr_pending`, and cross-company `hr` on company/job creation, candidate search, and candidate invitations.
- **Classification:** Confirmed

---

#### `SEC-002` — Client-Trusted CUI Mastery Evidence Forgery
- **Severity & Confidence:** Critical | Confirmed
- **Location:** `D:\Opportunity\backend\app\api\understanding.py:L57-82` (`submit_understanding_evidence`); `D:\Opportunity\backend\app\schemas\understanding.py:L6-12` (`EvidenceSubmitRequest`); `D:\Opportunity\backend\app\services\understanding_service.py:L135-190` (`record_understanding_evidence`)
- **Description:** `POST /curriculum/understanding/evidence` accepts `score: float` (`0.0–1.0`) and `passed: bool` directly from the client request body and writes them verbatim into `UnderstandingAttemptHistory` and `ConceptUnderstandingRecord`, computing the student's Composite Understanding Index (`cui`) and `mastery_status` (`VERIFIED_MASTERED`) without performing any server-side grading or challenge token verification.
- **Evidence / Safe Isolated Repro:** Isolated `TestClient`: Student `s1` sent 4 sequential `POST /curriculum/understanding/evidence` requests for `attempt_type` in `("transfer", "debug", "prediction", "retention")` with `{"concept_id": "py-c1", "score": 1.0, "passed": True}` and zero code/quiz submission. Response: HTTP `200`, `cui=1.0`, `mastery_status="VERIFIED_MASTERED"`.
- **Impact:** Complete compromise of OpportunityAI's core academic integrity metric (`CUI`), enabling any student to falsify `VERIFIED_MASTERED` status across all published concepts, inflate placement readiness rankings, unlock badge thresholds, and pollute HR talent matching and institutional analytics.
- **Exploit Prerequisites:** Any authenticated student account with a valid JWT.
- **Remediation:** Deprecate/restrict client-supplied `score`/`passed` submission. Only compute and persist CUI evidence server-side from verified grading engines (`auto_grader_service`, server-graded quick checks, signed spaced-review challenges with `challenge_token`, and server-executed project milestones), or require an authenticated `head_admin`/`faculty` actor for manual overrides.
- **Regression Tests Required:** Verify `POST /curriculum/understanding/evidence` rejects unverified student-supplied score payloads (`403` or server-graded challenge requirement) and ensure `cui` only updates via verified server graders.
- **Classification:** Confirmed

---

#### `SEC-003` — Arbitrary Project Peer-Review Collusion & Credential Precondition Tampering
- **Severity & Confidence:** Critical | Confirmed
- **Location:** `D:\Opportunity\backend\app\api\projects.py:L277-302` (`review_project`); `D:\Opportunity\backend\app\services\project_service.py:L216-250`; `D:\Opportunity\backend\app\schemas\project.py:L52-56` (`ProjectReviewRequest`)
- **Description:** `POST /projects/{id}/review` only requires `Depends(get_current_user)` and checks `if reviewer_id == project.user_id`. Any authenticated user anywhere on the platform (a second student account, friend, or unapproved `hr_pending` account) can submit `review_type="FACULTY"` and `decision="APPROVED"`, immediately transitioning `StudentProject.status` to `"verified"` (or sabotaging peers via `"CHANGES_REQUESTED"`).
- **Evidence / Safe Isolated Repro:** Isolated `TestClient`: `hr_pending` user (`id=6`) submitted `POST /projects/1/review` with `{"review_type": "FACULTY", "decision": "APPROVED", "comments": "...", "rubric_evaluation": {"correctness": 100.0}}` against Student 1's submitted project (`sp1`). Response: HTTP `200`, `sp1.status` transitioned from `"submitted"` to `"verified"`.
- **Impact:** Any student using a second/colluding account can fraudulently mark capstone projects `"verified"`, bypass automated hidden-test/rubric checks, forge faculty sign-off, and satisfy verified-project preconditions for portfolio credential issuance and HR recruitment. Additionally, malicious users can grieve other students by resetting their submitted projects via `"CHANGES_REQUESTED"`.
- **Exploit Prerequisites:** Any second authenticated user account (self-signup via known college code or `hr-signup`) and target `StudentProject.id` integer enumeration.
- **Remediation:** Enforce role-based authorization on `review_type` (`FACULTY`/`ADMIN` strictly limited to `head_admin` or matching-college `college_admin`; restrict `PEER` review eligibility to assigned/enrolled peer cohorts and never allow peer review alone to set `status="verified"` without automated hidden-test/defense completion).
- **Regression Tests Required:** Test that `student` and `hr_pending` receive `403` when submitting `FACULTY`/`ADMIN` reviews or reviewing unassigned projects, and that `college_admin` cannot review students from another college.
- **Classification:** Confirmed

---

#### `SEC-004` — Cross-Tenant HR IDOR, Cross-College Shortlist/Portfolio Access, and Invite Code Leakage
- **Severity & Confidence:** Critical | Confirmed
- **Location:**
  - `D:\Opportunity\backend\app\api\recruitment.py:L69-77` (`/recruitment/colleges`), `L117-160` (`/admin/shortlists`), `L433-600` (`/requests/{request_id}*`, `/candidates/{student_id}/portfolio`), `L641-779` (`/requests/{id}/assessments`, `/requests/{id}/interviews`, `/interviews/{id}`)
  - `D:\Opportunity\backend\app\services\recruitment_service.py:L659-665`, `L789-887`, `L894-1042`
- **Description:**
  1. `GET /api/recruitment/colleges` uses `get_current_user` and returns raw `college_code` strings (student signup invite secrets) for all colleges to any authenticated user (including `hr_pending` or students).
  2. HR request/shortlist/candidate/assessment/interview endpoints (`require_hr_or_admin` / `require_hr`) never verify ownership (`rec_req.hr_user_id == current_user.id` or matching `company_id`), enabling competing HR companies to read/modify each other's recruitment requests, matched candidate scores, shortlists, assessments, and interviews (`update_interview` lacks `interview.scheduled_by_hr_id` / `company_id` check).
  3. `GET /api/recruitment/admin/shortlists` uses `require_admin` (`college_admin` + `head_admin`) without filtering by `current_user.college_id` for `college_admin`.
  4. `GET /api/recruitment/candidates/{student_id}/portfolio` accepts any `get_current_user` at the router and skips relationship checks in `get_candidate_portfolio_for_hr` whenever `current_user.role in ["head_admin", "college_admin"]`, exposing cross-college student PII, `college_code`, and truncated `hmac_signature` to any `college_admin`.
- **Evidence / Safe Isolated Repro:** Isolated `TestClient`:
  - `hr_pending` `GET /api/recruitment/colleges` -> `200`, exposed `"ALPHA-SECRET-99"`.
  - `HR2` (Company 2) `GET /api/recruitment/requests/1` and `/requests/1/shortlist` (owned by `HR1` / Company 1) -> `200` on both.
  - `CollegeAdmin2` (Beta College) `GET /api/recruitment/admin/shortlists` -> `200`, exposed `"Alpha College"` shortlist.
  - `CollegeAdmin2` `GET /api/recruitment/candidates/1/portfolio` -> `200`, exposed Alpha College student portfolio and `"ALPHA-SECRET-99"`.
- **Impact:** Cross-company corporate espionage (leaking confidential job pipelines and candidate rankings), unauthorized modification/sabotage of rival companies' interviews, platform-wide exposure of college signup invite codes, and cross-college student PII leakage.
- **Exploit Prerequisites:** Any valid `hr`, `college_admin`, or `hr_pending`/`student` (for `/colleges`) JWT.
- **Remediation:** Strip `college_code` from `/recruitment/colleges` and portfolio responses; enforce `company_id` / `hr_user_id` ownership in all HR request, candidate-match, shortlist, assessment, and interview service helpers; scope `college_admin` in `/admin/shortlists` and `/candidates/{id}/portfolio` strictly to `student.college_id == current_user.college_id` / matching `target_college_id`.
- **Regression Tests Required:** Cross-HR (`company_id` mismatch -> `403`/`404`) and cross-college `college_admin` isolation test suite across all `/recruitment/*` endpoints, plus assertion that `college_code` is absent from `/recruitment/colleges` and portfolio payloads.
- **Classification:** Confirmed

---

### HIGH FINDINGS

#### `SEC-005` — Arbitrary User Tier & Spaced-Review Mutation via `/api/adaptive/*`
- **Severity & Confidence:** High | Confirmed
- **Location:** `D:\Opportunity\backend\app\api\adaptive.py:L78-115` (`evaluate_tier`, `schedule_spaced_review`); `D:\Opportunity\backend\app\schemas\adaptive.py:L12-16,L52-55`
- **Description:** Both `POST /api/adaptive/evaluate-tier` and `POST /api/adaptive/spaced-reviews/schedule` compute `target_user_id = current_user.id if current_user.role == "student" else payload.user_id`. Because the check uses negative exclusion (`== "student"`) rather than an explicit allowlist and college check, `hr`, `hr_pending`, and cross-college `college_admin` accounts can alter any student's adaptive pedagogy tier or spaced review schedule by passing `payload.user_id`.
- **Evidence / Safe Isolated Repro:** Isolated `TestClient`: `hr_pending` (`id=6`) sent `POST /api/adaptive/evaluate-tier` with `{"user_id": 1, "concept_id": "py-c1", "latest_score": 0.2, "detected_misconceptions": ["loop"]}` -> HTTP `200`, mutating Student 1's pedagogical state.
- **Impact:** Unauthorized tampering with arbitrary students' adaptive difficulty tiers and spaced-repetition intervals by `hr_pending`, `hr`, or out-of-scope college admins.
- **Exploit Prerequisites:** Authenticated non-student JWT (`hr_pending` via open `POST /recruitment/hr-signup`, `hr`, or `college_admin`).
- **Remediation:** Restrict `evaluate-tier` and `spaced-reviews/schedule` strictly to `current_user.id` for students, allow `head_admin` globally, allow `college_admin` only if `target_student.college_id == current_user.college_id`, and reject `hr`/`hr_pending` (`403`).
- **Regression Tests Required:** Verify `403` for `hr`, `hr_pending`, and cross-college `college_admin` attempting to set `payload.user_id != current_user.id`.
- **Classification:** Confirmed

---

#### `SEC-006` — Cross-User Competency Profile IDOR
- **Severity & Confidence:** High | Confirmed
- **Location:** `D:\Opportunity\backend\app\api\badges.py:L109-122` (`get_student_competency_profile`)
- **Description:** `GET /api/badges/competency-profile/{user_id}` uses only `_: User = Depends(get_current_user)` and passes any sequential integer `user_id` directly to `BadgeService.get_student_competency_profile`, with zero ownership, role, or college verification.
- **Evidence / Safe Isolated Repro:** Isolated `TestClient`: Student 2 (`Beta College`) called `GET /api/badges/competency-profile/1` (`Alpha College` Student 1) -> HTTP `200`.
- **Impact:** Horizontal & cross-tenant disclosure of every student's full CUI breakdown, mastery records, and badge competency profile via sequential `user_id` enumeration.
- **Exploit Prerequisites:** Any authenticated user JWT.
- **Remediation:** Enforce access control: permit `user_id == current_user.id`, `head_admin`, matching-college `college_admin`, or verified `hr` only when the student is shortlisted/consented for that HR's active job.
- **Regression Tests Required:** Test `403` when Student A requests Student B's competency profile and when College Admin B requests College A student's profile.
- **Classification:** Confirmed

---

#### `SEC-007` — Cross-College Idea Board Admin IDOR & Real-Identity Deanonymization
- **Severity & Confidence:** High | Confirmed
- **Location:** `D:\Opportunity\backend\app\services\idea_board_service.py:L299-450` (`get_idea_detail`, `update_idea`)
- **Description:** `idea_board_service.py` defines `is_admin = user.role in ["college_admin", "head_admin"]` without verifying `idea.college_id == user.college_id` when `user.role == "college_admin"`. Consequently, a `college_admin` from College B can view any College A idea (even anonymous ones with `reveal_name=False`, exposing the student's real `author.full_name`, private `team_space` notes/links, and `requester_email` on join requests) and modify College A's ideas via `PATCH /ideas/{idea_id}`.
- **Evidence / Safe Isolated Repro:** Isolated `TestClient`: `CollegeAdmin2` (Beta College) called `GET /ideas/1` (Alpha College `reveal_name=False` idea) -> HTTP `200` with `reveals_author_name=True` (`"Student One"` leaked); `PATCH /ideas/1` -> HTTP `200` (idea modified).
- **Impact:** Cross-institutional privacy breach (deanonymizing anonymous campus idea authors across colleges, leaking student emails and private workspace data) and unauthorized cross-college data modification.
- **Exploit Prerequisites:** Valid `college_admin` JWT from any college + target `idea_id`.
- **Remediation:** Introduce a shared helper enforcing `user.role == "head_admin"` OR (`user.role == "college_admin"` and `idea.college_id == user.college_id`) across `get_idea_detail`, `update_idea`, and `college_ideas` moderation paths.
- **Regression Tests Required:** Verify `403`/`404` when `college_admin` from College 2 reads or patches College 1's idea.
- **Classification:** Confirmed

---

#### `SEC-008` — Containerized Project Runner Executes Dummy Pass Stub When Docker Enabled
- **Severity & Confidence:** High | Confirmed (Code Audit)
- **Location:** `D:\Opportunity\backend\app\services\project_runner_service.py:L85` (`ProjectRunnerService.run_milestone_tests`)
- **Description:** When Docker is reachable (`subprocess.run(["docker", "info"])`), the project runner builds a container command invoking a trivial `sys.exit(0)` pass stub rather than executing genuine template-specific project test suites. Combined with `SEC-003`, milestone evaluation integrity in Docker-enabled environments does not validate functional code behavior.
- **Evidence:** Confirmed during Step 3 code inspection of `D:\Opportunity\backend\app\services\project_runner_service.py` (L85) before summary handoff (note: dynamic container execution not run in audit due to host Docker unavailability / no-destructive policy).
- **Impact:** False-positive milestone passes, unearned `ProjectCUIEvidenceLedger` entries, and inflated project readiness metrics whenever Docker is running.
- **Exploit Prerequisites:** Docker daemon active on backend host + student submitting any project milestone.
- **Remediation:** Replace the dummy command with deterministic, template-bound read-only test harnesses (`pytest` / `junit` / `node --test` mounted `:ro`) that verify actual functional assertions and fail closed if the test suite is missing.
- **Regression Tests Required:** Unit/integration tests verifying failing code fails milestone grading even when Docker runtime returns exit code 0 unless template test assertions pass.
- **Classification:** Confirmed (code path), runtime Docker execution not invoked (fail-closed environment).

---

#### `SEC-009` — Production Default `SECRET_KEY` Fallback & Lack of JWT Revocation
- **Severity & Confidence:** High | Confirmed
- **Location:** `D:\Opportunity\backend\app\config.py:L12`; `D:\Opportunity\backend\app\services\auth_service.py:L31-45,L110-144`; `D:\Opportunity\backend\app\api\auth.py:L119-163`; `D:\Opportunity\backend\app\api\deps.py:L19-68`; `D:\Opportunity\backend\app\api\portfolio.py:L65-108`
- **Description:**
  1. `Settings.SECRET_KEY` defaults to hardcoded `"dev_secret_key_opportunity_ai_2026_super_secure"` with no Pydantic validator rejecting the default when `ENVIRONMENT` is `"production"`, `"prod"`, or `"staging"`. Furthermore, `portfolio.py` uses `settings.SECRET_KEY` both for HS256 JWTs and as the HMAC-SHA256 key signing `ProjectCredential` artifacts.
  2. JWTs contain only `sub`, `exp` (`1440` minutes = 24 hours), and `iat` — with no `jti` or `token_version`. Neither a server-side `/auth/logout` endpoint nor password-change invalidation exists; changing a password leaves all previously issued JWTs valid for up to 24 hours.
- **Evidence / Safe Isolated Repro:** Isolated checks:
  - `Settings(ENVIRONMENT="production").SECRET_KEY.startswith("dev_secret")` returned `True`.
  - `POST /auth/change-password` (`200`) followed by `GET /auth/me` using the pre-change JWT still returned HTTP `200`.
- **Impact:** If deployed without explicitly overriding `SECRET_KEY`, any attacker reading public source code can forge `head_admin` JWTs and forge valid `ProjectCredential` HMAC signatures. Additionally, stolen JWTs remain usable for up to 24 hours even after a user resets/changes their password or clicks Logout in the UI.
- **Exploit Prerequisites:** Misconfigured `.env` omitting `SECRET_KEY` in production/staging, or a compromised client JWT prior to password change/logout.
- **Remediation:** Add a `model_validator` in `Settings` refusing startup in `production`/`prod`/`staging` if `SECRET_KEY` matches the default or is `< 32` random bytes; separate `CREDENTIAL_SIGNING_KEY` from JWT `SECRET_KEY`; add `token_version` on `User` checked in `get_current_user` and incremented on password change/logout/deactivation + implement `POST /auth/logout`; shorten access token TTL.
- **Regression Tests Required:** Config tests confirming startup error on default `SECRET_KEY` in production mode; auth tests verifying prior JWTs return `401` after `POST /auth/change-password` and `POST /auth/logout`.
- **Classification:** Confirmed

---

### MEDIUM FINDINGS

#### `SEC-010` — Stored `javascript:` URI XSS Vectors & Frontend `Function()` Evaluation Sink
- **Severity & Confidence:** Medium | Confirmed
- **Location:**
  - Unvalidated URL fields in `D:\Opportunity\backend\app\schemas\recruitment.py:L16,L238,L257,L266` (`company_website`, `external_url`, `meeting_link_or_location`) and `board_team_spaces.links`
  - Unsanitized `<a href={...}>` sinks: `D:\Opportunity\frontend\src\app\admin\hr-approvals\page.tsx:L178`, `D:\Opportunity\frontend\src\app\recruitment\page.tsx:L1954,L2006`, `D:\Opportunity\frontend\src\app\hr\requests\[id]\page.tsx:L607`, `D:\Opportunity\frontend\src\app\ideas\[id]\page.tsx:L739`
  - `Function()` sink: `D:\Opportunity\frontend\src\components\curriculum\examples\CodePlayground.tsx:L51`
- **Description:** Backend schemas accept arbitrary strings for `company_website`, `external_url`, `meeting_link_or_location`, and Idea Board team links (`link.url`) without enforcing `http://` or `https://` URL schemes. Frontend React 18 components render these directly in `<a href={...}>` tags, allowing stored `javascript:...` payloads to execute JS on click (including reading `opportunity_ai_token` from `localStorage`/`sessionStorage`). Separately, `CodePlayground.tsx:L51` executes `Function(\`"use strict"; return (${inner});\`)()` on `print(...)` expressions.
- **Evidence:** Direct code inspection of schemas and JSX sinks; confirmed `localStorage` and `sessionStorage` store JWT under `opportunity_ai_token` in `frontend/src/lib/auth.ts:L3-34`.
- **Impact:** Account takeover (admin session theft when clicking malicious `company_website` during HR approval, or student session theft when clicking malicious `external_url` / meeting link / idea resource link).
- **Exploit Prerequisites:** Authenticated `hr`, `hr-signup` submitter, or Idea Board team member submitting a `javascript:` URL, and target victim clicking the rendered link.
- **Remediation:** Validate `http`/`https` schemes in Pydantic schemas (`HttpUrl` or explicit scheme whitelist) and reject `javascript:`/`data:`/`vbscript:` on the frontend before rendering `<a href>` (render plain text or `#` when unsafe); replace `Function(...)` in `CodePlayground.tsx` with a sandboxed parser or server `/run` call, and migrate session tokens to `HttpOnly; SameSite=Lax` cookies.
- **Regression Tests Required:** Schema validation tests rejecting `javascript:alert(1)` on HR signup, assessment creation, interview scheduling, and idea team-space updates; frontend unit test for safe URL helper.
- **Classification:** Confirmed

---

#### `SEC-011` — JavaScript Pre-Execution Security Check Single-Match Regex Bypass
- **Severity & Confidence:** Medium | Confirmed
- **Location:** `D:\Opportunity\backend\app\services\code_runner_service.py:L401-420` (`validate_code_safety`)
- **Description:** For JavaScript, `validate_code_safety` checks `require(...)` and `import ...` using `re.search(...)`, inspecting only the **first** match in the submitted script. Placing any harmless `require('lodash')` or `import x from 'y'` before `require('fs')` or `require('child_process')` bypasses `FORBIDDEN_JS_MODULES` static validation completely (and also misses obfuscated `require('f'+'s')` or `globalThis.process.mainModule`).
- **Evidence / Safe Isolated Repro:** Calling `validate_code_safety("const a = require('lodash'); const fs = require('fs');", "javascript")` returned `(True, None)`.
- **Impact:** Weakens defense-in-depth AST/static blocking for JS submissions; harmless while `ALLOW_UNSAFE_HOST_EXECUTION=False` and Docker enforces `--network none --cap-drop=ALL`, but high-risk if host fallback or shared container state were ever misconfigured.
- **Exploit Prerequisites:** Submitting JS code to `/curriculum/tasks/{id}/run` or `/grade` when Docker/host Node execution is active.
- **Remediation:** Iterate all matches via `re.finditer(...)` (or parse JS AST cleanly) and treat Node execution as untrusted solely within `--network none --read-only --cap-drop=ALL` ephemeral containers.
- **Regression Tests Required:** Test confirming multi-require bypass payload returns `(False, "Security Violation...")`.
- **Classification:** Confirmed

---

#### `SEC-012` — CSV Formula Injection in Student & College Data Exports
- **Severity & Confidence:** Medium | Confirmed
- **Location:** `D:\Opportunity\backend\app\services\college_service.py:L856-875` (`generate_college_students_csv`), `L926-948` (`generate_all_colleges_students_csv`)
- **Description:** Student and college export CSV generators write `full_name`, `email`, `college_name`, and `target_role` straight into `csv.writer` without neutralizing leading spreadsheet formula triggers (`=`, `+`, `-`, `@`, `\t`, `\r`).
- **Evidence / Safe Isolated Repro:** Isolated test seeded student with `full_name="=HYPERLINK(\"http://evil\",\"Student Two\")"` and called `generate_college_students_csv(db, college_id=2, actor_user=ca2)` -> output retained raw `=HYPERLINK(...)` cell without quoting/prefixing (`'`).
- **Impact:** Spreadsheet formula execution on administrator workstations when opening exported CSVs in Microsoft Excel or LibreOffice Calc.
- **Exploit Prerequisites:** Student or college admin setting a formula-prefixed `full_name` or `target_role`, and a `college_admin` or `head_admin` exporting and opening the CSV.
- **Remediation:** Prefix any cell string whose trimmed/raw leading character is `=`, `+`, `-`, `@`, `\t`, or `\r` with a single quote (`'`) across all CSV export paths.
- **Regression Tests Required:** Assert exported CSV cells starting with `=`, `+`, `-`, `@` are prefixed with `'` on both `/college-admin/export/students.csv` and `/admin/export/all-colleges.csv`.
- **Classification:** Confirmed

---

#### `SEC-013` — Production CORS Permissiveness, Missing Security Headers, and Client-Side-Only Route Guards
- **Severity & Confidence:** Medium | Confirmed
- **Location:** `D:\Opportunity\backend\app\config.py:L66-85` (`cors_origins`); `D:\Opportunity\backend\app\main.py:L36-46,L78-90`; `D:\Opportunity\frontend\next.config.mjs`; absent `D:\Opportunity\frontend\src\middleware.ts`; `D:\Opportunity\frontend\src\lib\auth.ts:L3-100`
- **Description:**
  1. `Settings.cors_origins` unconditionally appends `http://localhost:3000/3001/3002` and `http://127.0.0.1:3000/3001/3002` alongside `allow_credentials=True`, `allow_methods=["*"]`, and `allow_headers=["*"]` even when `ENVIRONMENT="production"`.
  2. `add_security_headers` sets `X-Content-Type-Options`, `X-Frame-Options: DENY`, and `Referrer-Policy`, but omits `Content-Security-Policy`, `Strict-Transport-Security`, and `Permissions-Policy`.
  3. The Next.js frontend has no `middleware.ts` (`Test-Path` -> `False`), relies exclusively on client-side `useEffect` + `localStorage`/`sessionStorage` role objects to hide `/admin/*`, `/college/*`, and `/hr/*` views (meaning UI bundle/markup loads before redirect, relying entirely on backend enforcement which has gaps `SEC-001`..`SEC-007`), and exposes JWTs to any XSS via `localStorage`/`sessionStorage`.
- **Evidence / Safe Isolated Repro:** `Settings(ENVIRONMENT="production").cors_origins` includes `"http://localhost:3001"`; `TestClient` response headers show `Content-Security-Policy: None`, `Strict-Transport-Security: None`.
- **Impact:** Any local-origin service on a user's machine or co-hosted dev origin is trusted with credentials in production; missing CSP/HSTS weakens XSS and transport downgrade protection; client-side JWT storage increases impact of XSS.
- **Exploit Prerequisites:** Cross-origin script/local server interaction or XSS (`SEC-010`).
- **Remediation:** Restrict `cors_origins` append of localhost ports strictly to non-production (`ENVIRONMENT not in ("production","prod","staging")`) and narrow allowed methods/headers; add `Content-Security-Policy` (plus HSTS behind TLS) headers; plan migration from `localStorage` JWTs to `HttpOnly; Secure; SameSite=Lax` cookies.
- **Regression Tests Required:** Config unit test checking `Settings(ENVIRONMENT="production").cors_origins` excludes `localhost`; HTTP test checking presence of CSP header.
- **Classification:** Confirmed

---

#### `SEC-014` — In-Memory Login Brute-Force Limiter & Raw Exception Leaks (`500` Vector)
- **Severity & Confidence:** Medium | Confirmed
- **Location:** `D:\Opportunity\backend\app\api\auth.py:L20-90`; `D:\Opportunity\backend\app\api\projects.py:L231-262`; `activities.py:L33`, `badges.py:L94,L122`, `checkpoints.py:L39,L66,L98,L119`, `community.py:L40,L57,L74,L97,L118`, `plans.py:L203`, `portfolio.py:L100`, `subscriptions.py:L72,L94,L114`, `talent.py:L40,L72,L154,L171`
- **Description:**
  1. `_login_failures` in `auth.py` is an unbounded in-memory dictionary keyed only by lowercase email (`5` failures / `300s`), reset on restart and unshared across multi-worker deployments (`uvicorn --workers N`), and lacks per-IP throttling; `POST /auth/signup` also returns explicit `"Email is already registered."` enabling account enumeration, and minimum password length is 8 (6 on `HRRegisterRequest` in `schemas/recruitment.py:L13`) without complexity/breach checks.
  2. `POST /projects/{id}/milestones/{index}/submit` (`projects.py:L252`) does not catch `SecurityViolationException` raised by `emit_project_cui_evidence_server_derived`, causing unhandled `500` errors on unauthorized/mismatch attempts, while `31` catch blocks across API routers expose raw `str(e)` details to clients.
- **Evidence:** Confirmed in backend static scan (`steps/43015/output.txt`: `traceback_leak (31)`) and code audit of `auth.py`, `schemas/recruitment.py:L13`, `projects.py:L231-262`.
- **Impact:** Brute-force/credential stuffing bypass in multi-worker production, account enumeration, inconsistent 6-char weak password threshold on HR signup, and internal error-message leakage / unhandled `500` responses.
- **Exploit Prerequisites:** Direct API requests to `/auth/login`, `/auth/signup`, `/recruitment/hr-signup`, or malformed project/domain inputs.
- **Remediation:** Move rate-limiting state to shared persistent/Redis store keyed by both IP and email with bounded eviction; harmonize HR signup password minimum (`>=8`+); catch `SecurityViolationException` explicitly as HTTP `403`/`409` in `projects.py`; replace raw `str(e)` details with sanitized domain error messages and server-side structured logs.
- **Regression Tests Required:** Test HR signup rejects `<8` char passwords; test milestone ownership mismatch returns `403`/`404` cleanly rather than `500`.
- **Classification:** Confirmed

---

### LOW & OPERATIONAL HYGIENE FINDINGS

#### `SEC-015` — Privileged Account Sprawl, Single Credential Signing Key (`k1`), and Duplicate Router Mounting
- **Severity & Confidence:** Low | Confirmed
- **Location:** `D:\Opportunity\backend\opportunity.db` (read-only stats); `D:\Opportunity\backend\app\main.py` (`admin_pilot_router`, `recruitment_router`)
- **Description:**
  1. Read-only inspection of `users` in `opportunity.db` shows `24` active `head_admin` accounts (vs `2` active + `1` `must_change_password` `college_admin`, `20` `hr`, `6` `hr_pending`, `60` `student`), indicating test/seed privilege sprawl in the live database.
  2. All `18` `project_credentials` rows use `key_id='k1'` tied directly to `settings.SECRET_KEY` without key rotation registry or separation between signing and verification keys (`HMAC` symmetric key shared with JWT signing).
  3. `admin_pilot_router` and `recruitment_router` are mounted twice in `main.py` (root and `/api`), increasing surface area and route-policy drift risk.
- **Evidence:** Read-only `sqlite3` query (`?mode=ro`) on `opportunity.db`; AST route scan (`262` handlers).
- **Impact:** Excess blast radius if any seeded `head_admin` test account retains weak/default credentials in deployment; inability to rotate JWT `SECRET_KEY` without invalidating all historical project credentials!
- **Exploit Prerequisites:** Deploying `opportunity.db` directly or rotating JWT `SECRET_KEY` in production.
- **Remediation:** Purge non-production `head_admin` accounts before deployment; decouple `CREDENTIAL_SIGNING_KEYS` (mapped by `key_id`, ideally asymmetric Ed25519/ECDSA or dedicated rotated HMAC keys) from JWT `SECRET_KEY`; consolidate router prefixes cleanly.
- **Regression Tests Required:** Verify credential verification still succeeds across key rotation via `key_id` lookup without depending on JWT `SECRET_KEY`.
- **Classification:** Confirmed

---

#### `SEC-016` — Workspace Leftover Files & Unpinned Dependency Ranges
- **Severity & Confidence:** Low | Confirmed
- **Location:** `D:\Opportunity\opportunity.db` (`0` bytes), `D:\Opportunity\PID`, `D:\Opportunity\backend\{0]), 15).all()]), 2')}`, `D:\Opportunity\backend\requirements.txt`, `D:\Opportunity\frontend\package.json`
- **Description:** Workspace contains an empty `0`-byte `opportunity.db` at repo root and malformed scratch files (`0])`, `15).all()])`, `2')`) in `backend/` alongside legacy DB backup files (`opportunity.db.bak`, `opportunity_backup_pre_integrity_recovery_20261118_112257.db`). Furthermore, `backend/requirements.txt` uses open `>=` upper bounds (`fastapi>=0.111.0,<1.0.0`, etc.) without a hash-pinned lockfile.
- **Evidence:** Directory listing (`Get-ChildItem`) and `read_file` of `requirements.txt` and `package.json`.
- **Impact:** Confusion over authoritative DB file path if CWD changes, supply-chain drift on fresh installs.
- **Exploit Prerequisites:** Running backend from repo root instead of `backend/` or rebuilding dependencies without pinned versions.
- **Remediation:** Clean leftover empty/malformed files during maintenance and generate exact pinned `requirements.txt` / lockfile (`pip freeze` / `uv.lock`).
- **Regression Tests Required:** CI check ensuring clean startup without creating `opportunity.db` in wrong working directories.
- **Classification:** Confirmed

---

## 5. Dependency & Environment Audit Summary

- **Backend Python (`D:\Opportunity\backend\.venv`):**
  - Core security packages observed installed via `pip list`: `fastapi 0.162.0`, `starlette 1.10.0`, `pydantic 2.14.1`, `pydantic-settings 2.16.1`, `SQLAlchemy 2.1.6`, `bcrypt 4.3.0`, `PyJWT 2.15.1`, `cryptography 50.0.2`, `rfc8785 0.1.4`, `uvicorn 0.54.0`.
  - **Limitation:** `pip-audit` is not installed in the backend `.venv` (`No module named pip-audit`), and external network CVE lookups were excluded under read-only/offline rules.
- **Frontend Node (`D:\Opportunity\frontend`):**
  - `next@14.2.35`, `react@18.3.1`, `react-dom@18.3.1`, `lucide-react@0.453.0`, `typescript@5.6.3`.
  - `npm audit --offline --json` ran and returned `0` cached vulnerabilities across `117` total packages (`24` prod, `85` dev, `10` optional).
  - **Limitation:** `--offline` checks only local npm cache without contacting the live npm advisory registry; verify online advisory status for `next@14.2.35` before public deployment.

---

## 6. Verification & Testing Summary

All dynamic tests ran strictly in isolated memory (`sqlite:///:memory:`) with `ALLOW_UNSAFE_HOST_EXECUTION=false` and `AI_MOCK_MODE=true` via `scratch\verify_security_findings_isolated.py`, without modifying any source code or `opportunity.db`.

| Check Performed | Result | Scope / Notes |
|---|---|---|
| Isolated `TestClient` security suite (`18` assertions) | Exit code `0`; reproduced `SEC-001`..`SEC-007`, `SEC-009`..`SEC-014`; verified `POST /api/badges/award-admin` -> `403`, SQL `PRAGMA` -> denied, Python host fallback -> `environment_unavailable` | In-memory SQLite (`StaticPool`), synthetic multi-college/HR/student users |
| Frontend TypeScript check (`npx tsc --noEmit`) | Exit code `0` (`0` errors) | Full `D:\Opportunity\frontend` workspace |
| Static security pattern scans (`backend/app`, `frontend/src`) | Completed across all Python & TS/TSX files | Confirmed `0` `shell=True`, `0` `dangerouslySetInnerHTML`, `31` raw `str(e)` catches |
| Read-only DB & Git hygiene inspection (`?mode=ro`, `git ls-files`) | Completed; `opportunity.db` SHA-256 unchanged | Confirmed `113` `$2b$` user hashes, `24` `head_admin`, `0` tracked secrets/DBs |

---

## 7. Areas Not Verified / Audit Boundaries

1. **Live Docker Container Escape / Resource Isolation:** Host container escape behavior was inspected statically (`code_runner_service.py`), not executed dynamically, as Docker sandbox execution was unavailable/disabled and host security boundaries prohibit live exploit testing.
2. **Pilot Application (`D:\Opportunity-Pilot`, ports `8001`/`3001`):** Explicitly excluded from scope and untouched.
3. **Online CVE Databases & Network Penetration Testing:** Online `pip-audit` / live npm advisory feeds and automated external network/DoS fuzzing were excluded under strict audit rules.
