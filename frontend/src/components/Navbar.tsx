"use client";

import Link from "next/link";
import { useRouter, usePathname } from "next/navigation";
import { useEffect, useState } from "react";
import { getToken, getUser, clearSession } from "@/lib/auth";
import { UserRole } from "@/types";
import NotificationBell from "./NotificationBell";

export default function Navbar() {
  const router = useRouter();
  const pathname = usePathname();
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [userRole, setUserRole] = useState<UserRole | null>(null);
  const [mustChangePassword, setMustChangePassword] = useState(false);

  useEffect(() => {
    const token = getToken();
    setIsLoggedIn(!!token);
    if (token) {
      const user = getUser();
      setUserRole(user?.role || "student");
      setMustChangePassword(!!user?.must_change_password);
    } else {
      setUserRole(null);
      setMustChangePassword(false);
    }
  }, [pathname]);

  const handleLogout = () => {
    clearSession();
    setIsLoggedIn(false);
    setUserRole(null);
    setMustChangePassword(false);
    router.push("/login");
  };

  return (
    <header className="border-b border-slate-200 bg-white/95 backdrop-blur shadow-2xs sticky top-0 z-50">
      <div className="max-w-6xl mx-auto px-4 h-16 flex items-center justify-between">
        <Link href="/" className="flex items-center gap-2">
          <div className="w-8 h-8 rounded-lg bg-indigo-600 flex items-center justify-center text-white font-bold text-lg shadow-sm">
            O
          </div>
          <span className="font-bold text-xl tracking-tight text-slate-900">
            Opportunity<span className="text-indigo-600">AI</span>
          </span>
        </Link>

        <nav className="flex items-center gap-4">
          {isLoggedIn ? (
            <>
              {mustChangePassword && (
                <Link
                  href="/change-password"
                  className="text-xs font-semibold px-2.5 py-1 bg-amber-100 text-amber-800 rounded-full border border-amber-300 animate-pulse"
                >
                  ⚠️ Update Password
                </Link>
              )}

              {userRole === "head_admin" && (
                <>
                  <Link
                    href="/admin"
                    className={`text-sm font-medium transition-colors ${
                      pathname.startsWith("/admin")
                        ? "text-indigo-600 font-semibold"
                        : "text-slate-600 hover:text-slate-900"
                    }`}
                  >
                    Admin Portal
                  </Link>
                  <Link
                    href="/community"
                    className={`text-sm font-medium transition-colors ${
                      pathname === "/community"
                        ? "text-indigo-600"
                        : "text-slate-600 hover:text-slate-900"
                    }`}
                  >
                    Problem Hub
                  </Link>
                </>
              )}

              {userRole === "college_admin" && (
                <>
                  <Link
                    href="/college/dashboard"
                    className={`text-sm font-medium transition-colors ${
                      pathname === "/college/dashboard"
                        ? "text-indigo-600"
                        : "text-slate-600 hover:text-slate-900"
                    }`}
                  >
                    Campus Roster
                  </Link>
                  <Link
                    href="/community"
                    className={`text-sm font-medium transition-colors ${
                      pathname === "/community"
                        ? "text-indigo-600"
                        : "text-slate-600 hover:text-slate-900"
                    }`}
                  >
                    Problem Hub
                  </Link>
                </>
              )}

              {userRole === "student" && (
                <>
                  <Link
                    href="/dashboard"
                    className={`text-sm font-medium transition-colors ${
                      pathname === "/dashboard"
                        ? "text-indigo-600"
                        : "text-slate-600 hover:text-slate-900"
                    }`}
                  >
                    Dashboard
                  </Link>
                  <Link
                    href="/community"
                    className={`text-sm font-medium transition-colors ${
                      pathname === "/community"
                        ? "text-indigo-600"
                        : "text-slate-600 hover:text-slate-900"
                    }`}
                  >
                    Problem Hub
                  </Link>
                  <Link
                    href="/profile"
                    className={`text-sm font-medium transition-colors ${
                      pathname === "/profile"
                        ? "text-indigo-600"
                        : "text-slate-600 hover:text-slate-900"
                    }`}
                  >
                    Profile
                  </Link>
                </>
              )}

              <Link
                href="/settings"
                className={`text-sm font-medium transition-colors ${
                  pathname === "/settings"
                    ? "text-indigo-600"
                    : "text-slate-600 hover:text-slate-900"
                }`}
              >
                Settings
              </Link>
              <NotificationBell />
              <button
                onClick={handleLogout}
                className="text-sm font-medium text-rose-600 hover:text-rose-700 bg-rose-50 hover:bg-rose-100 px-3 py-1.5 rounded-md transition-colors"
              >
                Log Out
              </button>
            </>
          ) : (
            <>
              <Link
                href="/login"
                className="text-sm font-medium text-slate-600 hover:text-slate-900 px-3 py-1.5 transition-colors"
              >
                Log In
              </Link>
              <Link
                href="/signup"
                className="text-sm font-medium text-white bg-indigo-600 hover:bg-indigo-700 px-4 py-2 rounded-lg transition-colors shadow-sm"
              >
                Sign Up
              </Link>
            </>
          )}
        </nav>
      </div>
    </header>
  );
}
