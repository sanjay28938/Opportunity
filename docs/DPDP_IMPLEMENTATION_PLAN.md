# OpportunityAI DPDP Implementation Plan

**Branch:** `feature/dpdp-act-compliance`  
**Audit baseline:** `1c5008f8491451287a0da2d60d27b3bac0368173`  
**Plan date:** 2026-12-18  
**Status:** Planning and source-audit gate only. No application feature is represented as implemented.

## Legal calendar and interim obligations

The commencement notifications phase the Act and Rules. As of 18 December 2026:
- The Act's definitions, Data Protection Board institutional provisions and specified general provisions commenced 13 November 2025.
- Act section 6(9) and section 27(1)(d), and DPDP Rules Rule 4 (Consent Managers), commenced 13 November 2026.
- Most substantive Data Fiduciary duties, Data Principal rights, notice/consent, security/breach and erasure rules are scheduled for 13 May 2027 under the 18-month commencement provisions.

The Rules commencement wording was corrected by G.S.R. 892(E); the correction does not change the dates. The Digital Personal Data Protection (Removal of Difficulties) Order, 2026 also amended wording in sections 9(1) and 10(2)(c)(ii); check the current Gazette text before implementing child-related and Significant Data Fiduciary requirements. Do not describe the entire Act as already fully in force. Until the relevant repeal takes effect, assess existing IT Act section 43A and SPDI Rules obligations where applicable.

Official legal source set:
- Act: https://www.meity.gov.in/static/uploads/2024/06/2bf1f0e9f04e6fb4f8fef35e82c42aa5.pdf
- Final Rules, G.S.R. 846(E): https://www.meity.gov.in/static/uploads/2025/11/53450e6e5dc0bfa85ebd78686cadad39.pdf
- Commencement, G.S.R. 843(E): https://www.meity.gov.in/static/uploads/2025/11/c56ceae6c383460ca69577428d36828b.pdf
- Corrigendum, G.S.R. 892(E): https://egazette.gov.in/WriteReadData/2025/268455.pdf
- 2026 Removal of Difficulties Order: verify latest Gazette/MeitY publication before legal sign-off.

## Delivery sequence (approval-gated)

### Phase 0 — establish facts (current)
- [x] Locate repository and create isolated feature branch.
- [x] Inspect signup consent schema/service, user model, auth endpoints, deletion endpoint, settings and privacy page, audit-log model, app router registration.
- [x] Record gaps and legal commencement calendar.
- [ ] Complete full repository data-flow inventory, including all models, API responses, logs, exports, integrations and backups.
- [ ] Obtain deployment configuration and vendor/processor contract inventory without exposing secrets.
- [ ] Confirm whether under-18 users or persons with disabilities may use the service and who operates each processing purpose.
- [ ] Obtain counsel decisions on Data Fiduciary/processor roles, lawful grounds, retention exceptions, notice, grievance contact and child safeguards.

### Phase 1 — foundations (after Phase 0 sign-off)
- Add versioned privacy notices with distinct purposes and accessible translations.
- Add append-only consent events: user, notice version/hash, purpose code, action (grant/withdraw), timestamp, channel, and minimal evidence. Never store a checkbox boolean as the only evidence.
- Keep essential account/service processing distinct from optional analytics, public sharing, recruiter disclosure, marketing or other optional purposes. Optional purposes default off and are independently withdrawable.
- Define a safe migration for existing users: no silent consent backfill; present updated notice at an appropriate interaction and record only an actual affirmative action.
- Add an internal purpose/data-class registry and processor inventory. Avoid collecting more data to prove compliance than necessary.

### Phase 2 — Data Principal rights and grievances
- Add authenticated request intake for access/summary, correction/update, erasure, consent withdrawal, grievance, and nomination/contact requests as legally applicable.
- Verify requester identity proportionately; support authorised representatives and special cases only after legal design.
- Track request type, scope, status, timestamps, assigned handler, verification state, response evidence, lawful exception and reason. Never put full personal data in audit metadata.
- Provide a student-facing request centre with clear status and secure export/download.
- Define escalation and response targets from the applicable Act/Rules and operational policy.

### Phase 3 — retention, erasure and processor controls
- Define a counsel-approved retention matrix by data class and purpose, not one global retention period.
- Implement dry-run first, then scheduled retention jobs with idempotency, row counts, approvals and audit evidence.
- Implement scoped erasure/anonymisation and processor deletion instructions. Preserve another student's records and valid legal/security evidence only where a documented exception applies.
- Add legal holds with reason, owner, review date and narrow scope.
- Document backup retention, expiry and restore-time deletion replay; do not promise immediate backup erasure unless technically true.

### Phase 4 — security and incident response
- Maintain processor/subprocessor register, written instructions and contracts, data location/transfer review, access restrictions and deletion support.
- Add privacy-aware access/export logs, admin least privilege, periodic access review and staff training.
- Establish breach detection, triage, containment, evidence preservation, risk assessment and legally timed Board/Data Principal notification workflows. Test with tabletop exercises.
- Review child safeguards and verifiable parental consent requirements against the amended current Act/Rules before allowing child accounts.

### Phase 5 — assurance and release
- Unit tests for consent grant/withdrawal, purpose gating, access, correction, export, erasure exceptions, retention, processor deletion, tenant boundaries and audit integrity.
- Migration rehearsal on disposable cloned database only; backup and rollback evidence.
- Browser QA for signup, settings, request centre, accessibility, mobile and translated notices.
- Run retention in dry-run mode first; require approval before destructive execution.
- Legal sign-off and production readiness review. No compliance badge/claim until controls are evidenced.

## Non-negotiable safety boundaries
- Main only. Never access or mutate Pilot from this work.
- No live database reads/writes or migrations during this branch's audit/planning phase.
- No production student personal data, secrets, tokens, or database files in GitHub.
- No paid APIs or new AI/data processors.
- Preserve student learning history and cross-student/college integrity.
- No default-branch changes, merge, deployment, or public release without explicit user approval.
- Engineering completion is not a legal certification.

## Acceptance criteria

The feature is complete only when each processing purpose has an approved notice and documented basis; consent is demonstrable and withdrawable where relied upon; all rights/grievances have an operational workflow; retention and deletion are tested end-to-end including backups/processors; incident response and processor governance are evidenced; child safeguards are resolved; and counsel approves the actual production configuration.
