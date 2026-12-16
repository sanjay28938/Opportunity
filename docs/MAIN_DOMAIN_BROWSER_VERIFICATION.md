# Main — Domain Browser Verification

**Date:** 2026-12-12
**Session:** authenticated student (user 9) at `http://localhost:3000/onboarding?step=2`.

---

## 1. Catalog rendering

| Check | Result |
|---|---|
| Backend `GET /domains/registry/all` | 10 entries, IDs 1–10, no pagination filter |
| Frontend domain cards | 10 headings: Java Developer, Python Developer, Full Stack Web Developer, Data Analyst, Forward Deployed Engineer, Backend Developer, Data Scientist, AI / Machine Learning Engineer, Data Engineer, UI/UX Designer |
| Duplicates | 0 (`cards.length - new Set(cards).size = 0`) |
| Availability badges | 4 × Active Track · 26 Weeks Ready, 1 × Curriculum in Authoring, 5 × Proposed Track · Coming Soon — totals 10 |
| Descriptions | From registry: e.g. Java "Core Java, OOP principles, collections, JVM concurrency…"; FDE "Client-facing technical solutions, distributed integrations…" |
| Layout | Responsive grid (`grid-cols-1 sm:grid-cols-2`); bright-only styling preserved |

## 2. Selection and restriction behavior

| Check | Result |
|---|---|
| Clicking a COMING_SOON card (Backend Developer) | Did not change selection; Continue proceeded with the previously selected active domain and advanced to step 3 — no accidental enrollment. |
| Restriction messaging | Now derives active names from the registry (source verified); no hardcoded four-domain literal remains in onboarding or backend profile/registry messages. |
| Back navigation | From step 3 back to step 2 preserved the selected domain (`Full Stack Web Developer`) — verified via DOM class `border-indigo-600` on the selected card. |
| Plan generation payload | `onboarding/page.tsx:631-644` sends `domain_id: currentDomain.id` and `target_role: currentDomain.name` with degree/semester/knowledge fields; value reaches profile/plan generation unchanged. |
| Server-side enforcement | `is_domain_enrollable()` and `profile_service` independently reject AUTHORING_ONLY and COMING_SOON domains. |

## 3. Role boundaries

Domain selection is a student onboarding flow. `/domains/registry/all` is discovery-only; enrollment/profile writes require authentication and server-side eligibility checks. College Admin and Head Admin workflows were not modified; their syllabus/admin routes remain intact.

## 4. Screenshots

No new screenshot was captured for this task; the rendered DOM evidence above is recorded directly in this report.

## 5. Remaining notes

- Domain 11 (`AI Engineer`) exists in the Main DB but not in the 10-domain registry; it is intentionally not displayed. Expanding the registry to 11 is a separate product decision.
- The 4-domain `accessible_domains` lists in subscription entitlements and Pilot scope are intentional and were not changed.
