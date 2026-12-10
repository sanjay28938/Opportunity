# OpportunityAI — Pilot Remaining Blockers & Readiness Audit

**Status Date:** November 23, 2026  
**Auditor / Agent:** OpportunityAI Engineering  
**Application Scope:** 14-Day College Student Pilot Preparation

---

## 1. Readiness Status Categorization

To maintain strict engineering rigor, all platform capabilities are categorized into three definitive states:
- **PASS:** Fully implemented, verified with automated tests, and operational.
- **BLOCKED:** Cannot operate in the current environment without external dependency setup or action.
- **NOT TESTED:** Intentionally deferred outside the local rehearsal boundary (e.g. production cloud infrastructure).

---

## 2. Summary Status Table

| Area | Component | Status | Technical Details & Reason |
|---|---|:---:|---|
| **Curriculum** | 4 Active Pilot Domains (W1–W2, 56 Days) | **PASS** | 56 published days verified; DA Power BI & churn pedagogy aligned. |
| **Curriculum** | FDE Authoring Guard | **PASS** | Forward Deployed Engineer track strictly returns HTTP 400 for students. |
| **Tasks & Hints** | 73 Authored Pilot Tasks & 219 Hints | **PASS** | In-place updates, non-leaking starter code, 3-level progressive hints. |
| **Automated Tests** | Backend Pytest Suite (465 tests) | **PASS** | 465/465 passed in 4m 35s; all 7 historical failures cleanly repaired. |
| **Frontend** | Production Build & Type Checking | **PASS** | 38/38 Next.js 14 routes statically compiled and optimized (code 0). |
| **Database** | Live Production Database Protection | **PASS** | `backend/opportunity.db` isolated, read-only, PRAGMA integrity ok. |
| **Database** | Acceptance Test Database Isolation | **PASS** | `scratch/acceptance_test_clone.db` active target; PRAGMA integrity ok. |
| **Admin Portal** | Head Admin College Filtering | **PASS** | Multi-college dropdown selector re-scopes metrics and feedback queue. |
| **Admin Portal** | College Admin Tenant Isolation | **PASS** | Cross-college queries strictly blocked with HTTP 403 Forbidden. |
| **Onboarding** | College Invite Code & Consent Gates | **PASS** | Invite code `CAMPUS-2026` + mandatory academic data sharing consent. |
| **Launcher** | Safe Process Management | **PASS** | `start_pilot_mode.ps1` and `stop_pilot_mode.ps1` with PID tracking & path guards. |
| **Code Execution** | SQL Sandboxing (In-Memory SQLite) | **PASS** | In-memory SQLite sandbox, AST checks, table isolation, 1.0s timeout. |
| **Code Execution** | Python Sandboxing (Docker) | **BLOCKED** | Docker CLI not installed on host machine; fail-closed active. |
| **Code Execution** | Java Sandboxing (Docker) | **BLOCKED** | Docker CLI not installed on host machine; fail-closed active. |
| **Code Execution** | JavaScript Sandboxing (Docker) | **BLOCKED** | Docker CLI not installed on host machine; fail-closed active. |
| **Operations** | Pilot Coordinator Campus Contact | **BLOCKED** | Institutional contact email placeholder in onboarding guide not yet filled. |
| **Production** | Clean Student Cohort Database | **BLOCKED** | Live DB contains 47 synthetic test accounts; requires clean pilot instance before real students join. |
| **Infrastructure** | Multi-Container Concurrent Stress Test | **NOT TESTED** | 25–30 simultaneous Docker container launches not tested locally. |
| **Infrastructure** | Production Cloud Deployment & SSL | **NOT TESTED** | Hosting/deployment intentionally deferred per user mandate. |

---

## 3. Detailed Analysis of Active Blockers

### Blocker 1: Multi-Language Docker Execution on Windows Host
* **Current State:** **BLOCKED ON HOST**
* **Root Cause:** Docker Desktop is not installed or accessible in the system PATH on this Windows workstation (`shutil.which("docker") == None`).
* **Current Safe Behavior:** The code runner service detects the absence of Docker and enforces `ALLOW_UNSAFE_HOST_EXECUTION = False`. Any attempt to run Python, Java, or JavaScript code safely fails closed and returns:
  ```json
  {
    "status": "environment_unavailable",
    "error_detail": "Secure [Language] execution requires containerized isolation (Docker)..."
  }
  ```
  Host-level execution of arbitrary student code is strictly blocked to protect the host operating system.
* **Exact Setup Required to Unblock:**
  1. Download and install **Docker Desktop for Windows** with the WSL 2 backend enabled.
  2. Start Docker Desktop and verify the daemon is reachable in terminal:
     ```powershell
     docker info
     ```
  3. Pre-pull the required pinned container images:
     ```powershell
     docker pull python:3.13-slim
     docker pull eclipse-temurin:21-jdk-alpine
     docker pull node:22-alpine
     ```
  4. Verify container execution via test runner:
     ```powershell
     & backend\.venv\Scripts\python.exe -c "from app.services.code_runner_service import is_docker_available; print('Docker Available:', is_docker_available())"
     ```
* **Impact on Pilot Rehearsal:**
  - Local rehearsal can proceed immediately for student signup, onboarding, curriculum viewing, quick check questions, hint unlocking, feedback submission, and admin dashboard filtering.
  - Actual grading of Python, Java, and JS code will remain in `environment_unavailable` state until Docker Desktop is installed.

---

### Blocker 2: Onboarding Guide Institutional Contact Placeholder
* **Current State:** **ACTION REQUIRED BEFORE STUDENT SHARING**
* **Root Cause:** In `docs/PILOT_STUDENT_ONBOARDING_GUIDE.md` (Section 7.2), the campus contact is currently a placeholder:
  `[PILOT COORDINATOR: Insert verified institutional email or campus contact here]`
* **Action Required to Unblock:** The campus pilot lead must replace this placeholder with their verified institutional email address or helpdesk ticketing link before distributing the guide to students.

---

### Blocker 3: Pilot Database Cleansing Procedure (Pre-Deployment)
* **Current State:** **ACTION REQUIRED BEFORE REAL STUDENT ONBOARDING**
* **Root Cause:**
  - `backend/opportunity.db` contains 60 student accounts, of which 47 are synthetic accounts (`student_a_*`, `student_b_*`) created by automated isolation tests, plus 3 historical attempt records.
  - `scratch/acceptance_test_clone.db` contains 58 student accounts and 5 test attempts.
* **Recommended Solution (Clean Pilot Instance Preparation):**
  Do not delete records from the live historical database. When authorized to prepare the real pilot cohort:
  1. Generate a clean pilot database file: `backend/pilot_live.db`.
  2. Retain all 70 curriculum days (56 published, 14 FDE authoring), 6,480 concepts, 8,842 questions, 1,823 tasks, and 1,569 hints.
  3. Reset the student tables (`users` where `role='student'`, `student_day_progress`, `student_concept_progress`, `student_task_attempts`, `student_pilot_feedback`) to zero records.
  4. Seed only the designated pilot college(s) and confirmed invite codes (e.g. `CAMPUS-2026`).
  5. Provision admin accounts with secure credentials.

---

## 4. Administrative Security Audit & Recommendations

### Findings
1. The administrative accounts (`admin@opportunity.ai` and `college.admin@opportunity.ai`) originated from development seed scripts (`backend/scripts/seed_demo_users.py`) and documentation references.
2. Passwords in the database are stored as bcrypt hashes (60 bytes).
3. The application enforces `must_change_password` functionality for newly provisioned college administrators.

### Pre-Deployment Security Hardening Protocol
Before any deployment or external access:
1. **Rotate Administrative Passwords:** Execute an isolated admin credential rotation script that sets a cryptographically random password for `head_admin`.
2. **Force Password Reset on First Login:** Set `must_change_password = True` for all provisioned administrator accounts.
3. **Environment Secrets Vaulting:** Ensure `SECRET_KEY`, `DATABASE_URL`, and `GEMINI_API_KEY` are injected via secure environment variables or a secrets manager, never hardcoded in `.env` files committed to version control.
