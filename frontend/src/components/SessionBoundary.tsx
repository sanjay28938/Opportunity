"use client";

import { useEffect, useRef } from "react";
import { User } from "@/types";
import { hydrateSessionUser, purgeLegacyBrowserStorage } from "@/lib/auth";

export default function SessionBoundary({
  initialUser,
  children,
}: {
  initialUser: User | null;
  children: React.ReactNode;
}) {
  const hydratedRef = useRef<string | null>(null);
  const key = initialUser ? `${initialUser.id}:${initialUser.role}:${initialUser.must_change_password}` : "anon";

  // Synchronously seed in-memory user state on SSR/hydration before child
  // components mount and run enforceRoleAccess/isAuthenticated checks.
  if (typeof window !== "undefined" && hydratedRef.current !== key) {
    purgeLegacyBrowserStorage();
    hydrateSessionUser(initialUser);
    hydratedRef.current = key;
  }

  useEffect(() => {
    purgeLegacyBrowserStorage();
    hydrateSessionUser(initialUser);
  }, [initialUser]);

  return <>{children}</>;
}
