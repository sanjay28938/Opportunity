# R9 Consistency Completion Report (2026-12-13)

**Result: R9 audit COMPLETE — lattice, schedules, registry IDs, domain/skill mappings, diagnostic composition grid, and API/frontend labels verified consistent; exactly one proven-safe defect was found and fixed live (Quick Check 377 duplicate distractor). No renames were executed (fragmented D5 skill names and other editorial items are documented with reference-check evidence and gated recommendations). All 10 diagnostic test sets pass the exact 30-question composition grid; the stratified 20% key audit (60 questions) found 60/60 stored keys correct.**

## Method
Read-only audits on the live DB (`backend/.runtime/r9_audit.py`, `r9_audit2.py`, `r9_sample_audit.txt`) plus registry/CSV cross-checks and code inspection (`diagnostic_service.REQUIRED_COMPOSITION`, `domain_registry.py`, `frontend/src/lib/api.ts`). The single fix followed the standard batch procedure: fresh baseline → Main stopped → verified SQLite-backup-API backup → isolated clone validate → guarded live apply with SHA guard → table-by-table compare → restart → regression tests.

## Verified consistent (no change needed)
- **Week/day lattice (11 domains):** every domain has weeks 1–26 sequential, exactly 7 days per week, no duplicate (week, day) groups. ✔
- **ID ↔ schedule mappings:** authored concept IDs (`w#d#_c#`) match their scheduled week/day in **0** mismatches; `day_tasks.task_key` week/day vs scheduled day **0** mismatches. ✔
- **Curriculum units:** `(domain, code)` and `(domain, order_index)` unique in D1–D4; code `U01…U26` is 1-based while `order_index` is uniformly 0-based (104/104 units) — consistent convention, not a mismatch. ✔
- **Resource registry:** 335 rows, 335 unique `resource_id`s, prefix matches `domain_id` on every row, registry `domain_id` equals the DB domain of `concept_id` on every row, no duplicate `(domain, url, concept)` triples. ✔
- **Domains:** code registry names for IDs 1–10 exactly equal DB domain names, all `ACTIVE`; exactly one active 30-question test set per domain 1–10; `questions.domain_id` equals its skill's domain on all 300 rows; no orphan skill references. ✔
- **Test-set integrity:** 300 `test_set_questions` = 30 per set, unique positions, no question used in two sets, none missing/unused/orphaned. ✔
- **API/frontend labels:** frontend domain display is API-driven (`frontend/src/lib/api.ts` calls `/domains` and `/domains/registry/all`); no hardcoded domain-name list exists in `frontend/src`. ( `/domains` still exposes D11 ACTIVE — the known R7 alias item, gated.) ✔ for domains 1–10.
- **Milestone bank re-verified live:** 90 exams (9/domain), 10 questions each, no duplicate `(domain, checkpoint)`, zero structural defects (options/keys/explanations). ✔
- **Profiles vs onboarding:** 36 profiles with NULL domain = the 36 not-onboarded profiles — consistent incomplete state, not corruption. ✔

## Diagnostic keys (300 approved questions)
- **Composition grid:** all 10 test sets pass `REQUIRED_COMPOSITION` exactly (basic 4/3/2/1, intermediate 3/3/2/2, advanced 3/4/1/2 across concept_mcq/output_prediction/spot_the_error/complete_the_code); all questions `approved`, 4 options, correct answer present, explanations present. Case-sensitive duplicate-option check: **0** defects.
- **20% stratified key audit:** every 5th question per domain by ID (6/domain, 60 total) reviewed item-by-item — **60/60 stored keys correct**, explanations grounded (incl. the tricky Q86 chained-assignment semantics, verified correct).
- **Q70 reviewed, not a defect:** options `onClick` / `onclick` differ only by case — this is the intentional JSX camelCase trap the item tests; byte-distinct and disclosed here so it is not re-flagged.
- **QC bank structure (12,836 rows):** exactly one exact-duplicate-option defect existed — fixed below. `correct_option_index` in range and explanations present on all rows post-fix.

## Executed fix (1 row, clone-validated)
**QC377** (`py_w1d7_weekly_recap`, “What does s[1:5] extract from 'OPPORTUNITY'?”): options were `['OPPOR', 'PPOR', 'PORT', 'PPOR']` — index 3 duplicated the correct option text, making two textually-correct answers where only index 1 graded correct. Fix changed **only index 3** to `'OPPO'` (the 0:4 slice). Correct index (1), question, and explanation untouched; zero recorded attempts exist for QC377 (exact-JSON check of `understanding_attempt_history`), so no historical result is affected.
- Clone `.runtime/r9_clone.db`: dry-run → apply (rowcount 1) → QC structural audit **NONE**, integrity ok.
- Backup (Main stopped, Pilot untouched): `.runtime/opportunity_pre_r9_20261213-011644.db`, SHA `624db0d1…b80`, integrity ok.
- Live apply guarded by pre-fix SHA `eae3dbea…a60`. Post-fix live SHA: **`762dbbf7d68c1b547932617aca9f92434d9ea195497672d48d7bb7f02a0e2747`**.
- Compare vs backup (`r9_compare.py`): 94 tables compared — **only `quick_check_questions` row 377 differs**; all other tables content-identical.
- Main `:8000` restarted (mock mode confirmed in startup log), Pilot `:8001` untouched/healthy; regression suite **34 passed**.

## Documented inconsistencies — gated, NOT renamed/fixed in R9
1. **D5 skills 30–36 fragmented names** (`Full‑stack development (Python`, `SQL) Distributed systems`, `microservices Cloud platforms (AWS`, `Azure`, `GCP) Data engineering`, `pipelines AI/ML integration and MLOps basics`, plus intact `Java`): a comma-split artifact of one long FDE descriptor. Reference checks: 0 questions, no hits in `profiles.skills/self_rated_skills`, `diagnostic_tests.skill_scores`, or plans. Renaming mechanically is safe but the *intended* consolidated skill set cannot be proven from the fragments — recommended: consolidate into the five authored D5 competencies (37–41) or author questions, as an editorial decision.
2. **12 core skills have 0 diagnostic questions** (Git in D1/D2/D3, FastAPI in D3, Python in D4, + the 7 D5 fragments). The composition grid constrains pattern×difficulty, not per-skill quotas, so all sets remain valid; per-skill counts are otherwise skewed (e.g. D2 Python 20 vs Data Structures/SQL/Unit Testing 1 each). Authoring/rebalancing questions is a separate SME batch.
3. **Pattern-label looseness in D5–D10 diagnostics:** many `output_prediction` items are scenario judgments, not literal code output; several D5+ distractors are implausible (“UI colour scheme”, “Logo placement”). Keys unaffected; grid counts would break if relabelled piecemeal. Refresh recommended as its own authoring batch.
4. **Historical plan 20** has `target_role='DevOps Engineer'` (no such domain) — preserved untouched per the no-silent-history-change rule; plan generation resolves by fallback (Phase 1).
5. **Duplicate concept titles** (D2 544 groups incl. the 504 R8 duplicate pairs; ~38–50 groups in each roadmap domain from weekly-topic titles repeated across stage days) — titles are display text, tasks reference concept IDs; no rename executed. D2 ordering collisions remain the R8-gated item.
6. Concept `tier='standard'` on 31 published authored concepts (D1–D5) vs `essential` elsewhere — inherited variance; no breakage proven.
7. Pre-existing QC duplicate-stem groups (censused in R2) untouched by R9 — only QC377's options text changed.

## Files & evidence
- Scripts: `backend/.runtime/r9_audit.py`, `r9_audit2.py`, `r9_sample_audit.txt`, `r9_backup.py`, `r9_fix_qc377.py`, `r9_compare.py`.
- Backup: `backend/.runtime/opportunity_pre_r9_20261213-011644.db` (SHA `624db0d1f12d62264e75776e500f98f240a2a2801cca99ab61b8ff9681087b80`); clone `.runtime/r9_clone.db`.
- **Failed checks: none.** Live DB SHA after R9: `762dbbf7…2747` (QC 12,836 rows; all counts otherwise unchanged).
