# OpportunityAI — Complete Platform Unslop Report (2026-12-13)

Consolidated record for **Main** (`D:\Opportunity`, :8000/:3000) and **Pilot** (`D:\Opportunity-Pilot`, :8001/:3001), audited and remediated as completely separate applications. Detail lives in the six per-application reports; this file is the single cross-app record. **Work stops here, before the separately planned Main + Pilot security audit — which has not been started.**

Per-app reports: `docs/MAIN_UNSLOP_AUDIT_REPORT.md`, `MAIN_UNSLOP_REMEDIATION_REPORT.md`, `MAIN_UNSLOP_VERIFICATION_REPORT.md` (Main repo); `docs/PILOT_UNSLOP_AUDIT_REPORT.md`, `PILOT_UNSLOP_REMEDIATION_REPORT.md`, `PILOT_UNSLOP_VERIFICATION_REPORT.md` (Pilot repo); handoff: `OPPORTUNITYAI_UNSLOP_COMPLETION_HANDOFF.md`.

## 1. Method, skills, tools (honest statement)

- Three parallel read-only sub-agents (Main backend/DB, Main frontend/UX, Pilot full) + main-agent re-verification of every load-bearing claim (greps, source reads, `mode=ro` DB queries, live OpenAPI/HTTP probes, browser journeys). No agent edited files during audit; `scratch_aud_openapi.json` (Pilot root, 432,858 B) is the one disclosed audit artifact, left for owner deletion.
- **Skills:** harness-loaded skills in this environment are Browser/OpenCode/Report only — no ECC skill is harness-loaded. Repo-local skill *files*: Main `.agents/skills/` holds a 12,053-dir dump (incl. 1,089 ECC-named dirs and a text-oriented `unslop` CLI skill + `unslop-ui-audit`); Pilot `.agents/skills/unslop/` holds the curated UI Unslop skill (Damir Sokolovsky, CC-BY-4.0) — read in full, signs lens applied (emoji-as-icons, uppercase tracked labels, 800/900 headings, dual accents). Its Playwright/ffmpeg snapshot/story scripts were **not run** (limitation). Nothing unavailable was pretended to exist.
- **Tools/versions:** Python 3.13.7, pytest 9.2.0, Node v22.19.0, npm 10.9.3; Main Next 16.5.1 (dev) + Tailwind 3.4; Pilot Next 14.2.35 (production-served) — version divergence itself noted in Pilot audit. Free/local tools only; no paid APIs.

## 2. Coverage & inventory (both apps)

| | Main | Pilot |
|---|---|---|
| Backend | 29 routers, 43 services, 252 paths/281 ops | 28 routers, 42 services, 288 paths/318 ops |
| Frontend | 51 pages + 1 route; 45-route shared core −3 Main-only (`/agents`,`/assistant`,`/my-learning`) | 54 pages; +6 Pilot-only (`/pilot/**`) |
| Database | 94 tables; 8,482 concepts (8,200 published) | 81 tables; 718 concepts (214 `active`, 504 Java drafts) |
| Tests | 80 files, ~631 tests; frontend 2 node suites | 69 files, 554 tests; frontend 3 node suites, no test runner |
| Domains | 10 ACTIVE (+D11 alias anomaly) | 5 configured; 14-day published slice ×5 |
| Users | 124 | 17 |

Every in-scope module has a coverage status in the per-app audit reports (§2/§4): features classified COMPLETE / PARTIALLY_COMPLETE / BROKEN / PLACEHOLDER / DUPLICATED / UNUSED / NOT_IMPLEMENTED / NEEDS_PRODUCT_DECISION with file evidence. Page rendering alone was never taken as completeness (e.g. Main talent/subscriptions are backend-complete but frontend-absent; Pilot diagnostic pages exist over an empty bank).

## 3. Headline findings (both apps)

**Shared heritage (same ancestor code):** mock-mode AI labelling debt (Main P-1 / Pilot F12); template-fallback generators; duplicate router mounts (Main D-2 ×2 routers hidden aliases; Pilot F6 ~45 ops); emoji-as-decoration in visualizers (fixed pack scope both sides); dead duplicate CSS token files with the same `--slate-100 #f12549` typo declaration; only 2 files honour `prefers-reduced-motion`; generated-lesson `# TODO` stubs; empty speculative suites (badges/subscriptions/community/idea-board/talent-frontend).

**Main-specific:** two learning engines + two hint systems (MF-1, Critical); five dead backend-backed frontend clients (MF-2, Critical); fabricated fallback pedagogy in ConceptReader (MF-5, High — **fixed**); client-trusted concept completion incl. `needs_revision`→`completed` server-side (MF-4, High — decision pending); D2 504 duplicate published concepts (D-1, gated); D11 alias exposed enrolable (D-4, gated); validator stale Alembic pin (B-1 — **fixed**); raw `str(exc)` leaks in agents API (E-1).

**Pilot-specific:** three journey generations (F1); ≥4 content sources of truth (F2); **diagnostic bank absent live** — assessment cannot run (F11, High); 656 orphan quick-checks + no `alembic_version` tracking (F20/F4); Java weeks 3–26 draft-only; **no Git repository at all** (F21); shell-junk files + 132 MB scratch/62 MB backups/duplicate `.next-verify` (F7/F8); latent `:8000` cross-talk defaults (**fixed** PL-1); CORS always-allows Main's :3000 origin (referred to security audit).

**Genuinely strong (verified both):** server-graded quick checks with no pre-submit answer keys; 3 hints per task everywhere published; API-derived progress; honest empty/fail-closed project execution without Docker; no dead `href="#"`/empty-handler buttons in either frontend; Main's R-programme content closures (QC/hints/milestone/diagnostic coverage) all re-confirmed live.

## 4. Remediations executed (verified safe only)

| Batch | App | Change | Verification |
|---|---|---|---|
| M-1 | Main | Prod validator derives Alembic head via ScriptDirectory (was hardcoded stale `025`); tests updated + new regression test | pytest 2 passed; live CLI DB-readiness passes on `026_agent_system` |
| M-2 | Main | ConceptReader fabricated fallbacks → honest empties behind pre-verified render guards | tsc clean; grep=0; browser: no fabricated strings, QC journey intact |
| M-3 | Main | 101 emoji stripped from visualizer pack* (32 files) | recount=0; tsc clean; browser rendered text emoji-free (fresh compile) |
| PL-1 | Pilot | `:8000`→`:8001` fallbacks/examples; `pilot_live.db` in backend example (3 files; live envs untouched) | grep shipped-code `localhost:8000` = 0 |
| PL-2 | Pilot | 160 emoji stripped from visualizer pack* (42 files) | recount=0; tsc clean; frontend tests 12 pass; **production rebuild exit 0**, login + redirect browser-verified on new build |

Preservation guarantees held throughout: both DBs byte-identical before/after (Main `762dbbf7…2747`, Pilot `09a76cdc…810c`); no Git reset/clean/commit/push in Main (dirty tree grew only by this programme's files, 91→131 entries); Pilot has no VCS so **nothing was deleted** there (previous `.next` preserved as `.next-pre-unslop/` for rollback); no credentials, secrets, CORS, or security-sensitive config modified; no deploys; `AI_MOCK_MODE=true` / `ALLOW_UNSAFE_HOST_EXECUTION=false` preserved in both.

## 5. Main ↔ Pilot separation verification

Separate repos ✅ (Pilot: no `.git` at all); separate DBs ✅ (`opportunity.db` vs `pilot_live.db`, distinct hashes/sizes, neither opened for writes by the other's work); separate processes ✅ (4 listeners verified repeatedly; Main frontend dev restart and Pilot frontend prod rebuild/restart were performed as separate, sequential operations, each re-verified before the other app was touched); separate frontend configs ✅ live (Main `localhost:8000`, Pilot `localhost:8001` in `.env.local`) — Pilot *defaults/examples* contained Main's port and are now fixed (PL-1); separate auth/users/plans/content ✅ (disjoint user sets: Main 124 vs Pilot 17; no shared tables/files; zero hardcoded `D:\Opportunity` paths in Pilot shipped code). Residual latent risks documented, not hidden: Pilot CORS always-allow :3000 (security audit), Pilot 0-byte `opportunity.db` decoy + stale config default (example fixed; decoy file left for owner), differing status vocabularies (`published` vs `active`), differing Next majors (16 dev vs 14 prod).

## 6. Remaining issues, blocked items, approval-required decisions

Full lists in per-app audit §6 + remediation reports. Consolidated decision queue for the owner:

1. **Product decisions:** completion semantics (Main MF-4 — server-side pass check + `needs_revision` status); journey consolidation (Main MF-1/D-3 Dashboard↔My-Learning, plan-steps, Assistant↔Agents; Pilot F1/F6 three generations + bare-vs-`/api` prefixes); dead-surface build-or-remove (Main MF-2 clients, MF-8/U-* dead code; Pilot F13 empty suites); mock-AI UI labelling (both); unenrolled-domain fallback (Main P-5).
2. **Gated data repairs (separate approval + backup protocol):** Main D11 hide (D-4/R7), D2 duplicate merge (D-1/R8), orphan hints; Pilot orphan-QC disposition (F20), Alembic stamping (F4), diagnostic seeding (F11), Java wks 3–26 publish-or-retire (F2).
3. **Repo hygiene:** initialise Git for Pilot **before** any deletion programme (F21), then junk/artifact cleanup (F7/F8, `scratch_aud_openapi.json`, `.next-pre-unslop/`, `.next-verify`, 0-byte decoy DB); Main 131-entry dirty tree stabilisation commit (separate Git approval).
4. **Design pass programme (direction approval first):** single token source (kill dead `styles/` + unused brand/edu scales), one accent (indigo vs violet), unified focus system, route-level loading/error boundaries, reduced-motion CSS, Lucide replacements for semantic-spot emoji (Main `SpacedReviewQueueCard`, Pilot `StepItem`/`Concept3DViewer`), monolith splits (admin syllabus ~6k lines, recruitment ~2.2k).
5. **Security-audit referrals (not Unslop changes):** per-action authz on `/api/agents` + learning endpoints, E-1/E-2 error leaks, Pilot CORS always-allow, code-runner host fallback (Pilot F14), dev-secret defaults (Main P-6) — all sequenced in the planned security audit S1/S2 per `MAIN_SECURITY_PREFLIGHT_HANDOFF_REPORT.md`.

**Blocked:** nothing in this programme is blocked; items above await owner decisions (not tooling failures). Known unverified areas are listed honestly in each audit §7 (notably: Pilot authenticated journey not re-clicked post-change — no documented demo passwords; full axe pass not run; per-endpoint validation conformance sampled only).

## 7. Completion criteria checklist (task §7)

- ✅ Both applications comprehensively inspected (backend, frontend, DB/content, learning experience, roles, design/a11y — per-app §2 coverage).
- ✅ Every in-scope module has a coverage/classification status (per-app §4 inventories).
- ✅ All verified-safe issues corrected (M-1…M-3, PL-1…PL-2 — and only those).
- ✅ All fixes have regression checks (pytest head-tracking test; tsc; node suites; prod build; greps; browser).
- ✅ Main and Pilot independently verified (sequential work, separate reports, separate browser/CLI evidence).
- ✅ Existing user work and student data preserved (DB hashes identical; no deletions in Pilot; no Git actions in Main).
- ✅ Remaining issues explicitly documented (this report §6 + per-app reports).
- ✅ Final reports saved (6 per-app + consolidated + handoff).
- ⏸ Stopping before the separately planned security audit, as instructed.
