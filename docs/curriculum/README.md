# OpportunityAI — 6-Month Domain Curriculum Plans

**Generated:** 2026-12-11  
**Input:** `C:\Users\sanju\Downloads\OpportunityAI_BCA_MCA_All_Domain_Set_Roadmaps.zip` (70 PDFs, 524 KB)  
**Output:** 10 canonical plans, one per domain — each 26 weeks × 7 days = 182 study days.

## What the archive contains

The archive holds **10 domains × 7 entry variants** (BCA 1st/2nd/3rd-year and MCA 1st/2nd-year, with 6, 4, 2 or 1 learning sets). Every PDF carries the same integrity statement: *“One master curriculum · Same topics · Same sequence · Different pacing”*. I verified this mechanically: for each of the 10 domains all 7 variants contain an identical ordered stage list. One canonical plan per domain plus a pacing map is therefore lossless; 70 near-duplicate plans would not add information.

| Domain | Entry variants | Sets available | Stages | Concepts | Plan |
|---|---:|---|---:|---:|---|
| AI Engineer | 7 | 1, 2, 4, 6 | 10 | 40 | [6-month plan](6_MONTH_PLAN_AI_ENGINEER.md) |
| AI/ML Engineer | 7 | 1, 2, 4, 6 | 10 | 39 | [6-month plan](6_MONTH_PLAN_AI_ML_ENGINEER.md) |
| Backend Developer | 7 | 1, 2, 4, 6 | 10 | 40 | [6-month plan](6_MONTH_PLAN_BACKEND_DEVELOPER.md) |
| Data Analyst | 7 | 1, 2, 4, 6 | 10 | 40 | [6-month plan](6_MONTH_PLAN_DATA_ANALYST.md) |
| Data Scientist | 7 | 1, 2, 4, 6 | 10 | 40 | [6-month plan](6_MONTH_PLAN_DATA_SCIENTIST.md) |
| Forward Deployed Engineer (FDE) | 7 | 1, 2, 4, 6 | 10 | 38 | [6-month plan](6_MONTH_PLAN_FORWARD_DEPLOYED_ENGINEER_FDE.md) |
| Full-Stack Developer | 7 | 1, 2, 4, 6 | 10 | 40 | [6-month plan](6_MONTH_PLAN_FULL_STACK_DEVELOPER.md) |
| Java Developer | 7 | 1, 2, 4, 6 | 10 | 40 | [6-month plan](6_MONTH_PLAN_JAVA_DEVELOPER.md) |
| Python Developer | 7 | 1, 2, 4, 6 | 10 | 40 | [6-month plan](6_MONTH_PLAN_PYTHON_DEVELOPER.md) |
| UI/UX Designer | 7 | 1, 2, 4, 6 | 10 | 40 | [6-month plan](6_MONTH_PLAN_UI_UX_DESIGNER.md) |

## How each plan is organised

- **Month blocks:** Weeks 1–4, 5–8, 9–12, 13–16, 17–21 and 22–26 (foundations → industry delivery).
- **Weeks:** titled from the stage and the dominant concept that occupies most of that week.
- **Days:** each concept is spread over 4–5 consecutive days using this learning loop: concept and mental model → guided walkthrough from the primary source → independent exercise → edge cases and review → explain-back and stage checkpoint. The 4-day version merges guided and independent practice.
- **Stage tools and checkpoints:** copied verbatim from the source PDFs; the original generic “Suggested practice project” line is replaced by concrete, phase-specific exercises and evidence.
- **Final industry set:** Week 26 reproduces all eight real-world delivery requirements from the PDFs (genuine problem, measurable criteria, end-to-end solution, realistic data and edge cases, user testing, deployment, README/case study, timed interview practice).
- **Pacing map:** each plan maps the 7 PDF variants to checkpoint weeks and a suggested weekly load. The 1-set accelerated options keep the full 182 days and all concepts at much higher weekly workload.

## Sources

Every day links to authoritative sources matched to that day's concept. Selection priority: official documentation and standards (MDN, W3C/WCAG, OWASP, Oracle, Python, PostgreSQL, Docker, GitHub, Google, PyTorch, Hugging Face, Material Design, Apple HIG), then established open learning resources. All links were fetched successfully on 2026-12-11 and are listed in [SOURCES.md](SOURCES.md). No paid course is required and no unverified link is used.

## Application implementation

The plans are also available to the application, not just as documents:

| File | Purpose |
|---|---|
| `backend/app/curriculum/data/roadmap_curriculum.json` | Self-contained spec: 10 domains × 182 day records with topic, stage, tools, checkpoint, phase and authoritative source links (1.34 MB). |
| `backend/app/curriculum/roadmap_curriculum.py` | Read-only loaders (`load_spec`, `domain_keys`, `record_for`, `concept_id`, `content_blocks`). |
| `backend/app/curriculum/seed_roadmap_topics.py` | Idempotent, additive seeder. |
| `backend/tests/test_roadmap_curriculum.py` | Spec integrity, content blocks and seeder idempotency tests (3 passed). |

Run the seeder with:

```powershell
cd D:\Opportunity\backend
venv\Scripts\python.exe -m app.curriculum.seed_roadmap_topics
```

**Main DB effect (already applied on 2026-12-11):** 1,820 new published `concepts` rows (one roadmap topic per day for each of the 10 domains) with frontend-compatible `content_blocks` containing the definition, source links, checkpoint and daily exercise. The nine domains already present in the DB were left untouched apart from these new concepts. A tenth domain row, **AI Engineer**, was created together with 26 weeks and 182 days, because the PDF domain had no matching Main DB domain. No existing week, day, task, hint, concept or student-progress row was modified or deleted; `PRAGMA integrity_check` remains `ok` and the pre-existing 6 `task_hints` FK violations are unchanged. A pre-seed DB copy is retained at `%TEMP%\opencode\opportunity_preseed_backup.db`.

**Visibility note:** the new concepts are `published`, but the app shows only weeks whose days are also `published`. Existing week/day publication states were not changed: domains 1–4 have mostly draft days, and domains 5–8 and 10 are `coming_soon`/`authoring_only`. The new AI Engineer domain (11) is fully published. An admin can publish the existing days per domain if roadmap topics should be student-visible before that release state changes.

Web search was retried but is unavailable in this environment (HTTP 402), so sourcing used the 96 URLs verified by direct fetch on 2026-12-11.

## Fidelity notes

- No stage or topic from the source roadmaps was removed or reordered; only pacing and daily exercises were added.
- One domain (AI/ML Engineer) has 39 topic bullets in the source PDFs rather than 40; its day durations were redistributed so the plan still totals exactly 182 days.
- Source PDFs are small generated summaries (11 KB each). They list concepts, tools and checkpoints but do not contain full lesson text; the authoritative links supply the genuine technical content.
- Each day now includes a lesson focus that directs study to the primary source; the plans do not reproduce copyrighted lesson text, they link to the genuine authoritative content.
- The structured spec and seeder do write new rows to the Main DB (details above); they do not change the schema.
