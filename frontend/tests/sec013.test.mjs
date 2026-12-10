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
    constructor({ status = 200, body = null, headers = {}, cookies = {} } = {}) {
      this.status = status;
      this.body = body;
      this.headers = new Headers(headers);
      this.cookies = new MockCookies(cookies);
      this._kind = "response";
    }
    static next() {
      const res = new MockNextResponse({ status: 200 });
      res._kind = "next";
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

  // Production HTTPS emits HSTS
  const prodHttpsHeaders = buildFrontendSecurityHeaders({
    isProduction: true,
    isHttps: true,
    isLoopback: false,
    apiOrigin: "https://api.opportunity.example",
  });
  assert.equal(
    prodHttpsHeaders["Strict-Transport-Security"],
    "max-age=31536000; includeSubDomains"
  );
  assert.doesNotMatch(prodHttpsHeaders["Content-Security-Policy"], /'unsafe-eval'/);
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

test("/api/auth/session validates token via backend and sets HttpOnly SameSite=Lax cookie", async () => {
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

    // Accept verified token and set HttpOnly SameSite=Lax cookie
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
    assert.equal(setCookie.options.sameSite, "lax");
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

test("Finding 2: syncServerSession fails loudly, clears client session, and propagates safe errors", async () => {
  const { syncServerSession, setToken, setUser, getToken, getUser } = loadTsModule("lib/auth.ts");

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
    // 1. HTTP 500 failure from /api/auth/session clears storage and throws generic safe error
    setToken("secret.jwt.do_not_leak");
    setUser({ id: 1, email: "qa@example.com", role: "student", full_name: "QA" });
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
    assert.ok(calls.some((c) => c.method === "DELETE" && c.url === "/api/auth/session"));

    // 2. Non-authenticated 200 JSON payload fails & clears storage
    setToken("secret.jwt.do_not_leak");
    globalThis.fetch = async () => ({
      ok: true,
      status: 200,
      json: async () => ({ authenticated: false }),
    });
    await assert.rejects(() => syncServerSession("secret.jwt.do_not_leak"));
    assert.equal(getToken(), null);

    // 3. Network exception fails & clears storage
    setToken("secret.jwt.do_not_leak");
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
    assert.equal(getToken(), null);

    // 4. Valid 200 { authenticated: true, role: "student" } succeeds cleanly
    setToken("secret.jwt.valid");
    globalThis.fetch = async () => ({
      ok: true,
      status: 200,
      json: async () => ({ authenticated: true, role: "student" }),
    });
    await syncServerSession("secret.jwt.valid");
    assert.equal(getToken(), "secret.jwt.valid");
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
    assert.equal(createdCookie.options.sameSite, "lax");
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
    assert.equal(deletedCookie.options.sameSite, "lax");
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
    assert.equal(mwCleared.options.sameSite, "lax");
    assert.equal(mwCleared.options.path, "/");
    assert.equal(mwCleared.options.secure, true);

    // Development HTTP deletion keeps secure: false
    process.env.NODE_ENV = "development";
    const delHttp = await DELETE(makeMockRequest("http://localhost:3000/api/auth/session"));
    const devCleared = delHttp.cookies.get(SESSION_COOKIE_NAME);
    assert.equal(devCleared.options.secure, false);
    assert.equal(devCleared.options.httpOnly, true);
    assert.equal(devCleared.options.sameSite, "lax");
    assert.equal(devCleared.options.path, "/");
  } finally {
    process.env.NODE_ENV = origEnv;
    globalThis.fetch = origFetch;
  }
});
