# OpportunityAI Main — Phase 2B All-Domain Verification & Defect Resolution Report

**Project Root:** `D:\Opportunity`  
**Isolated Pilot Exclusion:** `D:\Opportunity-Pilot` untouched (services on ports `8001` PID `2540` and `3001` PID `13016` remained running untouched throughout).  
**Live Database Integrity:** Main `opportunity.db` (`88,674,304` bytes) SHA-256 remained identical before, during, and after all checks:
`1666E14B3801738A4B16A8C7ADC3FCB8C259F0A60C6291B4FAACFFDC27C1F970`  
**Environment Guards:** `AI_MOCK_MODE=true`, `ALLOW_UNSAFE_HOST_EXECUTION=false`, zero paid AI calls, zero new package installations, zero Git state modifications, zero changes to domain IDs, publication statuses, or enrollment rules.  
**Isolation Cleanup:** Temporary clone servers (`8000` / `3000`) verified stopped and ports confirmed free after verification.

---

## 1. Authoritative 10-Domain Registry & Database Audit

Source of truth: [`domain_registry.py`](file:///D:/Opportunity/backend/app/services/domain_registry.py), `GET /domains/registry/all`, and read-only SQLite audit (`file:...?mode=ro`) of `D:\Opportunity\backend\opportunity.db`.

| ID | Domain Name | Registry Status | Enrollable | Curriculum Ready | Weeks (Published) | Days | Concepts | Tasks | Active DB Projects | Curated Registry Projects |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **1** | Java Developer | `ACTIVE` | Yes | Yes | 26 (26) | 182 | 573 | 182 | 18 | 6 |
| **2** | Python Developer | `ACTIVE` | Yes | Yes | 26 (26) | 182 | 1174 | 185 | 0 | 6 |
| **3** | Full Stack Web Developer | `ACTIVE` | Yes | Yes | 26 (26) | 182 | 699 | 182 | 0 | 6 |
| **4** | Data Analyst | `ACTIVE` | Yes | Yes | 26 (26) | 182 | 716 | 182 | 0 | 6 |
| **5** | Forward Deployed Engineer | `AUTHORING_ONLY` | No | No | 26 (0) | 182 | 588 | 182 | 0 | 0 |
| **6** | Backend Developer | `COMING_SOON` | No | No | 26 (0) | 182 | 546 | 182 | 0 | 0 |
| **7** | Data Scientist | `COMING_SOON` | No | No | 26 (0) | 182 | 546 | 182 | 0 | 0 |
| **8** | AI / Machine Learning Engineer | `COMING_SOON` | No | No | 26 (0) | 182 | 546 | 182 | 0 | 0 |
| **9** | Data Engineer | `COMING_SOON` | No | No | 26 (0) | 182 | 546 | 182 | 0 | 0 |
| **10** | UI/UX Designer | `COMING_SOON` | No | No | 26 (0) | 182 | 546 | 182 | 0 | 0 |

- **Total tasks verified statically across all 10 domains:** `1,823` tasks (`ANOMALIES: []` via `verify_all_1823_tasks.py`).
- **Active vs Non-Enrollable Gating Preserved:**
  - Domain 5 (`AUTHORING_ONLY`): `GET /curriculum/weeks?domain_id=5` → HTTP `400`; `GET /curriculum/days/1/1?domain_id=5` → HTTP `400`; `POST /profile/change-domain` (`domain_id=5`) → HTTP `400`.
  - Domains 6–10 (`COMING_SOON`): `GET /curriculum/weeks?domain_id=6..10` → HTTP `200 []` (zero future weeks exposed); `GET /curriculum/days/1/1?domain_id=6..10` → HTTP `404`; `POST /profile/change-domain` (`domain_id=6..10`) → HTTP `400`.
  - `/onboarding` Step 2 renders `CURRICULUM IN AUTHORING` (Domain 5) and `PROPOSED TRACK • COMING SOON` (Domains 6–10) badges.

---

## 2. Two Remaining Batch 2 Defect Fixes

### Defect A — Explicit, Domain-Aware Task Language Detection (No Prose Scanning)
- **Root Cause:** [`TaskCard.tsx`](file:///D:/Opportunity/frontend/src/components/curriculum/TaskCard.tsx) previously concatenated `task.starter_code + " " + task.statement` and searched substrings like `"function "`, `"const "`, and `"let "`, causing Python Day 1 (`#py_w1d1_task_input_casting`, whose English prompt reads *"Implement the function `normalize_sensor_reading`..."*) to misidentify as `javascript` (`Node.js v22 Sandbox`), and causing bare Python/JS `class` declarations to collide if matched naively.
- **Resolution:**
  1. **Backend Metadata ([`curriculum.py`](file:///D:/Opportunity/backend/app/schemas/curriculum.py), [`curriculum_service.py`](file:///D:/Opportunity/backend/app/services/curriculum_service.py)):** Added optional `domain_id` and `language` fields to `DayTaskResponse` populated by centralized `resolve_task_runtime_language(task_key, task_type, starter_code, domain_id)`. It checks explicit `task_type == "sql_query"`, SQL starter syntax, comment-stripped starter-code syntax (Python, Java with explicit Java modifiers/signatures, JS/TS), and deterministic domain fallback (`1 -> java`, `3 -> javascript`, `2/4/5..10 -> python`) — never scanning `task.statement` prose.
  2. **Frontend Helper ([`taskLanguage.ts`](file:///D:/Opportunity/frontend/src/lib/taskLanguage.ts), [`curriculum.ts`](file:///D:/Opportunity/frontend/src/types/curriculum.ts), [`TaskCard.tsx`](file:///D:/Opportunity/frontend/src/components/curriculum/TaskCard.tsx)):** Added `resolveTaskLanguage(task, domainId)` (preferring explicit `task.language` from backend with the same centralized fallback and `useEffect` sync on `task.id`) and `getTaskRuntimeLabel(activeLanguage)`.

### Defect B — `ConceptReader` Live Viewport Resize Without Reload
- **Root Cause:** When [`ConceptReader.tsx`](file:///D:/Opportunity/frontend/src/components/curriculum/ConceptReader.tsx) stayed open while resizing from `1440×900` down to mobile `390×844`, flex containers without `min-w-0` and fixed-width descendants (`<pre>` blocks and wide visualizers such as `min-w-[500px]`) could retain desktop sizing until reload.
- **Resolution:**
  1. Added a `window` `"resize"` listener (`viewportWidth` state) in [`ConceptReader.tsx`](file:///D:/Opportunity/frontend/src/components/curriculum/ConceptReader.tsx) computing a viewport-bounded inline `maxWidth` (`Math.min(896, Math.max(280, viewportWidth - (viewportWidth >= 640 ? 48 : 20)))`), plus `role="dialog" aria-modal="true"`, `overflow-x-hidden` on the backdrop, and `min-w-0` / `max-w-full` across the modal shell, header, scrollable body, Teaching Mode strip, code/console windows, and visualizer wrapper.
  2. Updated [`VisualizerHost.tsx`](file:///D:/Opportunity/frontend/src/components/curriculum/visualizers/VisualizerHost.tsx) (`min-w-0 max-w-full` outer container, `overflow-x-auto` viewport) so wide interactive visualizers scroll horizontally inside their own frame rather than expanding the modal.

---

## 3. Domain-by-Domain Repair Coverage Matrix

Legend: **PASS** = directly verified with observed execution/browser evidence; **FAIL** = verified defect; **BLOCKED** = verification could not be completed; **NOT APPLICABLE** = no student-facing curriculum/projects exist for that domain (shared components tested via admin views and synthetic fixtures).

| ID | Domain Name | R-06 Projects & Filter | R-08 ConceptReader + Defect B | R-10 Shared Nav & Wrappers | R-11 TaskCard + Defect A + Markdown | R-12 Admin Syllabus & Day Drills |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| **1** | Java Developer | **PASS** (6 cards, `0` synthetic) | **PASS** (4 tiers + live resize `896→387→896`) | **PASS** (1 header/nav/main, desktop & mobile) | **PASS** (`Java 21 Secure Docker Sandbox`, `182/182`) | **PASS** (`573` topics, 0 `[object Object]`, 0 dark boxes) |
| **2** | Python Developer | **PASS** (6 cards, `0` synthetic) | **PASS** (`390×844` `dialogWidth=370`, 2×2 grid) | **PASS** (shared layout clean) | **PASS** (`Python 3.13 Sandbox` on both W1D1 tasks incl. `#py_w1d1_task_input_casting`, `185/185`) | **PASS** (`1174` topics, clean review & drills) |
| **3** | Full Stack Web Developer | **PASS** (6 cards, `0` synthetic) | **PASS** (`390×844` `dialogWidth=370`, 2×2 grid) | **PASS** (shared layout clean) | **PASS** (`Node.js v22 Sandbox` W1D1 + `SQLite In-Memory Sandbox` W2D4; HTML tags escaped safely; `167 js / 15 sql`) | **PASS** (`699` topics, clean review & drills) |
| **4** | Data Analyst | **PASS** (6 cards, `0` synthetic) | **PASS** (`390×844` `dialogWidth=370`, 2×2 grid) | **PASS** (shared layout clean) | **PASS** (`Python 3.13 Sandbox` W1D1 + `SQLite In-Memory Sandbox` W1D4; `157 py / 25 sql`) | **PASS** (`716` topics, clean review & drills) |
| **5** | Forward Deployed Engineer | **NOT APPLICABLE** (`0` projects) | **NOT APPLICABLE** (student `400` authoring guard) | **PASS** (`/onboarding` & `/curriculum` guard use single shared shell) | **NOT APPLICABLE** (`182/182` resolver=`python` verified statically + synthetic pytest) | **PASS** (`588` topics, clean review & drills) |
| **6** | Backend Developer | **NOT APPLICABLE** (`0` projects) | **NOT APPLICABLE** (`COMING_SOON`, student guarded) | **PASS** (`/onboarding` Coming Soon badge in shared shell) | **NOT APPLICABLE** (`182/182` resolver=`python` + synthetic pytest) | **PASS** (`546` topics, clean review & drills) |
| **7** | Data Scientist | **NOT APPLICABLE** (`0` projects) | **NOT APPLICABLE** (`COMING_SOON`, student guarded) | **PASS** (shared shell) | **NOT APPLICABLE** (`182/182` resolver=`python` + synthetic pytest) | **PASS** (`546` topics, clean review & drills) |
| **8** | AI / Machine Learning Engineer | **NOT APPLICABLE** (`0` projects) | **NOT APPLICABLE** (`COMING_SOON`, student guarded) | **PASS** (shared shell) | **NOT APPLICABLE** (`182/182` resolver=`python` + synthetic pytest) | **PASS** (`546` topics, clean review & drills) |
| **9** | Data Engineer | **NOT APPLICABLE** (`0` projects) | **NOT APPLICABLE** (`COMING_SOON`, student guarded) | **PASS** (shared shell) | **NOT APPLICABLE** (`182/182` resolver=`python` + synthetic pytest) | **PASS** (`546` topics, clean review & drills) |
| **10** | UI/UX Designer | **NOT APPLICABLE** (`0` projects) | **NOT APPLICABLE** (`COMING_SOON`, student guarded) | **PASS** (shared shell) | **NOT APPLICABLE** (`182/182` resolver=`python` + synthetic pytest) | **PASS** (`546` topics, clean review & drills) |

---

## 4. Exact Tests, Builds & Browser Verification Evidence

### 4.1 Exhaustive Static & Unit Verification (Post Final Edit)
- **All-10-Domain Task Language Resolver (`verify_all_1823_tasks.py` on `?mode=ro` DB):**
  - `TOTAL_TASKS_CHECKED: 1823`
  - `Domain 1: {'java': 182}` | `Domain 2: {'python': 185}` | `Domain 3: {'javascript': 167, 'sql': 15}` | `Domain 4: {'python': 157, 'sql': 25}` | `Domains 5–10: {'python': 182}` each
  - `ANOMALIES: []`
- **Backend Pytest (`D:\Opportunity\backend\.venv\Scripts\python.exe -m pytest ... -v`):**
  - Ran 11 targeted suites (`test_phase2b_batch2_repairs.py`, `test_project_registry.py`, `test_project_cui_bridge.py`, `test_portfolio_verification.py`, `test_admin_syllabus.py`, `test_domain_builder_phase1.py`, `test_domain_builder_phase2.py`, `test_domain_builder_phase3.py`, `test_pedagogy_registry.py`, `test_multi_language_sandbox.py`, `test_zero_paid_ai_compliance.py`).
  - **Result:** **`89 passed, 1 warning in 43.79s`** (`0` failures, `0` skipped).
- **Frontend TypeScript & Build (`D:\Opportunity\frontend`):**
  - `npx tsc --noEmit` + `npm run build`: **Exit code `0`** (`38` routes built).
- **Markdown XSS Safety:** Verified [`MarkdownRenderer.tsx`](file:///D:/Opportunity/frontend/src/components/MarkdownRenderer.tsx) uses React JSX text nodes exclusively (zero `dangerouslySetInnerHTML`), confirmed visually in Domain 3 `#task_w1d1` where `<article role="article">` and `<header>` inline code spans render escaped literally.

### 4.2 Local Headless Chrome CDP Verification (`localhost:3000` / `127.0.0.1:8000` Clone)
- **Browser Availability Note:** Neither `playwright` nor `ms-playwright` Chromium was installed locally; verification ran via local `C:\Program Files\Google\Chrome\Application\chrome.exe` + `websockets==17.3` Chrome DevTools Protocol against the isolated QA clone (`qa_10domain_clone.db`, `AI_MOCK_MODE=true`), proven isolated (`LIVE_DB_QA_USER_COUNT=0` vs port `8000` login HTTP `200`). *(The earlier `browser` subagent failed with `429 RESOURCE_EXHAUSTED` and was not retried per instructions.)*
- **Live Resize Measurement (`D1_Java` without reload):**
  - Desktop `1440×900` open: `dialogWidth=896`, single-row mode buttons (`y=203`), `insideDlg=true`.
  - Live resize to mobile (`mobile=True`, no reload): `innerWidth=407`, `scrollWidth=407`, `dialogWidth=387`, buttons in `2×2` grid (`y=290, 322`), all `insideDlg=true`.
  - Live resize back to `1440×900` (no reload): `dialogWidth=896`, single-row mode buttons (`y=203`), `insideDlg=true`.
- **Console / Page / Network Errors:**
  - `console_errors`: `[]` across every audited flow (`R06_R10`, `D1_Java`, `D2_Python`, `D3_FullStack`, `D4_DataAnalyst`, `D5_to_10_Guard`, `R12_Admin_10_Domains`).
  - `page_errors`: `[]` across every audited flow.
  - `failed_requests`: `0` Batch 2 regressions; only expected pre-existing/guard statuses observed (`404` on deferred `R-07` `/curriculum/days/*/pilot-feedback`; `404` on `/curriculum/understanding/pedagogy/{conceptId}` for concepts outside the 25 curated entries; intentional `400` on student `GET /curriculum/weeks` for Domain 5 authoring).
- **Captured Screenshot Artifacts (`C:\Users\sanju\.gemini\antigravity\brain\dba80155-88b1-4ac2-8989-a6bba5ae8cc8\scratch\chrome_evidence\`):**
  - `01_projects_catalog_desktop.png`, `02_concept_reader_desktop_1440.png`, `03_concept_reader_live_resize_mobile_390.png`, `04_concept_reader_live_resize_desktop_1440.png`, `05_domain1_java_taskcard.png`, `06_domain2_python_input_casting_task.png`, `07_domain3_fullstack_js_task.png`, `08_domain3_fullstack_sql_task.png`, `09_domain4_analyst_python_task.png`, `10_domain4_analyst_sql_task.png`, `11_domain5_to_10_guard_ui.png`, `14_onboarding_step2_domains.png`, `15_admin_backend_developer.png`, `15_admin_ui_ux_designer.png`.

---

## 5. Remaining Risks & Deferred Items

1. **Deferred Repair Scope Outside Batch 2:** `R-01`, `R-02`, `R-07` (404 from `StudentPilotFeedbackWidget`), `R-09` (non-Batch-2 dark utility classes), `R-13`, `R-14`, `R-15` remain untouched cleanly.
2. **Curated Pedagogy 404 Fallback:** Non-curated concepts log HTTP `404` on `/curriculum/understanding/pedagogy/{conceptId}` before falling back to local synthesized lesson content; visually harmless in UI.
3. **Domains 5–10 Student UI Coverage:** Marked `NOT APPLICABLE` until curriculum authoring and domain publication are explicitly approved in a future phase; shared runtime resolver and Admin Syllabus coverage are verified across all 10 domains.
