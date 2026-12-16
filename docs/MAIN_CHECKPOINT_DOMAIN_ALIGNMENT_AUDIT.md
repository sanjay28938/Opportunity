# MAIN — Checkpoint ↔ Domain Alignment Audit

**Date:** 2026-12-12  
**Scope:** `D:\Opportunity` (Main only)  
**Method:** code tracing in `curriculum_assembly_service.py`, clone plan generation for all 10 domains, and live plan-24 inspection (read-only).

## 1. Bugs found

1. **Wrong count for assembled plans.** The legacy schedule derived checkpoint count from the number of roadmap phases. Assembly phases are single weeks (26 for 6 months), which produced ~26 checkpoints instead of the product rule of one every 20 days (~9 for 6 months).
2. **Wrong topics for contaminated plans.** Live plan 24 (AI/ML) checkpoint 1 listed `Web Development Topic 1`, `Syntax Scaffolding`, … — template filler from the Full Stack branch, unrelated to the AI/ML curriculum.
3. **Duplicate topics.** Cumulative topic collection repeated the same topic once per step (learn + practice steps share key topics), yielding `[topic, topic, topic, topic]`.

## 2. Fix

`_build_week_checkpoint_schedule(phases, duration_months, start_time)` in `curriculum_assembly_service.py`:

- **Count from duration:** `round(duration_months * 30 / 20)` checkpoints (3 mo → 5, 5 mo → 8, 6 mo → 9, 8 mo → 12).
- **Day/date:** checkpoint *i* at day `20*i`, scheduled date = plan start + that many days.
- **Phase:** the week-phase covering that day, `week_offset = (day - 1) // 7` from the plan's starting week; `phase_name` is that phase's real curriculum name (`Week N: <DB week title>`).
- **Target concepts:** topics covered cumulatively from plan start through the covering week, **deduplicated preserving order**, first 4.

Template-fallback plans keep `_build_checkpoint_schedule` from `template_generator`, which now uses each domain's own authored outlines (checkpoint topics derive from the domain's phases, verified by test).

## 3. Clone evidence — checkpoint 1 per domain

| Domain | Dur. | #Ckpts | Ckpt 1 phase (authentic DB week) | Ckpt 1 target concepts (first listed) |
|---|---:|---:|---|---|
| 1 Java Developer | 5 mo | 8 | Week 20: REST API Development with Spring MVC & Jakarta Validation | HTTP, REST, controllers, services and repositories |
| 2 Python Developer | 6 mo | 9 | Week 3: Collections: Lists, Tuples & Memory Mutation Mechanics | Python Runtime, Scripts, and Print Output |
| 3 Full Stack Web Developer | 8 mo | 12 | Week 7: React Hooks and Forms | CSS selectors, box model, positioning, Flexbox and Grid |
| 4 Data Analyst | 5 mo | 8 | Week 12: Data Cleanup & Hygiene: Handling Dirty Real-World Data | Missing values, duplicates, inconsistent categories and outliers |
| 5 Forward Deployed Engineer | 6 mo | 9 | Week 20: The Field-to-Product Bridge: Scaling Bespoke Workflows | Design integrations, data flows, permissions and failure paths |
| 6 Backend Developer | 6 mo | 9 | Week 3: Relational Database Modeling, Normalization & PostgreSQL | Choose one primary language and learn syntax, functions, data structures and OOP |
| 7 Data Scientist | 6 mo | 9 | Week 7: Linear Algebra for Data Science: Vectors, Matrices & Eigenvalues | Vectors, matrices, dot products and matrix operations |
| 8 AI / Machine Learning Engineer | 6 mo | 9 | Week 12: Retrieval-Augmented Generation (RAG): Document Chunking & Synthesis | Supervised learning: regression and classification |
| 9 Data Engineer | 6 mo | 9 | Week 20: Cloud Storage Optimization: S3 / GCS Lifecycle, Compaction & Cost | dbt project fundamentals: models, refs/sources, configs and Jinja macros |
| 10 UI/UX Designer | 6 mo | 9 | Week 3: Persona Development, Empathy Mapping & User Need Statements | What UX, UI, product design and interaction design mean |

Verification: a regex check confirmed every checkpoint-1 `Week N: <title>` exactly matches `curriculum_weeks.title` for that domain/week (N ≤ 26), and target concepts are unique within each checkpoint. Checkpoint 1 landing in the 3rd plan week is correct semantics: day 20 falls inside plan-week 3, and its topics are cumulative weeks 1–3.

## 4. UI behaviour reviewed (plan page)

- Schedule renders as “Evaluation Milestones (Every 20 Days)” from `plan.checkpoint_schedule` (falling back to `result_json.checkpoint_schedule`).
- Copy and flow are sealed-milestone based: opening the section never marks a checkpoint complete; the next checkpoint comes from the checkpoint summary API; passing requires the administrator's published threshold via the assessment service.
- Overall progress % is `round(completed_steps / total_steps * 100)` over the plan's persisted steps (152–364 steps in clone runs depending on duration/starting week) — derived from real step state, not hardcoded.

## 5. Gate interaction

Checkpoints are milestone assessments, distinct from step completion. Step “Mark done” is now gated separately (see repair report): a step cannot be toggled done without lesson/task evidence, so checkpoint progress can no longer be fabricated by bare toggles. Unmarking remains always allowed.

## 6. Residual notes

- Durations extending beyond week 26 (e.g. advanced pattern_2) map later checkpoints onto domain-named outline filler phases (`Week N: Advanced {domain} Systems`) — domain-correct naming, but not authored week titles. Pre-existing assembly behaviour; flagged for a future content pass.
- Existing contaminated plan 24 keeps its old schedule until the student regenerates; no silent rewrite was performed.
