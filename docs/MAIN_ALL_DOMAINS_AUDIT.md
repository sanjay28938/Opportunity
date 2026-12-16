# Main — All Domains Audit

**Date:** 2026-12-12
**Workspace:** `D:\Opportunity` only; Pilot untouched.
**Baseline:** HEAD `af316cf7`, branch `integration/phase1-phase2-mastery`, 32 modified/untracked entries preserved. Main DB SHA-256 `42310cd9cd910837015a46e3a696a3620561dc605f10bcf5e3be5dd4b0e550dc`, integrity `ok`.

---

## 1. All 10 configured domains (authoritative registry)

| ID | Name | Status | Enrollable | Curriculum ready |
|---:|---|---|---|---|
| 1 | Java Developer | ACTIVE | Yes | Yes |
| 2 | Python Developer | ACTIVE | Yes | Yes |
| 3 | Full Stack Web Developer | ACTIVE | Yes | Yes |
| 4 | Data Analyst | ACTIVE | Yes | Yes |
| 5 | Forward Deployed Engineer | AUTHORING_ONLY | No | No |
| 6 | Backend Developer | COMING_SOON | No | No |
| 7 | Data Scientist | COMING_SOON | No | No |
| 8 | AI / Machine Learning Engineer | COMING_SOON | No | No |
| 9 | Data Engineer | COMING_SOON | No | No |
| 10 | UI/UX Designer | COMING_SOON | No | No |

Source: `backend/app/services/domain_registry.py` → `DOMAIN_REGISTRY`, exposed by `GET /domains/registry/all` (10 items verified by curl). The Main DB also contains an 11th row (`AI Engineer`, id 11) added by the earlier curriculum work; it is **not** in the 10-domain registry and is therefore not shown in onboarding. No domain was removed.

## 2. Why only 4 appeared (root-cause analysis)

- The domain-selection grid at `frontend/src/app/onboarding/page.tsx` maps the `domains` state with **no slice, filter or limit**; it uses a responsive `grid-cols-1 sm:grid-cols-2` grid.
- The state is loaded from `domainApi.listRegistryAll()` (`GET /domains/registry/all`), with a fallback to `domainApi.list()` only on error. The registry endpoint returns all 10 entries and has no pagination.
- Live browser inspection at `/onboarding?step=2` showed **all 10 domain names with 0 duplicates**, with 4 ACTIVE badges, 1 AUTHORING badge and 5 COMING SOON badges.
- Therefore the "only 4 displayed" symptom was **not reproducible** on the current implementation; it matches the older behavior of `/domains` (DB-only list) or a stale build. The current source and running build already display all 10.

**Confirmed remaining problem:** although display was already correct, several user-facing restriction messages still hardcoded the four active domain names, which is misleading when the registry changes. These were fixed.

## 3. Other four-domain references audited

| Location | Meaning | Action |
|---|---|---|
| `backend/app/services/subscription_service.py` `accessible_domains=[1,2,3,4]` | Paid/entitlement tier access list, not the domain catalog. | Left unchanged — changing it would alter commercial entitlements. |
| `backend/app/api/admin_pilot.py` `pilot_domains=[1,2,3,4]` | Pilot cohort scope. | Left unchanged — Pilot behavior must not change. |
| Tests asserting `[1,2,3,4]` | Historical active-domain fixtures. | Left unchanged; they still pass. |
| `domain_registry.list_enrollable_registry_domains()` docstring "(Domains 1–4)" | Stale comment. | Cosmetic only. |
| Restriction messages in `profile_service.py`, `domain_registry.py`, onboarding page | Hardcoded four active names. | Fixed to derive from registry. |

## 4. Enrollment and availability rules verified

- `is_enrollable` and `curriculum_ready` come from the registry, not from the UI.
- Onboarding card click only selects when `is_enrollable && status === "ACTIVE" && !isDomainInAuthoring(...)`.
- `handleNextFromStep2` and the final submit re-check enrolability; restricted domains are rejected.
- Server-side checks (`is_domain_enrollable`, `profile_service`) independently block authoring and coming-soon domains — the UI cannot bypass them.
- Domains 1–4 have 26 published weeks and 182 published days each; they are truthfully marked active. Domains 5–10 remain visible but non-enrollable; no incomplete curriculum was activated.

## 5. Workflow/data trace

`domains` state → selected `domain.id` and `domain.name` → profile payload `domain_id`, `target_role` (`onboarding/page.tsx:631-644`) → profile API → plan generation. Selected domain persists across step Back/Forward because it is component state. Internal scheduling defaults (`getProgramSetsInfo`) are derived from degree/year/domain name and are preserved.
