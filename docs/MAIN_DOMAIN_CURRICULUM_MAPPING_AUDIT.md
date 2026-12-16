# MAIN — Domain → Curriculum Mapping Audit

**Date:** 2026-12-12  
**Scope:** `D:\Opportunity` (Main only; Pilot untouched)  
**Method:** read-only inspection of the live DB, code-path tracing in `template_generator.py` / `plan_service.py` / `curriculum_assembly_service.py`, then clone-database verification. The live DB was not mutated in this phase.

## 1. Verdict

The stored curriculum weeks in the DB were **already domain-correct**. The contamination was a **plan-generation routing bug**: AI/ML (and domains 5–10 generally) could fall into the Full Stack template branch and receive HTML5/CSS/React plans. That routing is now fixed, assembly from published DB weeks is primary, and all 10 domains were verified end-to-end on an isolated clone: **10/10 domain-faithful, 0 HTML5 contamination outside Full Stack**.

## 2. Root cause (evidence)

Live plan **24** (user 114, target role `AI / Machine Learning Engineer`, 8 months) still contains, read-only:

- Phase 1: `HTML5 Semantic Markup & Accessible Web Structure`
- Phase 2: `CSS3 Box Model, Styling & Modern Typography`
- Phase 3: `Flexbox, Grid & Mobile-First Responsive Design`
- Checkpoint 1 topics: `Web Development Topic 1`, `Syntax Scaffolding`, `Common Pitfalls & Fixes`, `Hands-on syntax drills`

Cause: `generate_and_save_plan` preferred the AI/mock/template path, and the template classifier used `is_web = not(java|data|python)`. Domains 5–10 (FDE, Backend, Data Scientist, AI/ML, Data Engineer, UI/UX) therefore matched the web branch and inherited the Full Stack outline. The DB weeks themselves were never wrong (e.g. domain 8 week 1 is Deep Learning).

## 3. Live DB curriculum inventory (pre-seed, read-only)

All 10 domains have **26 published weeks**. Published concept counts differ because domains 5–8/10 carry 546 generic `coming_soon` concepts plus 182 published roadmap concepts, while domain 9 had **0 published concepts** before this phase (its 182-day roadmap spec was authored now; seeding the live DB is pending approval).

| ID | Domain | Published weeks (live) | Published concepts (live) | Published concepts (clone, after DE seed) |
|---:|---|---:|---:|---:|
| 1 | Java Developer | 26 | 224 | 224 |
| 2 | Python Developer | 26 | 1,232 | 1,232 |
| 3 | Full Stack Web Developer | 26 | 227 | 227 |
| 4 | Data Analyst | 26 | 225 | 225 |
| 5 | Forward Deployed Engineer | 26 | 182 | 182 |
| 6 | Backend Developer | 26 | 182 | 182 |
| 7 | Data Scientist | 26 | 182 | 182 |
| 8 | AI / Machine Learning Engineer | 26 | 182 | 182 |
| 9 | Data Engineer | 26 | 0 | 182 |
| 10 | UI/UX Designer | 26 | 182 | 182 |

Domain 11 (`AI Engineer`) is an alias row in the DB and is not a student-enrollable registry domain.

## 4. Canonical domain resolution (fix)

`template_generator.resolve_domain_key()` now maps roles explicitly and order-sensitively (`fde`, `ui_ux`, `data_scientist`, `data_engineer`, `data_analyst`, `ai_ml`, `backend`, `java`, `python`, `full_stack`), including the `AI Engineer` alias. Unknown/empty roles return `None` and receive a generic outline named after the role itself — never the web curriculum. `plan_service._resolve_plan_domain_id()` resolves the plan domain from `profile.domain_id` → registry name/slug → DB name before generation, and the same resolved ID drives diagnostic lookup and core skills.

Precedence in `generate_and_save_plan`:

1. **Curriculum assembly** when the resolved domain has published weeks (`source="curriculum"`) — single source of truth, starting week from diagnostic level.
2. AI/template fallback only when no published weeks exist; the fallback generator now has authored phase/project outlines for FDE, Backend, Data Scientist, AI/ML, Data Engineer and UI/UX (9 phases / 3 projects each), so week-less fixtures and unknown roles stay domain-faithful.

## 5. Verification evidence

- `test_template_plans_are_domain_faithful` — for all 10 roles: first-phase marker present, forbidden cross-domain topics absent (e.g. no `HTML5`/`CSS3 Box Model`/`React Components`/`Spring Boot`/`PyTorch` leakage), checkpoint 1 bound to the domain's own first phase.
- `test_unknown_role_never_gets_web_curriculum` — unknown role gets a role-named generic plan with no HTML5.
- Clone E2E (`backend/scripts/verify_all_domains_clone.py`): every domain's first plan phase exactly equals the DB week title for its diagnostic starting week; HTML5 contamination flag false for all non-Full-Stack domains.

## 6. Residual notes

- Plan 24 remains contaminated **by design** (no silent overwrite of an existing student plan). The student regenerates via the UI; new plans are assembly-sourced and domain-correct.
- 36 live profiles have `domain_id = NULL`; resolution now falls back by target-role name/registry slug, but those students should re-confirm their domain in onboarding.
- Assembly durations that extend beyond the 26 authored weeks (pattern_2 / advanced starts) use domain-named outline filler phases — pre-existing behaviour, noted not changed.

## 7. Live follow-up pending approval

Seed Data Engineer roadmap concepts into the live DB (clone-verified, additive/idempotent):

```powershell
cd D:\Opportunity\backend
venv\Scripts\python.exe -c "from app.database import SessionLocal; from app.curriculum.seed_roadmap_topics import seed_roadmap_topics; db=SessionLocal(); print(seed_roadmap_topics(db, keys=['data_engineer'])); db.close()"
```
