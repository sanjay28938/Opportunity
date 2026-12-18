# DPDP Act 2023 Compliance — Initial Repository Audit

**Date:** 2026-12-18  
**Repository:** `sanjay28938/Opportunity`  
**Base commit:** `1c5008f8491451287a0da2d60d27b3bac0368173`  
**Working branch:** `feature/dpdp-act-compliance`  
**Scope:** Main OpportunityAI codebase; source inspection only. No database, application runtime, or student data was accessed or changed.

## Executive finding

OpportunityAI already has a privacy-policy route, a signup consent flag, authenticated account deletion, role/college boundaries, and audit logs. These are useful foundations, but a policy page and a single boolean consent field do not establish DPDP compliance. The current implementation needs a purpose-specific consent and withdrawal lifecycle, data-principal request workflows, defensible retention/deletion controls, processor/subprocessor governance, incident/breach handling, and accurate notices tied to actual data flows.

This audit is not a legal opinion and does not certify compliance. A qualified Indian privacy lawyer/DPO should approve the final notice, lawful bases, retention schedule, and operational procedures before production claims are made.

## Legal timing checkpoint (verified 2026-12-18)

The Central Government's 13 November 2025 commencement notification phases the Act:
- Effective 13 November 2025: definitions and institutional/administrative provisions listed in the notification.
- Effective 13 November 2026: section 6(9) and section 27(1)(d), and DPDP Rules, 2025 Rule 4 (Consent Managers).
- Scheduled 13 May 2027: sections 3–5, most consent and Data Fiduciary duties/rights provisions (including sections 6(1)–(8), 6(10), 7–17), and Rules 3, 5–16, 22 and 23.

Implementation should be readiness-first: design and test the full control set now, but accurately distinguish provisions already in force from provisions scheduled to commence on 13 May 2027. Re-check the Gazette for amendments/corrigenda before release.

Official references:
- DPDP Act, 2023: https://www.meity.gov.in/static/uploads/2024/06/2bf1f0e9f04e6fb4f8fef35e82c42aa5.pdf
- DPDP Rules, 2025 and commencement notification: https://www.meity.gov.in/documents/act-and-policies/digital-personal-data-protection-rules-2025-gDOxUjMtQWa
- PIB explainer: https://www.pib.gov.in/PressReleasePage.aspx?PRID=2190014&lang=1&reg=3

## Inspected implementation and gaps

### 1. Privacy notice — high priority
File: `frontend/src/app/privacy/page.tsx`
- Page explicitly labels itself a draft and says legal review is pending.
- It says the product collects B.Tech CSE and career-track data; current product scope is BCA/MCA and the platform has expanded beyond the original career-plan MVP.
- It states Google Gemini API processes profile data, while the current Main operating constraint is local/free AI and mock mode; this statement must not remain unless verified against actual production data flows.
- It does not provide a clear itemised notice of purposes, data categories, retention periods/criteria, rights/request channels, grievance escalation, or withdrawal consequences.
- Account deletion wording promises permanent removal while also admitting backup retention periods are pending legal review. These statements need to be reconciled with actual deletion, legal retention exceptions, and backup expiry.

### 2. Signup consent — insufficiently granular
Files: `backend/app/schemas/auth.py`, `backend/app/services/auth_service.py`, `backend/app/models/user.py`
- Signup accepts one required `consent_given` boolean.
- `create_user` rejects false consent and records `consent_timestamp`; it does not record notice version, exact purposes presented, affirmative action metadata, collection channel, or a separately withdrawable optional purpose.
- The signup description frames consent as permission for college/platform admins to view academic progress. This is not a complete consent record for all processing purposes.
- Required service processing and optional uses (for example, public profile/recruiter sharing, analytics, or marketing if ever introduced) must be separated. Do not bundle optional processing into a mandatory checkbox.

### 3. Rights and request fulfilment — incomplete
Files: `backend/app/api/auth.py`, `backend/app/services/auth_service.py`, `frontend/src/app/settings/page.tsx`
- `GET /auth/me` and `DELETE /auth/me` exist.
- Account deletion directly calls `db.delete(user)` and commits; related records are handled by ORM/database cascades. This is not a request-management workflow and does not establish a documented verification, status, deadline, exception review, or completion record.
- No inspected endpoint provides a structured access/summary request, correction/update request, grievance, consent withdrawal, or nomination/contact request.
- Existing deletion behaviour may erase records needed for legal claims, fraud/security evidence, immutable credential provenance, or accounting. Retention exceptions must be explicitly modelled and narrowly scoped rather than silently retaining all data or indiscriminately deleting it.

### 4. Security and accountability — foundations exist, evidence is incomplete
Files: `backend/app/main.py`, `backend/app/models/audit_log.py`, authentication services.
- Security headers, authenticated APIs, token revocation, and audit logs exist.
- Audit logs identify actors/actions, but a DPDP-specific record of processing, processor instructions, access disclosures, breach assessment/notification, and retention/deletion execution was not established by the inspected files.
- Audit metadata must not copy passwords, tokens, full diagnostic answers, or unnecessary personal data.

### 5. Children and educational context — needs an explicit age gate/operating rule
OpportunityAI is an educational platform. Establish whether the service is strictly for adults or may admit users under 18. Do not assume a student is an adult. If children may use the service, design the applicable verifiable parental-consent and child-protection flow before enabling those accounts; avoid behavioural monitoring/targeted advertising of children. Legal counsel must approve age thresholds and verification design.

### 6. Processor and cross-border inventory — not yet evidenced
Create and maintain an inventory of hosting, email, analytics, error monitoring, AI/model, storage, payment, and college integrations. For each, record data categories, purpose, location/transfer, retention, subprocessors, security terms, deletion support, and contract owner. Do not claim “no third parties” or “no cross-border processing” until verified from deployment configuration and contracts.

## Required implementation workstreams

1. **Data inventory and purpose register:** map every personal-data field and event across account, admission, college, profile, diagnostic, curriculum/progress, projects, community, portfolio/credentials, recruitment, subscriptions, support, logs, and backups. Assign purpose, necessity, lawful basis/consent status, recipients, retention rule, and owner.
2. **Versioned notices and consent ledger:** persist notice version/hash, purpose identifiers, affirmative action, timestamp, channel, and withdrawal/re-consent events. Preserve historical consent evidence. Separate necessary service processing from optional processing. Existing accounts require a carefully designed transition; do not silently backfill consent.
3. **Privacy controls in student settings:** show notice and current purpose choices; allow withdrawal of optional consent without blocking core service unless the purpose is genuinely necessary and legally supported. Explain consequences.
4. **Data-principal request centre:** authenticated request creation and verification, status tracking, export/summary, correction, erasure subject to lawful exceptions, grievance and escalation, and request audit trail. Define operational SLAs from the applicable Rules and validate legal deadlines.
5. **Retention and deletion engine:** approved schedule per data class; inactivity/retention triggers; deletion/anonymisation; processor deletion requests; backup expiry; legal-hold exception with reason, owner, review date, and minimal retained data. Preserve student progress only where necessary and lawful; do not erase another student's or college's records.
6. **Breach response:** detection and triage runbook, evidence preservation, impact assessment, Board and affected-person notification workflow aligned to applicable commencement/rules, and a tested incident register.
7. **Processor governance:** processor register, documented instructions, contracts/DPAs, access controls, subprocessor changes, cross-border review, and periodic assurance.
8. **Admin governance:** least-privilege access, purpose-limited academic views, export controls, access logging, staff training and grievance ownership.
9. **Age/child safeguards:** decide adult-only vs child-accessible service; implement and test the legally appropriate flow before launch.
10. **Evidence and release gate:** unit/integration/tenant-isolation tests, migration rehearsal on disposable clone, privacy UX/browser QA, retention dry-run, incident tabletop, and legal sign-off.

## Safe engineering rules

- Additive, reversible migrations only; never run migrations against Main or Pilot live databases during this implementation branch.
- Never read, copy, or print production student personal data or secrets during audit.
- Do not touch Pilot while working on Main.
- No paid APIs or external AI processors are introduced by this work.
- Preserve existing student learning progress and credential/event integrity; use anonymisation or scoped retention where hard deletion would break another person's records or legal evidence.
- No merge, push to the default branch, deployment, or public claim of compliance without explicit approval.
- A passing test suite is evidence of software behaviour, not legal certification.

## Initial release blockers

- Confirm actual production processor/vendor inventory and hosting/data locations.
- Approve adult-only vs under-18 eligibility and the corresponding safeguards.
- Approve a data-class retention schedule and legally required exceptions.
- Approve the updated privacy notice, grievance contact, and request fulfilment operating procedure with qualified Indian counsel.
- Reconcile account deletion with immutable credential history, audit logs, backups, and legal holds.

**Status:** Initial source audit recorded. No application code, schema, database, or user data has been modified in this audit commit.
