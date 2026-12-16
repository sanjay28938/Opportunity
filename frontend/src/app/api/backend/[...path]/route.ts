import { NextRequest, NextResponse } from "next/server";
import {
  BFF_CSRF_HEADER,
  BFF_CSRF_VALUE,
  clearAuthCookies,
  getApiBaseUrl,
  getCookieSecurityFlags,
  hasSameOrigin,
  refreshWithBackend,
  setAuthCookies,
} from "@/lib/bffServer";
import { REFRESH_COOKIE_NAME, SESSION_COOKIE_NAME } from "@/lib/routeSecurity";

const PUBLIC_AUTH_PATHS = new Set([
  "auth/login",
  "auth/signup",
  "auth/refresh",
  "auth/logout",
  "auth/password-reset/request",
  "auth/password-reset/confirm",
]);

function sanitizeBackendPath(segments: string[] | undefined): string | null {
  if (!segments || segments.length === 0) return null;
  for (const seg of segments) {
    if (!seg || seg === "." || seg === ".." || seg.includes("\\") || seg.includes("..")) {
      return null;
    }
  }
  return segments.join("/");
}

function buildUpstreamHeaders(request: NextRequest, accessToken?: string): Headers {
  const headers = new Headers();
  const contentType = request.headers.get("content-type");
  if (contentType) {
    headers.set("content-type", contentType);
  }
  const accept = request.headers.get("accept");
  if (accept) {
    headers.set("accept", accept);
  }
  if (accessToken) {
    headers.set("authorization", `Bearer ${accessToken}`);
  }
  return headers;
}

async function fetchUpstreamSafe(url: string, init: RequestInit): Promise<Response | null> {
  try {
    return await fetch(url, init);
  } catch {
    return null;
  }
}

function backendUnavailableResponse(): NextResponse {
  return NextResponse.json(
    { detail: "Backend service is temporarily unavailable. Please try again shortly." },
    { status: 502 }
  );
}

async function handleProxy(
  request: NextRequest,
  context: { params: Promise<{ path: string[] }> }
): Promise<NextResponse> {
  const { path } = await context.params;
  const relPath = sanitizeBackendPath(path);
  if (!relPath) {
    return NextResponse.json({ detail: "Invalid API path" }, { status: 400 });
  }

  const method = request.method.toUpperCase();
  if (method !== "GET" && method !== "HEAD") {
    const csrfHeader = request.headers.get(BFF_CSRF_HEADER);
    if (csrfHeader !== BFF_CSRF_VALUE || !hasSameOrigin(request)) {
      return NextResponse.json({ detail: "Forbidden" }, { status: 403 });
    }
  }

  const flags = getCookieSecurityFlags(request);
  let accessToken = request.cookies.get(SESSION_COOKIE_NAME)?.value?.trim() || "";
  const refreshToken = request.cookies.get(REFRESH_COOKIE_NAME)?.value?.trim() || "";

  const search = request.nextUrl?.search || new URL(request.url).search || "";
  const targetUrl = `${getApiBaseUrl()}/${relPath}${search}`;

  let rawBody: ArrayBuffer | undefined;
  if (method !== "GET" && method !== "HEAD") {
    rawBody = await request.arrayBuffer();
  }

  // Special BFF auth routes: strip raw tokens from browser responses and manage HttpOnly cookies server-side.
  if (relPath === "auth/login" && method === "POST") {
    const upstream = await fetchUpstreamSafe(targetUrl, {
      method: "POST",
      headers: buildUpstreamHeaders(request),
      body: rawBody,
      cache: "no-store",
    });
    if (!upstream) {
      return backendUnavailableResponse();
    }
    const payload = await upstream.json().catch(() => null);
    if (!upstream.ok) {
      return NextResponse.json(payload || { detail: "Authentication failed" }, { status: upstream.status });
    }
    const newAccess = typeof payload?.access_token === "string" ? payload.access_token.trim() : "";
    const newRefresh = typeof payload?.refresh_token === "string" ? payload.refresh_token.trim() : "";
    if (!newAccess) {
      return NextResponse.json({ detail: "Authentication failed" }, { status: 502 });
    }
    const response = NextResponse.json({
      authenticated: true,
      token_type: "bearer",
      role: payload.role,
      must_change_password: !!payload.must_change_password,
      college_id: payload.college_id ?? null,
      expires_in: payload.expires_in,
    });
    setAuthCookies(response, {
      accessToken: newAccess,
      refreshToken: newRefresh || null,
      expiresIn: typeof payload.expires_in === "number" ? payload.expires_in : undefined,
      ...flags,
    });
    return response;
  }

  if (relPath === "auth/refresh" && method === "POST") {
    if (!refreshToken) {
      return NextResponse.json({ detail: "Missing refresh session" }, { status: 401 });
    }
    const rotated = await refreshWithBackend(refreshToken);
    if (!rotated) {
      const fail = NextResponse.json({ detail: "Invalid or expired refresh token." }, { status: 401 });
      clearAuthCookies(fail, flags);
      return fail;
    }
    const response = NextResponse.json({
      authenticated: true,
      token_type: "bearer",
      role: rotated.role,
      must_change_password: rotated.must_change_password,
      college_id: rotated.college_id,
      expires_in: rotated.expires_in,
    });
    setAuthCookies(response, {
      accessToken: rotated.access_token,
      refreshToken: rotated.refresh_token,
      expiresIn: rotated.expires_in,
      ...flags,
    });
    return response;
  }

  if (relPath === "auth/logout" && method === "POST") {
    let allSessions = false;
    if (rawBody && rawBody.byteLength > 0) {
      try {
        const parsed = JSON.parse(new TextDecoder().decode(rawBody));
        allSessions = !!parsed?.all_sessions;
      } catch {
        allSessions = false;
      }
    }
    if (accessToken) {
      try {
        await fetch(targetUrl, {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${accessToken}`,
          },
          body: JSON.stringify({
            ...(refreshToken ? { refresh_token: refreshToken } : {}),
            all_sessions: allSessions,
          }),
          cache: "no-store",
        });
      } catch {
        // Best-effort upstream revocation; cookies always cleared below
      }
    }
    const response = NextResponse.json({ status: "ok", message: "Logged out successfully." });
    clearAuthCookies(response, flags);
    return response;
  }

  if (relPath === "auth/change-password" && method === "POST") {
    if (!accessToken && refreshToken) {
      const rotated = await refreshWithBackend(refreshToken);
      if (rotated) accessToken = rotated.access_token;
    }
    const upstream = await fetchUpstreamSafe(targetUrl, {
      method: "POST",
      headers: buildUpstreamHeaders(request, accessToken || undefined),
      body: rawBody,
      cache: "no-store",
    });
    if (!upstream) {
      return backendUnavailableResponse();
    }
    const payload = await upstream.json().catch(() => null);
    if (!upstream.ok) {
      return NextResponse.json(payload || { detail: "Failed to change password" }, { status: upstream.status });
    }
    const newAccess = typeof payload?.access_token === "string" ? payload.access_token.trim() : "";
    const newRefresh = typeof payload?.refresh_token === "string" ? payload.refresh_token.trim() : "";
    const response = NextResponse.json({
      status: payload?.status || "ok",
      message: payload?.message || "Password updated successfully.",
      authenticated: true,
    });
    if (newAccess) {
      setAuthCookies(response, {
        accessToken: newAccess,
        refreshToken: newRefresh || null,
        ...flags,
      });
    }
    return response;
  }

  // Standard proxied backend endpoint: if access cookie is missing or expired,
  // transparently refresh server-side using the HttpOnly refresh cookie.
  let rotatedCookies: { accessToken: string; refreshToken: string; expiresIn?: number } | null = null;

  if (!accessToken && refreshToken && !PUBLIC_AUTH_PATHS.has(relPath)) {
    const rotated = await refreshWithBackend(refreshToken);
    if (rotated) {
      accessToken = rotated.access_token;
      rotatedCookies = {
        accessToken: rotated.access_token,
        refreshToken: rotated.refresh_token,
        expiresIn: rotated.expires_in,
      };
    }
  }

  let upstream = await fetchUpstreamSafe(targetUrl, {
    method,
    headers: buildUpstreamHeaders(request, accessToken || undefined),
    body: rawBody,
    cache: "no-store",
  });
  if (!upstream) {
    return backendUnavailableResponse();
  }

  if (upstream.status === 401 && refreshToken && !PUBLIC_AUTH_PATHS.has(relPath) && !rotatedCookies) {
    const rotated = await refreshWithBackend(refreshToken);
    if (rotated) {
      rotatedCookies = {
        accessToken: rotated.access_token,
        refreshToken: rotated.refresh_token,
        expiresIn: rotated.expires_in,
      };
      const retried = await fetchUpstreamSafe(targetUrl, {
        method,
        headers: buildUpstreamHeaders(request, rotated.access_token),
        body: rawBody,
        cache: "no-store",
      });
      if (!retried) {
        return backendUnavailableResponse();
      }
      upstream = retried;
    }
  }

  const resHeaders = new Headers();
  const upstreamContentType = upstream.headers.get("content-type");
  if (upstreamContentType) resHeaders.set("content-type", upstreamContentType);
  const contentDisposition = upstream.headers.get("content-disposition");
  if (contentDisposition) resHeaders.set("content-disposition", contentDisposition);

  const responseBody = upstream.status === 204 ? null : await upstream.arrayBuffer();
  const response = new NextResponse(responseBody, {
    status: upstream.status,
    headers: resHeaders,
  });

  if (rotatedCookies && upstream.status !== 401) {
    setAuthCookies(response, {
      accessToken: rotatedCookies.accessToken,
      refreshToken: rotatedCookies.refreshToken,
      expiresIn: rotatedCookies.expiresIn,
      ...flags,
    });
  } else if (upstream.status === 401 && !PUBLIC_AUTH_PATHS.has(relPath)) {
    clearAuthCookies(response, flags);
  }

  return response;
}

export async function GET(
  request: NextRequest,
  context: { params: Promise<{ path: string[] }> }
): Promise<NextResponse> {
  return handleProxy(request, context);
}

export async function POST(
  request: NextRequest,
  context: { params: Promise<{ path: string[] }> }
): Promise<NextResponse> {
  return handleProxy(request, context);
}

export async function PUT(
  request: NextRequest,
  context: { params: Promise<{ path: string[] }> }
): Promise<NextResponse> {
  return handleProxy(request, context);
}

export async function PATCH(
  request: NextRequest,
  context: { params: Promise<{ path: string[] }> }
): Promise<NextResponse> {
  return handleProxy(request, context);
}

export async function DELETE(
  request: NextRequest,
  context: { params: Promise<{ path: string[] }> }
): Promise<NextResponse> {
  return handleProxy(request, context);
}
