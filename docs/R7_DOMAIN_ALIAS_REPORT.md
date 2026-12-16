# R7 — Domain 11 (`AI Engineer`) Alias Investigation

**Date:** 2026-12-13
**Scope:** `D:\Opportunity` (Main app only; `D:\Opportunity-Pilot` untouched)
**Live DB:** `D:\Opportunity\backend\opportunity.db`, opened read-only via URI `mode=ro`
**API check:** unauthenticated read-only `GET /domains`, `GET /domains/registry/all`, `GET /domains/11`, `GET /domains/8` on `http://localhost:8000` only. No login performed.

> **NO destructive change was made.** No database row was inserted, updated, or deleted; no code was modified; no service was stopped or started. The only file written by this investigation is this report.

## Executive verdict

Domain 11 is a **DB-only extra domain row** named `AI Engineer` (created 2026-12-11, `version_tag='roadmap-2026-12'`), created by the roadmap seeder because the roadmap specification contains an 11th track (`ai_engineer`) whose `db_domain_name` matches no pre-existing DB domain. It is **not in the 10-domain registry** (`backend/app/services/domain_registry.py` defines IDs 1–10 only; ID 8 is the canonical `AI / Machine Learning Engineer`).

Domain 11 is **unused by every user-facing record checked** (0 profiles, 0 plans by role, 0 diagnostics, 0 skills/questions/test_sets, 0 progress of any kind), but it is **not an exact duplicate of Domain 8**: it owns 182 unique roadmap concepts (40 topics, 0 exact title/content overlap with D8) that exist nowhere else in the DB. Deleting it today would lose that content (source spec remains in the repo), and re-running the seeder would recreate it.

**Recommendation: map `AI Engineer` to canonical Domain 8 conceptually (as the template generator already does), retain Domain 11 internally only until a planned follow-up decides the disposition of its 182 concepts, hide it from enrollable domain listings, then remove it transactionally together with a seeder/spec fix.** Do not present D11 as an 11th enrollable track, and do not just delete the DB row ad hoc. Details and evidence below.

---

## 1. Why Domain 11 exists

### 1.1 Registry: IDs 1–10 only, no 11

`backend/app/services/domain_registry.py:37-236` — `DOMAIN_REGISTRY` contains exactly IDs 1–10. ID 8 is `AI / Machine Learning Engineer` (`slug="ai-ml-engineer"`, ACTIVE, enrollable, curriculum_ready). There is no entry for ID 11 or for the name `AI Engineer`.

Consequences in that module:

- `is_domain_enrollable(11)` returns `(True, None)` — unknown IDs default to enrollable (`domain_registry.py:269-271`).
- `is_domain_curriculum_ready(11)` returns `False` — unknown IDs are treated as not curriculum-ready (`domain_registry.py:296-302`). These two defaults are inconsistent for D11 (see §4.3).

### 1.2 Roadmap spec has 11 tracks; the 11th had no DB domain

`backend/app/curriculum/data/roadmap_curriculum.json` (generated 2026-12-11 from `OpportunityAI_BCA_MCA_All_Domain_Set_Roadmaps.zip`) contains 11 domain keys, each with 182 day records (26 weeks × 7 days, 10 stages):

| Spec key | `title` | `db_domain_name` | DB domain |
|---|---|---|---|
| `java_developer` | Java Developer | Java Developer | 1 |
| `python_developer` | Python Developer | Python Developer | 2 |
| `full_stack_developer` | Full-Stack Developer | Full Stack Web Developer | 3 |
| `data_analyst` | Data Analyst | Data Analyst | 4 |
| `forward_deployed_engineer_fde` | Forward Deployed Engineer (FDE) | Forward Deployed Engineer | 5 |
| `backend_developer` | Backend Developer | Backend Developer | 6 |
| `data_scientist` | Data Scientist | Data Scientist | 7 |
| `ai_ml_engineer` | AI/ML Engineer | AI / Machine Learning Engineer | **8** |
| `data_engineer` | Data Engineer | Data Engineer | 9 |
| `ui_ux_designer` | UI/UX Designer | UI/UX Designer | 10 |
| `ai_engineer` | AI Engineer | **AI Engineer** | **none → created as 11** |

`backend/app/curriculum/roadmap_curriculum.py` is read-only access to this spec (`domain_keys()`, `domain_spec()`, `concept_id()` → `roadmap_<key>_w<week>d<day>`). Its docstring claims "Each of the 10 domains…" (line 5), but the spec actually holds 11 keys — confirmed by `backend/tests/test_roadmap_curriculum.py:22,40`, which asserts `len(keys) == 11` and 2,002 unique concept IDs (11 × 182).

### 1.3 The seeder explicitly creates D11 — and only D11

`backend/app/curriculum/seed_roadmap_topics.py`:

- Docstring lines 6–7: *"A domain that has no Main DB row yet (AI Engineer) is created with its own 26 weeks and 182 days; no other domain rows are created."*
- Lines 97–108: look up `Domain` by `db_domain_name`; if missing and `name != "AI Engineer"`, log a warning and skip; if missing and name is `AI Engineer`, create `Domain(name="AI Engineer", description="Local, role-aware AI engineering track derived from the OpportunityAI roadmap PDFs.", version_tag="roadmap-2026-12")`.
- Lines 41–88: `_get_or_create_week/_get_or_create_day` create missing weeks/days with `reviewer_note="Roadmap-derived track (2026-12-11)"`; lines 115–137: one `Concept` per day with ID `roadmap_ai_engineer_w<week>d<day>`, `order_index=100+(day-1)`, `tier="essential"`, reviewer note `Roadmap ai_engineer · stage …`.
- The seeder collects `totals`/per-domain logging and commits per domain. It does not modify existing rows (additive/idempotent on concept ID).

Live DB matches this exactly: `domains.id=11`, `name='AI Engineer'`, `created_at='2026-12-11 12:40:33'`, `version_tag='roadmap-2026-12'`. IDs 1–4 created 2026-10-28, ID 5 on 2026-11-08, IDs 6–10 on 2026-11-17 (`v1.0-draft`). `backend/scripts/build_data_engineer_roadmap.py:4` likewise refers to "the 11 DB domains".

Prior docs note the same fact without action: `docs/MAIN_DOMAIN_CURRICULUM_MAPPING_AUDIT.md:39` ("Domain 11 (`AI Engineer`) is an alias row in the DB and is not a student-enrollable registry domain") and `docs/MAIN_DOMAIN_BROWSER_VERIFICATION.md:39` ("exists in the Main DB but not in the 10-domain registry; it is intentionally not displayed").

### 1.4 Alias handling in code (inconsistent across layers)

| Layer | Handling of `AI Engineer` | Effect |
|---|---|---|
| `app/ai/template_generator.py:106-114` `resolve_domain_key()` | `"ai engineer" in role` (also exact `ai engineer`/`ai/ml engineer`/`ml engineer`) → returns `"ai_ml"` | Template plans treat `AI Engineer` as the canonical AI/ML track. |
| `template_generator.py:72-75` `DOMAIN_TRACK_SPECS["AI Engineer"]` | Present, identical durations to D8 entry (6 mo / 9 phases / 26 weeks both patterns) | Duration spec duplicated under both names. |
| `template_generator.py:126-137` `_DOMAIN_KEY_TO_SPEC_NAME["ai_ml"]` | → `"AI / Machine Learning Engineer"` | Canonical spec name is D8's name, never D11's. |
| `app/services/profile_service.py:196-199` `ROLE_MAP` | Only `Web Developer → Full Stack…`, `Data/AI Beginner → Data Analyst`. **No `AI Engineer` mapping.** | Profile upsert by free-text role `"AI Engineer"` matches the DB row D11 by name (lines 247–257), sets `domain_id=11`, `target_role="AI Engineer"`. |
| `domain_registry.py` lookup by name (line 244) | No entry named/slugged `AI Engineer` | `get_domain_registry_entry_by_name("AI Engineer") is None`. |
| `app/services/plan_service.py:407-440` `_resolve_plan_domain_id()` | 1) explicit `profile.domain_id` wins; 2) registry name/slug match; 3) DB `Domain.name ILIKE %target_role%` | For a NULL-domain profile with `target_role="AI Engineer"`: step 2 fails (name/slug differ from D8), step 3 matches **D11** (`"AI / Machine Learning Engineer"` does not contain the substring `AI Engineer`). Resolves to 11, not 8. For `target_role="AI / Machine Learning Engineer"` it resolves to 8. |
| `app/api/domains.py:55,114` | `entry = get_domain_registry_entry(id) or …_by_name(name)`; if none, defaults `status=ACTIVE`, `category=software_engineering`, `is_enrollable=True`, `curriculum_ready=True` | D11 is presented as an active, enrollable, curriculum-ready domain (wrong category vs D8's `data_ai`). See §4. |

So conceptually the codebase already treats `AI Engineer` as a *name alias* of the AI/ML track in the template path, while the DB/seeder treats it as a *separate domain row* with its own weeks/days/concepts. That split is the root of R7.


---

## 2. Does Domain 11 duplicate Domain 8?

**Short answer: same career intent, different and much thinner content. Not a row-for-row duplicate; not safely deletable as "redundant copy" without a content decision.**

### 2.1 Counts per domain (live DB, final snapshot 2026-12-13 ~00:32 local)

All counts below were queried read-only (`mode=ro`). Weeks/days/concepts/tasks/quick-checks are joined `curriculum_weeks.domain_id → curriculum_days.week_id → concepts/day_tasks.day_id` (and `quick_check_questions.concept_id`). `curriculum_units` is the separate unit-metadata table (only domains 1–4 have units at all).

| Measure | Domain 8 `AI / Machine Learning Engineer` | Domain 11 `AI Engineer` |
|---|---:|---:|
| `curriculum_weeks` (all `published`) | 26 | 26 |
| `curriculum_days` (all `published`) | 182 | 182 |
| `concepts` total | 728 | 182 |
| `concepts` published | 728 | 182 |
| Concepts per day | **4** on every day (3 original `d8_w…` + 1 `roadmap_ai_ml_engineer_w…`) | **1** on every day (`roadmap_ai_engineer_w…` only) |
| `day_tasks` | 182 (1 per day) | **0** |
| `task_hints` (via tasks) | 0 | 0 |
| `quick_check_questions` (via concepts) | **910** = 546 on original `d8_*` concepts + 364 on roadmap concepts (2 × 182) | **0** |
| `curriculum_units` | 0 | 0 |
| `skills` | 7 | 0 |
| `questions` (diagnostic bank, approved) | 30 | 0 |
| `test_sets` (active) | 1 (`AI / Machine Learning Engineer Diagnostic Assessment (v1)`) | 0 |

Context — the same snapshot for every domain (weeks/days/concepts/tasks/quick-checks/units):

| Domain | Weeks | Days | Concepts (pub.) | Tasks | Quick checks | Units |
|---:|---:|---:|---:|---:|---:|---:|
| 1 Java Developer | 26 | 182 | 755 (728) | 182 | 964 | 26 |
| 2 Python Developer | 26 | 182 | 1,356 (1,232) | 185 | 2,770 | 26 |
| 3 Full Stack Web Developer | 26 | 182 | 881 (840) | 182 | 1,762 | 26 |
| 4 Data Analyst | 26 | 182 | 898 (850) | 182 | 1,796 | 26 |
| 5 Forward Deployed Engineer | 26 | 182 | 770 (728) | 182 | 994 | 0 |
| 6 Backend Developer | 26 | 182 | 728 (728) | 182 | 910 | 0 |
| 7 Data Scientist | 26 | 182 | 728 (728) | 182 | 910 | 0 |
| 8 AI / Machine Learning Engineer | 26 | 182 | 728 (728) | 182 | 910 | 0 |
| 9 Data Engineer | 26 | 182 | 728 (728) | 182 | 910 | 0 |
| 10 UI/UX Designer | 26 | 182 | 728 (728) | 182 | 910 | 0 |
| **11 AI Engineer** | **26** | **182** | **182 (182)** | **0** | **0** | **0** |

So D11 matches the 26-week/182-day *shape* of every other domain but is the only domain with no tasks and no quick checks, and the only one whose concepts are exclusively the single roadmap concept per day. Domains 5–10 (including D8) have the same skeleton: 546 original concepts (3/day, IDs like `d8_w1d1_c1`, `reviewer_note IS NULL`) + 182 roadmap concepts (1/day, IDs `roadmap_<key>_w…`).

*Snapshot note:* `quick_check_questions` total rose during this investigation (8,842 at first scan → 12,836 at final snapshot) because the running server concurrently finished generating quick checks for roadmap concepts in domains 1–10. This investigation made no writes (all DB opens `mode=ro`); D11 quick checks were 0 in both snapshots, and all other counts above (weeks/days/concepts/tasks/profiles/plans) were stable.

### 2.2 Titles: completely different week/day/concept titles

- **D8 weeks** are authored deep-learning titles, e.g. W1 `Deep Learning Foundations: Perceptrons, Activations & Computation Graphs`, W2 `PyTorch Tensors, Automatic Differentiation & Custom Modules`, …, W10 `Large Language Model Foundations…`, W12 `Retrieval-Augmented Generation (RAG)…`, W26 `AI/MLE Capstone Phase 4: Production Deployment & Technical Defense` (all `reviewer_note IS NULL`).
- **D11 weeks** are seeder-generated stage titles: W1–W3 `Week N — Stage 1: Programming & engineering foundations`, W4–W6 `…Stage 2: Backend engineering & data stores`, W7–W9 `…Stage 3: LLM fundamentals`, W10–W12 `…Stage 4: Embeddings & retrieval foundations`, W13–W15 `…Stage 5: RAG engineering`, W16–W17 `…Stage 6: Evaluation, safety & quality`, W18–W20 `…Stage 7: Agents & workflow orchestration`, W21–W22 `…Stage 8: Fine-tuning…`, W23–W24 `…Stage 9: Production, observability…`, W25–W26 `…Stage 10: Portfolio & job readiness` (all `reviewer_note='Roadmap-derived track (2026-12-11)'`).
- **D11 days/concepts repeat 40 topics**: 182 days but only 40 distinct day titles and 40 distinct concept titles (each topic spans ~4–5 days for the 5 learning phases). D8 has 182 distinct day titles and 585 distinct concept titles.
- **Exact-overlap checks (live DB + spec JSON):**
  - Concept-title exact matches between D8 and D11: **0**.
  - Day-title exact matches: **0**.
  - `content_blocks` SHA-256 hash overlap: **0**.
  - Spec topics `ai_engineer` vs `ai_ml_engineer`: 40 vs 39 unique topics, exact topic overlap **0**, day-by-day identical topics **0/182**.

### 2.3 Semantic overlap (themes, not copies)

Title-keyword hits in concepts/weeks (concept or week title contains term, case-insensitive `LIKE`):

| Term | D8 | D11 |
|---|---:|---:|
| RAG | 56 | 34 |
| LLM | 56 | 23 |
| Embedding | 28 | 24 |
| Agent | **0** | **25** |
| Fine-tuning | 56 | 18 |
| Transformer | 33 | 0 |
| PyTorch | 28 | 0 |
| Deep Learning | 32 | 0 |
| retrieval | 28 | 31 |

D11's 10 stages (from spec `ai_engineer`): programming foundations → backend & data stores → LLM fundamentals → embeddings & retrieval → RAG engineering → evaluation/safety → **agents & workflow orchestration** → fine-tuning → production/observability → portfolio. D8's roadmap spec (`ai_ml_engineer`, seeded as the 4th concept/day on D8) is a different sequence: computational foundations → maths/statistics → data preparation → ML fundamentals → evaluation → deep learning → specialised AI → model serving/MLOps → scaling/responsible ML → portfolio. D8's original 546 concepts already cover LLM/RAG/embeddings/fine-tuning/serving in depth (see week titles above), but **agents/workflow orchestration appears only in D11**.

Difficulty/tier: both domains' published concepts are all `tier='essential'`; D11 splits basic 28 / intermediate 84 / advanced 70, D8 basic 28 / intermediate 630 / advanced 70 (the intermediate bulk is its 546 original concepts).

**Conclusion for §2:** D11 duplicates D8's *career intent* (a student searching "AI Engineer" wants the AI/ML track, and the template generator already routes that name to D8's spec), but its 182 concepts are unique roadmap content — including the only Agents stage in the DB. It is a thin parallel track (1 concept/day, no tasks, no quick checks, no units, no skills, no diagnostic), not a copy of D8's 728-concept curriculum.

---

## 3. Does anything reference Domain 11?

Schema first: 95 tables. Tables with a direct `domain_id` column (FK → `domains.id` unless noted) were counted for `domain_id=11` vs `=8`; tables chained via weeks/days/concepts were counted by joining to D11's 26 week IDs (391…), 182 day IDs, and 182 concept IDs (`roadmap_ai_engineer_w…`). Text columns across all tables (excluding FTS shadow tables) were swept for `roadmap_ai_engineer` and for `AI Engineer`.

### 3.1 Direct `domain_id` references — D11 is 0 everywhere

| Table | Rows domain 11 | Rows domain 8 | Table total / note |
|---|---:|---:|---|
| `profiles` | **0** | 2 | 63 total (36 NULL, then D1=2, D2=4, D3=11, D4=3, D5=1, D6=1, D7=1, D8=2, D9=1, D10=1) |
| `skills` | **0** | 7 | 81 total (7–12 per domain 1–10) |
| `test_sets` | **0** | 1 | 10 total, exactly one active set per domain 1–10 |
| `questions` | **0** | 30 approved | 300 total (30 per domain 1–10) |
| `diagnostic_tests` | **0** | 1 | 27 total (D1=3, D2=5, D3=10, D4=3, D5–D10=1 each) |
| `student_paths` | **0** | 2 | 27 total; D8 rows: students 114, 118, both `active` |
| `curriculum_units` | **0** | 0 | 104 total, only domains 1–4 (26 each) |
| `curriculum_weeks` | **26** | 26 | The only direct-reference rows D11 owns (its own curriculum) |
| `domain_milestone_exams` | 0 | 0 | 1 total (domain 4) |
| `project_templates` | 0 | 0 | 42 total (domains 1–4 only) |
| `cohort_requests` | 0 | 0 | 1 total |
| `job_postings` | 0 | 0 | 0 total |
| `recruitment_requests` | 0 | 0 | 37 total |
| `student_pilot_feedback.domain_id` | 0 | 0 | 1 total |
| `entitlement_access_logs.domain_id` | 0 | 0 | 0 total |

Profiles for D8 are IDs 53 (user 114) and 57 (user 118), both `target_role='AI / Machine Learning Engineer'`. No profile has `target_role='AI Engineer'` (exact or substring, excluding false positives in §3.3): the only AI-role profiles are the two D8 rows above. `subscription_tiers` is empty (0 rows), so `accessible_domains` references nothing.

### 3.2 Plans and plan steps — no `domain_id` column; no D11 plan

`plans` schema is `(id, user_id, target_role, result_json, prompt_version, created_at, source, duration_months, starting_level, checkpoint_schedule, roadmap_pattern)` — **there is no `plans.domain_id`**; domain linkage is via `profiles.domain_id` / `target_role` at generation time (`plan_service._resolve_plan_domain_id`, §1.4), and plans store only the resulting `target_role` text.

- 24 plans total. By `target_role`: Full Stack Web Developer 11, Python Developer 7, Data Analyst 3, Java Developer 1, DevOps Engineer 1, **AI / Machine Learning Engineer 1** (plan 24, user 114, `source='ai'`). **Plans with `target_role='AI Engineer'`: 0.**
- Plan 24 is the known contaminated legacy plan (HTML5/CSS3 phases) documented in `docs/MAIN_DOMAIN_CURRICULUM_MAPPING_AUDIT.md:13-20`; it has nothing to do with D11 rows.
- `plan_steps` (494 rows) has no domain/concept/day FK (only `plan_id → plans.id` CASCADE). Text search of `plan_steps.title/description/phase_name` for `AI Engineer` and for `roadmap_ai_engineer`: **0 hits**.
- `plans.result_json LIKE '%AI Engineer%'`: 1 hit, a false positive — plan 5 (`target_role='Data Analyst'`) project text “…Showcases modern **AI engineering** competence…”. Case-insensitive substring, not a domain reference.

### 3.3 Indirect chains via D11 weeks/days/concepts — all zero except D11's own content

D11 week IDs count 26, day IDs 182, concept IDs 182. Every FK chain into those rows:

| Referencing table (FK) | D11 rows | Table total |
|---|---:|---:|
| `curriculum_days.week_id → curriculum_weeks` | 182 (own days) | 2,002 |
| `concepts.day_id → curriculum_days` | 182 (own concepts) | 8,482 |
| `day_tasks.day_id → curriculum_days` | **0** | 1,823 |
| `quick_check_questions.concept_id → concepts` | **0** | 12,836 at final snapshot |
| `student_day_progress.day_id → curriculum_days` | **0** | 13 |
| `student_concept_progress.concept_id → concepts` | **0** | 5 |
| `concept_understanding_records.concept_id` | 0 | 36 |
| `understanding_attempt_history.concept_id` | 0 | 10 |
| `student_misconceptions.concept_id` | 0 | 0 |
| `spaced_review_items.concept_id` | 0 | 0 |
| `student_understanding_feedback.concept_id` | 0 | 0 |
| `student_reflections.day_id` | 0 | 0 |
| `student_pilot_feedback.day_id` | 0 | 1 |
| `concepts.shared_from_concept_id → concepts` (incoming) | 0 | — |

By-domain breakdowns confirm the zeros are not sampling artefacts: `student_day_progress` joins to domains 3 (11 rows) and 4 (2 rows) only; `student_concept_progress` joins to domain 3 only (5 rows). `practice_attempts` (0 rows), `student_task_attempts` (3, via `day_tasks` which has no D11 rows), `checkpoint_attempts` (4, via plans), `daily_activities` (4, via plan steps) — none can reach D11.

Historical/forensic text sweep (all TEXT/JSON/CHAR columns, FTS shadow tables excluded):

- `roadmap_ai_engineer` appears **only** in `concepts.id` (182) and `concepts.reviewer_note` (182) — D11's own rows.
- `AI Engineer` substring appears in: `domains.name` (1 = D11's own row), `domains.description` (1 = own row), `plans.result_json` (1 false positive, §3.2), `student_recruitment_preparations.tailored_resume` (14 rows, all the phrase “Opportunity**AI Engineer**ing curriculum” — false positives; that table has no domain FK).
- `audit_logs`: 0 hits for `AI Engineer`.
- `community_problems.domain` (free text): only `Full Stack Web` (1 row).

**Conclusion for §3:** No user, profile, plan, assessment, skill, question, test set, path, progress record, or historical record references Domain 11. The only rows mentioning it are its own domain/week/day/concept rows (26 + 182 + 182) and the seeder/spec code that created them.

---

## 4. Is Domain 11 exposed to students?

### 4.1 Live API shape (read-only GETs, no login)

- `GET /domains/registry/all` → **10 entries, IDs 1–10, no 11** (sourced purely from `DOMAIN_REGISTRY`, `app/api/domains.py:22-42`).
- `GET /domains` → **11 entries, IDs 1–11** (DB-backed `domain_service.list_domains()`, ordered by name; `app/api/domains.py:51-79`). The D11 entry is:
  `{"id":11,"name":"AI Engineer","description":"Local, role-aware AI engineering track derived from the OpportunityAI roadmap PDFs.","skills":[],"status":"ACTIVE","category":"software_engineering","is_enrollable":true,"curriculum_ready":true,"suggested_competencies":[],"created_at":"2026-12-11T12:40:33"}` — i.e. presented as ACTIVE/enrollable/curriculum-ready with empty skills, and category `software_engineering` (D8 is `data_ai`).
- `GET /domains/11` → same D11 object (`app/api/domains.py:88-135`; DB row found, registry entry None → same defaults).
- `GET /domains/8` → canonical D8 object with its 7 DB skills and registry competencies.

So at API level D11 **is** exposed as a seemingly enrollable domain on the DB-backed endpoints, contradicting the older browser-verification note that it is "intentionally not displayed" (`docs/MAIN_DOMAIN_BROWSER_VERIFICATION.md:39` — that observation was about the registry-driven onboarding cards, §4.2).

### 4.2 Student-facing frontend: normally hidden, fallback-visible

Frontend API client (`frontend/src/lib/api.ts:251-263`): `domainApi.list()` → `GET /domains` (11 domains incl. D11); `domainApi.listRegistryAll()` → `GET /domains/registry/all` (10 domains).

Call sites (grep `domainApi` in `frontend/src`):

| Screen | Code | D11 visible? |
|---|---|---|
| Student onboarding | `frontend/src/app/onboarding/page.tsx:346` `domainApi.listRegistryAll().catch(() => domainApi.list())` | **No** in normal operation (registry succeeds → 10 cards). D11 would appear only if the registry request fails and the fallback fires. |
| Student dashboard | `frontend/src/app/dashboard/page.tsx:87` `domainApi.listRegistryAll().catch(() => domainApi.list().catch(() => []))` | Same as above. |
| Admin milestones (head-admin only) | `frontend/src/app/admin/milestones/page.tsx:78` `domainApi.list()` | **Yes** — D11 appears in the head-admin domain dropdown (milestone-exam authoring). Not student-facing. |
| Admin syllabus (head-admin only) | `frontend/src/app/admin/syllabus/page.tsx:1369` → `GET /admin/syllabus/domains` | **Yes** — backend (`app/api/admin_syllabus.py:267-328`) iterates *all* `Domain` rows, so D11 is listed with weeks=26, days=182, concepts=182, tasks=0, quick-check questions=0, enrolled_students=0. Head-admin only. |

No literal `AI Engineer` and no hardcoded domain 11 exist anywhere in `frontend/src` (grep: 0 matches). No student screen links to `domain_id=11` in the normal flow, and there are 0 profiles/students on D11 to render it.

### 4.3 Authenticated curriculum API and the latent enrollment path (code inspection only; no login performed)

- `GET /curriculum/weeks?domain_id=11` (`app/api/curriculum.py:104-125`) would, by code path, return D11's 26 published weeks to any authenticated student: `_raise_if_domain_in_authoring` only blocks `AUTHORING_ONLY` registry entries, and `curriculum_service._is_domain_student_accessible()` (`curriculum_service.py:601-615`) returns `True` for a non-registry DB domain that is not authoring. A prior security audit recorded the equivalent live behaviour (`docs/SECURITY_AUDIT_COMPLETE_REPORT.md:106`: `/curriculum/weeks?domain_id=…11` → 26 weeks). This investigation did not log in to re-test it.
- **Profile creation is not gated for D11:** `profile_service.upsert_profile` with `domain_id=11` passes the enrollability check (registry entry is `None`, so the `… is not None and not can_enroll` guard at `profile_service.py:233` does not raise), finds the DB row, and would stamp `target_role='AI Engineer'`, `domain_id=11`. Same for the by-role path (§1.4). Any client can call this API directly even though the onboarding UI never offers D11.
- **Diagnostic is gated:** `diagnostic_service` checks `is_domain_curriculum_ready(11)` → `False` → HTTP 400 (`diagnostic_service.py:234-239`). A hypothetical D11 profile could not start a diagnostic (there is also no test set/questions for D11).
- **Plan generation would use D11 weeks:** `plan_service` resolves domain 11 (§1.4), finds 26 published weeks, and takes the curriculum-assembly path (`plan_service.py:559-573`) assembling from D11's weeks/days/concepts — with 0 core skills (`Skill.domain_id=11` = 0 rows) and 0 tasks/quick-checks downstream.

In short: students cannot reach D11 through the current UI, no student is on it, but the API layer does not consistently hide it — `/domains`, `/domains/{id}`, `/curriculum/weeks?domain_id=11`, admin listings, and direct profile creation all treat it as a live domain, while diagnostics treat it as not-ready.

---

## 5. Would migration/removal break relationships?

### 5.1 FK graph around Domain 11

Current FK actions (from live `PRAGMA foreign_key_list` and `app/models/`):

- `curriculum_weeks.domain_id → domains.id` **CASCADE** — 26 D11 rows.
- `curriculum_days.week_id → curriculum_weeks.id` **CASCADE** — 182 D11 rows.
- `concepts.day_id → curriculum_days.id` **CASCADE** — 182 D11 rows; `concepts.shared_from_concept_id` **SET NULL** — 0 incoming from anywhere.
- `day_tasks.day_id`, `quick_check_questions.concept_id`, `student_day_progress.day_id`, `student_reflections.day_id`, `student_pilot_feedback.day_id`, `student_concept_progress.concept_id`, `concept_understanding_records`, `student_misconceptions`, `spaced_review_items`, `understanding_attempt_history`, `student_understanding_feedback` — all CASCADE into the chain, all **0 D11 rows** (§3.3).
- Direct `domain_id` children of `domains`: `curriculum_units` CASCADE (0), `skills` CASCADE (0), `test_sets` CASCADE (0), `questions` CASCADE (0), `diagnostic_tests` CASCADE (0), `domain_milestone_exams` CASCADE (0), `cohort_requests` CASCADE (0), `student_paths` CASCADE (0), `student_pilot_feedback` CASCADE (0), `profiles` SET NULL (0), `job_postings` SET NULL (0), `recruitment_requests` SET NULL (0), `project_templates` RESTRICT (0).

`PRAGMA integrity_check` = `ok`. `PRAGMA foreign_key_check` returns 6 pre-existing orphan rows, all in `task_hints` (ids 1679–1684 → missing `day_tasks`) — unrelated to D11 (D11 has no tasks); noted here only so a future migration does not mistake them for D11 blockers.

**Therefore:** a single-transaction delete of the D11 domain row with FK enforcement enabled would cascade cleanly to its 26 weeks / 182 days / 182 concepts and touch **no user, plan, profile, assessment, progress, skill, question, or template rows**, because none exist. The `RESTRICT` child (`project_templates`) and all `SET NULL` children have 0 D11 rows. There is no orphan-creation risk from the D11 side provided the delete is done as one domain-row delete (or an explicit weeks→days→concepts ordered delete) inside a transaction with FKs on — partial/manual deletes with FKs off are the only way to orphan D11 content.

### 5.2 What a naive delete would still break or lose

1. **Content loss (not FK breakage):** the 182 `roadmap_ai_engineer_*` concepts are unique DB content (40 topics incl. the only Agents stage, §2). They survive only in the repo spec `roadmap_curriculum.json` (`ai_engineer` key) if the DB rows are deleted. A delete without first deciding "discard vs migrate selected topics into D8" destroys the seeded form of that track.
2. **The seeder recreates D11:** `seed_roadmap_topics()` special-cases `AI Engineer` creation (§1.3). Any DB-only cleanup is undone by the next full seed run (and `test_roadmap_curriculum.py` asserts the 11-key/2,002-concept behaviour). Removal must therefore include a code/spec change: e.g. remap the `ai_engineer` spec's `db_domain_name` to `AI / Machine Learning Engineer` (merging concepts would then collide semantically with D8's existing roadmap concepts — see §6), or drop/retire the `ai_engineer` spec key and the seeder special case, with test updates.
3. **Mechanical re-parenting to D8 is not clean:** D8 already has weeks 1–26 with authored titles and 4 concepts/day. D11's concepts are keyed to its own day rows and week titles (`Week N — Stage …`); moving them onto D8 days would overlay Python-foundations/Agents topics onto deep-learning days with mismatched titles and ordering. Any migration of selected D11 topics (notably Agents, stage 7) into D8 is an editorial curriculum change, not a FK-safe copy.
4. **API behaviour changes:** after removal, `GET /domains` returns 10 domains and `GET /domains/11` 404s (or falls through to registry → also 404). `GET /curriculum/weeks?domain_id=11` would return no weeks. No current client depends on these (student UI uses registry, §4.2; head-admin syllabus/milestones would simply list 10 domains). The `is_domain_enrollable` / `is_domain_curriculum_ready` unknown-ID defaults should be tightened at the same time, or a future stray DB domain recreates the same latent path (§4.3).

---

## 6. Recommendation

**Map to canonical Domain 8; retain Domain 11 internally only as a short-term holding state; migrate-or-discard its unique concepts by explicit product decision; then remove it. Do not keep it as a second enrollable AI domain, and do not delete it ad hoc today.**

Rationale, tied to the evidence:

1. **Canonical identity is already Domain 8.** The registry (IDs 1–10), diagnostic bank (30 questions, 1 test set), skills (7), profiles (2), student paths (2), diagnostic attempts (1), and the single AI plan all live on D8. The template generator already resolves the name `AI Engineer` to the D8 spec (`ai_ml`). Two enrollable AI domains would split students, diagnostics, and progress for no product reason evidenced in the data (0 students chose D11; it is not even offered in onboarding).
2. **Retaining D11 internals short-term is safe and lossless.** All FK/progress references are 0 (§3, §5.1), so nothing breaks while it sits unused; keeping the rows preserves the 182 unique roadmap concepts (incl. Agents) until a curriculum owner decides whether selected D11 topics should be folded into D8 editorially or discarded (the spec JSON in-repo is the fallback source either way).
3. **Hiding it from enrollable listings should happen with/before any later removal.** Concretely, in a future approved change (not made here): (a) make `GET /domains` and `GET /domains/{id}` registry-driven or explicitly exclude non-registry DB domains; (b) close the profile-creation path for non-registry domain IDs (`profile_service` / `is_domain_enrollable` unknown-ID default); (c) add an explicit `AI Engineer → D8` alias in `ROLE_MAP` / `_resolve_plan_domain_id` so the name resolves to 8 in every layer, matching `template_generator.resolve_domain_key`; (d) decide `_is_domain_student_accessible` policy for non-registry domains.
4. **Removal, when approved, is a single planned migration, not a manual row delete:** backup → export/archive the 182 D11 concepts → one transaction deleting domain 11 (FK CASCADE removes its 26 weeks/182 days/182 concepts; §5.1) → remove/retire the `ai_engineer` spec key or remap its `db_domain_name`, remove the seeder special case, update `test_roadmap_curriculum.py` (11 keys/2,002 concepts) and any domain-count assumptions → verify `GET /domains` = 10, FK checks, and D8 counts unchanged (728 concepts, 182 tasks). Re-running the seeder before the code fix would recreate D11, so code and DB must change together.
5. **Not recommended:** (i) promoting D11 to an 11th registry domain — it has no skills, diagnostic, tasks, quick checks, or units, and would duplicate D8's intent with inferior content (§2); (ii) mechanical re-parenting of D11 days/concepts onto D8 weeks — titles/topics do not align (§5.2.3); (iii) DB-only deletion without the seeder/spec fix — silently reverted by the next seed (§5.2.2).

If a future product decision is simply "the `ai_engineer` roadmap track is abandoned", then removal-only (step 4, with discard instead of migrate) is justified by the proven-zero usage in §3 — but that decision should be recorded explicitly, because the content loss in §5.2.1 is real even though the user impact is zero.

---

## 7. Method and safety statement

- Database: opened exclusively with SQLite URI `mode=ro` (`file:D:/Opportunity/backend/opportunity.db?mode=ro`); only `SELECT`/`PRAGMA` reads were issued. No `INSERT`/`UPDATE`/`DELETE`/`CREATE` was executed against the live DB.
- API: only unauthenticated `GET` requests to `/domains*`. No login was performed (no new accounts created; existing `browser_verify_*` accounts were not needed), no POST/PATCH/DELETE calls were made.
- Services: none stopped, started, or restarted. `D:\Opportunity-Pilot` was not touched.
- Code: read-only inspection (registry, seeder, spec, template/profile/plan/diagnostic/curriculum services, API routes, frontend `domainApi` call sites, tests).
- Counts are a live snapshot taken 2026-12-13 (~00:32 local for the §2.1 table; other tables stable across the investigation). The running server concurrently added roadmap quick-check rows during the investigation (§2.1 snapshot note); D11-specific counts (0 tasks, 0 quick checks, 0 references) were identical at first and final scans.
- **NO destructive change was made by this investigation.** The sole write is this report: `D:\Opportunity\docs\R7_DOMAIN_ALIAS_REPORT.md`.

## 8. Main-agent verification addendum (2026-12-13, post-R5)

Independently re-measured by the main agent on the live DB at post-R5 SHA `eae3dbea…a60` (`backend/.runtime/r7r8_verify.py`, read-only):

- Domains table: 11 rows; D11 `AI Engineer`, D8 `AI / Machine Learning Engineer`. D11: 26 weeks / 182 days / **182 published** concepts / 0 tasks / 0 quick checks / 0 units. D8: 26 / 182 / **728 published** concepts / 182 tasks / **910 quick checks** (546 authored + 364 roadmap added by R2) / 0 units. ✔ matches §2.1
- References: profiles D8=2, D11=0; plans `AI%` = only `AI / Machine Learning Engineer` (1) — no `AI Engineer` plan; skills D8=7/D11=0; questions 30/0; test_sets 1/0; D11 `student_day_progress` = 0. ✔ matches §3
- Overlap: D8∩D11 concept titles = **0** (585 vs 40 distinct titles); exact `content_blocks` overlap = **0**. ✔ matches §2.2
- Code: seeder special case confirmed at `app/curriculum/seed_roadmap_topics.py:98-108` (creates `Domain(name='AI Engineer', version_tag='roadmap-2026-12')` when absent); `DOMAIN_REGISTRY` keys are exactly 1–10; `template_generator.py:72` maps `"AI Engineer"`. ✔ matches §1
- API: unauthenticated `GET /domains` currently exposes **both** D8 and D11 as `ACTIVE, is_enrollable=true`. ✔ matches §4.1

**Verdict: the draft's evidence is verified; its recommendation stands unchanged (§6). No alias action was executed in R7** — mapping/hiding/removal remains gated on an explicit migrate-vs-discard decision plus the seeder/spec fix in one planned change.
