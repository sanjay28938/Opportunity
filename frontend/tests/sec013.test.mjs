/**
 * SEC-013 Frontend Security Test Suite (Node built-in test runner + TypeScript transpiler).
 * Covers:
 * 1. Content-Security-Policy, HSTS, Permissions-Policy, X-Frame-Options, X-Content-Type-Options.
 * 2. Production vs development CSP & HSTS behavior.
 * 3. Server-side route authorization policy (public routes, role RBAC, must_change_password).
 * 4. Next.js Edge middleware.ts execution with mocked requests & backend /auth/me verification.
 * 5. /api/auth/session route handler HttpOnly cookie verification & cleanup.
 * 6. next.config.mjs baseline security headers and poweredByHeader: false.
 */

import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import vm from "node:vm";
import { createRequire } from "node:module";
import { fileURLToPath, pathToFileURL } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const frontendDir = path.resolve(__dirname, "..");
const srcDir = path.join(frontendDir, "src");
const require = createRequire(import.meta.url);
const ts = require(path.join(frontendDir, "node_modules", "typescript"));

const moduleCache = new Map();

function createMockNextServer() {
  class MockCookies {
    constructor(initial = {}) {
      this._map = new Map();
      for (const [k, v] of Object.entries(initial)) {
        this._map.set(k, { name: k, value: v, options: {} });
      }
    }
    get(name) {
      return this._map.get(name);
    }
    set(name, value, options = {}) {
      this._map.set(name, { name, value, options });
    }
  }

  class MockNextResponse {
    constructor(bodyOrOpts = {}, init = undefined) {
      if (init && typeof init === "object") {
        this.status = init.status || 200;
        this.body = bodyOrOpts;
        this.headers = new Headers(init.headers || {});
        this.cookies = new MockCookies(init.cookies || {});
      } else {
        const opts = bodyOrOpts || {};
        this.status = opts.status || 200;
        this.body = opts.body ?? null;
        this.headers = new Headers(opts.headers || {});
        this.cookies = new MockCookies(opts.cookies || {});
      }
      this._kind = "response";
    }
    static next(init = {}) {
      const res = new MockNextResponse({ status: 200 });
      res._kind = "next";
      res._requestHeaders = init?.request?.headers || null;
      return res;
    }
    static redirect(url, status = 307) {
      const res = new MockNextResponse({
        status,
        headers: { location: url.toString() },
      });
      res._kind = "redirect";
      return res;
    }
    static json(data, init = {}) {
      const res = new MockNextResponse({
        status: init.status || 200,
        body: data,
        headers: init.headers || {},
      });
      res._kind = "json";
      return res;
    }
  }

  return {
    NextRequest: class MockNextRequest {},
    NextResponse: MockNextResponse,
  };
}

function loadTsModule(relPath, mockOverrides = {}) {
  const absPath = path.join(srcDir, relPath);
  const cacheKey = `${absPath}:${Object.keys(mockOverrides).sort().join(",")}`;
  if (Object.keys(mockOverrides).length === 0 && moduleCache.has(cacheKey)) {
    return moduleCache.get(cacheKey).exports;
  }

  const source = fs.readFileSync(absPath, "utf8");
  const { outputText } = ts.transpileModule(source, {
    compilerOptions: {
      module: ts.ModuleKind.CommonJS,
      target: ts.ScriptTarget.ES2020,
      esModuleInterop: true,
    },
    fileName: absPath,
  });

  const mod = { exports: {} };
  if (Object.keys(mockOverrides).length === 0) {
    moduleCache.set(cacheKey, mod);
  }

  const localRequire = (specifier) => {
    if (mockOverrides[specifier]) return mockOverrides[specifier];
    if (specifier === "next/server") return createMockNextServer();
    if (specifier.startsWith("@/")) {
      return loadTsModule(specifier.slice(2) + ".ts", mockOverrides);
    }
    if (specifier.startsWith(".")) {
      const resolved = path.resolve(path.dirname(absPath), specifier);
      const rel = path.relative(srcDir, resolved).replace(/\\/g, "/");
      return loadTsModule(rel.endsWith(".ts") ? rel : rel + ".ts", mockOverrides);
    }
    return require(specifier);
  };

  const fn = new vm.Script(outputText, { filename: absPath });
  const wrapper = `(function(require, module, exports, __filename, __dirname) {\n${outputText}\n})`;
  const compiled = vm.runInThisContext(wrapper, { filename: absPath });
  compiled(localRequire, mod, mod.exports, absPath, path.dirname(absPath));
  void fn;
  return mod.exports;
}

function makeMockRequest(urlStr, { cookies = {}, headers = {}, jsonBody = null } = {}) {
  const url = new URL(urlStr);
  const reqHeaders = new Headers(headers);
  if (!reqHeaders.has("origin")) reqHeaders.set("origin", url.origin);
  if (!reqHeaders.has("x-session-bootstrap")) reqHeaders.set("x-session-bootstrap", "1");
  const cookieMap = new Map(
    Object.entries(cookies).map(([k, v]) => [k, { name: k, value: v }])
  );
  return {
    url: url.toString(),
    nextUrl: {
      pathname: url.pathname,
      protocol: url.protocol,
      hostname: url.hostname,
    },
    headers: reqHeaders,
    cookies: {
      get: (name) => cookieMap.get(name),
    },
    json: async () => jsonBody,
  };
}

// ---------------------------------------------------------------------------
// 1. Security Headers & Environment Behavior
// ---------------------------------------------------------------------------

test("buildFrontendSecurityHeaders emits strict prod CSP & HSTS only in prod HTTPS", () => {
  const { buildFrontendSecurityHeaders } = loadTsModule("lib/routeSecurity.ts");

  const devHeaders = buildFrontendSecurityHeaders({
    isProduction: false,
    isHttps: false,
    isLoopback: true,
    apiOrigin: "http://localhost:8000",
  });
  assert.equal(devHeaders["X-Content-Type-Options"], "nosniff");
  assert.equal(devHeaders["X-Frame-Options"], "DENY");
  assert.equal(devHeaders["Referrer-Policy"], "strict-origin-when-cross-origin");
  assert.match(devHeaders["Permissions-Policy"], /camera=\(\)/);
  assert.match(devHeaders["Permissions-Policy"], /geolocation=\(\)/);
  assert.match(devHeaders["Content-Security-Policy"], /frame-ancestors 'none'/);
  assert.match(devHeaders["Content-Security-Policy"], /http:\/\/localhost:8000/);
  assert.match(devHeaders["Content-Security-Policy"], /'unsafe-eval'/);
  assert.equal(devHeaders["Strict-Transport-Security"], undefined);

  // Production loopback HTTP should not emit HSTS
  const prodLocalHeaders = buildFrontendSecurityHeaders({
    isProduction: true,
    isHttps: false,
    isLoopback: true,
    apiOrigin: "https://api.opportunity.example",
  });
  assert.doesNotMatch(prodLocalHeaders["Content-Security-Policy"], /'unsafe-eval'/);
  assert.match(prodLocalHeaders["Content-Security-Policy"], /https:\/\/api\.opportunity\.example/);
  assert.equal(prodLocalHeaders["Strict-Transport-Security"], undefined);

  // Production HTTPS emits HSTS and nonce CSP without 'unsafe-inline' in script-src
  const prodHttpsHeaders = buildFrontendSecurityHeaders({
    isProduction: true,
    isHttps: true,
    isLoopback: false,
    apiOrigin: "https://api.opportunity.example",
    nonce: "testNonceValue123==",
  });
  assert.equal(
    prodHttpsHeaders["Strict-Transport-Security"],
    "max-age=31536000; includeSubDomains"
  );
  assert.doesNotMatch(prodHttpsHeaders["Content-Security-Policy"], /'unsafe-eval'/);

  // D6 / M-SEC-11: no bare https: wildcard and no 'unsafe-inline' in prod script-src.
  const prodCsp = prodHttpsHeaders["Content-Security-Policy"];
  assert.doesNotMatch(prodCsp, /connect-src[^;]*\shttps:(;|$)/);
  assert.doesNotMatch(prodCsp, /img-src[^;]*\shttps:(;|$)/);
  assert.match(prodCsp, /script-src 'self' 'nonce-testNonceValue123==' 'strict-dynamic'/);
  assert.doesNotMatch(prodCsp, /script-src[^;]*'unsafe-inline'/);
});

// ---------------------------------------------------------------------------
// 2. Route Policy & Role Access Decisions
// ---------------------------------------------------------------------------

test("routeSecurity enforces public routes, RBAC isolation, and password reset gate", () => {
  const { isPublicRoute, getAllowedRolesForPath, evaluateRouteAccess } = loadTsModule(
    "lib/routeSecurity.ts"
  );

  for (const pub of [
    "/",
    "/login",
    "/signup",
    "/forgot-password",
    "/reset-password",
    "/privacy",
    "/verify/CRED-123",
    "/_next/static/chunk.js",
    "/favicon.ico",
    "/api/auth/session",
  ]) {
    assert.equal(isPublicRoute(pub), true, `Expected public route: ${pub}`);
    assert.deepEqual(evaluateRouteAccess(pub, null), { action: "allow" });
  }

  for (const priv of [
    "/dashboard",
    "/curriculum",
    "/today",
    "/portfolio",
    "/admin",
    "/admin/colleges",
    "/admin/shortlists",
    "/college/dashboard",
    "/hr/dashboard",
    "/hr/pending",
  ]) {
    assert.equal(isPublicRoute(priv), false, `Expected protected route: ${priv}`);
    assert.deepEqual(evaluateRouteAccess(priv, null), {
      action: "redirect",
      destination: "/login",
      clearCookie: true,
    });
  }

  // Student blocked from admin/college/hr
  assert.equal(
    evaluateRouteAccess("/admin/colleges", { role: "student" }).destination,
    "/dashboard"
  );
  assert.equal(
    evaluateRouteAccess("/college/dashboard", { role: "student" }).destination,
    "/dashboard"
  );
  assert.equal(
    evaluateRouteAccess("/hr/dashboard", { role: "student" }).destination,
    "/dashboard"
  );
  assert.equal(evaluateRouteAccess("/dashboard", { role: "student" }).action, "allow");

  // College admin gets /college/* and /admin/shortlists, but NOT /admin/colleges
  assert.deepEqual(getAllowedRolesForPath("/admin/shortlists"), ["head_admin", "college_admin"]);
  assert.equal(
    evaluateRouteAccess("/admin/shortlists", { role: "college_admin" }).action,
    "allow"
  );
  assert.equal(
    evaluateRouteAccess("/college/dashboard", { role: "college_admin" }).action,
    "allow"
  );
  assert.equal(
    evaluateRouteAccess("/admin/colleges", { role: "college_admin" }).destination,
    "/college/dashboard"
  );

  // HR pending isolated from full HR dashboard
  assert.equal(
    evaluateRouteAccess("/hr/pending", { role: "hr_pending" }).action,
    "allow"
  );
  assert.equal(
    evaluateRouteAccess("/hr/dashboard", { role: "hr_pending" }).destination,
    "/hr/pending"
  );

  // Local assistant workspace: explicit allowlist, never inherited by HR roles
  assert.equal(isPublicRoute("/assistant"), false);
  assert.deepEqual(getAllowedRolesForPath("/assistant"), [
    "student",
    "college_admin",
    "head_admin",
  ]);
  for (const role of ["student", "college_admin", "head_admin"]) {
    assert.equal(
      evaluateRouteAccess("/assistant", { role }).action,
      "allow",
      `Expected ${role} to access /assistant`
    );
  }
  assert.equal(
    evaluateRouteAccess("/assistant", { role: "hr" }).destination,
    "/hr/dashboard"
  );
  assert.equal(
    evaluateRouteAccess("/assistant", { role: "hr_pending" }).destination,
    "/hr/pending"
  );

  // M-SEC-10: deny-by-default — HR roles no longer inherit student surfaces,
  // and unknown protected paths deny every role (redirect to role home).
  for (const p of ["/plan/1", "/profile", "/diagnostic/test", "/recruitment", "/projects/1", "/onboarding"]) {
    assert.equal(evaluateRouteAccess(p, { role: "hr" }).destination, "/hr/dashboard", `hr must be denied ${p}`);
    assert.equal(evaluateRouteAccess(p, { role: "hr_pending" }).destination, "/hr/pending", `hr_pending must be denied ${p}`);
    assert.equal(evaluateRouteAccess(p, { role: "student" }).action, "allow", `student must reach ${p}`);
  }
  assert.deepEqual(getAllowedRolesForPath("/definitely-not-a-route"), []);
  assert.equal(evaluateRouteAccess("/definitely-not-a-route", { role: "student" }).destination, "/dashboard");
  assert.equal(evaluateRouteAccess("/settings", { role: "hr" }).action, "allow");
  assert.equal(evaluateRouteAccess("/change-password", { role: "hr_pending" }).action, "allow");

  // must_change_password gate
  assert.equal(
    evaluateRouteAccess("/dashboard", { role: "student", must_change_password: true })
      .destination,
    "/change-password"
  );
  assert.equal(
    evaluateRouteAccess("/change-password", { role: "student", must_change_password: true })
      .action,
    "allow"
  );
});

// ---------------------------------------------------------------------------
// 3. Edge Middleware Runtime Behavior
// ---------------------------------------------------------------------------

test("middleware redirects unauthenticated users, clears invalid cookies, and enforces RBAC", async () => {
  const { SESSION_COOKIE_NAME } = loadTsModule("lib/routeSecurity.ts");
  const { middleware } = loadTsModule("middleware.ts");

  const origFetch = globalThis.fetch;
  try {
    // Public route skips /auth/me fetch and still gets security headers
    let fetchCalled = false;
    globalThis.fetch = async () => {
      fetchCalled = true;
      return { ok: false, status: 500 };
    };
    const pubRes = await middleware(makeMockRequest("http://localhost:3000/verify/cred-99"));
    assert.equal(fetchCalled, false);
    assert.equal(pubRes._kind, "next");
    assert.equal(pubRes.headers.get("X-Frame-Options"), "DENY");
    assert.equal(pubRes.headers.get("X-Content-Type-Options"), "nosniff");

    // Protected route without cookie -> redirect to /login?next=... with headers
    const noCookieRes = await middleware(makeMockRequest("http://localhost:3000/admin/colleges"));
    assert.equal(noCookieRes._kind, "redirect");
    assert.equal(
      noCookieRes.headers.get("location"),
      "http://localhost:3000/login?next=%2Fadmin%2Fcolleges"
    );
    assert.equal(noCookieRes.headers.get("X-Frame-Options"), "DENY");

    // Protected route with stale/revoked cookie -> redirect & clear cookie
    globalThis.fetch = async () => ({ ok: false, status: 401, json: async () => ({}) });
    const invalidCookieRes = await middleware(
      makeMockRequest("http://localhost:3000/dashboard", {
        cookies: { [SESSION_COOKIE_NAME]: "stale.jwt.token" },
      })
    );
    assert.equal(invalidCookieRes._kind, "redirect");
    assert.equal(
      invalidCookieRes.headers.get("location"),
      "http://localhost:3000/login?next=%2Fdashboard"
    );
    const cleared = invalidCookieRes.cookies.get(SESSION_COOKIE_NAME);
    assert.equal(cleared.value, "");
    assert.equal(cleared.options.maxAge, 0);

    // Valid college_admin session -> allowed on /admin/shortlists, redirected off /admin/colleges
    globalThis.fetch = async () => ({
      ok: true,
      status: 200,
      json: async () => ({ role: "college_admin", must_change_password: false }),
    });
    const shortlistOk = await middleware(
      makeMockRequest("http://localhost:3000/admin/shortlists", {
        cookies: { [SESSION_COOKIE_NAME]: "valid.college.jwt" },
      })
    );
    assert.equal(shortlistOk._kind, "next");
    assert.match(shortlistOk.headers.get("Content-Security-Policy"), /frame-ancestors 'none'/);

    const adminDenied = await middleware(
      makeMockRequest("http://localhost:3000/admin/colleges", {
        cookies: { [SESSION_COOKIE_NAME]: "valid.college.jwt" },
      })
    );
    assert.equal(adminDenied._kind, "redirect");
    assert.equal(
      adminDenied.headers.get("location"),
      "http://localhost:3000/college/dashboard"
    );
  } finally {
    globalThis.fetch = origFetch;
  }
});

// ---------------------------------------------------------------------------
// 4. Session Bridge Route (/api/auth/session) & next.config.mjs
// ---------------------------------------------------------------------------

test("/api/auth/session validates token via backend and sets HttpOnly SameSite=Strict cookie", async () => {
  const { SESSION_COOKIE_NAME } = loadTsModule("lib/routeSecurity.ts");
  const { POST, DELETE } = loadTsModule("app/api/auth/session/route.ts");

  const origFetch = globalThis.fetch;
  try {
    // Reject forged/unverified token when /auth/me fails
    globalThis.fetch = async () => ({ ok: false, status: 401 });
    const badRes = await POST(
      makeMockRequest("http://localhost:3000/api/auth/session", {
        jsonBody: { access_token: "forged-token" },
      })
    );
    assert.equal(badRes.status, 401);
    assert.equal(badRes.cookies.get(SESSION_COOKIE_NAME), undefined);

    // Accept verified token and set HttpOnly SameSite=Strict cookie
    globalThis.fetch = async () => ({
      ok: true,
      status: 200,
      json: async () => ({ id: 1, role: "student" }),
    });
    const okRes = await POST(
      makeMockRequest("http://localhost:3000/api/auth/session", {
        jsonBody: { access_token: "verified.jwt.value" },
      })
    );
    assert.equal(okRes.status, 200);
    const setCookie = okRes.cookies.get(SESSION_COOKIE_NAME);
    assert.equal(setCookie.value, "verified.jwt.value");
    assert.equal(setCookie.options.httpOnly, true);
    assert.equal(setCookie.options.sameSite, "strict");
    assert.equal(setCookie.options.path, "/");

    // DELETE expires the session cookie
    const delRes = await DELETE(
      makeMockRequest("http://localhost:3000/api/auth/session")
    );
    assert.equal(delRes.status, 200);
    const deletedCookie = delRes.cookies.get(SESSION_COOKIE_NAME);
    assert.equal(deletedCookie.value, "");
    assert.equal(deletedCookie.options.maxAge, 0);
  } finally {
    globalThis.fetch = origFetch;
  }
});

test("next.config.mjs disables X-Powered-By and configures global security headers", async () => {
  const configMod = await import(
    pathToFileURL(path.join(frontendDir, "next.config.mjs")).href
  );
  const nextConfig = configMod.default;
  assert.equal(nextConfig.poweredByHeader, false);
  assert.equal(nextConfig.skipMiddlewareUrlNormalize, true);
  assert.equal(typeof nextConfig.headers, "function");

  const headerRules = await nextConfig.headers();
  assert.ok(Array.isArray(headerRules) && headerRules.length > 0);
  const globalRule = headerRules.find((r) => r.source === "/(.*)");
  assert.ok(globalRule, "Expected /(.*) global header rule in next.config.mjs");

  const headerMap = Object.fromEntries(globalRule.headers.map((h) => [h.key, h.value]));
  assert.equal(headerMap["X-Content-Type-Options"], "nosniff");
  assert.equal(headerMap["X-Frame-Options"], "DENY");
  assert.equal(headerMap["Referrer-Policy"], "strict-origin-when-cross-origin");
  assert.match(headerMap["Permissions-Policy"], /camera=\(\)/);
  assert.match(headerMap["Content-Security-Policy"], /frame-ancestors 'none'/);
});

// ---------------------------------------------------------------------------
// 5. Corrective Patch Tests (Findings 1, 2, 3)
// ---------------------------------------------------------------------------

test("Finding 1: resolveTrustedRedirectOrigin & middleware preserve trusted origin and block host spoofing", async () => {
  const { resolveTrustedRedirectOrigin, sanitizeInternalRedirectPath, SESSION_COOKIE_NAME } =
    loadTsModule("lib/routeSecurity.ts");
  const { middleware } = loadTsModule("middleware.ts");

  // 127.0.0.1 vs localhost preserved on matching port without hopping
  assert.equal(
    resolveTrustedRedirectOrigin({
      requestUrl: "http://localhost:3013/admin",
      hostHeader: "127.0.0.1:3013",
    }),
    "http://127.0.0.1:3013"
  );
  assert.equal(
    resolveTrustedRedirectOrigin({
      requestUrl: "http://127.0.0.1:3013/admin",
      hostHeader: "localhost:3013",
    }),
    "http://localhost:3013"
  );

  // Untrusted Host / X-Forwarded-Host / port-hop / userinfo injection rejected
  for (const malicious of [
    { hostHeader: "evil.example" },
    { forwardedHostHeader: "evil.example" },
    { hostHeader: "localhost@evil.example" },
    { hostHeader: "localhost:9999" },
    { hostHeader: "localhost:3013", forwardedHostHeader: "127.0.0.1:3013" },
  ]) {
    assert.equal(
      resolveTrustedRedirectOrigin({
        requestUrl: "http://localhost:3013/admin",
        ...malicious,
      }),
      "http://localhost:3013",
      `Spoofed headers must not override origin: ${JSON.stringify(malicious)}`
    );
  }

  // Configured reverse-proxy HTTPS origin allowed when explicitly configured
  assert.equal(
    resolveTrustedRedirectOrigin({
      requestUrl: "http://localhost:3000/dashboard",
      hostHeader: "localhost:3000",
      forwardedHostHeader: "portal.example.edu",
      forwardedProtoHeader: "https",
      configuredOriginsEnv: ["https://portal.example.edu"],
    }),
    "https://portal.example.edu"
  );

  // Protocol downgrade blocked
  assert.equal(
    resolveTrustedRedirectOrigin({
      requestUrl: "https://portal.example.edu/dashboard",
      forwardedProtoHeader: "http",
    }),
    "https://portal.example.edu"
  );

  // Open-redirect / double-slash path neutralization
  assert.equal(sanitizeInternalRedirectPath("//evil.example/steal"), "/");
  assert.equal(sanitizeInternalRedirectPath("/\\evil.example"), "/");
  assert.equal(sanitizeInternalRedirectPath("https://evil.example"), "/");
  assert.equal(sanitizeInternalRedirectPath("/admin/colleges"), "/admin/colleges");

  // Full middleware execution: student hitting 127.0.0.1:3013/admin redirects cleanly to 127.0.0.1:3013/dashboard
  const origFetch = globalThis.fetch;
  try {
    globalThis.fetch = async () => ({
      ok: true,
      status: 200,
      json: async () => ({ role: "student", must_change_password: false }),
    });
    const resIp = await middleware(
      makeMockRequest("http://localhost:3013/admin", {
        headers: { host: "127.0.0.1:3013", "x-forwarded-host": "evil.example" },
        cookies: { [SESSION_COOKIE_NAME]: "valid.student.jwt" },
      })
    );
    assert.equal(resIp._kind, "redirect");
    assert.equal(resIp.headers.get("location"), "http://127.0.0.1:3013/dashboard");
  } finally {
    globalThis.fetch = origFetch;
  }
});

test("Finding 2: syncServerSession fails loudly, clears client session, and keeps zero tokens in web storage", async () => {
  const { syncServerSession, setToken, setUser, getToken, getUser, isAuthenticated } = loadTsModule("lib/auth.ts");

  const createMemoryStorage = () => {
    const store = new Map();
    return {
      getItem: (k) => (store.has(k) ? store.get(k) : null),
      setItem: (k, v) => store.set(k, String(v)),
      removeItem: (k) => store.delete(k),
    };
  };

  const origWindow = globalThis.window;
  const origSession = globalThis.sessionStorage;
  const origLocal = globalThis.localStorage;
  const origFetch = globalThis.fetch;

  globalThis.window = {};
  globalThis.sessionStorage = createMemoryStorage();
  globalThis.localStorage = createMemoryStorage();

  try {
    // Legacy storage tokens are purged immediately and never written back
    globalThis.sessionStorage.setItem("opportunity_ai_token", "legacy.session.jwt");
    globalThis.localStorage.setItem("opportunity_ai_token", "legacy.local.jwt");
    setToken("secret.jwt.do_not_leak");
    setUser({ id: 1, email: "qa@example.com", role: "student", full_name: "QA" });
    assert.equal(getToken(), null);
    assert.equal(globalThis.sessionStorage.getItem("opportunity_ai_token"), null);
    assert.equal(globalThis.localStorage.getItem("opportunity_ai_token"), null);
    assert.equal(globalThis.sessionStorage.getItem("opportunity_ai_user"), null);
    assert.equal(globalThis.localStorage.getItem("opportunity_ai_user"), null);

    // 1. HTTP 500 failure from /api/auth/session clears memory state and throws generic safe error
    const calls = [];
    globalThis.fetch = async (url, init) => {
      calls.push({ url, method: init?.method });
      if (init?.method === "POST") {
        return { ok: false, status: 500, json: async () => ({ detail: "internal stack trace" }) };
      }
      return { ok: true, status: 200, json: async () => ({ authenticated: false }) };
    };

    await assert.rejects(
      () => syncServerSession("secret.jwt.do_not_leak"),
      (err) => {
        assert.match(err.message, /Unable to establish a secure session/);
        assert.doesNotMatch(err.message, /secret\.jwt|internal stack/);
        return true;
      }
    );
    assert.equal(getToken(), null);
    assert.equal(getUser(), null);
    assert.equal(isAuthenticated(), false);
    assert.ok(calls.some((c) => c.method === "DELETE" && c.url === "/api/auth/session"));

    // 2. Non-authenticated 200 JSON payload fails & clears state
    setUser({ id: 1, email: "qa@example.com", role: "student", full_name: "QA" });
    globalThis.fetch = async () => ({
      ok: true,
      status: 200,
      json: async () => ({ authenticated: false }),
    });
    await assert.rejects(() => syncServerSession("secret.jwt.do_not_leak"));
    assert.equal(getUser(), null);
    assert.equal(isAuthenticated(), false);

    // 3. Network exception fails & clears state
    setUser({ id: 1, email: "qa@example.com", role: "student", full_name: "QA" });
    globalThis.fetch = async (url, init) => {
      if (init?.method === "POST") throw new Error("ECONNREFUSED 127.0.0.1:8000");
      return { ok: true, status: 200 };
    };
    await assert.rejects(
      () => syncServerSession("secret.jwt.do_not_leak"),
      (err) => {
        assert.doesNotMatch(err.message, /ECONNREFUSED/);
        return true;
      }
    );
    assert.equal(getUser(), null);
    assert.equal(isAuthenticated(), false);

    // 4. Valid 200 { authenticated: true, role: "student" } marks authenticated without storing raw token in browser
    globalThis.fetch = async () => ({
      ok: true,
      status: 200,
      json: async () => ({ authenticated: true, role: "student", user: { id: 1, role: "student" } }),
    });
    await syncServerSession("secret.jwt.valid");
    assert.equal(isAuthenticated(), true);
    assert.equal(getToken(), null);
    assert.equal(globalThis.sessionStorage.getItem("opportunity_ai_token"), null);
    assert.equal(globalThis.localStorage.getItem("opportunity_ai_token"), null);
  } finally {
    globalThis.window = origWindow;
    globalThis.sessionStorage = origSession;
    globalThis.localStorage = origLocal;
    globalThis.fetch = origFetch;
  }
});

test("Finding 3: cookie deletion matches creation attributes including Secure in production HTTPS", async () => {
  const { SESSION_COOKIE_NAME } = loadTsModule("lib/routeSecurity.ts");
  const { POST, DELETE } = loadTsModule("app/api/auth/session/route.ts");
  const { middleware } = loadTsModule("middleware.ts");

  const origEnv = process.env.NODE_ENV;
  const origFetch = globalThis.fetch;

  try {
    process.env.NODE_ENV = "production";

    // Production HTTPS creation & DELETE parity
    globalThis.fetch = async () => ({
      ok: true,
      status: 200,
      json: async () => ({ id: 1, role: "student", must_change_password: false }),
    });
    const postHttps = await POST(
      makeMockRequest("http://localhost:3000/api/auth/session", {
        headers: { "x-forwarded-proto": "https" },
        jsonBody: { access_token: "prod.jwt.token" },
      })
    );
    const createdCookie = postHttps.cookies.get(SESSION_COOKIE_NAME);
    assert.equal(createdCookie.options.httpOnly, true);
    assert.equal(createdCookie.options.sameSite, "strict");
    assert.equal(createdCookie.options.path, "/");
    assert.equal(createdCookie.options.secure, true);

    const delHttps = await DELETE(
      makeMockRequest("http://localhost:3000/api/auth/session", {
        headers: { "x-forwarded-proto": "https" },
      })
    );
    const deletedCookie = delHttps.cookies.get(SESSION_COOKIE_NAME);
    assert.equal(deletedCookie.value, "");
    assert.equal(deletedCookie.options.maxAge, 0);
    assert.equal(deletedCookie.options.httpOnly, true);
    assert.equal(deletedCookie.options.sameSite, "strict");
    assert.equal(deletedCookie.options.path, "/");
    assert.equal(deletedCookie.options.secure, true);

    // Middleware cookie deletion on HTTPS also preserves secure: true
    globalThis.fetch = async () => ({ ok: false, status: 401 });
    const mwDelHttps = await middleware(
      makeMockRequest("http://localhost:3000/dashboard", {
        headers: { "x-forwarded-proto": "https" },
        cookies: { [SESSION_COOKIE_NAME]: "expired.prod.jwt" },
      })
    );
    const mwCleared = mwDelHttps.cookies.get(SESSION_COOKIE_NAME);
    assert.equal(mwCleared.value, "");
    assert.equal(mwCleared.options.maxAge, 0);
    assert.equal(mwCleared.options.httpOnly, true);
    assert.equal(mwCleared.options.sameSite, "strict");
    assert.equal(mwCleared.options.path, "/");
    assert.equal(mwCleared.options.secure, true);

    // Development HTTP deletion keeps secure: false
    process.env.NODE_ENV = "development";
    const delHttp = await DELETE(makeMockRequest("http://localhost:3000/api/auth/session"));
    const devCleared = delHttp.cookies.get(SESSION_COOKIE_NAME);
    assert.equal(devCleared.options.secure, false);
    assert.equal(devCleared.options.httpOnly, true);
    assert.equal(devCleared.options.sameSite, "strict");
    assert.equal(devCleared.options.path, "/");
  } finally {
    process.env.NODE_ENV = origEnv;
    globalThis.fetch = origFetch;
  }
});

test("D5: /api/auth/session rotates HttpOnly refresh cookie and revokes family on logout", async () => {
  const { REFRESH_COOKIE_NAME, SESSION_COOKIE_NAME } = loadTsModule("lib/routeSecurity.ts");
  const { POST, PUT, DELETE } = loadTsModule("app/api/auth/session/route.ts");

  const origFetch = globalThis.fetch;
  try {
    // Bootstrap with access + refresh token
    globalThis.fetch = async () => ({
      ok: true,
      status: 200,
      json: async () => ({ id: 1, role: "student", must_change_password: false }),
    });
    const postRes = await POST(
      makeMockRequest("http://localhost:3000/api/auth/session", {
        jsonBody: { access_token: "acc.1", refresh_token: "ref.1", expires_in: 900 },
      })
    );
    assert.equal(postRes.status, 200);
    const refCookie = postRes.cookies.get(REFRESH_COOKIE_NAME);
    assert.equal(refCookie.value, "ref.1");
    assert.equal(refCookie.options.httpOnly, true);
    assert.equal(refCookie.options.sameSite, "strict");
    assert.equal(refCookie.options.path, "/");

    // PUT without x-session-refresh header is rejected (CSRF guard)
    const missingHdr = await PUT(
      makeMockRequest("http://localhost:3000/api/auth/session", {
        headers: { "x-session-refresh": "" },
        cookies: { [REFRESH_COOKIE_NAME]: "ref.1" },
      })
    );
    assert.equal(missingHdr.status, 403);

    // PUT rotates refresh token via backend /auth/refresh without exposing raw tokens to browser JS
    globalThis.fetch = async (url, init) => {
      if (String(url).endsWith("/auth/refresh")) {
        assert.deepEqual(JSON.parse(init.body), { refresh_token: "ref.1" });
        return {
          ok: true,
          status: 200,
          json: async () => ({
            access_token: "acc.2",
            refresh_token: "ref.2",
            role: "student",
            must_change_password: false,
            expires_in: 900,
          }),
        };
      }
      return {
        ok: true,
        status: 200,
        json: async () => ({ id: 1, role: "student", must_change_password: false }),
      };
    };
    const putOk = await PUT(
      makeMockRequest("http://localhost:3000/api/auth/session", {
        headers: { "x-session-refresh": "1" },
        cookies: { [REFRESH_COOKIE_NAME]: "ref.1" },
      })
    );
    assert.equal(putOk.status, 200);
    assert.equal(putOk.body.authenticated, true);
    assert.equal(putOk.body.access_token, undefined);
    assert.equal(putOk.body.refresh_token, undefined);
    assert.equal(putOk.cookies.get(SESSION_COOKIE_NAME).value, "acc.2");
    assert.equal(putOk.cookies.get(REFRESH_COOKIE_NAME).value, "ref.2");

    // PUT on replay/revoked token clears both cookies
    globalThis.fetch = async () => ({ ok: false, status: 401 });
    const putFail = await PUT(
      makeMockRequest("http://localhost:3000/api/auth/session", {
        headers: { "x-session-refresh": "1" },
        cookies: { [REFRESH_COOKIE_NAME]: "ref.1" },
      })
    );
    assert.equal(putFail.status, 401);
    assert.equal(putFail.cookies.get(SESSION_COOKIE_NAME).value, "");
    assert.equal(putFail.cookies.get(REFRESH_COOKIE_NAME).value, "");

    // DELETE forwards HttpOnly refresh token to backend /auth/logout and clears both cookies
    const logoutCalls = [];
    globalThis.fetch = async (url, init) => {
      logoutCalls.push({ url: String(url), body: JSON.parse(init.body), auth: init.headers.Authorization });
      return { ok: true, status: 200, json: async () => ({ status: "ok" }) };
    };
    const delRes = await DELETE(
      makeMockRequest("http://localhost:3000/api/auth/session", {
        headers: { authorization: "Bearer acc.2" },
        cookies: { [REFRESH_COOKIE_NAME]: "ref.2" },
        jsonBody: { all_sessions: false },
      })
    );
    assert.equal(delRes.status, 200);
    assert.equal(logoutCalls.length, 1);
    assert.match(logoutCalls[0].url, /\/auth\/logout$/);
    assert.deepEqual(logoutCalls[0].body, { refresh_token: "ref.2", all_sessions: false });
    assert.equal(delRes.cookies.get(REFRESH_COOKIE_NAME).value, "");
    assert.equal(delRes.cookies.get(REFRESH_COOKIE_NAME).options.maxAge, 0);
  } finally {
    globalThis.fetch = origFetch;
  }
});

test("D6: middleware issues per-request CSP nonces in production without unsafe-inline script-src", async () => {
  const { middleware } = loadTsModule("middleware.ts");
  const origEnv = process.env.NODE_ENV;
  try {
    process.env.NODE_ENV = "production";
    const r1 = await middleware(makeMockRequest("http://localhost:3000/login"));
    const r2 = await middleware(makeMockRequest("http://localhost:3000/login"));
    const csp1 = r1.headers.get("Content-Security-Policy");
    const csp2 = r2.headers.get("Content-Security-Policy");
    assert.match(csp1, /script-src 'self' 'nonce-[A-Za-z0-9+/=]+' 'strict-dynamic'/);
    assert.doesNotMatch(csp1, /script-src[^;]*'unsafe-inline'/);
    assert.notEqual(csp1, csp2, "Each request must receive a distinct cryptographic CSP nonce");
  } finally {
    process.env.NODE_ENV = origEnv;
  }
});

test("D5 BFF Proxy (/api/backend): strips raw tokens, enforces CSRF, attaches HttpOnly cookies, and silent-refreshes", async () => {
  const { REFRESH_COOKIE_NAME, SESSION_COOKIE_NAME } = loadTsModule("lib/routeSecurity.ts");
  const { GET, POST } = loadTsModule("app/api/backend/[...path]/route.ts");

  const makeProxyReq = (urlStr, { method = "GET", cookies = {}, headers = {}, body = null } = {}) => {
    const req = makeMockRequest(urlStr, { cookies, headers });
    req.method = method;
    const u = new URL(urlStr);
    req.nextUrl.search = u.search;
    req.arrayBuffer = async () => {
      if (!body) return new ArrayBuffer(0);
      return new TextEncoder().encode(typeof body === "string" ? body : JSON.stringify(body)).buffer;
    };
    return req;
  };

  const origFetch = globalThis.fetch;
  try {
    // 1. State-changing request missing x-requested-with CSRF header or cross-origin is rejected with 403
    const noCsrf = await POST(
      makeProxyReq("http://localhost:3000/api/backend/plans", {
        method: "POST",
        headers: { origin: "http://localhost:3000" },
        body: { target_role: "Java" },
      }),
      { params: Promise.resolve({ path: ["plans"] }) }
    );
    assert.equal(noCsrf.status, 403);

    const crossOrigin = await POST(
      makeProxyReq("http://localhost:3000/api/backend/plans", {
        method: "POST",
        headers: { origin: "https://evil.example", "x-requested-with": "opportunityai-bff" },
        body: { target_role: "Java" },
      }),
      { params: Promise.resolve({ path: ["plans"] }) }
    );
    assert.equal(crossOrigin.status, 403);

    // 2. POST /api/backend/auth/login sets HttpOnly cookies and strips raw tokens from JSON response
    globalThis.fetch = async () => ({
      ok: true,
      status: 200,
      headers: new Headers({ "content-type": "application/json" }),
      json: async () => ({
        access_token: "secret.acc.1",
        refresh_token: "secret.ref.1",
        role: "student",
        must_change_password: false,
        college_id: 1,
        expires_in: 900,
      }),
    });
    const loginRes = await POST(
      makeProxyReq("http://localhost:3000/api/backend/auth/login", {
        method: "POST",
        headers: { origin: "http://localhost:3000", "x-requested-with": "opportunityai-bff" },
        body: { email: "s@example.com", password: "StrongPassword1!" },
      }),
      { params: Promise.resolve({ path: ["auth", "login"] }) }
    );
    assert.equal(loginRes.status, 200);
    assert.equal(loginRes.body.authenticated, true);
    assert.equal(loginRes.body.access_token, undefined);
    assert.equal(loginRes.body.refresh_token, undefined);
    assert.equal(loginRes.cookies.get(SESSION_COOKIE_NAME).value, "secret.acc.1");
    assert.equal(loginRes.cookies.get(REFRESH_COOKIE_NAME).value, "secret.ref.1");

    // 3. Expired access cookie silently refreshes server-side via HttpOnly refresh cookie and retries once
    let callNum = 0;
    globalThis.fetch = async (url, init) => {
      callNum += 1;
      if (callNum === 1) {
        assert.match(String(url), /\/plans$/);
        assert.equal(init.headers.get("authorization"), "Bearer expired.acc");
        return {
          ok: false,
          status: 401,
          headers: new Headers({ "content-type": "application/json" }),
          arrayBuffer: async () => new TextEncoder().encode('{"detail":"Expired"}').buffer,
        };
      }
      if (callNum === 2) {
        assert.match(String(url), /\/auth\/refresh$/);
        return {
          ok: true,
          status: 200,
          headers: new Headers({ "content-type": "application/json" }),
          json: async () => ({
            access_token: "fresh.acc.2",
            refresh_token: "fresh.ref.2",
            role: "student",
            must_change_password: false,
            expires_in: 900,
          }),
        };
      }
      assert.match(String(url), /\/plans$/);
      assert.equal(init.headers.get("authorization"), "Bearer fresh.acc.2");
      return {
        ok: true,
        status: 200,
        headers: new Headers({ "content-type": "application/json" }),
        arrayBuffer: async () => new TextEncoder().encode('[{"id":1}]').buffer,
      };
    };
    const proxyRes = await GET(
      makeProxyReq("http://localhost:3000/api/backend/plans", {
        method: "GET",
        cookies: {
          [SESSION_COOKIE_NAME]: "expired.acc",
          [REFRESH_COOKIE_NAME]: "secret.ref.1",
        },
      }),
      { params: Promise.resolve({ path: ["plans"] }) }
    );
    assert.equal(proxyRes.status, 200);
    assert.equal(proxyRes.cookies.get(SESSION_COOKIE_NAME).value, "fresh.acc.2");
    assert.equal(proxyRes.cookies.get(REFRESH_COOKIE_NAME).value, "fresh.ref.2");

    // 4. POST /api/backend/auth/signup forwards 201 when upstream succeeds and returns clean 502 JSON when upstream is unreachable
    globalThis.fetch = async () => {
      throw new Error("connect ECONNREFUSED");
    };
    const downRes = await POST(
      makeProxyReq("http://localhost:3000/api/backend/auth/signup", {
        method: "POST",
        headers: { origin: "http://localhost:3000", "x-requested-with": "opportunityai-bff" },
        body: { email: "new@example.com", password: "StrongPassword123!" },
      }),
      { params: Promise.resolve({ path: ["auth", "signup"] }) }
    );
    assert.equal(downRes.status, 502);

    globalThis.fetch = async (url) => {
      assert.match(String(url), /\/auth\/signup$/);
      return {
        ok: true,
        status: 201,
        headers: new Headers({ "content-type": "application/json" }),
        arrayBuffer: async () =>
          new TextEncoder().encode('{"id":10,"admission_status":"PENDING_APPROVAL"}').buffer,
      };
    };
    const okSignup = await POST(
      makeProxyReq("http://localhost:3000/api/backend/auth/signup", {
        method: "POST",
        headers: { origin: "http://localhost:3000", "x-requested-with": "opportunityai-bff" },
        body: { email: "new@example.com", password: "StrongPassword123!" },
      }),
      { params: Promise.resolve({ path: ["auth", "signup"] }) }
    );
    assert.equal(okSignup.status, 201);
  } finally {
    globalThis.fetch = origFetch;
  }
});

test("middleware.ts strips forged x-bff-session-token and refreshes expired session cookies", async () => {
  const { middleware } = loadTsModule("middleware.ts");
  const routeSecurity = loadTsModule("lib/routeSecurity.ts");
  const { SESSION_COOKIE_NAME, REFRESH_COOKIE_NAME } = routeSecurity;

  const makeMwReq = (urlStr, { cookies = {}, headers = {} } = {}) => {
    const u = new URL(urlStr);
    return {
      nextUrl: {
        pathname: u.pathname,
        protocol: u.protocol,
        hostname: u.hostname,
      },
      url: urlStr,
      headers: new Headers(headers),
      cookies: {
        get(name) {
          return cookies[name] ? { name, value: cookies[name] } : undefined;
        },
      },
    };
  };

  const origFetch = globalThis.fetch;
  try {
    // 1. Public route strips forged x-bff-session-token before SSR sees it
    const pubRes = await middleware(
      makeMwReq("http://localhost:3000/forgot-password", {
        headers: { "x-bff-session-token": "forged.jwt" },
      })
    );
    assert.equal(pubRes._kind, "next");
    assert.equal(pubRes._requestHeaders.get("x-bff-session-token"), null);

    // 2. Protected route with expired access cookie + valid refresh cookie silently refreshes
    let step = 0;
    globalThis.fetch = async (url, init) => {
      step += 1;
      if (step === 1) {
        assert.match(String(url), /\/auth\/me$/);
        assert.equal(init.headers.Authorization, "Bearer expired.acc");
        return { ok: false, status: 401, json: async () => ({ detail: "Expired" }) };
      }
      if (step === 2) {
        assert.match(String(url), /\/auth\/refresh$/);
        return {
          ok: true,
          status: 200,
          json: async () => ({
            access_token: "mw.fresh.acc",
            refresh_token: "mw.fresh.ref",
            role: "student",
            must_change_password: false,
            expires_in: 900,
          }),
        };
      }
      assert.match(String(url), /\/auth\/me$/);
      assert.equal(init.headers.Authorization, "Bearer mw.fresh.acc");
      return {
        ok: true,
        status: 200,
        json: async () => ({ role: "student", must_change_password: false }),
      };
    };

    const res = await middleware(
      makeMwReq("http://localhost:3000/dashboard", {
        cookies: {
          [SESSION_COOKIE_NAME]: "expired.acc",
          [REFRESH_COOKIE_NAME]: "valid.ref",
        },
        headers: { "x-bff-session-token": "forged.jwt" },
      })
    );
    assert.equal(res._kind, "next");
    assert.equal(res.cookies.get(SESSION_COOKIE_NAME).value, "mw.fresh.acc");
    assert.equal(res.cookies.get(REFRESH_COOKIE_NAME).value, "mw.fresh.ref");
    assert.equal(res._requestHeaders.get("x-bff-session-token"), "mw.fresh.acc");
  } finally {
    globalThis.fetch = origFetch;
  }
});

test("routeSecurity enforces admission_status gating to /pending-approval for unapproved students", () => {
  const { evaluateRouteAccess, getMiddlewareHomeRoute } = loadTsModule("lib/routeSecurity.ts");

  for (const blockedStatus of ["PENDING_APPROVAL", "REJECTED", "SUSPENDED"]) {
    assert.equal(getMiddlewareHomeRoute("student", blockedStatus), "/pending-approval");
    for (const protectedPath of ["/dashboard", "/onboarding", "/diagnostic", "/my-learning", "/curriculum", "/projects", "/plans"]) {
      const dec = evaluateRouteAccess(protectedPath, {
        role: "student",
        must_change_password: false,
        admission_status: blockedStatus,
      });
      assert.equal(dec.action, "redirect");
      assert.equal(dec.destination, "/pending-approval");
    }
    const allowedStatusPage = evaluateRouteAccess("/pending-approval", {
      role: "student",
      must_change_password: false,
      admission_status: blockedStatus,
    });
    assert.equal(allowedStatusPage.action, "allow");
  }

  // Approved students can access student workspace freely
  assert.equal(
    evaluateRouteAccess("/onboarding", {
      role: "student",
      must_change_password: false,
      admission_status: "APPROVED",
    }).action,
    "allow"
  );
  // College admin cannot view /admin
  assert.equal(
    evaluateRouteAccess("/admin", {
      role: "college_admin",
      must_change_password: false,
    }).action,
    "redirect"
  );
});

test("hasSameOrigin allows localhost browser origin on 127.0.0.1-bound server and rejects spoofed or cross-port origins", async () => {
  const { hasSameOrigin } = loadTsModule("lib/bffServer.ts");
  const { POST: proxyPost } = loadTsModule("app/api/backend/[...path]/route.ts");
  const { POST: sessionPost } = loadTsModule("app/api/auth/session/route.ts");

  const makeReq = (urlStr, { headers = {}, jsonBody = null } = {}) => {
    const req = makeMockRequest(urlStr, { headers, jsonBody });
    if (!("origin" in headers)) {
      req.headers.delete("origin");
    }
    req.method = "POST";
    req.arrayBuffer = async () =>
      jsonBody ? new TextEncoder().encode(JSON.stringify(jsonBody)).buffer : new ArrayBuffer(0);
    return req;
  };

  // Browser opens http://localhost:3000 when server binds 127.0.0.1:3000
  assert.equal(
    hasSameOrigin(
      makeReq("http://127.0.0.1:3000/api/backend/auth/login", {
        headers: { host: "localhost:3000", origin: "http://localhost:3000" },
      })
    ),
    true
  );

  // Browser opens http://127.0.0.1:3000 when server binds localhost:3000
  assert.equal(
    hasSameOrigin(
      makeReq("http://localhost:3000/api/backend/auth/login", {
        headers: { host: "127.0.0.1:3000", origin: "http://127.0.0.1:3000" },
      })
    ),
    true
  );

  // Rejects mismatched loopback host, cross-port (Pilot 3001), spoofed Host, and missing Origin
  for (const hdrs of [
    { host: "localhost:3000", origin: "http://127.0.0.1:3000" },
    { host: "localhost:3000", origin: "http://localhost:3001" },
    { host: "evil.example", origin: "https://evil.example" },
    { host: "localhost:3000" },
    { host: "localhost:3000", origin: "https://localhost:3000" },
  ]) {
    assert.equal(
      hasSameOrigin(makeReq("http://127.0.0.1:3000/api/backend/auth/login", { headers: hdrs })),
      false,
      `Must reject untrusted origin/host pair: ${JSON.stringify(hdrs)}`
    );
  }

  const origFetch = globalThis.fetch;
  try {
    globalThis.fetch = async (url) => {
      if (String(url).endsWith("/auth/login")) {
        return {
          ok: true,
          status: 200,
          headers: new Headers({ "content-type": "application/json" }),
          json: async () => ({
            access_token: "acc.localhost.1",
            refresh_token: "ref.localhost.1",
            role: "head_admin",
            must_change_password: false,
            expires_in: 900,
          }),
        };
      }
      return {
        ok: true,
        status: 200,
        headers: new Headers({ "content-type": "application/json" }),
        json: async () => ({ id: 5, role: "head_admin", must_change_password: false }),
      };
    };

    const loginRes = await proxyPost(
      makeReq("http://127.0.0.1:3000/api/backend/auth/login", {
        headers: {
          host: "localhost:3000",
          origin: "http://localhost:3000",
          "x-requested-with": "opportunityai-bff",
        },
        jsonBody: { email: "admin@opportunityai.com", password: "ValidPassword123!" },
      }),
      { params: Promise.resolve({ path: ["auth", "login"] }) }
    );
    assert.equal(loginRes.status, 200);
    assert.equal(loginRes.body.authenticated, true);

    const sessionRes = await sessionPost(
      makeReq("http://127.0.0.1:3000/api/auth/session", {
        headers: {
          host: "localhost:3000",
          origin: "http://localhost:3000",
          "x-session-bootstrap": "1",
        },
        jsonBody: { access_token: "acc.localhost.1" },
      })
    );
    assert.equal(sessionRes.status, 200);
  } finally {
    globalThis.fetch = origFetch;
  }
});
