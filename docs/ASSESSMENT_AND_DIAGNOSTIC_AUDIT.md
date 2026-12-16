# Assessment & Diagnostic Audit — tests, question banks, Quick Checks, checkpoints, learning sets

**Date:** 2026-12-12 · Live Main DB read-only (`mode=ro`); evidence `backend/.runtime/platform_audit_results.json`. Scope: `questions`/`test_sets`/`test_set_questions` (diagnostics), `quick_check_questions`, checkpoint machinery (`plans.checkpoint_schedule`, `checkpoint_attempts`, `cohort_checkpoints`, `domain_milestone_exams`), and step/mastery gating as assessed in the activation phase.

## 1. Diagnostic assessments (all 10 domains) — PASS on structure

| Check | Result |
|---|---|
| Active test set per domain | ✅ Exactly 1/domain (IDs 1–10), version 1 |
| Approved questions | ✅ 30/domain (300 total), domains 1–4 unchanged by activation seeding |
| Required composition grid (10/difficulty × pattern grid) | ✅ Exact match in all 10 domains |
| Correct answer ∈ options | ✅ 300/300 |
| Options = 4 and distinct | ✅ 300/300 |
| Explanations present | ✅ 300/300 non-empty |
| Question→skill→domain chain | ✅ 0 mismatches, 0 null skills |
| Duplicate question texts | ✅ 0 duplicate groups (within and across domains — no cross-domain leakage) |
| Test-set positions | ✅ Contiguous 1–30 in every active set |
| Set↔question domain consistency | ✅ 0 mismatches |
| Server-side scoring / persistence | ✅ Verified live in browser for all 10 domains (attempts #18–#27, 300 `test_answers`, results persist after refresh) |

**Balance notes:** questions-per-skill for the newly authored banks — D5: 5–7 per skill (5 skills); D6: 3–6; D7: 2–6; D8: 3–6; D9: 3–5; D10: **1–4 across 12 skills** (thinnest coverage; optional rebalance = batch R9). Difficulty progression basic→intermediate→advanced is enforced by the composition grid; level calibration (beginner/beginner_plus/intermediate/advanced → start weeks 1/5/10/18) was verified on the clone with deterministic answer patterns and grading extremes, and in live browser runs at Beginner (near-chance answering strategy). There is no separate “Master” calibrated track in the authoritative scoring rules.

**Residual (honest limit):** machine checks cannot prove every answer *key* is semantically correct. Domains 5–10 keys were authored in-repo with explanations (`backend/app/curriculum/diagnostic_questions.py`); domains 1–4 keys pre-date this audit. Sampled live questions (one per domain, §6 of `MAIN_DIAGNOSTIC_ASSESSMENT_AUDIT.md`) were coherent, correct-domain, and unambiguous. A full expert key-by-key audit is proposed as batch R9 (sampled 20% per domain first), not claimed here.

## 2. Quick Checks — valid but misallocated

- Total: 8,842 `quick_check_questions`; **0 structurally invalid** (options≠4: 0; correct index out of range: 0; empty explanation: 0; empty question: 0).
- Allocation defect: 2,137 of 3,182 student-visible published concepts have **zero** Quick Checks (D1 209/224 · D3 215/227 · D4 221/225 · D5–D11 182/182 · D2 218/1,232). The bank sits on unpublished authored concepts, so the visible mastery pulse (“passing quick check when present”) rarely fires; step gating on the visible path rests on concept completion alone.
- **Repair (R2):** author original Quick Checks (3–5 per concept, with explanations) for published roadmap/authored concepts, starting D5–D10 weeks 1–8. No copyrighted items may be copied; stems must be original (see `COPYRIGHT_AND_LICENSING_COMPLIANCE_REPORT.md`).

## 3. Checkpoints & milestone exams — schedule exists, exam bank missing

- `plans.checkpoint_schedule`: populated on 17/24 plans (generated at plan assembly from the domain curriculum; cadence derived from duration — audited in the checkpoint-alignment phase).
- `checkpoint_attempts`: 4 rows (attempt records only).
- `cohort_checkpoints`: 9 rows (college scheduling windows — operational records, not content).
- `domain_milestone_exams`: **1 row total (domain 4)** — there is no milestone question bank for the other 9 domains. Checkpoint *content* therefore depends on generated schedule topics rather than a curated exam bank.
- **Repair (R5):** author original milestone exams per domain (aligned to checkpoint weeks/topics from the schedule generator), persisted in `domain_milestone_exams.questions` JSON with documented keys/explanations.

## 4. Practice tasks as assessment-adjacent evidence

1,823 day tasks (97% `write_code`); all fields populated (statement, starter code, expected output, reference solution, verification criteria — 0 empty). 1,246 tasks lack hints (support gap, batch R3). Alias domain 11 has no tasks (batch R7). Mastery gating (learn step requires completed published concepts + passing Quick Check when present; practice requires a submitted attempt; bare “mark done” → 409) was verified live/clone in prior phases and is unaffected by this audit's findings.

## 5. Learning sets

`curriculum_units` (the unit/learning-set metadata layer with tier + visuals) exists only for domains 1–4 (26 units each). Domains 5–11 have no units, so unit-level visuals/metadata are absent there (batch R6). Student path sets (`student_paths`/`student_path_sets`) are runtime enrolment records, not content — out of scope for content defects; no writes made.

## 6. Verdict

Diagnostics: **fit for live use** (structurally perfect; semantic key audit sampled, full audit proposed). Quick Checks: **valid inventory, wrong allocation** (R2). Checkpoints: **schedule sound, exam bank missing** (R5). Learning sets: **partial** (R6). No assessment record was modified in this phase.
