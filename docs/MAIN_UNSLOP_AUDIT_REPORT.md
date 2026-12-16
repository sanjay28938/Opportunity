# OpportunityAI Main — Complete Platform Unslop Audit Report (2026-12-13)

**Scope:** `D:\Opportunity` only (backend `:8000`, frontend `:3000`). Pilot (`D:\Opportunity-Pilot`) audited separately and never modified while Main was audited. **Audit was read-only** (DB via SQLite `mode=ro`, live HTTP GET/OpenAPI only); remediation batches are recorded in `MAIN_UNSLOP_REMEDIATION_REPORT.md`, verification in `MAIN_UNSLOP_VERIFICATION_REPORT.md`.
**Baseline integrity:** live DB `backend/opportunity.db` 100,311,040 B, SHA-256 `762dbbf7…2747` (identical to Master Completion final state), `integrity_check=ok`, FK violations = exactly the 6 pre-existing orphan `task_hints` (ids 1679–1684). Git `integration/phase1-phase2-mastery` @ `af316cf7`, 91 dirty entries (28 modified + ~63 untracked reports/code) — running code ≠ HEAD.

## 1. Skills, tools, versions, limitations (honest discovery)

- **Harness-loaded skills available in this environment:** Browser, OpenCode, Report only. No ECC skill is loaded through the harness skill tool.
- **Repo-local skill files (reference files, not harness-loaded):** `D:\Opportunity\.agents\skills\` contains a dump of **12,053 skill directories**, including 1,089 ECC-named dirs (`ecc__agents__skills__…`: backend-patterns, api-design, …), an accessibility plugin family (accesslint, ui-a11y, wcag-audit-patterns, screen-reader-testing, webapp-testing…), API-builder skills (fastapi-pro, database-design, backend-architect, frontend-developer…), and an `unslop` family — **`unslop` there is a text post-processor CLI (MohamedAbdallah-14/unslop), not the UI skill**; `unslop-ui-audit` is a static UI linter skill (inventoried by name/front-matter, not executed).
- **Pilot repo** carries the curated UI **Unslop skill** (Damir Sokolovsky, CC-BY-4.0; `.agents/skills/unslop/` with `SKILL.md`, `references/signs.md|tokens.md|visuals.md|effects.md`, `scripts/snapshot.mjs|story.mjs`). It was read in full; its **signs checklist** (emoji-as-icons, purple gradients/glows, uppercase tracked labels, 800/900 headings, fake claims, arbitrary spacing) was applied as the design-signs lens for §5.4. Its screenshot/story-video scripts need Playwright+ffmpeg and were **not run** (limitation below).
- **Tools actually used:** Python 3.13.7, pytest 9.2.0 (targeted runs post-fix), Node v22.19.0 / npm 10.9.3, ripgrep-style greps, SQLite read-only queries, live OpenAPI (`/openapi.json`: 252 paths / 281 ops), HTTP header/status probes. Three parallel read-only sub-agents audited Main backend/DB, Main frontend/UX, and Pilot; every load-bearing claim below was re-verified by the main agent (grep counts, source reads, live counts).
- **Limitations:** full pytest suite not re-run during audit (targeted suites run post-fix); no axe/browser click-through of every page (static + sampled live evidence; per-feature browser status stated in §4); no screenshot diffing; 12k dumped skill files inventoried by name, relevant ones sampled — not read exhaustively.

## 2. Coverage inventory

| Area | Coverage |
|---|---|
| Backend | `app/main.py`, `config.py`, `database.py`, `api/deps.py`, all 29 routers (`api/*.py` + `assistant/api.py` + `agents/*`), 43 services, 26 models, 25 schemas, 6 `ai/` modules, 17 `curriculum/` modules, `prompts/`, `seeds/`, `alembic/versions/001–026`, 35 `scripts/` (29,694 lines inventoried), 80 test files (~631 `def test_`) |
| Frontend | 51 `page.tsx` routes + 1 `route.ts`, 0 `loading.tsx`/`error.tsx`, components/lib/types, `globals.css`, `tailwind.config.ts`, `src/styles/` |
| Database | 94 tables (30 empty), counts/status/coverage/orphans/duplicates (read-only) |
| Learning experience | my-learning, curriculum day, ConceptReader, TaskCard hints, Quick Checks, visualizers (registry ~40 components packs A–E), diagnostic, checkpoints/milestones, plan steps, prerequisite display, BCA/MCA semester fields |

## 3. What is genuinely working (verified, not assumed)

- **Server-graded Quick Checks:** public payload carries no answer key (`types/curriculum.ts:91-97`); grading returns result post-submit (`:99-105`); live preflight confirmed no `correct_*` keys in day payloads.
- **Hints:** curriculum tasks have 3 hints each (zero-hint `write_code` = 0/1,246); unlock is server-backed with ≥30-char guard (`TaskCard.tsx:86-101`).
- **Progress numbers are API-derived** (completed days/total, `my-learning/page.tsx:191-196`), not hardcoded — except the completion *trust* issue MF-4.
- **No dead buttons found:** `href="#"` = 0 (one valid `#checkpoints` anchor), empty `onClick` = 0, sampled links resolve; all sampled API calls funnel through single `apiFetch` (`lib/api.ts:152-204`).
- **Bright-only light theme** (`color-scheme: light`, `globals.css:9`), Lucide dominant (77 files import `lucide-react`), homepage sample data explicitly labelled "Sample" (`page.tsx:146-176`).
- `dangerouslySetInnerHTML` = 0 in `frontend/src`; no `501`/`NotImplemented` in backend app code.

## 4. Feature inventory (classification)

### 4.1 Backend features

| Feature | Where | class | Note |
|---|---|---|---|
| Auth/JWT/revocation | `api/auth.py`, `services/auth_service.py` | COMPLETE | tv-enforced in `deps.py:19-88` |
| Profiles/onboarding | `api/profiles.py`, `profile_service.py` | COMPLETE | |
| AI career plans | `api/plans.py`, `plan_service.py`, `ai/mock_generator|template_generator|gemini_client.py` | **PLACEHOLDER** | P-1/P-2: mock mode = templated, labelled only in logs |
| Domains registry | `api/domains.py`, `domain_registry.py` | **BROKEN** | D-4/B-3: D11 exposed ACTIVE/enrollable outside 1–10 |
| Diagnostic (30Q ×10 sets) | `api/diagnostic.py` | COMPLETE | R9-verified composition |
| Curriculum lessons/QC/hints | `api/curriculum.py`, `curriculum_service.py` | PARTIALLY_COMPLETE | D-1 duplicates, P-5 domain fallback, MF-4 completion trust |
| Checkpoints/scheduler | `api/checkpoints.py`, `checkpoint_service.py` | PARTIALLY_COMPLETE | no direct service tests |
| Admin syllabus/CSV | `api/admin_syllabus.py` | COMPLETE | E-3 error-handling outlier |
| Admin pilot | `api/admin_pilot.py` | **DUPLICATED** | mounted twice `main.py:169,171` |
| Milestone exams | `api/admin_milestones.py`, `milestone_exam_service.py` | PARTIALLY_COMPLETE | 9/domain D1–D10 live |
| Idea board / college ideas | `api/idea_board.py`, `college_ideas.py` | **UNUSED** | all `board_*` tables empty |
| Community Q&A | `api/community.py` | **UNUSED** | 1 problem, 0 solutions |
| Understanding/CUI | `api/understanding.py` | PARTIALLY_COMPLETE | 403 evidence gate present |
| Projects/code runner | `api/projects.py`, `code_runner_service.py`, `project_runner_service.py` | PARTIALLY_COMPLETE | P-4 fail-closed w/o Docker |
| Portfolio/credentials | `api/portfolio.py` | PARTIALLY_COMPLETE | |
| Adaptive learning | `api/adaptive.py`, `adaptive_*.py` | COMPLETE (backend) | but no frontend caller (MF-2) |
| Badges/activities | `api/badges.py`, `activities.py` | **UNUSED** | 0 badges live; no UI (MF-2) |
| College intelligence | `api/college_intelligence.py` | PARTIALLY_COMPLETE | no UI (MF-2) |
| Talent (HR) | `api/talent.py` | COMPLETE (backend) | no UI (MF-2) |
| Recruitment/interviews | `api/recruitment.py` | **DUPLICATED** + PARTIALLY_COMPLETE | mounted twice `main.py:182,184` |
| Subscriptions | `api/subscriptions.py` | **UNUSED** | 0 tiers/subs; no UI (MF-2) |
| Assistant (legacy) | `assistant/api.py` (`/assistant`) | **DUPLICATED** | D-3 vs agents |
| Agents control plane | `api/agents.py` (`/api/agents`) | **DUPLICATED / NEEDS_PRODUCT_DECISION** | D-3; per-action authz → security audit S1 |
| Cohorts/notifications/audit/throttle/CSV/safe-URL | various | COMPLETE | |

### 4.2 Frontend routes (51 pages)

| Route(s) | Class | Evidence |
|---|---|---|
| `/` landing, `/login`, `/signup`, `/privacy`, `/verify/[credential_id]`, `/api/auth/session` | COMPLETE | labelled sample only |
| `/onboarding`, `/diagnostic*`, `/projects*`, `/ideas*`, `/community`, `/college/*`, `/hr/*`, `/admin/*` (incl. `/admin/pilot`) | COMPLETE | OpenAPI-backed |
| `/my-learning` | COMPLETE | canonical hub `?view=overview\|today\|week\|day\|syllabus` |
| `/today`, `/curriculum`, `/curriculum/week/[n]`, `/curriculum/day/[w]/[d]` | DUPLICATED (intentional redirect stubs) | 4–9 lines each → `/my-learning` |
| `/dashboard` (1,541 lines) | COMPLETE + **DUPLICATED** vs `/my-learning` | both render today-drill/progress/checkpoints; mixes both engines (MF-1) |
| `/plan/[id]`, `/plan/[id]/day/[stepId]`, `/plan/[id]/checkpoint/[index]` | COMPLETE but **parallel legacy system** | second hint/progress engine (MF-1) |
| `/plan/[id]/syllabus` | DUPLICATED vs my-learning syllabus view | |
| `/plan/[id]/portfolio` + `/portfolio` | DUPLICATED pair | per-plan vs global wallet |
| `/profile` + `/settings` + `/onboarding` | overlapping trio | edit flows split across three pages |
| `/recruitment` (~2,200-line monolith) | PARTIALLY_COMPLETE | 25 API methods all backed; single-file state machine |
| `/assistant` + `/agents` | **DUPLICATED / NEEDS_PRODUCT_DECISION** | two agent UIs; `/agents` reachable only via dock |
| `/change-password` | COMPLETE | |

**Duplicate verdict:** redirect stubs are clean unslop. Real duplication: Dashboard↔My-Learning, plan-steps↔curriculum-days (two task/hint/progress engines), Assistant↔Agents, Profile↔Onboarding↔Settings, two syllabus views, two portfolio views.

## 5. Findings

### 5.1 Backend duplicates (D), dead (U), placeholder/fake (P), broken (B), inconsistent (E)

| ID | Sev | Finding (evidence) |
|---|---|---|
| D-1 | High | 504 duplicate published D2 concepts (`w*` vs `d2_w*`, identical content+QC) collide on `(day_id,order_index)` — served twice per slot. R8-gated repair, **not touched** (approval). |
| D-2 | Med | `admin_pilot_router` + `recruitment_router` each mounted twice (canonical + hidden deprecated `/api` alias), `main.py:169-184`. Removal gated on ingress non-usage (SEC-015). |
| D-3 | Med | Two parallel agent systems: `/api/agents` (10 paths) vs `/assistant` (11 paths), separate orchestrator/tool stacks. Consolidation = product decision. |
| D-4 | High | Domain 11 "AI Engineer" alias in DB/`/domains` ACTIVE+enrollable, outside the 1–10 registry; 182 published roadmap concepts, 0 tasks/QC/units (`domain_registry.py:269-302`). R7-gated. |
| D-5 | Low | Duration spec duplicated under AI-Engineer + AI/ML keys in `template_generator.py:72-137`. |
| U-1 | Med | `curriculum/fullstack_knowledge_engine.py` (302 l.) — 0 refs in app/tests/scripts (main-agent re-verified). |
| U-2 | Med | `curriculum/parse_user_syllabus.py` (219 l.) — 0 refs. |
| U-3 | Med | `curriculum/seed_authentic_java.py` / `seed_authentic_python.py` — 0 refs (siblings test-imported). |
| U-4 | Low | `curriculum/concept_knowledge.py` (851 l.) reachable only via test-only seeder — effectively dead in app. |
| U-5 | Low | 30/94 tables empty (badges/subscriptions/board_*/practice/project evidence…) — whole coded features with zero live data. |
| U-6 | Low | `scripts/curriculum_data_*.py` ×5 (~3.3k lines each) + task scripts: one-shot seeders dominate `scripts/`; rebuild-vs-dead needs owner intent. |
| P-1 | High | `AI_MOCK_MODE` plans are templated (`plan_service.py:159-205`, `mock_generator→generate_template_plan`); labelling is server-log only (`main.py:49-56`) — mock plans can masquerade as AI-generated. (Local config preserves `AI_MOCK_MODE=true` by governance; disclosure in API/UI is the unslop debt.) |
| P-2 | Med | Template fallback (`template_generator.py:1-17,1111`, `pattern2_curricula.py`) is de-facto generator on any Gemini failure/mock. |
| P-3 | Med | `# TODO` verification stubs shipped inside generated lesson code (`batch_synthesis_service.py:534,565`; `python_knowledge.py:1647`). |
| P-4 | Med | Code/project execution fail-closed `environment_unavailable` without Docker; 24/42 templates non-functional pending contracts (SEC-008 external). Honest failure, not fake success. |
| P-5 | Low | Unenrolled student silently falls back to Domain 2 (`api/curriculum.py:110-116`, main-agent verified) instead of an onboarding error. |
| P-6 | Low | Known dev signing-secret defaults in `config.py:129-130` (prod validator mitigates; SEC-009 external). |
| P-7 | Low | Synthetic placeholder project templates filtered at read-time but still in DB (`api/projects.py:42-47`). |
| B-1 | Low | **Prod validator hardcodes Alembic `025`** (`scripts/validate_production_config.py:164`); live/code head is `026_agent_system` → gate false-fails when correctly configured. **→ Remediation batch M-1.** |
| B-2 | Low | `GET /curriculum/understanding/pedagogy/d9_w1d1_c1` 404 seen in Master integrated verification — wired pedagogy route misses. |
| B-3 | Med | D11 contradictory defaults: enrollable=True but curriculum-ready=False (`domain_registry.py:269-302`). |
| E-1 | Med | Raw `detail=str(exc)` leaks in `api/agents.py:117,119,270,272,290` (+ `auth_service.py:219`, `recruitment_service.py:77`) bypass the central scrubber (main-agent verified ×5 in agents.py). |
| E-2 | Low | Grader returns `"stderr": str(e)` (`auto_grader_service.py:767`). |
| E-3 | Med | Three error regimes: `safe_http_exception` (74 refs/12 modules) vs `admin_syllabus.py` 42 hand-built `HTTPException`s vs 0 in idea_board/community/college_ideas/activities. |
| E-4 | Low | 75× `except Exception` in `app/` (runner/grader heavy), inconsistent swallow-vs-surface. |

Clean (verified): zero `501`/`NotImplemented`; zero `app.api` imports in services/models/curriculum; assistant/agent fallbacks are flagged deterministic, not fake.

### 5.2 Frontend findings (MF)

| ID | Sev | Finding (evidence; main-agent re-verified where marked ✓) |
|---|---|---|
| MF-1 | **Critical** | **Two learning engines.** Legacy plan-steps (`POST /plan-steps/{id}/hint`, `lib/api.ts:570`) vs curriculum tasks (`POST /curriculum/tasks/{id}/hints/{level}`, `api.ts:1002-1011`); Dashboard mixes both. Students see two "today" progresses. Consolidation = product decision (do not merge in this batch). |
| MF-2 | **Critical** | **Dead backend-backed clients ✓:** `adaptiveApi`, `badgeApi`, `collegeIntelligenceApi`, `talentApi`, `subscriptionApi` (`lib/api.ts:1801-1865`) have **0 imports** outside their definitions, though backends exist. Prerequisites-diagnosis, badges, talent search, subscriptions are NOT_IMPLEMENTED in frontend. Keep-or-build = product decision. |
| MF-3 | High | Fake fetch in dead lib ✓: `lib/syllabusConcepts.ts:377` fetches `https://api.platform.com/v1/users/…`; only importer is dead `Concept3DViewer` (0 importers ✓). |
| MF-4 | High | **Client decides completion; server trusts it.** `ConceptReader.tsx:232-248` calls `completeConcept()` at client-computed `correct >= min(2,total)`; worse, `handleProceedNeedsRevision:267-274` also completes — and server `complete_concept_for_student` (`curriculum_service.py:1083-1120`, read ✓) marks `completed` unconditionally, ignoring recorded QC attempts. Fake-progress path exists for any authenticated API caller. Completion-semantics fix needs product decision (pass threshold? needs_revision status? zero-QC concepts?) → referred with proposal in remediation report; authz depth belongs to the planned security audit S1. |
| MF-5 | High | **Fabricated fallback pedagogy ✓:** `ConceptReader.tsx:132-218` invents generic content when server blocks are missing — `print("Executed {title}")` working examples, O(1) tradeoffs matrix for *every* concept, templated interview Q&A ("How does the runtime optimize {title}…"), generic takeaways/defensive rules — presented as real lesson content. **→ Remediation batch M-2** (render guards verified: sections already hide on empty/null). |
| MF-6 | High | 0 `loading.tsx` / 0 `error.tsx` ✓ — every page hand-rolls loading/error state with varying spinner markup; no skeletons. |
| MF-7 | Med | Monoliths: `admin/syllabus/page.tsx` (~6,000 l.), `recruitment/page.tsx` (~2,200 l.), `dashboard/page.tsx` (1,541 l.). |
| MF-8 | Med | Dead components ✓: `Concept3DViewer`, `StepItem`, `TopicPillarsModal`, `StudentPilotFeedbackWidget` (0 importers each, grep-proven); `syllabusConcepts.ts` chain dead with MF-3. |
| MF-9 | Med | Design tokens defined 3×, used ~0× ✓: `globals.css:8-137` vars + `tailwind.config.ts` brand/edu scales (0 real `brand-`/`edu.` uses) + unimported `src/styles/theme.css`/`components.css` duplicates — `theme.css:17-18` defines `--slate-100` twice, first `#f12549` (typo pink), immediately overridden. UI hardcodes slate/indigo/violet utilities instead (my-learning alone: 100+ hits; violet-600 vs app-wide indigo-600 = two accents). |
| MF-10 | Med | **Emoji-as-icon ✓:** 135 emoji chars in 38 files; `visualizers/pack*` alone = 101 across ~35 files (🔐/🧠/🐼 titles). Unslop-sign fix = strip from pack labels + Lucide for semantic spots. **→ pack* strip = batch M-3; semantic-spot Lucide replacement = proposal.** |
| MF-11 | Med | A11y inconsistent: 37 `aria-label` matches total vs hundreds of buttons; 3 focus systems (global `:focus-visible` outline `globals.css:148-157` vs `focus:ring-violet-400` vs `focus:ring-indigo-500` + `focus:outline-none` overrides); reduced-motion honored in only 2 files, no CSS `@media (prefers-reduced-motion)` guard (Main grep = 2 ✓); dashboard heatmap is mouse-only `title` tooltips. |
| MF-12 | Low | Unslop signs in copy/type: uppercase tracked micro-labels (`text-[10px] font-black uppercase tracking-wider`, e.g. `ConceptReader:612`), `font-extrabold` headings vs `font-semibold` elsewhere, container widths drift (`max-w-7xl/6xl/5xl/4xl`), arbitrary `text-[10px]/[11px]` pervasive. Typeset-pass = proposal (visual change, needs direction approval per Unslop skill step 4). |
| MF-13 | Low | 24 `console.log` in frontend src; decorative indeterminate `w-2/3 animate-pulse` generating bar (`dashboard:291`) reads as progress. |

Positives: single `apiFetch` client with 401 handling; `safeUrl.sanitizeHref`/`safePlaygroundEval` live; server-graded QC (no key leak); honest "Coming Soon/In Authoring" gating (`dashboard:1435-1487`); prerequisites rendered but unlock uses completed/needs_revision only (`my-learning:202,532-536` — graph resolution is cosmetic display, logged as PARTIALLY_COMPLETE learning fit).

### 5.3 Database & content state (read-only census, matches R-programme records)

- Concepts 8,482: published 8,200 · archived 257 · draft 24 (all D2 `py_w3*/py_w4*`) · reviewed 1 (`d3_w3d1_c1`). By domain published: D1 728, D2 1,232, D3 840, D4 850, D5 728, D6–D10 728 ea., D11 182.
- Published `(day_id,order_index)` collisions: 504 groups, D2 only (= D-1).
- Zero-QC published concepts: 182 — **all D11**; D1–D10 = 0 (R2 closure holds). Zero-hint `write_code` tasks: 0.
- Scaffolding gaps (R6 census, unchanged): `curriculum_units` = 26 ea. D1–D4, **0 for D5–D11**; `prepare_items` empty on 1,260 published days (1,078 excl. D11); `recap_questions` empty 1,596 (1,414 excl. D11); `prerequisites` empty ~2,012 published (live recount; R6 quoted 1,820 D1–D10 — ~10-row definition drift, immaterial).
- Orphans: exactly 6 FK violations (`task_hints` 1679–1684 → missing tasks 732/733), pre-existing, preserved.
- Users 124 (student 71, hr 20, hr_pending 6, college_admin 3, head_admin 2 active + 22 deactivated); plans 24; day_tasks 1,823; task_hints 5,307; QC 12,836; milestone exams 90 (9/domain D1–D10 + preserved D4#1); test_sets 10 active (1/domain).
- **No DB changes proposed or made in this audit.** D-1/D-4/U-5 repairs remain gated per R7/R8.

### 5.4 Student learning experience — genuine vs cosmetic

Genuine: beginner→advanced tiering in ConceptReader (server pedagogy tiers), server-graded QC with explanations post-answer, 3-level hints gated by real attempts, working examples + ~40 visualizers driven by server params, 9 milestone exams/domain with preserved attempts, spaced-review card wired in my-learning, diagnostic anti-cheat tab-switch handling.
Cosmetic/weak: fabricated Go-Deeper fallbacks (MF-5 — the single worst learning-trust defect), client-trusted completion (MF-4), prerequisite graph displayed but not enforced, D2 duplicates served twice (D-1), mock-plan labelling (P-1), silent D2 fallback for unenrolled users (P-5), B-2 pedagogy 404 in journeys, empty prepare/recap scaffolding on ~1.1–1.4k days (honest empties — UI must not dress them up), D11 enrolment surface with zero QC/tasks (D-4).

### 5.5 Roles/workflows

Student flows are the deep, tested surface. College-admin (roster/cohorts/ideas moderation) and HR (requests/shortlists) are wired end-to-end. Head-admin syllabus editor works but is a ~6,000-line monolith (MF-7) with hand-built errors (E-3). Talent discovery and subscriptions are backend-complete but have **no frontend at all** (MF-2) — visible nowhere, so not "broken buttons" but NOT_IMPLEMENTED product surface.

## 6. Prioritised remediation plan

**Executed in this phase (clearly verified, safe, smallest-change):**
- **M-1 (B-1):** validator derives known Alembic revisions from `alembic/versions/` instead of hardcoding `025`; regression tests for `025` (legacy), `026` (live head), unknown-revision rejection.
- **M-2 (MF-5):** remove fabricated fallbacks in `ConceptReader` (working_example/takeaways/goDeeper) → honest empty states behind existing render guards.
- **M-3 (MF-10, pack* scope):** strip emoji decorations from visualizer pack labels (101 chars, ~35 files); semantic-spot emoji (SpacedReviewQueueCard etc.) deferred to Lucide proposal.

**Proposals requiring product/owner decision (NOT executed):**
1. Completion semantics (MF-4): server-side pass verification + distinct `needs_revision` status + zero-QC rule.
2. Engine consolidation (MF-1/D-3): Dashboard↔My-Learning, plan-steps retirement, Assistant↔Agents — one journey each.
3. Dead surface decisions (MF-2/MF-8/U-1…U-6): build UI (talent/adaptive/badges/subscriptions) or remove clients+modules; delete dead components/libs (`Concept3DViewer`, `syllabusConcepts`, `StepItem`, `TopicPillarsModal`, styles duplicates, U-1–U-4 modules).
4. D11 hide (D-4/B-3) and D2 duplicate repair (D-1) per R7/R8 gated decisions; P-5 unenrolled-domain error; P-1 mock-plan UI labelling.
5. Error-regime unification (E-1…E-4) — overlaps planned security audit S1/S2; sequence there.
6. Design-system pass (MF-6/9/11/12): single token source, one accent, focus system, loading/error boundaries, reduced-motion CSS, Lucide-for-semantic-emoji — needs direction approval (Unslop skill step 4) before visual edits.
7. Monolith splits (MF-7); scaffolding authoring (prepare/recap/prereq/units D5–D10) as content programme.

## 7. Unverified (stated honestly)

Per-action authz on `/api/agents` + R-programme endpoints (security audit S1); server labelling of mock plans end-to-end (P-1 suspicion §5.1); circular-import hint at `curriculum_assembly_service.py:261`; full axe pass (MF-11 sampled); browser click-through of every route (statuses from static+API evidence); `GET …/pilot-feedback` method mismatch suspicion (widget unused, latent).
