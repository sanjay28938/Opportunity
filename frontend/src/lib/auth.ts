import { User } from "@/types";

const LEGACY_STORAGE_KEYS = [
  "opportunity_ai_token",
  "opportunity_ai_user",
  "auth_token",
];

// SECURITY REMEDIATION (D5): Keep session state strictly in memory and manage
// access + refresh tokens exclusively via server-side HttpOnly BFF cookies.
// Zero tokens and zero user objects are persisted in localStorage or sessionStorage.
let memoryUser: User | null = null;
let memoryAuthenticated = false;
let inFlightRefresh: Promise<boolean> | null = null;

export function purgeLegacyBrowserStorage(): void {
  if (typeof window === "undefined") return;
  for (const key of LEGACY_STORAGE_KEYS) {
    try {
      sessionStorage.removeItem(key);
    } catch {
      // ignore
    }
    try {
      localStorage.removeItem(key);
    } catch {
      // ignore
    }
  }
}

export function getToken(): string | null {
  purgeLegacyBrowserStorage();
  return null;
}

export function setToken(_token: string): void {
  purgeLegacyBrowserStorage();
}

export function removeToken(): void {
  purgeLegacyBrowserStorage();
}

export function getUser(): User | null {
  purgeLegacyBrowserStorage();
  return memoryUser;
}

export function setUser(user: User): void {
  purgeLegacyBrowserStorage();
  memoryUser = user;
  memoryAuthenticated = true;
}

export function removeUser(): void {
  purgeLegacyBrowserStorage();
  memoryUser = null;
}

export function hydrateSessionUser(user: User | null): void {
  purgeLegacyBrowserStorage();
  memoryUser = user;
  memoryAuthenticated = !!user;
}

export async function syncServerSession(
  token?: string | null,
  refreshToken?: string | null,
  expiresIn?: number
): Promise<void> {
  if (typeof window === "undefined") return;
  purgeLegacyBrowserStorage();
  if (typeof fetch !== "function") {
    clearSession();
    throw new Error("Unable to establish a secure session. Please sign in again.");
  }

  let res: Response;
  try {
    if (token) {
      res = await fetch("/api/auth/session", {
        method: "POST",
        headers: { "Content-Type": "application/json", "x-session-bootstrap": "1" },
        body: JSON.stringify({
          access_token: token,
          ...(refreshToken ? { refresh_token: refreshToken } : {}),
          ...(typeof expiresIn === "number" ? { expires_in: expiresIn } : {}),
        }),
        credentials: "same-origin",
      });
    } else {
      res = await fetch("/api/auth/session", {
        method: "GET",
        credentials: "same-origin",
      });
    }
  } catch {
    clearSession();
    throw new Error("Unable to establish a secure session. Please sign in again.");
  }

  let payload: unknown = null;
  try {
    payload = await res.json();
  } catch {
    payload = null;
  }

  const isValidResponse =
    res.ok &&
    typeof payload === "object" &&
    payload !== null &&
    (payload as { authenticated?: unknown }).authenticated === true &&
    (typeof (payload as { role?: unknown }).role === "string" ||
      typeof (payload as { user?: { role?: unknown } }).user?.role === "string");

  if (!isValidResponse) {
    clearSession();
    throw new Error("Unable to establish a secure session. Please sign in again.");
  }

  const verifiedUser = (payload as { user?: User }).user;
  if (verifiedUser && typeof verifiedUser === "object") {
    memoryUser = verifiedUser;
  }
  memoryAuthenticated = true;
}

export async function refreshServerSession(): Promise<boolean> {
  if (typeof window === "undefined" || typeof fetch !== "function") return false;
  if (inFlightRefresh) return inFlightRefresh;

  inFlightRefresh = (async () => {
    try {
      const res = await fetch("/api/auth/session", {
        method: "PUT",
        headers: { "x-session-refresh": "1" },
        credentials: "same-origin",
      });
      if (!res.ok) return false;
      const payload = (await res.json().catch(() => null)) as
        | { authenticated?: unknown; user?: User }
        | null;
      if (payload && payload.authenticated === true) {
        if (payload.user) {
          memoryUser = payload.user;
        }
        memoryAuthenticated = true;
        return true;
      }
      return false;
    } catch {
      return false;
    } finally {
      inFlightRefresh = null;
    }
  })();

  return inFlightRefresh;
}

export async function clearServerSession(
  allSessions = false,
  accessToken?: string | null
): Promise<void> {
  if (typeof window === "undefined" || typeof fetch !== "function") return;
  try {
    const headers: Record<string, string> = {};
    if (accessToken) {
      headers["Authorization"] = `Bearer ${accessToken}`;
    }
    if (allSessions) {
      headers["Content-Type"] = "application/json";
    }
    await fetch("/api/auth/session", {
      method: "DELETE",
      credentials: "same-origin",
      ...(Object.keys(headers).length ? { headers } : {}),
      ...(allSessions ? { body: JSON.stringify({ all_sessions: true }) } : {}),
    });
  } catch {
    // Best-effort clear for server-side HttpOnly cookies
  }
}

export function clearSession(): void {
  if (typeof window === "undefined") return;
  memoryUser = null;
  memoryAuthenticated = false;
  purgeLegacyBrowserStorage();
  void clearServerSession();
}

export function isAuthenticated(): boolean {
  purgeLegacyBrowserStorage();
  return memoryAuthenticated || memoryUser !== null;
}

export function getUserRole(): string | null {
  const user = getUser();
  return user ? user.role : null;
}

export function mustChangePassword(): boolean {
  const user = getUser();
  return !!user?.must_change_password;
}

const ROLE_HOME_ROUTES: Record<string, string> = {
  head_admin: "/admin",
  college_admin: "/college/dashboard",
  hr: "/hr/dashboard",
  hr_pending: "/hr/pending",
  student: "/dashboard",
};

/** Return the primary portal path for a user role. */
export function getRoleHomeRoute(role?: string | null): string {
  if (!role) return "/dashboard";
  return ROLE_HOME_ROUTES[role] || "/dashboard";
}

/**
 * Enforce client-side authentication and allowed role access, redirecting
 * unauthenticated or mismatched-role visitors to their sanctioned portal.
 */
export function enforceRoleAccess(
  router: { push: (path: string) => void },
  allowedRoles: readonly string[]
): boolean {
  if (!isAuthenticated()) {
    router.push("/login");
    return false;
  }
  const role = getUserRole() || "student";
  if (!allowedRoles.includes(role)) {
    router.push(getRoleHomeRoute(role));
    return false;
  }
  return true;
}
