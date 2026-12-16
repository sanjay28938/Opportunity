# Platform Resource Gap Audit — Main OpportunityAI (read-only)

**Date:** 2026-12-12 · **Scope:** `D:\Opportunity` live DB opened `mode=ro` (no writes) · **Evidence:** `backend/.runtime/platform_audit_results.json` produced by `backend/.runtime/platform_resource_audit.py`; live DB SHA-256 at audit start `26e97bf908a607bd60a55ff0913ddf96f9d23c10c6fb4b3b45e77d210683dd01`; integrity `ok`. URL liveness was checked live over HTTP for every unique external resource URL in concept content. Companion: `ALL_DOMAIN_CONTENT_DIAGNOSTIC_REPORT.md`, `ASSESSMENT_AND_DIAGNOSTIC_AUDIT.md`, `RESOURCE_REGISTRY.csv` (335 rows).

## Headline

The platform's **structure is complete** (26 published weeks × 182 published days in every domain incl. alias domain 11; no week/day gaps) and its **diagnostics are machine-clean**, but the **student-visible lesson layer is thin**: in domains 5–10 (and most of 1, 3, 4) students see only the 182 templated "roadmap" concepts per domain (~1.3k chars, 3 generic blocks, identical 5-phase pedagogy), while a full authored curriculum (6 blocks, ~9k chars/concept: theory, points, example, program, visual, takeaway) sits **unpublished**. Quick Checks, hints, milestone exams, units, and day preparation/recap scaffolding are likewise concentrated in the unpublished layer or missing. These are **authorisation-gated repairs**, not structural reloads — no DB writes were made in this phase.

## Findings register

### F1 — P0 · Authored curriculum trapped in draft/coming-soon (5,300 concepts)
Published concepts per domain: D1 224, D2 1,232, D3 227, D4 225, D5–D11 exactly 182 (roadmap only). Authored-but-unpublished: D1 draft 504 (+27 archived), D3 draft 613 (+40 archived, 1 reviewed), D4 draft 625 (+48 archived), D5 `authoring_only` 546 (+42 archived), D6–D10 `coming_soon` 546 each, D2 draft 24 (+100 archived). In D1/D3/D4, authored-published exists **only in weeks 1–2** (42/45/43 concepts; 21/week thereafter unpublished = 3/day). Sampled unpublished concepts are complete (6 blocks, 6.9k–10.5k chars, incl. code examples and visuals) — comparable to D2's published authored set (avg 7,109 chars). Students in D5–D10 therefore learn from roadmap stubs while the real lessons are invisible. *Repair:* editorial QA pass (sampled + automated checks) then staged status promotion weeks 1→26 per domain, on a clone first, with backup. See `CONTENT_REPAIR_CHANGELOG.md` batch R1.

### F2 — P0/P1 · Roadmap concepts are generic templates (2,002 published)
Every roadmap concept (182/domain × 11) has exactly 3 blocks (`theory_deep_dive`, `takeaway`, `common_mistakes`) with boilerplate pedagogy ("Today's phase (1 of 5): Read the primary source…"), avg ~1.3k chars vs ~9k for authored. The same concept title repeats across the 5 daily phases (38–40 duplicate-title groups/domain in D1, D3–D11; 544 in D2's authored set). They carry the platform's only external source links (official docs — good) but no code examples, visuals (`visual_waived=true`), prerequisites (2,006 published concepts have empty prerequisites = all roadmap + 4 authored), or Quick Checks. *Repair:* supersede by F1 promotions; until then, enrich highest-traffic weeks with original examples. Batch R1/R6.

### F3 — P1 · Quick Checks missing on student-visible concepts (2,137 published concepts have none)
`quick_check_questions` total 8,842 and **structurally valid** (0 bad options/index/explanation), but attached overwhelmingly to unpublished authored concepts. Published concepts with zero Quick Checks: D1 209/224, D3 215/227, D4 221/225, D5–D11 182/182 each; D2 218/1,232. Mastery pulse on the visible path is therefore mostly absent (the step gate falls back to concept completion). *Repair:* author original Quick Checks (3–5/concept) for visible concepts, mapped by `concept_id`. Batch R2.

### F4 — P1 · Task hints missing for 68% of tasks; 6 orphan hints
1,246 of 1,823 `day_tasks` have no hints. All task fields (statement/starter/expected_output/reference/verification) are populated (0 empty). Tasks exist on every published day in D1–D10; alias domain 11 has **0 tasks on all 182 days**. Orphan `task_hints` rows 1679–1684 reference deleted tasks 732/733 (the only FK violations in the DB; pre-existing). *Repair:* author original 3-level hints for published D1–D10 tasks (prioritise weeks 1–8); surgically remove the 6 orphans under backup. Batches R3/R4.

### F5 — P1 · Milestone-exam bank essentially absent
`domain_milestone_exams` has **1 row** (domain 4). Plan checkpoints are generated schedules (17/24 plans carry `checkpoint_schedule`; `checkpoint_attempts` has 4 rows; `cohort_checkpoints` 9 scheduling records) — the *schedule* exists, but there is no per-domain milestone question bank for 9 of 10 domains. *Repair:* author original milestone exams per domain aligned to checkpoint schedule weeks. Batch R5.

### F6 — P1 · One genuinely broken resource URL (20 concepts)
119 unique external URLs extracted from concept content; 115 passed HTTP checks directly, Airflow/Hibernate/Snowflake failures were client false-negatives (verified live via independent fetch), leaving **1 genuine 404**: `https://parquet.apache.org/documentation/` (embedded in 20 D9 roadmap concepts; registry `RES-D9-006`). Replacement verified live 2026-12-12: `https://parquet.apache.org/docs/` (200, “Documentation | Parquet”). *Repair:* single-string replacement in those 20 `content_blocks` under backup. Batch R4.

### F7 — P2 · Traceability gaps: units, prepare/recap, prerequisites, semester/month fields
- `curriculum_units` exists only for D1–D4 (26 each = 104); D5–D11 have none (no unit metadata/visuals layer).
- Day scaffolding empty: `prepare_items` empty on D6–D11 all 182 days and D5 168/182; `recap_questions` empty D1 168, D4 168, D5 168, D6–D11 182 each.
- Prerequisites empty on 2,006 published concepts (all roadmap).
- **No semester/month columns** exist on weeks/days: semester sets are derived in the onboarding/UI layer (26-week sets; BCA/MCA remaining-semester calibration). Auditable ground truth is week number; semester/month provenance cannot be traced in the DB. *Repair:* optional additive columns/backfill document (needs product decision). Batch R6.
- Authored published concepts (1,180) contain **zero external source links** — provenance exists only for roadmap concepts (182/domain). Registry cross-reference for authored content must be added during R1 QA (map each authored concept to its official reference; link, don't copy).

### F8 — P2 · Alias domain 11 ("AI Engineer") duplicates domain 8 without tasks
DB domain 11 mirrors D8's 26 weeks/182 days and 182 roadmap concepts but has 0 tasks, no hints, no units, no Quick Checks, and is not one of the 10 registry domains. It inflates totals (286 weeks = 11×26) and risks leakage/confusion. *Repair:* product decision — retire from normalisation (status) or fully sync; do not delete without approval. Batch R7.

### F9 — P2 · Duplicated published titles
38–40 duplicate-title groups per domain (roadmap 5-phase repetition) and 544 in D2 (authored daily variants share titles, e.g. phase suffixes). IDs are unique and ordering is correct, so this is a presentation/clarity defect, not data corruption. *Repair:* phase-labelled titles in UI or title variants during R1. Batch R8.

### F10 — Informational · Diagnostics are structurally sound; answer-key accuracy only sampled
All 300 diagnostic questions pass machine checks (exact composition grid per domain, correct answer present, 4 distinct options, explanations present, skill→domain chains consistent, zero duplicate texts within/across domains, test-set positions contiguous, zero set/question domain mismatches). Per-skill balance for new banks: D5 5–7/skill, D6 3–6, D7 2–6, D8 3–6, D9 3–5, D10 1–4 (thinnest). Semantic correctness of every key was **not** exhaustively expert-audited (domains 5–10 authored in-repo; domains 1–4 pre-existing) — sampled live Q1s were coherent and correct-domain. Optional expert spot-audit + D10 rebalance = Batch R9. Detail: `ASSESSMENT_AND_DIAGNOSTIC_AUDIT.md`.

### F11 — Informational · No stale-content signal; current-docs drift is the watch item
`concepts.updated_at` ranges 2026-11-06…2026-12-12 (recent). Roadmap links point at living docs (e.g. Airflow “stable” now serves 3.4.x; Hibernate docs index lists 7.4/8.0) — links track current versions, so page content may drift from lesson text over time. Mitigation is the annual re-verification in the registry (`last_checked`), not pinning.

## What is NOT broken
Week/day lattice (complete, 7 days/week, titles/goals populated); diagnostics (above); task completeness fields; Quick Check internal validity; roadmap ID→domain mapping (0 mismatches across 2,002); content JSON (0 empty, 0 unparseable across 8,482 concepts); FK integrity except the 6 known orphan hints; DB integrity `ok`.

## Repair batches (prioritised, approval-gated)
R1 publish authored curriculum (P0) · R2 Quick Checks for visible concepts (P0/P1) · R3 task hints (P1) · R4 Parquet URL fix + orphan-hint cleanup (P1, tiny/surgical) · R5 milestone exams (P1) · R6 units/prepare/recap/prerequisites/semester traceability (P2) · R7 alias-domain decision (P2) · R8 duplicate-title presentation (P2) · R9 diagnostic key spot-audit + D10 balance (P2). Exact scopes, evidence and preconditions: `CONTENT_REPAIR_CHANGELOG.md`. **No repairs were executed in this read-only phase.**
