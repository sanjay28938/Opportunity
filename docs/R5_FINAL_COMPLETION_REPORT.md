# R5 Final Completion Report — Milestone Exam Bank (2026-12-13)

**Result: R5 LIVE COMPLETE — 89 milestone exams inserted (domains 1–10 × checkpoints 1–9), so every eligible domain now has a custom exam at every 20-day checkpoint; the pre-existing D4 #1 bank is preserved byte-identical and all completed attempts are untouched.**

## Baseline and backup
- Live SHA before: `7cf6c776be01a4553dc5468129ece40de6fd90442f02d9f8f786d98d36312056` (post-R3); abort-guarded in `backend/.runtime/r5_live_apply.py`.
- Fresh backup (SQLite backup API, Main `:8000` stopped only): `backend/.runtime/opportunity_pre_r5_20261213-010302.db`, SHA-256 `122e59a873627bc1a5412365fc854bc6a6cb9e29e5d616c0edd1409c53d84f7e`, integrity `ok`, exams 1 / attempts 4.

## Scope reconciled
Before R5 the bank held exactly **1** active exam (D4 checkpoint 1, 10 questions); all other milestones fell back to one of four generic code banks. Checkpoint cadence is 20 days (`checkpoint_index` 1–9 → days 20–180), pass mark 60%, 30 minutes.

## Procedure (clone-first)
Generator `backend/.runtime/r5_generate_milestones.py` (clone-only guard) → fresh clone `.runtime/r5_clone.db` → exported manifest `.runtime/r5_validated_exams.json` → guarded live insert via `backend/.runtime/r5_live_apply.py` (dry-run snapshot → verified backup → single transaction). Clone validation initially exposed same-topic roadmap duplicates inside 7 exams; the generator was tightened (no topic title twice in one exam) and the clone regenerated before any live write. A stricter variant (no roadmap topic reuse across a domain's whole bank) proved infeasible for D1 checkpoint 9 (usable pool exhausted under the verbatim-grounding gates) and was rejected with evidence; cumulative revisits across *different* checkpoint exams remain (see Quality).

## What was inserted (exact)
**89 `domain_milestone_exams` rows × 10 questions = 890 questions** (bank total 1 → 90 exams / 900 questions). Per domain: 9 exams (D4 keeps its original #1 plus 8 new). Question patterns (all text verbatim-grounded in the target concept's own lesson, original stems):
- **Misconception (214):** quotes the lesson's documented misconception; correct = its `truth`; distractors = other same-domain truths.
- **Takeaway (524):** "core takeaway of *{title}*"; correct = lesson takeaway (first 1–2 sentences); distractors = other same-domain takeaways.
- **Roadmap checkpoint (152):** stage-checkpoint application (same grounded pattern as R2-RA); correct = stage checkpoint; distractors = other same-domain stage checkpoints.

Sampling is stratified across the taught window (day ≤ checkpoint×20) in 10 ordered buckets per exam (foundational → advanced), preferring authored concepts. 16 buckets needed the window-wide fallback fill (still in-window); no exam was left short.

## Quality validation (clone, all 890)
- **Grounding:** 890/890 correct options occur verbatim in a same-domain lesson with that exact title taught **within** the checkpoint window; 0 title misses; 0 cross-domain leakage by construction (sources and distractor pools are domain-local).
- **Structure:** every question has exactly 4 distinct options, in-range key, explanation ≥ 40 chars (bank min 82); keys balanced across the 900-question bank (240/210/229/221); correct answer is the longest option in 26.0% of questions (≈ chance — no length cue).
- **Duplicates:** 0 normalized-stem duplicates per domain and bank-wide (including the preserved D4 #1); 0 topic-title repeats inside any single exam; authored titles never repeat anywhere in the bank. Disclosed residual: the 152 roadmap questions cover 105 unique (domain, topic, stage) combinations — later *cumulative* checkpoint exams revisit foundational stage topics under a different phase label (47 repeat occurrences). This mirrors the cumulative milestone design (each exam covers everything taught up to its checkpoint); per-domain topic uniqueness bank-wide was attempted and shown infeasible for D1 #9 under the grounding gates.
- **Copyright:** all stems/options/explanations derived from this platform's own lessons; no third-party questions copied.

## Verification evidence
- **Clone service path** (`checkpoint_service`, clone DB only): D1 #1 returns the new custom bank shuffled with **no correct_index exposed to students**; an all-correct clone submission scores 10/10 passed in 100% (one attempt created in the disposable clone only); D4 #1 still serves the preserved `data_q*` bank; D8 #9 serves correctly.
- **DB (live):** inserted-vs-backup difference is exactly the 89 exams; **all non-exam tables row-identical to backup**; `checkpoint_attempts` rows identical (4, unchanged); D4 #1 row identical to backup; integrity `ok`; FK = same 6 pre-existing `task_hints` orphans; students unchanged (users 124, plans 24, answers 453).
- **Tests:** 34 passed post-apply. Main `:8000` restarted healthy, frontend 200, Pilot untouched/healthy. No live submission was made (would create a student attempt record on live).

## Final hash
Live DB SHA-256 after R5: `eae3dbea317346f25d3714b1f12cbce63e80545dcbb61aa5dbfddf833c5cda60`

## Remaining / failed checks
- **Failed checks: none.** Remaining (out of R5 scope): roadmap cross-exam topic revisits (disclosed above); the 4 generic fallback banks remain in code for any future/custom edge case but are now unreachable for D1–D10 checkpoints 1–9; D11 alias has no exams by design (R7 decision pending — no enrollable D11 plans exist).
