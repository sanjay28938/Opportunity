# MAIN — All 10 Domains Verification (Browser-Path E2E on Isolated Clone)

**Date:** 2026-12-12  
**Method:** `backend/scripts/verify_all_domains_clone.py` drives the real HTTP/API paths the browser uses (signup → profile → diagnostic start/answer/result → plan generate/fetch → curriculum day → quick-check/concept complete → task attempt → plan-step toggle) via FastAPI `TestClient` against an **isolated clone** of the live DB with clone-only seeds (domain 5–10 diagnostics, Data Engineer concepts). The live DB was not written (SHA-256 unchanged: `03320ad239ca39e1f742cbc0187228eb81cd3046fcdcac88d3862b6be098cc14`). Frontend `:3000` and restarted backend `:8000` were separately health-checked (`/health` OK; registry 10/10 ACTIVE).

## 1. Summary table

| ID | Domain | Course/Sem | Target → Actual level | Plan source | Dur. | Steps | Ckpts | First phase authentic | HTML5 contam. | Gate learn | Gate practice | OK |
|---:|---|---|---|---|---:|---:|---:|---|---|---|---|---|
| 1 | Java Developer | BCA S1 | advanced → advanced | curriculum | 5 | 152 | 8 | ✅ Week 18 Spring IoC/DI | No | 409→200 | 200 | ✅ |
| 2 | Python Developer | MCA S2 | beginner → beginner | curriculum | 6 | 364 | 9 | ✅ Week 1 Python Core Syntax… | No | 409→200 | 200 | ✅ |
| 3 | Full Stack Web Developer | BCA S2 | beginner_plus → beginner_plus | curriculum | 8 | 332 | 12 | ✅ Week 5 Async JS and APIs | (in-domain) | 409→200 | 200 | ✅ |
| 4 | Data Analyst | MCA S4 | intermediate → intermediate | curriculum | 5 | 248 | 8 | ✅ Week 10 Pandas GroupBy… | No | 409→200 | 200 | ✅ |
| 5 | Forward Deployed Engineer | BCA S3 | advanced → advanced | curriculum | 6 | 160 | 9 | ✅ Week 18 LLM/RAG Integration | No | 409→200 | 200 | ✅ |
| 6 | Backend Developer | MCA S2 | beginner → beginner | curriculum | 6 | 364 | 9 | ✅ Week 1 Network Protocols… | No | 409→200 | 200 | ✅ |
| 7 | Data Scientist | BCA S4 | beginner_plus → beginner_plus | curriculum | 6 | 316 | 9 | ✅ Week 5 Statistical Inference… | No | 409→200 | 200 | ✅ |
| 8 | AI / Machine Learning Engineer | MCA S4 | intermediate → intermediate | curriculum | 6 | 256 | 9 | ✅ Week 10 LLM Foundations… | No | 409→200 | 200 | ✅ |
| 9 | Data Engineer | BCA S5 | advanced → advanced | curriculum | 6 | 160 | 9 | ✅ Week 18 Data Quality Pipelines… | No | 409→200 | 200 | ✅ |
| 10 | UI/UX Designer | MCA S2 | beginner → beginner | curriculum | 6 | 364 | 9 | ✅ Week 1 UX Foundations… | No | 409→200 | 200 | ✅ |

**Result: 10/10 domains fully verified.**

## 2. Per-domain evidence

Common flow per domain: fresh isolated user → profile PUT (rotating BCA/MCA, semesters 1–5, 3 registry competencies as skills) → 30-question diagnostic answered to target the rotated starting level → `POST /plans/generate` (201, `source="curriculum"`) → bare toggle on step 1 refused **409** → day lesson concepts completed (quick checks answered correctly first where present) → toggle **200** → practice step unlocked after task attempt (**200**) → re-fetch plan confirms `is_done` persisted.

1. **Java Developer** — advanced start at Week 18 “Spring Framework Core: Inversion of Control (IoC) & DI”; 152 steps; checkpoint 1 = Week 20 REST/Spring MVC with HTTP/REST + Spring Boot topics. Concepts+quick-checks evidence path.
2. **Python Developer** — beginner from Week 1 “Python Core Syntax, Dynamic Typing & Execution Model”; 364 steps (8 concepts served incl. 3 authored + roadmap); checkpoint 1 = Week 3 Collections with runtime/variables topics.
3. **Full Stack Web Developer** — beginner_plus from Week 5 “Asynchronous JavaScript and APIs”; 332 steps / 12 checkpoints (8-month duration); checkpoint 1 = Week 7 React Hooks and Forms. HTML5 present only here, as intended.
4. **Data Analyst** — intermediate from Week 10 “Tabular Data Wrangling with Pandas: GroupBy & Reshaping”; 248 steps; checkpoint 1 = Week 12 Data Cleanup & Hygiene with missing-values/parsing topics.
5. **Forward Deployed Engineer** *(new diagnostic)* — advanced from Week 18 “LLM & AI Feature Integration: Enterprise RAG Pipelines”; 160 steps; checkpoint 1 = Week 20 Field-to-Product Bridge with integration/prototype topics; no web content.
6. **Backend Developer** *(new diagnostic)* — beginner from Week 1 “Network Protocols, Sockets & HTTP/1.1 vs HTTP/2 Mechanics”; 364 steps; checkpoint 1 = Week 3 Relational Database Modeling with language/HTTP/JSON topics.
7. **Data Scientist** *(new diagnostic)* — beginner_plus from Week 5 “Statistical Inference, Sampling Distributions & Central Limit Theorem”; 316 steps; checkpoint 1 = Week 7 Linear Algebra with vectors/probability/stats/SQL topics.
8. **AI / Machine Learning Engineer** *(new diagnostic; formerly contaminated as plan 24)* — intermediate from Week 10 “Large Language Model Foundations: Pretraining, Tokenization & BPE”; 256 steps; checkpoint 1 = Week 12 RAG with supervised/unsupervised/ensemble topics; `html5_contamination=false` (previously plan 24's Phase 1 was HTML5).
9. **Data Engineer** *(new diagnostic + newly seeded concepts)* — advanced from Week 18 “Data Quality Assertion Pipelines: Great Expectations & Soda Core”; 160 steps; checkpoint 1 = Week 20 Cloud Storage Optimization with dbt topics; day-1 lesson served the seeded roadmap concept.
10. **UI/UX Designer** *(new diagnostic)* — beginner from Week 1 “Foundations of User Experience (UX): Design Thinking & UCD”; 364 steps; checkpoint 1 = Week 3 Persona Development with UX-foundations topics.

Raw machine output: `backend/.runtime/audit_verify_results.json` (regenerated by the script; per-domain first-phase expected/actual, checkpoint authenticity flag, gate codes, persisted done IDs).

## 3. Mastery-gate evidence

For every domain: bare `PATCH /plan-steps/{learn}` before any lesson evidence → **409** (detail references lesson completion); after completing the day's published concepts (+ passing quick checks where present) → **200** and persisted. Practice steps: 409 before a task attempt, **200** after submitting one. This closes the previous “Mark done” bypass while preserving the legitimate complete-the-lesson → mark-done flow; unmarking is never gated (covered by unit test).

## 4. Progress-calculation review

- Plan page overall % = `round(done/total × 100)` over persisted steps — totals legitimately vary (152–364) by duration/starting week; no hardcoded denominator found.
- Streak (dashboard) is computed server-side from `DailyActivity` dates plus completed-step `completed_at` dates (today/yesterday-anchored current streak, longest run, 60-day calendar) — not fabricated client-side.
- Checkpoint section is sealed: viewing never completes a checkpoint; state comes from the checkpoint summary API; pass threshold is administrator-published.

## 5. Caveats

- Verification ran against the clone via the API layer (the same endpoints/payloads the browser calls), not by clicking the live UI with clone users — the live DB intentionally received no audit users. Frontend code was unchanged this phase and was already browser-verified in the prior phase; backend `:8000` was restarted and health/registry-checked live.
- Live seeding of diagnostics (5–10) and Data Engineer concepts was subsequently approved and applied (see `MAIN_LIVE_SEEDING_MANIFEST.md` and §6 below); domains 1–4 diagnostics were not modified.

## 6. Live browser verification (real UI, post-seeding, 2026-12-12)

After live seeding (diagnostics 5–10 + 182 Data Engineer concepts; backup `.runtime/opportunity_pre_domain_seed_20261212-225045.db` verified before writes; Main backend/frontend restarted on the production build; Pilot untouched), the **actual browser UI** was driven end-to-end in Chromium for every domain with a fresh student account (`browser_verify_dN@example.com`, BCA Semester 3):

1. `/signup` → consent → account created.
2. Onboarding 5 steps: Semester 3 + Beginner → domain card selected (all 10 cards shown “ACTIVE TRACK • 26 WEEKS READY”) → domain-specific skills checklist → calibrated sets → review shows the chosen domain.
3. “Complete Onboarding & Start Learning” → `/diagnostic` → “Start 30-Q Benchmark” → `/diagnostic/test` loads that domain's questions (shuffled options; sample Q1 per domain in `MAIN_DIAGNOSTIC_ASSESSMENT_AUDIT.md` §6).
4. All 30 questions answered in the UI (“Submit & Next” per question; answers cannot be revised).
5. Result page shows server-side score, calibrated level, per-tier and per-skill breakdown.
6. Page refresh → identical result persisted.
7. “Start Today's Lesson (Day 1)” → `/my-learning` header shows the correct domain and calibrated week.

| Domain | Attempt ID | Score | Level | Plan domain/week | Persisted after refresh |
|---|---:|---|---|---|---|
| Java Developer | #24 | 5/30 (17%) | Beginner Track | Java Developer · Week 1 of 26 | ✅ |
| Python Developer | #25 | 10/30 (33%) | Beginner Track | Python Developer · Week 1 of 26 | ✅ |
| Full Stack Web Developer | #26 | 6/30 (20%) | Beginner Track | Full Stack Web Developer · Week 1 of 26 | ✅ |
| Data Analyst | #27 | 12/30 (40%) | Beginner Track | Data Analyst · Week 1 of 26 | ✅ |
| Forward Deployed Engineer | #18 | 3/30 (10%) | Beginner Track | Forward Deployed Engineer · Week 1 of 26 | ✅ |
| Backend Developer | #19 | 12/30 (40%) | Beginner Track | Backend Developer · Week 1 of 26 | ✅ |
| Data Scientist | #20 | 9/30 (30%) | Beginner Track | Data Scientist · Week 1 of 26 | ✅ |
| AI / Machine Learning Engineer | #21 | 4/30 (13%) | Beginner Track | AI / Machine Learning Engineer · Week 1 of 26 | ✅ |
| Data Engineer | #22 | 7/30 (23%) | Beginner Track | Data Engineer · Week 1 of 26; Weekly Plan Day 1 opened — seeded concept “Relational modeling, normalization, keys and constraints for pipeline tables” rendered with practice gate | ✅ |
| UI/UX Designer | #23 | 6/30 (20%) | Beginner Track | UI/UX Designer · Week 1 of 26 | ✅ |

**Result: 10/10 domains verified in the real live UI.** No domain displayed another domain's questions (verified by Q1 content per domain and by DB attempt→test-set mapping: attempts 18–27 map 1:1 to test sets 5,6,7,8,9,10,1,2,3,4). Scores came from server-side grading of the submitted answers (near-chance first-option strategy → Beginner calibration in all browser runs; higher-level calibrations verified on the clone, §1–§2 above). The 10 `browser_verify_*` accounts, their profiles, attempts and answers remain in the live DB as verification artifacts; no pre-existing student/progress rows were modified (plans 24 / plan_steps 494 unchanged).
