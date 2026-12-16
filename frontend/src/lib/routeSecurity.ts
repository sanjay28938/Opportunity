/**
 * Shared security headers and server-side route authorization policy (SEC-013).
 * Consumed by Next.js Edge middleware and verified in SEC-013 security tests.
 */

export const SESSION_COOKIE_NAME = "opportunity_ai_session";
export const REFRESH_COOKIE_NAME = "opportunity_ai_refresh";

const PERMISSIONS_POLICY =
  "camera=(), microphone=(), geolocation=(), payment=(), usb=(), interest-cohort=()";

const ROLE_HOME_ROUTES: Record<string, string> = {
  head_admin: "/admin",
  college_admin: "/college/dashboard",
  hr: "/hr/dashboard",
  hr_pending: "/hr/pending",
  student: "/dashboard",
};

export interface SecurityHeaderOptions {
  isProduction: boolean;
  isHttps: boolean;
  isLoopback: boolean;
  apiOrigin?: string;
  nonce?: string;
}

export function buildFrontendSecurityHeaders(
  options: SecurityHeaderOptions
): Record<string, string> {
  const { isProduction, isHttps, isLoopback, apiOrigin, nonce } = options;

  // SECURITY REMEDIATION (D6 / M-SEC-11): per-request nonce CSP in production
  // with zero 'unsafe-inline' and zero 'unsafe-eval' in script-src.
  const scriptSrc = isProduction
    ? nonce
      ? `'self' 'nonce-${nonce}' 'strict-dynamic'`
      : "'self'"
    : nonce
      ? `'self' 'nonce-${nonce}' 'unsafe-inline' 'unsafe-eval'`
      : "'self' 'unsafe-inline' 'unsafe-eval'";

  const connectOrigins = new Set<string>(["'self'"]);
  if (apiOrigin && /^https?:\/\/[^/\s]+$/i.test(apiOrigin)) {
    connectOrigins.add(apiOrigin);
  }
  if (!isProduction) {
    connectOrigins.add("http://localhost:8000");
    connectOrigins.add("http://127.0.0.1:8000");
    connectOrigins.add("ws://localhost:3000");
    connectOrigins.add("ws://127.0.0.1:3000");
  }
  // SECURITY REMEDIATION (M-SEC-11, partial): production connect-src is
  // 'self' + the configured API origin only — no bare https: wildcard.
  // Nonce-based script-src remains an architecture decision (Batch C ADR).

  const csp = [
    "default-src 'self'",
    `script-src ${scriptSrc}`,
    "style-src 'self' 'unsafe-inline'",
    "img-src 'self' data: blob:",
    "font-src 'self' data:",
    `connect-src ${Array.from(connectOrigins).join(" ")}`,
    "frame-ancestors 'none'",
    "base-uri 'self'",
    "form-action 'self'",
    "object-src 'none'",
  ].join("; ");

  const headers: Record<string, string> = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "strict-origin-when-cross-origin",
    "Permissions-Policy": PERMISSIONS_POLICY,
    "Content-Security-Policy": csp,
  };

  if (isProduction && (isHttps || !isLoopback)) {
    headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains";
  }

  return headers;
}

export function isPublicRoute(pathname: string): boolean {
  if (
    pathname === "/" ||
    pathname === "/login" ||
    pathname === "/signup" ||
    pathname === "/forgot-password" ||
    pathname === "/reset-password" ||
    pathname === "/privacy" ||
    pathname === "/verify" ||
    pathname === "/favicon.ico" ||
    pathname === "/robots.txt" ||
    pathname === "/sitemap.xml"
  ) {
    return true;
  }
  if (
    pathname.startsWith("/verify/") ||
    pathname.startsWith("/_next/") ||
    pathname.startsWith("/api/auth/session") ||
    pathname.startsWith("/api/backend/")
  ) {
    return true;
  }
  return false;
}

export function getAllowedRolesForPath(pathname: string): readonly string[] | null {
  if (
    pathname === "/assistant" ||
    pathname.startsWith("/assistant/") ||
    pathname === "/agents" ||
    pathname.startsWith("/agents/")
  ) {
    return ["student", "college_admin", "head_admin"];
  }
  if (pathname === "/admin/shortlists" || pathname.startsWith("/admin/shortlists/")) {
    return ["head_admin", "college_admin"];
  }
  if (pathname === "/admin" || pathname.startsWith("/admin/")) {
    return ["head_admin"];
  }
  if (pathname === "/college" || pathname.startsWith("/college/")) {
    return ["college_admin", "head_admin"];
  }
  if (pathname === "/hr/pending" || pathname.startsWith("/hr/pending/")) {
    return ["hr_pending", "hr", "head_admin"];
  }
  if (pathname === "/hr" || pathname.startsWith("/hr/")) {
    return ["hr", "head_admin"];
  }
  if (pathname === "/dashboard" || pathname.startsWith("/dashboard/")) {
    return ["student"];
  }
  if (
    pathname === "/my-learning" ||
    pathname.startsWith("/my-learning/") ||
    pathname === "/curriculum" ||
    pathname.startsWith("/curriculum/") ||
    pathname === "/today" ||
    pathname.startsWith("/today/") ||
    pathname === "/portfolio" ||
    pathname.startsWith("/portfolio/")
  ) {
    return ["student", "head_admin"];
  }
  // SECURITY REMEDIATION (M-SEC-10): deny-by-default route table. Every
  // protected surface now has an explicit role list; HR roles no longer
  // inherit student surfaces, and unknown protected paths deny all roles
  // (evaluateRouteAccess redirects to the role home) instead of allowing
  // any verified role. Backend RBAC remains authoritative.
  if (
    pathname === "/plan" || pathname.startsWith("/plan/") ||
    pathname === "/profile" || pathname.startsWith("/profile/") ||
    pathname === "/diagnostic" || pathname.startsWith("/diagnostic/") ||
    pathname === "/recruitment" || pathname.startsWith("/recruitment/") ||
    pathname === "/projects" || pathname.startsWith("/projects/")
  ) {
    return ["student", "head_admin"];
  }
  if (pathname === "/onboarding" || pathname.startsWith("/onboarding/")) {
    return ["student"];
  }
  if (
    pathname === "/ideas" || pathname.startsWith("/ideas/") ||
    pathname === "/community" || pathname.startsWith("/community/")
  ) {
    return ["student", "college_admin", "head_admin"];
  }
  if (
    pathname === "/settings" || pathname.startsWith("/settings/") ||
    pathname === "/change-password" || pathname.startsWith("/change-password/")
  ) {
    return ["student", "college_admin", "head_admin", "hr", "hr_pending"];
  }
  if (pathname === "/pending-approval" || pathname.startsWith("/pending-approval/")) {
    return ["student"];
  }
  return [];
}

export function getMiddlewareHomeRoute(role?: string | null, admissionStatus?: string | null): string {
  if (!role) return "/dashboard";
  if (role === "student" && admissionStatus && admissionStatus !== "APPROVED") {
    return "/pending-approval";
  }
  return ROLE_HOME_ROUTES[role] || "/dashboard";
}

export interface VerifiedSessionUser {
  role: string;
  must_change_password?: boolean;
  admission_status?: string;
}

export interface RouteAccessDecision {
  action: "allow" | "redirect";
  destination?: string;
  clearCookie?: boolean;
}

const LOOPBACK_HOSTS = new Set(["localhost", "127.0.0.1", "::1", "[::1]"]);
const STRICT_AUTHORITY_RE = /^(\[[0-9a-fA-F:]+\]|[a-zA-Z0-9.-]+)(?::(\d{1,5}))?$/;

function isLoopbackHostname(hostname: string): boolean {
  return LOOPBACK_HOSTS.has(hostname.toLowerCase());
}

function parseStrictAuthority(
  rawValue: string | null | undefined,
  defaultProtocol: "http:" | "https:"
): { host: string; hostname: string; effectivePort: string } | null {
  if (!rawValue) return null;
  const trimmed = rawValue.trim();
  if (!trimmed || trimmed.includes(",")) return null;
  const match = STRICT_AUTHORITY_RE.exec(trimmed);
  if (!match) return null;

  const hostname = match[1].toLowerCase();
  if (
    !hostname.startsWith("[") &&
    (hostname.startsWith(".") || hostname.endsWith(".") || hostname.includes(".."))
  ) {
    return null;
  }

  const explicitPort = match[2];
  if (explicitPort) {
    const portNum = Number(explicitPort);
    if (!Number.isInteger(portNum) || portNum < 1 || portNum > 65535) {
      return null;
    }
  }

  const effectivePort = explicitPort || (defaultProtocol === "https:" ? "443" : "80");
  const normalizedHost = explicitPort ? `${hostname}:${explicitPort}` : hostname;
  return { host: normalizedHost, hostname, effectivePort };
}

function parseConfiguredTrustedHosts(rawEnvValues: Array<string | undefined>): Set<string> {
  const hosts = new Set<string>();
  for (const raw of rawEnvValues) {
    if (!raw) continue;
    for (const entry of raw.split(",")) {
      const candidate = entry.trim();
      if (!candidate) continue;
      try {
        const parsed = new URL(candidate);
        if ((parsed.protocol === "http:" || parsed.protocol === "https:") && parsed.host) {
          hosts.add(parsed.host.toLowerCase());
        }
      } catch {
        // Ignore malformed entries
      }
    }
  }
  return hosts;
}

export function isRequestHttps(
  requestUrlProtocol: string | undefined,
  forwardedProtoHeader: string | null | undefined
): boolean {
  if ((requestUrlProtocol || "").toLowerCase() === "https:") {
    return true;
  }
  const firstForwarded = forwardedProtoHeader?.split(",")[0]?.trim().toLowerCase();
  return firstForwarded === "https";
}

export function buildSessionCookieOptions(options: {
  isProduction: boolean;
  isHttps: boolean;
  maxAge: number;
}) {
  return {
    httpOnly: true,
    // SECURITY REMEDIATION (M-SEC-09): Strict (not Lax) so the session cookie
    // is never attached to cross-site requests; Secure forced in production
    // (localhost is a secure context, so local prod builds still work).
    sameSite: "strict" as const,
    secure: options.isProduction || options.isHttps,
    path: "/",
    maxAge: options.maxAge,
  };
}

export function buildRefreshCookieOptions(options: {
  isProduction: boolean;
  isHttps: boolean;
  maxAge: number;
}) {
  return {
    httpOnly: true,
    sameSite: "strict" as const,
    secure: options.isProduction || options.isHttps,
    path: "/",
    maxAge: options.maxAge,
  };
}

export function sanitizeInternalRedirectPath(rawPath: string | null | undefined): string {
  if (!rawPath) return "/";
  const trimmed = rawPath.trim();
  if (!trimmed.startsWith("/") || trimmed.startsWith("//") || trimmed.includes("\\")) {
    return "/";
  }
  return trimmed;
}

export function resolveTrustedRedirectOrigin(options: {
  requestUrl: string;
  hostHeader?: string | null;
  forwardedHostHeader?: string | null;
  forwardedProtoHeader?: string | null;
  configuredOriginsEnv?: Array<string | undefined>;
}): string {
  const baseUrl = new URL(options.requestUrl);
  const httpsActive = isRequestHttps(baseUrl.protocol, options.forwardedProtoHeader);
  const proto: "http:" | "https:" = httpsActive ? "https:" : "http:";

  const baseHost = parseStrictAuthority(baseUrl.host, baseUrl.protocol === "https:" ? "https:" : "http:");
  const fallbackOrigin = `${proto}//${baseUrl.host.toLowerCase()}`;
  if (!baseHost) {
    return fallbackOrigin;
  }

  const configuredHosts = parseConfiguredTrustedHosts(options.configuredOriginsEnv ?? []);
  const isTrustedAuthority = (
    parsed: { host: string; hostname: string; effectivePort: string } | null
  ): parsed is { host: string; hostname: string; effectivePort: string } => {
    if (!parsed) return false;
    if (parsed.host === baseHost.host || configuredHosts.has(parsed.host)) {
      return true;
    }
    return (
      isLoopbackHostname(baseHost.hostname) &&
      isLoopbackHostname(parsed.hostname) &&
      parsed.effectivePort === baseHost.effectivePort
    );
  };

  const forwardedHostRaw = options.forwardedHostHeader?.split(",")[0]?.trim();
  const parsedForwarded = parseStrictAuthority(forwardedHostRaw, proto);
  if (parsedForwarded && configuredHosts.has(parsedForwarded.host)) {
    return `${proto}//${parsedForwarded.host}`;
  }

  const parsedHost = parseStrictAuthority(options.hostHeader, proto);
  if (isTrustedAuthority(parsedHost)) {
    return `${proto}//${parsedHost.host}`;
  }

  if (isTrustedAuthority(parsedForwarded)) {
    return `${proto}//${parsedForwarded.host}`;
  }

  return fallbackOrigin;
}

export function evaluateRouteAccess(
  pathname: string,
  sessionUser: VerifiedSessionUser | null
): RouteAccessDecision {
  if (isPublicRoute(pathname)) {
    return { action: "allow" };
  }

  if (!sessionUser) {
    return { action: "redirect", destination: "/login", clearCookie: true };
  }

  if (
    sessionUser.must_change_password &&
    pathname !== "/change-password" &&
    pathname !== "/settings"
  ) {
    return { action: "redirect", destination: "/change-password" };
  }

  if (
    sessionUser.role === "student" &&
    sessionUser.admission_status &&
    sessionUser.admission_status !== "APPROVED" &&
    pathname !== "/pending-approval" &&
    !pathname.startsWith("/pending-approval/") &&
    pathname !== "/settings" &&
    pathname !== "/change-password"
  ) {
    return { action: "redirect", destination: "/pending-approval" };
  }

  const allowedRoles = getAllowedRolesForPath(pathname);
  if (allowedRoles && !allowedRoles.includes(sessionUser.role)) {
    return {
      action: "redirect",
      destination: getMiddlewareHomeRoute(sessionUser.role, sessionUser.admission_status),
    };
  }

  return { action: "allow" };
}
