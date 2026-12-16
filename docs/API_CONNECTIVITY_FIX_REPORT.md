# API Connectivity Fix Report — ERR_FAILED / Response status 0 / CORS

**Date:** 2026-12-11
**Scope:** OpportunityAI Main (`D:\Opportunity`) and Pilot (`D:\Opportunity-Pilot`)
**Companion:** `API_CONNECTIVITY_DIAGNOSIS_REPORT.md`

---

## 1. What was changed

### Application files

**No application source file, environment file, build configuration, database or migration was changed.** The confirmed Main root cause was an incorrect process on the API port, not code. All fixes were service-level:

| Action | Before | After |
|---|---|---|
| Main port 8000 | `python.exe -m http.server 8000` (PID 18632), static file server | `D:\Opportunity\backend\venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000` |
| Pilot port 8001 | not listening | `D:\Opportunity-Pilot\backend\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8001` |
| Pilot port 3001 | not listening | `npm run start -- -p 3001` from `D:\Opportunity-Pilot\frontend` (production build, live student experience preserved) |
| Main port 3000 | `next dev` (already running) | unchanged |

The pre-existing frontend/backend configuration was verified correct and left in place:

- Main `NEXT_PUBLIC_API_URL=http://localhost:8000`, backend `ALLOWED_ORIGINS=http://localhost:3000,http://127.0.0.1:3000`.
- Pilot `NEXT_PUBLIC_API_URL=http://localhost:8001`, backend explicitly allows 3001 and 3000.
- Both backends keep `CORSMiddleware` with credentials enabled and no wildcard origin; Authorization/Content-Type handling unchanged.

Because no tracked file was modified for the fix, there are no before/after application-file hashes to record. Hashes of the two new report files are recorded at the end.

### Approval

Stopping the Main static server and starting the Main/Pilot services was explicitly approved before execution. No Pilot service was stopped or restarted.

---

## 2. OPTIONS preflight and API results (actual HTTP responses)

| Test | Result |
|---|---|
| Main `OPTIONS /auth/login`, Origin `http://localhost:3000`, `POST`, `authorization,content-type` | **200**, `Access-Control-Allow-Origin: http://localhost:3000`, `Allow-Credentials: true`, methods `GET, POST, PUT, PATCH, DELETE, OPTIONS`, headers include `Authorization`/`Content-Type` |
| Main `OPTIONS`, Origin `http://127.0.0.1:3000` | 200, ACAO `http://127.0.0.1:3000` |
| Main `OPTIONS`, Origin `http://evil.example` | **400 `Disallowed CORS origin`**, no ACAO |
| Pilot `OPTIONS /auth/login`, Origin `http://localhost:3001` | **200**, ACAO `http://localhost:3001`, credentials true, requested method/headers echoed |
| Pilot `OPTIONS`, Origin `http://127.0.0.1:3001` | 200, ACAO `http://127.0.0.1:3001` |
| Pilot `OPTIONS`, Origin `http://evil.example` | **400 `Disallowed CORS origin`**, no ACAO |
| Main `GET /domains` with Origin 3000 | 200, ACAO present |
| Pilot `GET /domains` with Origin 3001 | 200, ACAO present |
| Main `POST /auth/login` (bad credentials) with Origin 3000 | 401 JSON `{"detail":"Invalid email or password"}`, ACAO present — transport/CORS healthy |
| Pilot `POST /auth/login` (bad credentials) with Origin 3001 | **500 Internal Server Error**, no ACAO — see blocker below |
| Main `GET /auth/me` with Bearer token | 200, ACAO present |
| Pilot `GET /auth/me` with Bearer token | 401 `Invalid or expired token` (token signed with the other app's secret; expected) |
| Main token sent to Pilot API | 401 — rejected |
| Spoofed `Host: evil.example` / `X-Forwarded-Host: evil.example` (both apps) | 200 — **not rejected** (see blockers) |
| Cookies | No `Set-Cookie` on any tested response; Bearer-token auth only; `apiFetch` does not send `credentials: include` |

---

## 3. Browser verification

### Main — fixed

`http://localhost:3000/login` → dummy credentials submitted:

```
Before: OPTIONS 501, POST failed net::ERR_FAILED, console CORS error
After:  OPTIONS 200, POST 401 (completed)
Console after: only "401 (Unauthorized)" resource message — no CORS error, no ERR_FAILED
```

Authenticated workflow: token injected into session/local storage, navigated to `/dashboard`:

```
Console: no errors
Network: OPTIONS /notifications 200, GET /notifications 200 (all completed, no failure)
```

### Pilot — CORS fixed, login still blocked

`http://localhost:3001/login` → dummy credentials submitted:

```
OPTIONS /auth/login 200 (CORS preflight now succeeds)
POST /auth/login 500 (failed, net::ERR_FAILED with "No Access-Control-Allow-Origin")
```

The POST fails because of the server-side 500 described below. The browser symptom is now caused by that 500, not by CORS policy.

---

## 4. Regression results

| Check | Result |
|---|---|
| Main backend `pytest tests/test_security_*.py -q -rs` | **251 passed, 1 failed** — failure is `test_security_batch9a_sec014a`: `backend/.runtime/auth_throttle.db` exists. This runtime file was created by the live backend during earlier verification in this session; it is regenerable throttle state, not application data. No security test failed on CORS, auth, RBAC or headers. |
| Main frontend `npx tsc --noEmit` | exit 0 |
| Main frontend Node security tests (`sec010`, `sec013`) | 14 passed, 0 failed |
| Main frontend `npm run build` | exit 0 (build succeeded; dev frontend still serves HTTP 200 afterwards) |
| Pilot frontend `npx tsc --noEmit` | exit 0 |
| Pilot frontend Node tests (3 files) | 0 failed |
| Pilot frontend `npm run build` | exit 0, using isolated `NEXT_DIST_DIR=.next-verify` so the live `next start` build was not touched |
| Pilot backend `pytest tests -q -rs` | **418 passed, 131 failed, 2 warnings** (9,646 s). First failure root cause: several tests build an engine at `sqlite:///backend/pilot_live.db` relative to the working directory, resolving to `D:\Opportunity-Pilot\backend\backend\pilot_live.db`, which does not exist → `sqlite3.OperationalError: unable to open database file`. This is a pre-existing test-suite path defect, not a regression from the connectivity fix; no Pilot source file was changed. Full log: `%TEMP%\opencode\pilot_tests.log`. |

Separately, the earlier curriculum work in this session left a known baseline-count regression in `tests/test_phase2a_curriculum.py` (2 tests expect 260 weeks / 1820 days; the Main DB now has 286 / 2002 after the additive roadmap seed). That is unrelated to this connectivity fix and is not included in the security-test run above.

---

## 5. Remaining blockers / honest limitations

1. **Pilot login 500 (DB schema, not fixed).** `pilot_live.db` has no `users.token_version` column, but Pilot's auth query selects it: `sqlite3.OperationalError: no such column: users.token_version`. The resulting 500 response lacks CORS headers, which is why the browser still reports `ERR_FAILED`. Fixing this requires a DB migration or an auth-code change; both were explicitly out of scope for this mission. The live Pilot database was not touched.
2. **Host spoofing not rejected.** Neither backend has trusted-host middleware; `Host: evil.example` and `X-Forwarded-Host: evil.example` returned 200. Existing redirect/origin protections were preserved, but no new host validation was added.
3. **Successful Main login with real credentials was not exercised** because no password was provided. Transport-level success is proven (preflight 200, POST 401 completed, no CORS error) and the authenticated Bearer workflow was verified with a minted token.
4. **Dev-origin widening:** both backends append 3000/3001/3002 dev origins in non-production even when not in `.env`. This is pre-existing and not the cause of the failure; left unchanged to avoid altering security configuration.
5. **Pilot DB file hash differs from the December 8 documented value.** Current file is 8,290,304 bytes with `integrity_check = ok` and the same documented row counts (`users` 17, `student_day_progress` 56, `student_concept_progress` 4, `student_task_attempts` 6, `audit_logs` 27, `understanding_attempt_history` 21), but SHA-256 is `d383bfd8cdc30d61fdcf7c300ece98d770d3ffafd2020b00974ae3a046ce9619` rather than the `F4C18DD5…` value recorded earlier. Its mtime is 2026-12-11 18:39, when the Pilot backend was started with approval. No intentional write, migration or account change was made; the difference is most likely a SQLite header/checkpoint update from opening the DB. Because no pre-mission copy exists, this cannot be proven either way — it is recorded honestly rather than claimed as unchanged.
6. **Services were restarted by a harness event** after verification. All four services were restored after that event (Main frontend 3000, Main backend 8000, Pilot backend 8001, Pilot frontend 3001). The Main static file server on 8000 was not restored because it was the root cause.

---

## 6. State preservation

- No Git reset/clean/commit/push/merge was performed.
- No database was changed, and no migration was run.
- No student account was modified.
- No secrets were exposed in this report (the minted token used for browser verification is a short-lived dev token and is not reproduced here).
- Main remains on its existing dev frontend; Pilot remains on its production build server on 3001.

## 7. Report file hashes

Hashes are recorded in the verification log (`%TEMP%\opencode\connectivity_hashes.txt`).
