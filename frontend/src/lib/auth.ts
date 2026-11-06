import { User } from "@/types";

const TOKEN_KEY = "opportunity_ai_token";
const USER_KEY = "opportunity_ai_user";

export function getToken(): string | null {
  if (typeof window === "undefined") return null;
  // 1. Check tab-isolated sessionStorage first (enables multiple users in different tabs)
  const sessionToken = sessionStorage.getItem(TOKEN_KEY);
  if (sessionToken) return sessionToken;

  // 2. Fall back to localStorage and adopt into this tab's sessionStorage
  const localToken = localStorage.getItem(TOKEN_KEY);
  if (localToken) {
    try {
      sessionStorage.setItem(TOKEN_KEY, localToken);
    } catch {
      // ignore storage quota errors
    }
    return localToken;
  }
  return null;
}

export function setToken(token: string): void {
  if (typeof window === "undefined") return;
  // Write to tab-isolated sessionStorage first, and update localStorage
  sessionStorage.setItem(TOKEN_KEY, token);
  try {
    localStorage.setItem(TOKEN_KEY, token);
  } catch {
    // ignore
  }
}

export function removeToken(): void {
  if (typeof window === "undefined") return;
  sessionStorage.removeItem(TOKEN_KEY);
  try {
    localStorage.removeItem(TOKEN_KEY);
  } catch {
    // ignore
  }
}

export function getUser(): User | null {
  if (typeof window === "undefined") return null;
  // 1. Check tab-isolated sessionStorage first
  const sessionUser = sessionStorage.getItem(USER_KEY);
  if (sessionUser) {
    try {
      return JSON.parse(sessionUser) as User;
    } catch {
      // fall through
    }
  }

  // 2. Fall back to localStorage and adopt into this tab's sessionStorage
  const localUser = localStorage.getItem(USER_KEY);
  if (localUser) {
    try {
      sessionStorage.setItem(USER_KEY, localUser);
      return JSON.parse(localUser) as User;
    } catch {
      return null;
    }
  }
  return null;
}

export function setUser(user: User): void {
  if (typeof window === "undefined") return;
  const userJson = JSON.stringify(user);
  sessionStorage.setItem(USER_KEY, userJson);
  try {
    localStorage.setItem(USER_KEY, userJson);
  } catch {
    // ignore
  }
}

export function removeUser(): void {
  if (typeof window === "undefined") return;
  sessionStorage.removeItem(USER_KEY);
  try {
    localStorage.removeItem(USER_KEY);
  } catch {
    // ignore
  }
}

export function clearSession(): void {
  if (typeof window === "undefined") return;
  // Clear only this tab's session so other open tabs remain logged in!
  sessionStorage.removeItem(TOKEN_KEY);
  sessionStorage.removeItem(USER_KEY);
  try {
    localStorage.removeItem(TOKEN_KEY);
    localStorage.removeItem(USER_KEY);
  } catch {
    // ignore
  }
}

export function isAuthenticated(): boolean {
  return !!getToken();
}

export function getUserRole(): string | null {
  const user = getUser();
  return user ? user.role : null;
}

export function mustChangePassword(): boolean {
  const user = getUser();
  return !!user?.must_change_password;
}
