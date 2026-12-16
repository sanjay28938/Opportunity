# API Connectivity Diagnosis Report — ERR_FAILED / Response status 0 / CORS

**Date:** 2026-12-11
**Scope:** OpportunityAI Main (`D:\Opportunity`) and Pilot (`D:\Opportunity-Pilot`)
**Ports:** Main frontend 3000 / backend 8000; Pilot frontend 3001 / backend 8001

---

## 1. Summary

| Application | Affected | Exact failing endpoint | Root cause |
|---|---|---|---|
| **Main** | Yes | `POST http://localhost:8000/auth/login` (and every `/api` call) | Port 8000 was occupied by `python -m http.server 8000` (PID 18632), a static file server, **not** the FastAPI backend. Its `OPTIONS` returns `501 Unsupported method` with no `Access-Control-Allow-Origin`, so the browser blocks the preflight and reports `Response status: 0` / `net::ERR_FAILED`. |
| **Pilot** | Yes (secondary) | `POST http://localhost:8001/auth/login` | Both Pilot services were not running. After starting them, CORS preflight succeeds, but login returns HTTP 500 because `pilot_live.db` lacks the `users.token_version` column that Pilot's auth query selects. The 500 response has no CORS headers, so the browser again reports `net::ERR_FAILED` with a CORS message. This is a **database schema mismatch**, not a CORS policy fault. |

CORS configuration itself was **not** the root cause for Main. This was verified before any file or service change.

---

## 2. Phase 1 evidence

### 2.1 Frontend API base URLs

| App | Source | Effective URL |
|---|---|---|
| Main | `frontend/.env.local` → `NEXT_PUBLIC_API_URL`; fallback in `frontend/src/lib/api.ts:146` | `http://localhost:8000` (correct) |
| Pilot | `frontend/.env.local` → `NEXT_PUBLIC_API_URL`; fallback in `frontend/src/lib/api.ts:126` | `http://localhost:8001` (correct) |

No Main source references port 8001. Pilot's only 8000 references are a commented example (`.env.example`) and the inactive code fallback; neither is active because `.env.local` overrides them.

### 2.2 Backend CORS configuration

- **Main** `app/main.py:117-124`: `CORSMiddleware` with `allow_origins=settings.cors_origins`, `allow_credentials=True`, explicit methods `GET, POST, PUT, PATCH, DELETE, OPTIONS` and headers `Authorization, Content-Type, Accept`. `backend/.env` sets `ALLOWED_ORIGINS=http://localhost:3000,http://127.0.0.1:3000`. `app/config.py:395-428` additionally appends dev defaults (3000/3001/3002) in non-production.
- **Pilot** `app/main.py:69-76`: `CORSMiddleware` with `allow_origins=settings.cors_origins`, `allow_credentials=True`, wildcard methods and headers. `backend/.env` explicitly lists 3000 and 3001 origins; `app/config.py:104-125` also appends dev defaults.

No wildcard origin is configured in either application.

### 2.3 Process and port state (before fix)

| Port | State before | Process | Expected |
|---|---|---|---|
| 3000 | LISTEN | `node …/next/dist/server/lib/start-server.js` (`D:\Opportunity\frontend`) | Main frontend ✔ |
| 8000 | LISTEN | `python.exe -m http.server 8000` | **Main FastAPI backend** ✘ |
| 3001 | not listening | — | Pilot frontend ✘ |
| 8001 | not listening | — | Pilot backend ✘ |

No uvicorn process for either application was running.

### 2.4 Raw HTTP before fix (Main :8000)

```
GET /health
HTTP/1.0 404 File not found
Server: SimpleHTTP/0.6 Python/3.13.7
```

```
OPTIONS /auth/login
Origin: http://localhost:3000
Access-Control-Request-Method: POST
Access-Control-Request-Headers: authorization,content-type

HTTP/1.0 501 Unsupported method ('OPTIONS')
Server: SimpleHTTP/0.6 Python/3.13.7
(no Access-Control-Allow-Origin)
```

### 2.5 Browser evidence before fix (Main)

Opened `http://localhost:3000/login` in the in-app Chromium browser, submitted dummy credentials, and read Console + Network:

```
Console: Access to fetch at 'http://localhost:8000/auth/login' from origin
         'http://localhost:3000' has been blocked by CORS policy: Response to
         preflight request doesn't pass access control check: No
         'Access-Control-Allow-Origin' header is present on the requested resource.
Console: Failed to load resource: net::ERR_FAILED

Network: OPTIONS http://localhost:8000/auth/login    status 501  completed
Network: POST   http://localhost:8000/auth/login    status —      failed  net::ERR_FAILED
```

This is the exact `ERR_FAILED` / status 0 symptom. The failing method is the `OPTIONS` preflight; the observed HTTP status on that preflight is 501.

### 2.6 Redirects, credentials, cookies, proxy

- Neither `next.config.mjs` defines rewrites/proxies to the API; the browser talks directly to the backend origin.
- `apiFetch` sets `Content-Type: application/json` and `Authorization: Bearer <token>` from local session storage. It does **not** set `credentials: "include"`, and responses contain no `Set-Cookie`. Authentication is Bearer-token based, so cookie behaviour is "no auth cookies".
- `Next.js` dev CSP `connect-src` includes `http://localhost:8000` and `http://127.0.0.1:8000`; no CSP block was observed.
- `localhost` and `127.0.0.1` are both allowed by both backends; no hostname mismatch was found.
- No trusted-host middleware exists in either backend: spoofed `Host` and `X-Forwarded-Host` headers were accepted with HTTP 200. This is noted as a separate hardening gap, not the cause of the reported failure.

---

## 3. Root cause conclusion

**Main:** wrong service on the API port. The frontend and CORS configuration were correct; the backend was simply not listening on 8000. A static file server answered `OPTIONS` with 501 and no CORS headers, producing the browser error.

**Pilot:** services were down; once started, preflight works. The remaining browser failure is a server-side 500 from a stale Pilot database schema (`users.token_version` column absent), whose error response bypasses CORS headers. Database changes and migrations were explicitly out of scope, so this remains a blocker rather than a code change.
