# OpportunityAI Main — Security Batch 6: SEC-010 Remediation Report

**Finding Remediated:** `SEC-010` (Frontend URL Scheme Validation & `Function()` Evaluation Sink)  
**Scope:** `D:\Opportunity` (Main workspace only; `SEC-012`–`SEC-016` intentionally untouched; migration `025` not applied)  
**Git Branch / HEAD:** `integration/phase1-phase2-mastery` @ `02fa0a1ec81c4631443a82fbafc91ead3b843f70`  

---

## 1. Root Causes Identified

1. **Unvalidated External URL Sinks (Backend & Frontend):**
   - Backend schemas ([recruitment.py](file:///D:/Opportunity/backend/app/schemas/recruitment.py), [idea_board.py](file:///D:/Opportunity/backend/app/schemas/idea_board.py), [talent.py](file:///D:/Opportunity/backend/app/schemas/talent.py)) accepted arbitrary strings for `company_website`, `external_url`, `meeting_link_or_location`, `TeamSpaceLinkItem.url`, `github_url`/`linkedin_url`/`portfolio_url`, and `CompanyBase.{website, logo_url}` without enforcing `http://`/`https://` schemes.
   - Frontend views ([admin/hr-approvals/page.tsx](file:///D:/Opportunity/frontend/src/app/admin/hr-approvals/page.tsx), [recruitment/page.tsx](file:///D:/Opportunity/frontend/src/app/recruitment/page.tsx), [hr/requests/[id]/page.tsx](file:///D:/Opportunity/frontend/src/app/hr/requests/[id]/page.tsx), [ideas/[id]/page.tsx](file:///D:/Opportunity/frontend/src/app/ideas/[id]/page.tsx), [NotificationBell.tsx](file:///D:/Opportunity/frontend/src/components/NotificationBell.tsx)) rendered database URLs directly into `<a href={...}>` (including `rel="noreferrer"` without `noopener` on `ideas/[id]` and `hr-approvals`).
   - [MarkdownRenderer.tsx](file:///D:/Opportunity/frontend/src/components/MarkdownRenderer.tsx) lacked sanitized `[label](url)` and `![alt](url)` support with explicit protocol filtering.
2. **`Function()` Dynamic Code Evaluation Sink (`CodePlayground.tsx`):**
   - [`CodePlayground.tsx`](file:///D:/Opportunity/frontend/src/components/curriculum/examples/CodePlayground.tsx) evaluated non-literal `print(...)` expressions using `Function(\`"use strict"; return (${inner});\`)()`, creating an arbitrary JavaScript execution sink inside the browser origin.

---

## 2. Files Changed

### Frontend Utilities & Components
- [`frontend/src/lib/safeUrl.ts`](file:///D:/Opportunity/frontend/src/lib/safeUrl.ts) *(new)*
  - Added `sanitizeExternalUrl()`, `sanitizeHref()`, and `isExternalHttpUrl()` rejecting `javascript:`, `data:`, `vbscript:`, `file:`, `blob:`, `about:`, protocol-relative `//`, backslashes, whitespace/tabs/newlines, control characters (`\u0000-\u001F`, `\u007F-\u009F`), mixed-case variants, percent-encoded schemes, and HTML-entity-encoded schemes while preserving valid `http://`/`https://` URLs and safe internal relative paths (`/path`, `?query`, `#anchor` when `allowRelative=true`).
- [`frontend/src/lib/safePlaygroundEval.ts`](file:///D:/Opportunity/frontend/src/lib/safePlaygroundEval.ts) *(new)*
  - Replaced `Function()` with a side-effect-free recursive-descent expression parser (`evaluateSafePlayground()`) supporting numeric/boolean/string/array literals, local scalar/array variable bindings, `len()`, `.length`/indexing/slicing, and `print()`/`console.log()` previews while explicitly blocking `Function`, `eval`, `window`, `document`, `globalThis`, `localStorage`, `sessionStorage`, `fetch`, DOM/global identifiers, and arbitrary function calls.
- [`frontend/src/components/curriculum/examples/CodePlayground.tsx`](file:///D:/Opportunity/frontend/src/components/curriculum/examples/CodePlayground.tsx)
  - Removed `Function(...)` completely and wired `handleRun()` to `evaluateSafePlayground()`, surfacing actual non-zero `exitCode` when blocked or unsupported.
- [`frontend/src/components/MarkdownRenderer.tsx`](file:///D:/Opportunity/frontend/src/components/MarkdownRenderer.tsx)
  - Added protocol-validated Markdown links `[label](url)` and images `![alt](url)` via `sanitizeHref(..., { allowRelative: true })`, adding `target="_blank" rel="noopener noreferrer"` on external HTTP(S) links and `referrerPolicy="no-referrer"` on safe images while degrading unsafe links/images to non-executable text.
- [`frontend/src/app/admin/hr-approvals/page.tsx`](file:///D:/Opportunity/frontend/src/app/admin/hr-approvals/page.tsx), [`frontend/src/app/recruitment/page.tsx`](file:///D:/Opportunity/frontend/src/app/recruitment/page.tsx), [`frontend/src/app/hr/requests/[id]/page.tsx`](file:///D:/Opportunity/frontend/src/app/hr/requests/[id]/page.tsx), [`frontend/src/app/ideas/[id]/page.tsx`](file:///D:/Opportunity/frontend/src/app/ideas/[id]/page.tsx), and [`frontend/src/components/NotificationBell.tsx`](file:///D:/Opportunity/frontend/src/components/NotificationBell.tsx)
  - Sanitized every rendered external URL/href before `<a href>` output, upgraded external targets to `rel="noopener noreferrer"`, and rendered plain non-clickable fallback text when an unsafe URL is encountered.

### Backend Schemas
- [`backend/app/schemas/safe_url.py`](file:///D:/Opportunity/backend/app/schemas/safe_url.py) *(new)*
  - Added `validate_safe_http_url()` and `validate_meeting_link_or_location()` enforcing `http://`/`https://` and blocking control/whitespace/entity/percent-encoded scheme smuggling.
- [`backend/app/schemas/recruitment.py`](file:///D:/Opportunity/backend/app/schemas/recruitment.py), [`backend/app/schemas/idea_board.py`](file:///D:/Opportunity/backend/app/schemas/idea_board.py), and [`backend/app/schemas/talent.py`](file:///D:/Opportunity/backend/app/schemas/talent.py)
  - Added strict validators on `HRRegisterRequest.company_website`, `AssessmentCreateRequest.external_url`, `InterviewCreateRequest.meeting_link_or_location` / `InterviewUpdateRequest.meeting_link_or_location` (enforcing `http`/`https` when `mode="online"` or URL-like and rejecting dangerous schemes in all modes while preserving offline physical rooms), `ResumeProjectItem.github_url`, `ResumeUpdateRequest.{github_url, linkedin_url, portfolio_url}`, `TeamSpaceLinkItem.url`, and `CompanyBase.{website, logo_url}`.

### Tests Added
- [`frontend/tests/sec010.test.mjs`](file:///D:/Opportunity/frontend/tests/sec010.test.mjs) *(new — 6 test suites)*
- [`backend/tests/test_security_batch6_sec010.py`](file:///D:/Opportunity/backend/tests/test_security_batch6_sec010.py) *(new — 37 parameterized HTTP schema cases)*

---

## 3. Disabled Functionality & Remaining Risks

- **Disabled in Client `CodePlayground` Preview:** Arbitrary JavaScript expressions, global/DOM references, imports, loops, and custom function calls no longer execute dynamically in the browser preview (`CodePlayground.tsx`). Only literals, local scalar/array assignments, safe arithmetic/logical expressions, `len()`, `.length`/indexing, and `print()`/`console.log()` run client-side; full multi-statement code execution continues through the backend sandbox endpoints.
- **Production Build Not Executed Over Live Dev `.next`:** `next build` (`npm run build`) was intentionally skipped to avoid overwriting `.next/` underneath the running Main Next.js server on port `3000`. Full TypeScript typechecking (`npx tsc --noEmit`) and Node runtime AST/component rendering tests verified all changes cleanly.
- **Historical Stored DB Strings:** Legacy rows in persisted databases created before `SEC-010` schema validation are safely neutralized at render time by `sanitizeExternalUrl()` / `sanitizeHref()`, without modifying live `opportunity.db`.

---

## 4. Verification & Test Results

### Frontend Security Tests & TypeScript Check
- `node --test tests/sec010.test.mjs`: **`6 passed, 0 failed`** (`sanitizeExternalUrl`, `sanitizeHref`, `MarkdownRenderer` HTML output, `CodePlayground` `Function()`/`eval()` blocking and legitimate arithmetic preview, and TypeScript AST scan confirming zero remaining `Function()`/`eval()` call sites in `frontend/src`).
- `npx tsc --noEmit`: **Exited with code `0` (0 errors).**

### Backend Isolated Security & Regression Pytest Run
- **Command:** `d:\Opportunity\backend\.venv\Scripts\python.exe -m pytest tests/test_security_batch6_sec010.py tests/test_recruitment_workflow.py tests/test_student_recruitment_prep.py tests/test_talent_discovery_phase6.py tests/test_idea_board.py tests/test_security_batch1.py tests/test_security_batch1a.py tests/test_security_batch4_sec009.py tests/test_security_batch5_sec011.py tests/test_zero_paid_ai_compliance.py -vv -rs`
- **Result:** **`164 passed, 0 failed, 0 skipped`** (`1` third-party Starlette/httpx deprecation warning) in `54.68s`:
  - `tests/test_security_batch6_sec010.py`: **`37 passed`**
  - `tests/test_recruitment_workflow.py`: **`1 passed`**
  - `tests/test_student_recruitment_prep.py`: **`1 passed`**
  - `tests/test_talent_discovery_phase6.py`: **`4 passed`**
  - `tests/test_idea_board.py`: **`11 passed`**
  - `tests/test_security_batch1.py`: **`6 passed`**
  - `tests/test_security_batch1a.py`: **`5 passed`**
  - `tests/test_security_batch4_sec009.py`: **`20 passed`**
  - `tests/test_security_batch5_sec011.py`: **`76 passed`**
  - `tests/test_zero_paid_ai_compliance.py`: **`3 passed`**

---

## 5. Database, Git & Pilot Isolation Verification

- **Main Database (`D:\Opportunity\backend\opportunity.db`):**
  - Size: `88,674,304` bytes *(unchanged)*
  - SHA-256: `248B8042093C4B5C97FBE9EB2B3665490042C09BBF4185BBEE3F7AC5628FB8F1` *(identical to baseline)*
  - `PRAGMA integrity_check`: `ok`
  - Migration `025` intentionally **not** applied.
- **Git State:** Branch `integration/phase1-phase2-mastery`, HEAD `02fa0a1ec81c4631443a82fbafc91ead3b843f70` *(preserved)*; zero secrets exposed.
- **Pilot Workspace & Services:** `D:\Opportunity-Pilot`, its DB, and live ports (`8000`, `3000`, `8001`, `3001`) remained untouched.
- **Paid AI / Safety Flags:** `AI_MOCK_MODE=True` and `ALLOW_UNSAFE_HOST_EXECUTION=False` verified active (`test_zero_paid_ai_compliance.py` passed).
