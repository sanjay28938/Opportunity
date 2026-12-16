# Student Admission, Access & Performance Rankings Regression Test Report

**Scope:** OpportunityAI Main (`D:\Opportunity`)  
**Execution Date:** 2026-12-13  
**Environment:** Isolated disposable SQLite clone (migration check), isolated in-memory/temp pytest SQLite databases, Node test runner, Next.js 16.5.1 production build (`npx next start -p 3019` temporary local smoke verification, terminated after check).  

---

## 1. Alembic Migration & Schema Integrity (Disposable Clone)

- **Script:** `C:\Users\sanju\.gemini\antigravity\brain\753ad72d-2bc5-4168-81b2-3da1bfabd4fb\scratch\test_clone_028.py` (deleted after verification; live DB untouched)
- **Live DB Status (Verified Untouched Structure/Schema):**
  - `backend/opportunity.db`: `100,335,616` bytes, `PRAGMA integrity_check = [('ok',)]`, `alembic_version = [('026_agent_system',)]` (live migration NOT run without owner approval).
  - Row counts preserved intact: `124` users (`college_admin=3`, `head_admin=24`, `hr=20`, `hr_pending=6`, `student=71`), `45` colleges, `11` domains.
  - `backend/.env`: `SHA-256 = 98C4115967C8C0FDEDAF6DBAFC821E6A05261ADD8E274F54F2C3DA6BC4809C2A` (unchanged).
- **Clone Migration Result:**
  - Upgraded disposable clone through `028_student_admission_college_access` -> `alembic_version = [('028_student_admission_college_access',)]`.
  - Preserved all `124` existing users as `admission_status = 'APPROVED'`.
  - `PRAGMA integrity_check = [('ok',)]`.
  - Verified full rollback `downgrade 026_agent_system` -> re-`upgrade head` with exit code `0`.

---

## 2. New Dedicated Admission, Access & Rankings Test Suite

File: [test_student_admission_and_rankings.py](file:///d:/Opportunity/backend/tests/test_student_admission_and_rankings.py)

| Test Function | Verified Behaviors | Result |
|---|---|---|
| `test_pending_student_blocked_from_all_learning_until_head_admin_approves` | Signup requires reg number + creates `PENDING_APPROVAL` with `college_id=None`; pending student can call `GET /admission/status` & `GET /auth/me` only; blocked (`403`) on onboarding/profile/diagnostic/plans/curriculum/agent APIs; profile spoof rejected; non-admin cannot approve; Head Admin search & idempotent approval assigns verified `college_id`, unlocks onboarding & learning paths | PASS |
| `test_invalid_inactive_campus_code_rejects_reject_suspend_and_transfer` | Unmapped/inactive campus codes cannot be approved (`400`) and never fall back; reject & suspend immediately block protected access (`403`) & invalidate tokens; reactivation & Head Admin college transfer (`POST /admin/students/{id}/transfer-college`) update `college_id` with audit logs | PASS |
| `test_college_domain_and_set_releases_are_isolated_and_server_enforced` | Enabling/disabling domains & releasing Set 2 for College A leaves College B locked (`403` on direct `/curriculum/sets/2` & `/curriculum/days/7/1`); scheduled releases stay blocked until scheduled timestamp; disabled domain blocked across onboarding/diagnostic/curriculum | PASS |
| `test_cui_rankings_methodology_and_college_admin_isolation` | CUI weights `0.35 / 0.25 / 0.20 / 0.20` reused; College Admin sees own college only (`403` when requesting another `college_id`); students with lesson completion only (`INSUFFICIENT_EVIDENCE`) never outrank `ESTABLISHED` or `PROVISIONAL` CUI students; missing CUI scores remain `null`; exact ties share rank; Head Admin cross-college comparison & domain filters match | PASS |

---

## 3. Comprehensive Backend Regression Suite (19 Files)

Command:
```powershell
cd d:\Opportunity\backend
.\venv\Scripts\pytest.exe tests/test_student_admission_and_rankings.py tests/test_auth.py tests/test_roles_and_colleges.py tests/test_profiles.py tests/test_plans.py tests/test_community.py tests/test_idea_board.py tests/test_mock_mode.py tests/test_phase4_roadmap.py tests/test_understanding_engine_phase2.py tests/test_multi_semester_onboarding_phase2.py tests/test_zero_paid_ai_compliance.py tests/test_security_remediation_batchB.py tests/test_security_remediation_batchF.py tests/test_security_batch9_sec014.py tests/test_security_batch9a_sec014a.py tests/test_security_batch1.py tests/test_security_batch5_sec011.py tests/test_security_batch8_sec013.py -q
```

- **Result:** **250 passed, 0 failed** (`1 warning` — Starlette `httpx` deprecation warning), elapsed `147.48s`.
- Includes `test_zero_paid_ai_compliance.py` confirming 100% local/free AI compliance.

### Known Pre-Existing Unrelated Failures (Recorded from Pre-Edit Baseline, Not Modified)
Consistent with our pre-edit baseline and Batch F D4 completion semantics changes, pre-existing failures outside the admission/rankings scope remain untouched and are disclosed transparently:
- `test_curriculum_engine_phase2.py`: `test_day_unlock_progression`, `test_reference_solution_shielded_until_submission` (Batch F D4 Quick-Check & reference solution gating changes).
- `test_phase5_modules.py`: `test_daily_task_submission_and_streak` (reference solution submission requirement).

---

## 4. Frontend Verification, Build & Smoke Check

1. **Node Security & Admission Gating Tests:**
   - Command: `cd d:\Opportunity\frontend; node --test tests/sec010.test.mjs tests/sec013.test.mjs`
   - Includes `routeSecurity enforces admission_status gating to /pending-approval for unapproved students` in [sec013.test.mjs](file:///d:/Opportunity/frontend/tests/sec013.test.mjs).
   - **Result:** **19 passed, 0 failed, 0 skipped**.
2. **TypeScript & Next.js Production Build:**
   - Command: `npx tsc --noEmit` & `npm run build` (`Next.js 16.5.1 Turbopack`).
   - **Result:** **Exited 0**; compiled all 44 routes including `/pending-approval`, `/signup`, `/admin`, and `/college/dashboard`.
3. **Temporary Local Production Smoke Check (`next start -p 3019 -H 127.0.0.1`, terminated immediately after):**
   - `/signup` -> `HTTP 200` (`has_csp=True`, `has_nonce=True`)
   - `/login` -> `HTTP 200` (`has_csp=True`, `has_nonce=True`)
   - `/pending-approval` -> `HTTP 307` -> `/login?next=%2Fpending-approval` (`has_csp=True`, `has_nonce=True`)
   - `/admin`, `/college/dashboard`, `/onboarding`, `/dashboard` -> `HTTP 307` -> `/login?...` (`has_csp=True`, `has_nonce=True`)
   - Verified port `3019` closed after cleanup (`open: False`).
4. **Bright-Only & UI Guardrail Static Check:**
   - Checked all 11 edited/new TSX pages and components (`pending-approval`, `signup`, `login`, `AdmissionsReviewSection`, `CollegeAccessSection`, `CrossCollegeRankingsSection`, `CollegeStudentRankingsSection`, `admin`, `college/dashboard`, `onboarding`, `dashboard`): **0** native dialogs (`alert`/`confirm`/`prompt`), **0** raw Unicode arrows, **0** `dark:` classes.
