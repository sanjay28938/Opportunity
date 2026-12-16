import { NextRequest, NextResponse } from "next/server";
import {
  REFRESH_COOKIE_NAME,
  SESSION_COOKIE_NAME,
  buildRefreshCookieOptions,
  buildSessionCookieOptions,
  isRequestHttps,
  resolveTrustedRedirectOrigin,
} from "@/lib/routeSecurity";

export const BFF_CSRF_HEADER = "x-requested-with";
export const BFF_CSRF_VALUE = "opportunityai-bff";

export function getApiBaseUrl(): string {
  const runtimeUrl =
    process.env["BACKEND_INTERNAL_URL"] ||
    process.env["BACKEND_API_URL"] ||
    process.env["API_URL"] ||
    process.env.NEXT_PUBLIC_API_URL;
  return (runtimeUrl || "http://localhost:8000").replace(/\/+$/, "");
}

export function getCookieSecurityFlags(request: NextRequest): {
  isProduction: boolean;
  isHttps: boolean;
} {
  return {
    isProduction: process.env.NODE_ENV === "production",
    isHttps: isRequestHttps(
      request.nextUrl.protocol,
      request.headers.get("x-forwarded-proto")
    ),
  };
}

export function hasSameOrigin(request: NextRequest): boolean {
  const originHeader = request.headers.get("origin");
  if (!originHeader) return false;
  let parsedOrigin: URL;
  let baseUrl: URL;
  try {
    parsedOrigin = new URL(originHeader);
    baseUrl = new URL(request.url);
  } catch {
    return false;
  }
  if (parsedOrigin.protocol !== "http:" && parsedOrigin.protocol !== "https:") {
    return false;
  }

  const forwardedProto = request.headers.get("x-forwarded-proto");
  const expectedOrigin = resolveTrustedRedirectOrigin({
    requestUrl: request.url,
    hostHeader: request.headers.get("host"),
    forwardedHostHeader: request.headers.get("x-forwarded-host"),
    forwardedProtoHeader: forwardedProto,
    configuredOriginsEnv: [
      process.env.ALLOWED_APP_ORIGINS,
      process.env.NEXT_PUBLIC_SITE_URL,
      process.env.APP_URL,
      process.env.APP_PUBLIC_URL,
    ],
  });

  try {
    const expected = new URL(expectedOrigin);
    if (parsedOrigin.host.toLowerCase() !== expected.host.toLowerCase()) {
      return false;
    }
    const viaTlsProxy =
      forwardedProto?.split(",")[0]?.trim().toLowerCase() === "https" &&
      baseUrl.protocol === "http:";
    if (viaTlsProxy) {
      return parsedOrigin.protocol === "https:" || parsedOrigin.protocol === "http:";
    }
    return parsedOrigin.protocol === expected.protocol;
  } catch {
    return false;
  }
}

export function setAuthCookies(
  response: NextResponse,
  params: {
    accessToken: string;
    refreshToken?: string | null;
    expiresIn?: number | null;
    isProduction: boolean;
    isHttps: boolean;
  }
): void {
  const maxAge =
    typeof params.expiresIn === "number" && params.expiresIn > 0
      ? Math.floor(params.expiresIn)
      : params.refreshToken
        ? 60 * 15
        : 60 * 60 * 24;

  response.cookies.set(
    SESSION_COOKIE_NAME,
    params.accessToken,
    buildSessionCookieOptions({
      isProduction: params.isProduction,
      isHttps: params.isHttps,
      maxAge,
    })
  );

  if (params.refreshToken) {
    response.cookies.set(
      REFRESH_COOKIE_NAME,
      params.refreshToken,
      buildRefreshCookieOptions({
        isProduction: params.isProduction,
        isHttps: params.isHttps,
        maxAge: 60 * 60 * 24 * 30,
      })
    );
  }
}

export function clearAuthCookies(
  response: NextResponse,
  flags: { isProduction: boolean; isHttps: boolean }
): void {
  response.cookies.set(
    SESSION_COOKIE_NAME,
    "",
    buildSessionCookieOptions({
      isProduction: flags.isProduction,
      isHttps: flags.isHttps,
      maxAge: 0,
    })
  );
  response.cookies.set(
    REFRESH_COOKIE_NAME,
    "",
    buildRefreshCookieOptions({
      isProduction: flags.isProduction,
      isHttps: flags.isHttps,
      maxAge: 0,
    })
  );
}

export interface BackendRefreshPayload {
  access_token: string;
  refresh_token: string;
  role: string;
  must_change_password: boolean;
  college_id?: number | null;
  expires_in?: number;
}

const inFlightRefreshMap = new Map<string, Promise<BackendRefreshPayload | null>>();

/**
 * Single-flight refresh helper so concurrent requests with an expired access
 * cookie trigger exactly one backend refresh rotation instead of triggering
 * replay-detection family revocation.
 */
export async function refreshWithBackend(
  refreshToken: string
): Promise<BackendRefreshPayload | null> {
  const trimmed = (refreshToken || "").trim();
  if (!trimmed) return null;

  const existing = inFlightRefreshMap.get(trimmed);
  if (existing) return existing;

  const promise = (async (): Promise<BackendRefreshPayload | null> => {
    try {
      const res = await fetch(`${getApiBaseUrl()}/auth/refresh`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ refresh_token: trimmed }),
        cache: "no-store",
      });
      if (!res.ok) return null;
      const data = await res.json().catch(() => null);
      if (
        !data ||
        typeof data.access_token !== "string" ||
        !data.access_token.trim() ||
        typeof data.refresh_token !== "string" ||
        !data.refresh_token.trim()
      ) {
        return null;
      }
      return {
        access_token: data.access_token.trim(),
        refresh_token: data.refresh_token.trim(),
        role: String(data.role || "student"),
        must_change_password: !!data.must_change_password,
        college_id: typeof data.college_id === "number" ? data.college_id : null,
        expires_in: typeof data.expires_in === "number" ? data.expires_in : undefined,
      };
    } catch {
      return null;
    } finally {
      inFlightRefreshMap.delete(trimmed);
    }
  })();

  inFlightRefreshMap.set(trimmed, promise);
  return promise;
}

export async function fetchBackendMe(accessToken: string): Promise<Record<string, unknown> | null> {
  if (!accessToken) return null;
  try {
    const res = await fetch(`${getApiBaseUrl()}/auth/me`, {
      method: "GET",
      headers: { Authorization: `Bearer ${accessToken}` },
      cache: "no-store",
    });
    if (!res.ok) return null;
    const data = await res.json().catch(() => null);
    if (!data || typeof data.role !== "string") return null;
    return data as Record<string, unknown>;
  } catch {
    return null;
  }
}
