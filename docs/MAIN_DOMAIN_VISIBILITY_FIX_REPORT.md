# Main — Domain Visibility Fix Report

**Date:** 2026-12-12

---

## 1. What was changed

| File | Change |
|---|---|
| `frontend/src/app/onboarding/page.tsx` | Both restriction messages now build the active-domain list from `domains.filter(d => d.is_enrollable && d.status === "ACTIVE" && !isDomainInAuthoring(d))` instead of hardcoding "Java Developer, Python Developer, Full Stack Web Developer, or Data Analyst". |
| `backend/app/services/profile_service.py` | Imported `list_enrollable_registry_domains` and added `_authoring_domain_message(...)`; both authoring-domain HTTP 400 messages now derive active names from the registry. |
| `backend/app/services/domain_registry.py` | `is_domain_enrollable()` now builds the authoring hint from `list_enrollable_registry_domains()` instead of a four-name literal. |

## 2. What was NOT changed (and why)

- The domain grid itself: it already sourced `GET /domains/registry/all`, had no `.slice(0, 4)` / filter / pagination, and rendered all 10 domains in the browser.
- Domain statuses and `is_enrollable` flags: no domain was activated merely to raise the selectable count.
- Subscription entitlements `[1,2,3,4]` and Pilot cohort domain scope: unrelated to the domain catalog; changing them would alter commercial/Pilot behavior.
- Stable domain IDs and DB rows: no migration, no row inserted/deleted, no student profile changed.

## 3. Root cause summary

The reported four-domain display was not present in the current implementation: both the API and the live browser exposed all 10. The genuine defect found was the hardcoded four-domain text in enrollment-restriction messages, which could mislead students and become stale whenever the registry changes. That defect is fixed. If the earlier observation came from a stale frontend build, the current production build now contains the corrected catalog-driven code.

## 4. Test results

- `npx tsc --noEmit`: exit 0.
- `npm run build`: exit 0 (`/onboarding` emitted).
- Backend domain/profile/subscription tests: **41 passed, 1 warning** (`test_phase3b_beginner_experience.py`, domain tests, `test_subscriptions_and_entitlements_phase7.py`).

## 5. Safety

No DB mutation (hash unchanged `42310cd9…550dc`, integrity `ok`), no migration, no Git reset/clean/commit/push/merge, no security or enrollment restriction weakened, Pilot untouched.
