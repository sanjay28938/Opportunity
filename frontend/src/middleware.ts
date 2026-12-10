import { NextRequest, NextResponse } from "next/server";
import {
  SESSION_COOKIE_NAME,
  buildFrontendSecurityHeaders,
  buildSessionCookieOptions,
  evaluateRouteAccess,
  isPublicRoute,
  isRequestHttps,
  resolveTrustedRedirectOrigin,
  sanitizeInternalRedirectPath,
  VerifiedSessionUser,
} from "@/lib/routeSecurity";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

function applyHeaders(response: NextResponse, request: NextRequest): NextResponse {
  const isProd = process.env.NODE_ENV === "production";
  const isHttps = isRequestHttps(
    request.nextUrl.protocol,
    request.headers.get("x-forwarded-proto")
  );
  const hostname = (request.nextUrl.hostname || "").toLowerCase();
  const isLoopback = hostname === "localhost" || hostname === "127.0.0.1" || hostname === "::1";

  let apiOrigin: string | undefined;
  try {
    apiOrigin = new URL(API_BASE_URL).origin;
  } catch {
    apiOrigin = undefined;
  }

  const secHeaders = buildFrontendSecurityHeaders({
    isProduction: isProd,
    isHttps,
    isLoopback,
    apiOrigin,
  });

  for (const [key, value] of Object.entries(secHeaders)) {
    response.headers.set(key, value);
  }
  return response;
}

async function verifySessionCookie(token: string | undefined): Promise<VerifiedSessionUser | null> {
  if (!token) return null;
  try {
    const res = await fetch(`${API_BASE_URL}/auth/me`, {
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
    };
  } catch {
    return null;
  }
}

export async function middleware(request: NextRequest) {
  const { pathname } = request.nextUrl;

  if (isPublicRoute(pathname)) {
    return applyHeaders(NextResponse.next(), request);
  }

  const token = request.cookies.get(SESSION_COOKIE_NAME)?.value;
  const verifiedUser = await verifySessionCookie(token);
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
    if (decision.clearCookie && token) {
      const isProd = process.env.NODE_ENV === "production";
      const isHttps = isRequestHttps(
        request.nextUrl.protocol,
        request.headers.get("x-forwarded-proto")
      );
      response.cookies.set(
        SESSION_COOKIE_NAME,
        "",
        buildSessionCookieOptions({
          isProduction: isProd,
          isHttps,
          maxAge: 0,
        })
      );
    }
    return applyHeaders(response, request);
  }

  return applyHeaders(NextResponse.next(), request);
}

export const config = {
  matcher: ["/((?!_next/static|_next/image|favicon.ico).*)"],
};
