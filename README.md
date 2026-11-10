# OpportunityAI — MVP

> **From confused to job-ready:** A personalized career planning and skill acceleration platform tailored for Indian engineering students (Tier 2 & Tier 3 colleges).

OpportunityAI analyzes student academic profiles, determines qualitative fit across supported tracks (**Web Developer** and **Data/AI Beginner**), calculates critical missing technical prerequisites, generates a week-by-week learning roadmap with hour estimates, and suggests resume-worthy portfolio projects with suggested tech stacks.

---

## ⚡ Quick Start: Demo Account (Ready to Test)

A pre-configured demo student has already been seeded into the database:

- **URL:** [http://localhost:3000](http://localhost:3000)
- **Email:** `demo@opportunityai.org`
- **Password:** `DemoPassword123!`
- **Profile:** 3rd Year B.Tech CSE, Target Role: **Web Developer**, 15 hours/week.
- **Plan:** Active 10-week roadmap with 6 steps (2 completed to demonstrate live momentum).

To re-seed or refresh this demo account at any time:
```powershell
# From the backend directory:
.venv\Scripts\python scripts/seed_demo_user.py
```

---

## 🚀 How to Run the Application

### 1. Backend (FastAPI + SQLAlchemy + Alembic)

```powershell
cd d:\Opportunity\backend

# 1. Activate virtual environment
.venv\Scripts\Activate.ps1

# 2. Run database migrations to latest schema
alembic upgrade head

# 3. Start the FastAPI development server
uvicorn app.main:app --reload --port 8000
```
- API Base URL: `http://localhost:8000`
- Interactive Swagger Docs: `http://localhost:8000/docs`
- Health Check: `http://localhost:8000/health`

### 2. Frontend (Next.js 14 + Tailwind CSS)

```powershell
cd d:\Opportunity\frontend

# Start Next.js development server
npm run dev
```
- Web Application: `http://localhost:3000`

---

## 🤖 AI Provider, Offline Mock Mode & Fallback System

The system is built to be resilient against rate limits and external service outages:

### 1. Curated Template Plan (Deterministic Fallback)
- **Automatic Fallback:** If Google Gemini returns an error (429 quota exhausted, 503 service unavailable, 504 timeout, or schema validation failure), the backend **never** crashes or returns an error to the student.
- **Tailored Personalization:** The system automatically falls back to an algorithmic, curated template generator ([template_generator.py](file:///d:/Opportunity/backend/app/ai/template_generator.py)) that:
  - Filters out skills the student already declared on their profile.
  - Dynamically calculates step hours based on their declared `hours_per_week`.
  - Calibrates the starting phase according to `year_of_study`.
  - Tags the plan with `source="template"`.
- **UI Visibility:** The dashboard and plan detail pages display a subtle badge: `Standard Roadmap — generated while our AI was busy. You can regenerate whenever you'd like.`

### 2. Development Mock Mode (`AI_MOCK_MODE`)
To develop or demo offline without making any calls to Google Gemini:
1. Open your `backend/.env` file.
2. Add or update the following line:
   ```env
   AI_MOCK_MODE=true
   ```
3. Restart the backend uvicorn server.
4. When `AI_MOCK_MODE=true`, all calls to `POST /plans/generate` generate tailored plans using student profile data completely offline without hitting Gemini quotas. A prominent startup banner will confirm this mode is active.

---

## 🧪 Automated Testing & Verification

### Run Backend Tests (100% Isolated In-Memory SQLite)
Backend tests run against an isolated in-memory database and never modify `opportunity.db`:
```powershell
cd d:\Opportunity\backend
.venv\Scripts\python -m pytest -v
```
*Current test suite: 45 passed tests covering JWT auth, cascading account deletion, login rate limiting, security headers, quota limits, AI client exponential backoff on 429, and template fallbacks.*

### Run Frontend Typecheck & Production Build
```powershell
cd d:\Opportunity\frontend
npm run build
```
*Verifies all 11 routes, TypeScript strict typing, and Tailwind styles compile cleanly.*

---

## 🛡️ Security & Student Privacy Commitments

1. **Student Data Privacy Policy:** Accessible at `/privacy`. Clearly describes data collected, purpose, third-party AI transmission boundaries, and data deletion rights. Marked as draft pending legal review.
2. **Account Deletion (Right to Erasure):** Accessible via `/settings`. Users can permanently delete their account by typing `DELETE`. Cascades atomically across `users`, `profiles`, `plans`, and `plan_steps` in one transaction.
3. **Data Isolation Boundaries:** Strict authorization filters prevent any student from viewing or modifying another student's profile, plans, or roadmap steps.
4. **Brute Force Protection:** In-memory failed login rate limiting (max 5 failed attempts per email within 5 minutes returns HTTP 429).
5. **Input Length Limits:** Enforced in both Pydantic schemas and frontend inputs:
   - Full Name: max 100 chars
   - Email: max 255 chars
   - Password: 8 to 100 chars (bcrypt safely bounded at 72 bytes)
   - College: max 200 chars
   - Course: max 100 chars
   - Goal: max 300 chars
   - Skills & Interests: max 20 tags each, max 50 chars per tag
6. **Security Headers & CORS:** Responses include `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: strict-origin-when-cross-origin`, and restricted CORS origins (no wildcard `*` with credentials).

---

## 📋 Production Readiness Checklist

Before public and institutional rollout to colleges:

- [ ] **Legal Review:** Have specialized legal counsel review the plain-language Privacy Policy (`/privacy`) and author Terms of Service compliant with the Indian Digital Personal Data Protection (DPDP) Act.
- [ ] **Email Verification & SMTP:** Connect an enterprise transactional email provider (AWS SES, Resend, or SendGrid) to verify student college email domains and handle password resets.
- [ ] **Production Database:** Transition `DATABASE_URL` from SQLite to managed PostgreSQL (e.g. AWS RDS or Supabase) with connection pooling (`pgbouncer`).
- [ ] **Distributed Cache & Rate Limiting:** Swap in-memory rate limiting dictionaries (`_login_failures` and plan quotas) for Redis / Upstash to maintain state across multiple load-balanced worker instances.
- [ ] **Error Monitoring & Telemetry:** Configure Sentry for backend and frontend exception tracking and log aggregation.
- [ ] **Gemini API Tier Upgrade:** Upgrade Google Gemini API from the free tier to a paid tier with higher TPM/RPM quotas to handle concurrent batch student generations.

---

## 🏗️ Domain Builder (`/admin/syllabus`) — End-to-End Operational Guide

The **Domain Builder** is OpportunityAI's enterprise-grade curriculum factory and publishing pipeline. It allows Head Admins to rapidly design, clone, synthesize, review, and publish 26-week role-based roadmaps with **zero AI calls at runtime** for enrolled students.

### Architectural Principles
1. **Offline Pre-Synthesized Curriculum:** All lesson chapters, diagrams, code examples, drills, hints, and quick checks are synthesized and validated ahead of time. When students study, content is served instantly from the database.
2. **Head Admin RBAC & Auditability:** Every curriculum mutation (blueprint import, domain cloning, shared concept linking, batch synthesis, review approval/rejection, and publishing) strictly requires `head_admin` privileges and emits an immutable `AuditLog` entry.
3. **5-Gate Automated Quality Assurance:** AI synthesis cannot be published unless every concept passes strict quality gates preventing hallucinated URLs, missing solutions, or broken structures.
4. **Fail-Safe Offline Mode:** Fully supports `AI_MOCK_MODE=true` for offline development, air-gapped deployments, and automated testing.

---

### Step-by-Step Curriculum Workflow

```
[CSV Blueprint] ──> [Import Stubs] ──> [Batch Synthesize] ──> [Quality Checks] ──> [Review & Inline Edit] ──> [Gated Publish] ──> [v1.0 Live]
     (CSV)           (needs_content)        (drafted)            (5 Gates)            (reviewed)           (Blocking Rules)    (published)
```

#### 1. Blueprint Ingestion & Domain Cloning
- **CSV Blueprint Import:** Upload or paste a CSV blueprint (`week,week_title,day,day_title,day_type,concept_title,tier,visual_needed`). The system validates row formats, enforces valid tiers (`essential`, `standard`, `deep`), and creates draft concept stubs with `status='needs_content'`.
- **Domain Cloning:** Deep-copy an existing 26-week curriculum track into a new specialized engineering domain (e.g., *Full Stack Web Developer* $\to$ *Cloud Full Stack Specialist*). All weeks, days, concepts, and coding drills are cloned with dependencies preserved.
- **Shared Concept Linking:** Link a concept to an existing canonical concept across domains (e.g., *Git Fundamentals* or *REST APIs*). Linked concepts dynamically resolve content from the canonical source, eliminating duplicate maintenance.

#### 2. Batch Lesson Generation & Automated Quality Gates
- **10-Part Textbook Lesson Chapters:** Synthesizes structured, deep technical chapters:
  1. Formal Definition & Conceptual Foundation
  2. Core Sub-Points & Execution Mechanics
  3. 2–3 Production Code Examples (with expected console outputs)
  4. Architecture Diagram & Visual Dataflow (Mermaid/ASCII)
  5. Worked Real-World Problem / Production Case Study
  6. 2 Hands-on Coding Practice Problems (each with 3 sequential hints)
  7. Common Mistakes & Defensive Coding Habits
  8. 3-Question Concept Quick-Check Assessment (with explanations)
  9. Key Architectural Principles & Takeaways
  10. **Collapsible "Go Deeper" Section (collapsed by default):** Memory models, runtime internals, complexity analysis, and scaling bottlenecks.
- **Batch Orchestrator:** Asynchronously generates concepts with live progress tracking, ETA calculations, and non-blocking Pause, Resume, and Cancel job controls.
- **Safety Guardrail:** Multi-week generation scopes require explicit confirmation to avoid accidental token consumption.
- **5 Automated Post-Generation Quality Checks:**
  - **Required Fields:** Ensures all 10 structural sections and drills exist.
  - **Zero URLs:** Verifies no external URLs exist; all lessons are completely self-contained.
  - **Reading Duration Calibration:** Validates reading time fits within ~8–12 minutes (~180 wpm).
  - **Visual Uniqueness:** Uses SHA-256 diagram hashing to detect and reject duplicate visuals across concepts in a domain.
  - **Execution Flagging:** Ensures all code snippets are tagged with `needs_execution_check: true`.

#### 3. Review Queue & Inline Editing
- **Status Filter Pills:** Filter concepts by review stage: `All`, `Needs Content`, `Drafted (Pending Review)`, `Reviewed (Ready)`, and `Published`.
- **10-Part Lesson Drawer:** Full-screen responsive drawer previewing the complete formatted lesson with the "Go Deeper" section collapsed by default.
- **Inline Content Editing:** Toggle inline editing mode to directly modify definitions, code examples, expected outputs, visual diagrams, and drills. Saving re-evaluates all 5 automated quality checks in real-time.
- **Approve / Reject Workflow:**
  - **Approve:** Advances concept to `status='reviewed'` with optional reviewer sign-off notes.
  - **Reject with Note:** Rejection strictly requires an explanatory note detailing defects or required revisions. Resets status back to `needs_content` and records feedback on the concept and in the audit log.

#### 4. Gated Publishing & Syllabus Version Tagging
- **Pre-Flight Validation Gating:** Neither a week nor a whole domain can be published until all gating criteria are met:
  1. All concepts must be in `status='reviewed'` or `status='published'`.
  2. All concepts must pass all 5 automated quality checks.
  3. Each concept must have at least 2 practice coding problems with hints.
  4. Each week must have at least 1 worked real-world production problem across its concepts.
- **Clickable Jump Links:** If gating fails, the Publish Validation modal lists all blocking defects. Clicking **"Jump to Review →"** on any defect instantly expands that week and day, navigating directly into the offending concept's review drawer.
- **Bulk Publishing & Version Tagging:**
  - **Publish Week:** Publishes all reviewed concepts and sets week to `status='published'`.
  - **Publish Domain:** Atomically publishes all weeks and concepts, tagging the syllabus version (e.g. `v1.0`, `v1.1`).

---

### Domain Builder API & CLI Reference

| Method | Endpoint | Access | Description |
|---|---|---|---|
| `POST` | `/admin/syllabus/domains/{id}/blueprint/validate` | Head Admin | Pre-flight validation of CSV blueprint rows |
| `POST` | `/admin/syllabus/domains/{id}/blueprint/import` | Head Admin | Ingests CSV and creates draft concept stubs |
| `POST` | `/admin/syllabus/domains/{id}/clone` | Head Admin | Deep copies complete curriculum tree into new domain |
| `POST` | `/admin/syllabus/concepts/{id}/link-shared` | Head Admin | Links concept to shared canonical parent concept |
| `DELETE` | `/admin/syllabus/concepts/{id}/link-shared` | Head Admin | Unlinks shared concept and clones standalone copy |
| `GET` | `/admin/syllabus/domains/{id}/progress` | Head Admin | Returns domain readiness metrics and status percentages |
| `POST` | `/admin/syllabus/domains/{id}/generate/estimate` | Head Admin | Estimates input/output token usage, duration, and scope |
| `POST` | `/admin/syllabus/domains/{id}/generate/start` | Head Admin | Launches background batch generation job |
| `POST` | `/admin/syllabus/domains/{id}/generate/pause` | Head Admin | Pauses running batch synthesis job |
| `POST` | `/admin/syllabus/domains/{id}/generate/resume` | Head Admin | Resumes paused batch synthesis job |
| `POST` | `/admin/syllabus/domains/{id}/generate/cancel` | Head Admin | Cancels running batch synthesis job |
| `GET` | `/admin/syllabus/domains/{id}/generate/status` | Head Admin | Polls current batch synthesis job progress |
| `GET` | `/admin/syllabus/concepts/{id}/checks` | Head Admin | Runs and returns the 5 automated quality checks |
| `POST` | `/admin/syllabus/concepts/{id}/regenerate` | Head Admin | Regenerates content for an individual concept |
| `POST` | `/admin/syllabus/concepts/{id}/approve` | Head Admin | Approves concept, setting `status='reviewed'` |
| `POST` | `/admin/syllabus/concepts/{id}/reject` | Head Admin | Rejects concept with feedback note to `needs_content` |
| `PUT` | `/admin/syllabus/concepts/{id}/content` | Head Admin | Inline updates concept blocks and re-runs quality checks |
| `GET` | `/admin/syllabus/weeks/{id}/publish/validate` | Head Admin | Validates week publish gating criteria |
| `POST` | `/admin/syllabus/weeks/{id}/publish` | Head Admin | Publishes all reviewed concepts in week |
| `GET` | `/admin/syllabus/domains/{id}/publish/validate` | Head Admin | Validates whole domain publish gating criteria |
| `POST` | `/admin/syllabus/domains/{id}/publish` | Head Admin | Publishes domain and tags syllabus version (e.g. `v1.0`) |

---

### Troubleshooting Guide

- **`STATUS_NOT_REVIEWED`**: One or more concepts in the week or domain are still in `drafted` or `needs_content`. Click **"Jump to Review →"** on the blocking defect in the publish modal, inspect the lesson, and click **"Approve (Mark Reviewed)"**.
- **`QUALITY_CHECK_FAILED`**: The concept failed one of the 5 automated checks (e.g., missing expected output or word count out of range). Click **"Jump to Review →"**, toggle **"✏️ Inline Edit"**, correct the text or code snippet, and click **"✓ Save Inline Edits"** to re-evaluate quality immediately.
- **`INSUFFICIENT_PRACTICE_PROBLEMS`**: Each concept requires at least 2 practice tasks with hints. Either generate the concept via Batch Generate or manually add drills under the corresponding day.
- **`MISSING_WORKED_PROBLEM`**: A week must have at least one real-world production case study. Ensure at least one concept in that week contains a `worked_problem` block.
- **Batch Generation Timeout or 429**: Enable `AI_MOCK_MODE=true` in `backend/.env` for fast, offline generation without API rate limits or cost.

