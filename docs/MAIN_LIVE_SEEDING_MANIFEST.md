# MAIN — Live Seeding Manifest (Domains 5–10 Diagnostics + Data Engineer Concepts)

**Date:** 2026-12-12  
**Status:** **PREPARED — NOT APPLIED.** Live Main DB untouched (SHA-256 `03320ad239ca39e1f742cbc0187228eb81cd3046fcdcac88d3862b6be098cc14` at preparation; re-verify before applying). Pilot untouched. **Applying requires explicit approval.**

This manifest describes the exact, additive-only database changes to promote domains 5–10 to full learning readiness: diagnostic assessments for domains 5–10 and the missing Data Engineer curriculum concepts. Everything below was executed and verified **only on an isolated clone** (`.runtime/audit_clone.db`, fresh SQLite backup of live): readiness checks 47/47, student workflow 10/10 domains, regression suites 134 passed.

## 1. Exact changes (additive only — zero existing rows modified or deleted)

### 1a. Diagnostics seed — `backend/scripts/seed_domain_diagnostics.py --live`

Per domain 5–10:

| Object | Change | Detail |
|---|---|---|
| `skills` | **Insert** missing exact-name rows only | Names = registry `suggested_competencies` (listed in §3). Domain 5’s 7 pre-existing comma-split garbage skill rows are **not** touched. |
| `questions` | **Insert 30/domain** (180 total) | Source: `backend/app/curriculum/diagnostic_questions.py`. `status='approved'`, `reviewer_note='Authored domain diagnostic bank (composition-validated)'`, `skill_id` → the exact-name skill at the authored index, `correct_answer` always one of the 4 options. |
| `test_sets` | **Insert 1/domain** (6 total) | `name='<Domain> Diagnostic Assessment (v1)'`, `version=1`, `status='active'`. IDs are DB-assigned at apply time. |
| `test_set_questions` | **Insert 30/domain** (180 total) | `position` 1–30, ordered basic → intermediate → advanced (authored order within difficulty). |

Composition per domain (identical for 5–10):

| Difficulty | concept_mcq | output_prediction | spot_the_error | complete_the_code |
|---|---:|---:|---:|---:|
| basic | 4 | 3 | 2 | 1 |
| intermediate | 3 | 3 | 2 | 2 |
| advanced | 3 | 4 | 1 | 2 |

### 1b. Data Engineer concepts seed — `seed_roadmap_topics(db, keys=['data_engineer'])`

| Object | Change | Detail |
|---|---|---|
| `curriculum_weeks` / `curriculum_days` | **None** | All 26 weeks / 182 days for domain 9 already exist published; seeder returns `weeks_created=0, days_created=0`. |
| `concepts` | **Insert 182** | IDs `roadmap_data_engineer_w{1..26}d{1..7}`, `status='published'`, `tier='essential'`, `is_core=true`, `estimated_minutes=10`, `order_index=100+(day-1)`, `visual_waived=true` (reason: authoritative-text roadmap topics), `difficulty`: basic 28 (wks 1–4) / intermediate 84 (wks 5–16) / advanced 70 (wks 17–26), `content_blocks` = theory + checkpoint + official-source links (spec: `backend/scripts/build_data_engineer_roadmap.py`), attached to the existing domain-9 day rows. |

No other tables are written by either seed (`users`, `profiles`, `plans`, `plan_steps`, `day_tasks`, `quick_check_questions`, `task_hints` unchanged — clone-measured delta 0).

### 1c. Expected row counts

Baseline measured on live (read-only) at preparation; “after” measured on the seeded clone:

| Table | Before | After | Delta |
|---|---:|---:|---:|
| `skills` | 36 | 81 | **+45** |
| `questions` | 120 | 300 | **+180** |
| `test_sets` | 4 | 10 | **+6** |
| `test_set_questions` | 120 | 300 | **+180** |
| `concepts` | 8,300 | 8,482 | **+182** |
| `curriculum_weeks` | 286 | 286 | 0 |
| `curriculum_days` | 2,002 | 2,002 | 0 |
| `day_tasks` | 1,823 | 1,823 | 0 |
| `quick_check_questions` | 8,842 | 8,842 | 0 |
| `users` / `profiles` / `plans` / `plan_steps` | 114 / 53 / 24 / 494 | unchanged | 0 |

Per-domain skills created: D5 +5 (7→12 incl. legacy rows), D6 +7 (0→7), D7 +7 (0→7), D8 +7 (0→7), D9 +7 (0→7), D10 +12 (0→12).

## 2. Procedure (only after approval)

```powershell
# 0. Maintenance: stop ONLY the Main backend listener on :8000 (never Pilot :8001/:3001)
#    (stop the owning python/uvicorn process for 127.0.0.1:8000, confirm port free)

cd D:\Opportunity\backend

# 1. Backup (consistent snapshot via SQLite backup API from a read-only connection)
venv\Scripts\python.exe -c "import sqlite3,hashlib,datetime; ts=datetime.datetime.now().strftime('%Y%m%d-%H%M%S'); src=sqlite3.connect('file:opportunity.db?mode=ro',uri=True); dst=sqlite3.connect(f'.runtime/opportunity_pre_domain_seed_{ts}.db'); src.backup(dst); dst.close(); src.close(); print('backup written', ts)"
#    then: sha256sum opportunity.db .runtime\opportunity_pre_domain_seed_*.db  (record both hashes)
#    and:  PRAGMA integrity_check  -> 'ok' on the backup; counts match §1c "Before".

# 2. Seed diagnostics (guard refuses opportunity.db without --live)
venv\Scripts\python.exe scripts\seed_domain_diagnostics.py --live

# 3. Seed Data Engineer concepts
venv\Scripts\python.exe -c "from app.database import SessionLocal; from app.curriculum.seed_roadmap_topics import seed_roadmap_topics; db=SessionLocal(); print(seed_roadmap_topics(db, keys=['data_engineer'])); db.close()"

# 4. Restart Main backend on :8000, then verify (§4).
```

Expected outputs: diagnostics — six lines `status='seeded', questions=30, composition_valid=True` (skills_created 5/7/7/7/7/12); roadmap — `{'domains': 1, 'weeks_created': 0, 'days_created': 0, 'concepts_created': 182, 'concepts_skipped': 0}`.

**Idempotent by design:** re-running prints `skipped_existing_active_set` ×6 and `concepts_created=0, concepts_skipped=182`. Safe to retry after a partial failure.

## 3. Skill rows inserted (exact names)

- **D5 FDE (+5):** Systems Architecture & Integration · Cloud Deployment & Infrastructure · Enterprise Security & Auth · Production Telemetry & Observability · Client Technical Solution Design
- **D6 Backend (+7):** Advanced API Design & OpenAPI · Distributed Systems Architecture · Caching with Redis & Memcached · Message Brokers (Kafka / RabbitMQ) · Container Orchestration & Docker · Database Indexing & Query Tuning · High-Throughput Concurrency
- **D7 Data Scientist (+7):** Linear Algebra & Multivariate Calculus · Statistical Inference & Probability · Feature Engineering & Cleansing · Supervised & Unsupervised ML · Scikit-Learn Workflows · Model Evaluation & Cross-Validation · Data Storytelling & Executive Reporting
- **D8 AI/ML (+7):** Neural Network Architectures (CNN/RNN/Transformer) · PyTorch / TensorFlow Frameworks · LLM Fine-Tuning & Prompt Engineering · Vector Databases & RAG Pipelines · Model Quantization & Optimization · MLOps & CI/CD for Models · Scalable Model Serving (Triton / TorchServe)
- **D9 Data Engineer (+7):** Batch & Stream Processing (Spark / Flink) · Workflow Orchestration (Airflow / Dagster) · Data Warehousing (Snowflake / BigQuery) · Data Modeling (Star Schema / Data Vault) · Lakehouse Architectures (Delta / Iceberg) · Data Quality & Validation · Infrastructure as Code for Data
- **D10 UI/UX (+12):** Design fundamentals · Colour theory and typography · User research and personas · User journeys and information architecture · Wireframing · Prototyping · Figma · Design systems · Responsive design · Accessibility · Usability testing · Portfolio projects

## 4. Post-seed verification checklist (read-only)

1. Counts equal §1c “After”; `PRAGMA integrity_check` → `ok`.
2. `PRAGMA foreign_key_check` → exactly the 6 pre-existing `task_hints` orphans (present before seeding; untouched by this change — do not mistake for seed damage).
3. Per domain 5–10: one active test set; 30 approved questions matching the §1a grid; positions 1–30 contiguous; every `questions.domain_id`/`skills.domain_id` equals the test set domain; every `correct_answer ∈ options`.
4. Domain 9: 182 `roadmap_data_engineer_%` concepts, all published, chained day→week→domain 9, non-empty `content_blocks`.
5. Runtime smoke (no writes): `GET /health` OK; `GET /domains/registry/all` 10× ACTIVE/enrollable.
6. Optional functional smoke: one fresh test student in a domain 5–10 completes the diagnostic and generates a plan whose first phase is that domain’s Week 1/5/10/18 title (clone-verified pattern).

## 5. Rollback

**Preferred — restore backup** (exact, returns the pre-seed file hash):

```powershell
# stop Main backend (:8000) first; then:
Copy-Item .runtime\opportunity_pre_domain_seed_<ts>.db opportunity.db -Force
# verify: sha256 equals the pre-seed hash recorded in step 1; PRAGMA integrity_check = ok
# restart Main backend
```

Caveat: restore also discards any writes made after seeding — roll back promptly inside the maintenance window.

**Surgical alternative** (only if **no** student diagnostic attempts/plans were created against the new content; backend stopped):

```sql
DELETE FROM test_set_questions WHERE test_set_id IN
  (SELECT id FROM test_sets WHERE domain_id BETWEEN 5 AND 10 AND name LIKE '%Diagnostic Assessment (v1)%');
DELETE FROM test_sets WHERE domain_id BETWEEN 5 AND 10 AND name LIKE '%Diagnostic Assessment (v1)%';
DELETE FROM questions WHERE domain_id BETWEEN 5 AND 10 AND status='approved'
  AND reviewer_note='Authored domain diagnostic bank (composition-validated)';
DELETE FROM concepts WHERE id LIKE 'roadmap_data_engineer_%';
DELETE FROM skills WHERE (domain_id,name) IN (VALUES (5,'Systems Architecture & Integration'), /* …all §3 names… */ );
```

Then verify counts return to §1c “Before” and `integrity_check` is `ok`. (The DB file hash will differ from the original after surgical deletes — expected; only backup-restore reproduces the exact hash.) If any `test_answers`/`diagnostic_tests` reference the new sets/questions, do **not** use the surgical path — restore the backup.

## 6. Verification evidence behind this manifest (clone only)

- `scripts/verify_domain_readiness_clone.py` → **47/47**: integrity/FK baseline; curriculum chains all 10 domains (26 published weeks, 182 days, 0 orphan concepts/days); diagnostic contracts all 10 domains; DE 182/182 complete; template mapping all roles + unknown; answer evaluation — domains 5–10 all-correct → advanced with `is_correct` sum 30/30, all-wrong → beginner with 0/30 (server-side grading over shuffled options).
- `scripts/verify_all_domains_clone.py` → **10/10 student workflows** (diagnostic level → authentic first phase → lesson → 409→200 gate → persisted).
- Regression suites → **134 passed** (domain-alignment, plans, mock mode, phase 2a/2b/3a/3b/4, profiles, roadmap spec, curriculum engine).
- Companion reports: `MAIN_DOMAIN_CURRICULUM_MAPPING_AUDIT.md`, `MAIN_DIAGNOSTIC_ASSESSMENT_AUDIT.md`, `MAIN_CHECKPOINT_DOMAIN_ALIGNMENT_AUDIT.md`, `MAIN_ALL_10_DOMAINS_REPAIR_REPORT.md`, `MAIN_ALL_10_DOMAINS_BROWSER_VERIFICATION.md`.

**Gate:** prepared for approval. No live write has been performed.
