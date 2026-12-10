import { NextRequest, NextResponse } from "next/server";
import {
  SESSION_COOKIE_NAME,
  buildSessionCookieOptions,
  isRequestHttps,
} from "@/lib/routeSecurity";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export async function POST(request: NextRequest) {
  try {
    const body = await request.json();
    const accessToken = typeof body?.access_token === "string" ? body.access_token.trim() : "";
    if (!accessToken) {
      return NextResponse.json({ detail: "Missing access token" }, { status: 400 });
    }

    // Verify JWT authoritatively against the backend before setting HttpOnly session cookie
    const verifyRes = await fetch(`${API_BASE_URL}/auth/me`, {
      method: "GET",
      headers: { Authorization: `Bearer ${accessToken}` },
      cache: "no-store",
    });

    if (!verifyRes.ok) {
      return NextResponse.json({ detail: "Invalid or expired session token" }, { status: 401 });
    }

    const verifiedUser = await verifyRes.json();
    const isHttps = isRequestHttps(
      request.nextUrl.protocol,
      request.headers.get("x-forwarded-proto")
    );
    const isProd = process.env.NODE_ENV === "production";

    const response = NextResponse.json({
      authenticated: true,
      role: verifiedUser.role,
      must_change_password: !!verifiedUser.must_change_password,
    });

    response.cookies.set(
      SESSION_COOKIE_NAME,
      accessToken,
      buildSessionCookieOptions({
        isProduction: isProd,
        isHttps,
        maxAge: 60 * 60 * 24,
      })
    );

    return response;
  } catch {
    return NextResponse.json({ detail: "Session verification failed" }, { status: 500 });
  }
}

export async function DELETE(request: NextRequest) {
  const isHttps = isRequestHttps(
    request.nextUrl.protocol,
    request.headers.get("x-forwarded-proto")
  );
  const isProd = process.env.NODE_ENV === "production";

  const response = NextResponse.json({ authenticated: false });
  response.cookies.set(
    SESSION_COOKIE_NAME,
    "",
    buildSessionCookieOptions({
      isProduction: isProd,
      isHttps,
      maxAge: 0,
    })
  );
  return response;
}
