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
