import { NextRequest, NextResponse } from "next/server";
import {
  clearAuthCookies,
  fetchBackendMe,
  getApiBaseUrl,
  getCookieSecurityFlags,
  hasSameOrigin,
  refreshWithBackend,
  setAuthCookies,
} from "@/lib/bffServer";
import { REFRESH_COOKIE_NAME, SESSION_COOKIE_NAME } from "@/lib/routeSecurity";

function hasBootstrapHeader(request: NextRequest): boolean {
  return request.headers.get("x-session-bootstrap") === "1";
}

function hasRefreshHeader(request: NextRequest): boolean {
  return request.headers.get("x-session-refresh") === "1";
}

export async function GET(request: NextRequest) {
  const flags = getCookieSecurityFlags(request);
  const accessToken = request.cookies.get(SESSION_COOKIE_NAME)?.value?.trim() || "";
  const refreshToken = request.cookies.get(REFRESH_COOKIE_NAME)?.value?.trim() || "";

  let user = accessToken ? await fetchBackendMe(accessToken) : null;
  let rotated: Awaited<ReturnType<typeof refreshWithBackend>> = null;

  if (!user && refreshToken) {
    rotated = await refreshWithBackend(refreshToken);
    if (rotated) {
      user = await fetchBackendMe(rotated.access_token);
    }
  }

  if (!user) {
    const res = NextResponse.json({ authenticated: false, user: null });
    if (accessToken || refreshToken) {
      clearAuthCookies(res, flags);
    }
    return res;
  }

  const response = NextResponse.json({
    authenticated: true,
    user,
  });
  if (rotated) {
    setAuthCookies(response, {
      accessToken: rotated.access_token,
      refreshToken: rotated.refresh_token,
      expiresIn: rotated.expires_in,
      ...flags,
    });
  }
  return response;
}

export async function POST(request: NextRequest) {
  if (!hasBootstrapHeader(request) || !hasSameOrigin(request)) {
    return NextResponse.json({ detail: "Forbidden" }, { status: 403 });
  }
  try {
    const flags = getCookieSecurityFlags(request);
    const body = await request.json().catch(() => ({}));
    let accessToken = typeof body?.access_token === "string" ? body.access_token.trim() : "";
    let refreshToken = typeof body?.refresh_token === "string" ? body.refresh_token.trim() : "";
    let expiresIn =
      typeof body?.expires_in === "number" && body.expires_in > 0 ? Math.floor(body.expires_in) : null;

    if (!accessToken) {
      const cookieAccess = request.cookies.get(SESSION_COOKIE_NAME)?.value?.trim() || "";
      accessToken = cookieAccess;
    }

    if (!accessToken) {
      return NextResponse.json({ detail: "Missing access token" }, { status: 400 });
    }

    const verifiedUser = await fetchBackendMe(accessToken);
    if (!verifiedUser) {
      return NextResponse.json({ detail: "Invalid or expired session token" }, { status: 401 });
    }

    const response = NextResponse.json({
      authenticated: true,
      role: verifiedUser.role,
      must_change_password: !!verifiedUser.must_change_password,
      user: verifiedUser,
    });

    setAuthCookies(response, {
      accessToken,
      refreshToken: refreshToken || null,
      expiresIn,
      ...flags,
    });

    return response;
  } catch {
    return NextResponse.json({ detail: "Session verification failed" }, { status: 500 });
  }
}

export async function PUT(request: NextRequest) {
  if (!hasRefreshHeader(request) || !hasSameOrigin(request)) {
    return NextResponse.json({ detail: "Forbidden" }, { status: 403 });
  }

  const flags = getCookieSecurityFlags(request);
  const refreshToken = request.cookies.get(REFRESH_COOKIE_NAME)?.value?.trim();

  if (!refreshToken) {
    return NextResponse.json({ detail: "Missing refresh session" }, { status: 401 });
  }

  const rotated = await refreshWithBackend(refreshToken);
  if (!rotated) {
    const failResponse = NextResponse.json(
      { authenticated: false, detail: "Invalid or expired refresh token" },
      { status: 401 }
    );
    clearAuthCookies(failResponse, flags);
    return failResponse;
  }

  const user = await fetchBackendMe(rotated.access_token);
  const response = NextResponse.json({
    authenticated: true,
    role: rotated.role,
    must_change_password: rotated.must_change_password,
    expires_in: rotated.expires_in ?? 60 * 15,
    ...(user ? { user } : {}),
  });
  setAuthCookies(response, {
    accessToken: rotated.access_token,
    refreshToken: rotated.refresh_token,
    expiresIn: rotated.expires_in,
    ...flags,
  });
  return response;
}

export async function DELETE(request: NextRequest) {
  if (!hasSameOrigin(request)) {
    return NextResponse.json({ detail: "Forbidden" }, { status: 403 });
  }
  const flags = getCookieSecurityFlags(request);
  const refreshToken = request.cookies.get(REFRESH_COOKIE_NAME)?.value?.trim();
  const bearerHeader = request.headers.get("authorization");
  const cookieAccess = request.cookies.get(SESSION_COOKIE_NAME)?.value?.trim();
  const effectiveBearer = bearerHeader || (cookieAccess ? `Bearer ${cookieAccess}` : "");

  let allSessions = false;
  try {
    if (typeof request.json === "function") {
      const body = await request.json().catch(() => null);
      allSessions = !!body?.all_sessions;
    }
  } catch {
    allSessions = false;
  }

  if (effectiveBearer && (refreshToken || allSessions)) {
    try {
      await fetch(`${getApiBaseUrl()}/auth/logout`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: effectiveBearer,
        },
        body: JSON.stringify({
          ...(refreshToken ? { refresh_token: refreshToken } : {}),
          all_sessions: allSessions,
        }),
        cache: "no-store",
      });
    } catch {
      // Best-effort backend revocation; always clear local cookies below
    }
  }

  const response = NextResponse.json({ authenticated: false });
  clearAuthCookies(response, flags);
  return response;
}
