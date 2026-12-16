import { NextRequest, NextResponse } from "next/server";
import {
  clearAuthCookies,
  getApiBaseUrl,
  getCookieSecurityFlags,
  refreshWithBackend,
  setAuthCookies,
} from "@/lib/bffServer";
import {
  REFRESH_COOKIE_NAME,
  SESSION_COOKIE_NAME,
  buildFrontendSecurityHeaders,
  evaluateRouteAccess,
  isPublicRoute,
  isRequestHttps,
  resolveTrustedRedirectOrigin,
  sanitizeInternalRedirectPath,
  VerifiedSessionUser,
} from "@/lib/routeSecurity";

function generateCspNonce(): string {
  const bytes = new Uint8Array(16);
  globalThis.crypto.getRandomValues(bytes);
  let binary = "";
  for (let i = 0; i < bytes.length; i += 1) {
    binary += String.fromCharCode(bytes[i]);
  }
  return btoa(binary);
}

function buildHeadersForRequest(request: NextRequest, nonce: string): Record<string, string> {
  const isProd = process.env.NODE_ENV === "production";
  const isHttps = isRequestHttps(
    request.nextUrl.protocol,
    request.headers.get("x-forwarded-proto")
  );
  const hostname = (request.nextUrl.hostname || "").toLowerCase();
  const isLoopback = hostname === "localhost" || hostname === "127.0.0.1" || hostname === "::1";

  let apiOrigin: string | undefined;
  try {
    apiOrigin = new URL(getApiBaseUrl()).origin;
  } catch {
    apiOrigin = undefined;
  }

  return buildFrontendSecurityHeaders({
    isProduction: isProd,
    isHttps,
    isLoopback,
    apiOrigin,
    nonce,
  });
}

function applyHeaders(
  response: NextResponse,
  secHeaders: Record<string, string>
): NextResponse {
  for (const [key, value] of Object.entries(secHeaders)) {
    response.headers.set(key, value);
  }
  return response;
}

async function verifySessionCookie(token: string | undefined): Promise<VerifiedSessionUser | null> {
  if (!token) return null;
  try {
    const res = await fetch(`${getApiBaseUrl()}/auth/me`, {
      method: "GET",
      headers: { Authorization: `Bearer ${token}` },
      cache: "no-store",
    });
    if (!res.ok) return null;
    const data = await res.json();
    if (!data || typeof data.role !== "string") return null;
    return {
      role: data.role,
      must_change_password: !!data.must_change_password,
      admission_status: typeof data.admission_status === "string" ? data.admission_status : "APPROVED",
    };
  } catch {
    return null;
  }
}

export async function middleware(request: NextRequest) {
  const { pathname } = request.nextUrl;
  const nonce = generateCspNonce();
  const secHeaders = buildHeadersForRequest(request, nonce);
  const requestHeaders = new Headers(request.headers);
  // Strip any client-supplied internal header before evaluating session state.
  requestHeaders.delete("x-bff-session-token");
  requestHeaders.set("x-nonce", nonce);
  requestHeaders.set("Content-Security-Policy", secHeaders["Content-Security-Policy"]);

  if (isPublicRoute(pathname)) {
    return applyHeaders(NextResponse.next({ request: { headers: requestHeaders } }), secHeaders);
  }

  const token = request.cookies.get(SESSION_COOKIE_NAME)?.value;
  const refreshToken = request.cookies.get(REFRESH_COOKIE_NAME)?.value;
  const flags = getCookieSecurityFlags(request);

  let verifiedUser = await verifySessionCookie(token);
  let rotated: Awaited<ReturnType<typeof refreshWithBackend>> = null;

  if (!verifiedUser && refreshToken) {
    rotated = await refreshWithBackend(refreshToken);
    if (rotated) {
      verifiedUser = await verifySessionCookie(rotated.access_token);
      if (verifiedUser) {
        requestHeaders.set("x-bff-session-token", rotated.access_token);
      }
    }
  }

  const decision = evaluateRouteAccess(pathname, verifiedUser);

  if (decision.action === "redirect" && decision.destination) {
    const trustedOrigin = resolveTrustedRedirectOrigin({
      requestUrl: request.url,
      hostHeader: request.headers.get("host"),
      forwardedHostHeader: request.headers.get("x-forwarded-host"),
      forwardedProtoHeader: request.headers.get("x-forwarded-proto"),
      configuredOriginsEnv: [
        process.env.ALLOWED_APP_ORIGINS,
        process.env.NEXT_PUBLIC_SITE_URL,
        process.env.APP_URL,
      ],
    });
    const safeDestination = sanitizeInternalRedirectPath(decision.destination);
    const redirectUrl = new URL(safeDestination, trustedOrigin);
    if (safeDestination === "/login" && pathname !== "/") {
      redirectUrl.searchParams.set("next", sanitizeInternalRedirectPath(pathname));
    }
    const response = NextResponse.redirect(redirectUrl);
    if (decision.clearCookie && (token || refreshToken)) {
      clearAuthCookies(response, flags);
    } else if (rotated && verifiedUser) {
      setAuthCookies(response, {
        accessToken: rotated.access_token,
        refreshToken: rotated.refresh_token,
        expiresIn: rotated.expires_in,
        ...flags,
      });
    }
    return applyHeaders(response, secHeaders);
  }

  const response = NextResponse.next({ request: { headers: requestHeaders } });
  if (rotated && verifiedUser) {
    setAuthCookies(response, {
      accessToken: rotated.access_token,
      refreshToken: rotated.refresh_token,
      expiresIn: rotated.expires_in,
      ...flags,
    });
  }
  return applyHeaders(response, secHeaders);
}

export const config = {
  matcher: ["/((?!_next/static|_next/image|favicon.ico).*)"],
};
