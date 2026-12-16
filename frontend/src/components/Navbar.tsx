"use client";

import Link from "next/link";
import { useRouter, usePathname } from "next/navigation";
import { useEffect, useState } from "react";
import { isAuthenticated, getUser, clearSession } from "@/lib/auth";
import { authApi } from "@/lib/api";
import { UserRole } from "@/types";
import NotificationBell from "./NotificationBell";
import {
  LayoutDashboard,
  Code2,
  User,
  Settings,
  LogOut,
  KeyRound,
  Shield,
  GraduationCap,
  Menu,
  X,
  LogIn,
  UserPlus,
  Lightbulb,
  Briefcase,
  Building2,
  CheckCircle,
  Clock,
  Plus,
  BookOpen,
  FolderKanban,
  Award,
  Bot,
} from "lucide-react";

interface NavLinkItem {
  href: string;
  label: string;
  icon: typeof LayoutDashboard;
  exact: boolean;
  title?: string;
  matchPrefixes?: string[];
  excludePrefixes?: string[];
}

export default function Navbar() {
  const router = useRouter();
  const pathname = usePathname();
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [userRole, setUserRole] = useState<UserRole | null>(null);
  const [admissionStatus, setAdmissionStatus] = useState<string>("APPROVED");
  const [mustChangePassword, setMustChangePassword] = useState(false);
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  useEffect(() => {
    const loggedIn = isAuthenticated();
    setIsLoggedIn(loggedIn);
    if (loggedIn) {
      const user = getUser();
      setUserRole(user?.role || "student");
      setAdmissionStatus(user?.admission_status || "APPROVED");
      setMustChangePassword(!!user?.must_change_password);
    } else {
      setUserRole(null);
      setAdmissionStatus("APPROVED");
      setMustChangePassword(false);
    }
    // Close mobile menu whenever pathname changes
    setMobileMenuOpen(false);
  }, [pathname]);

  const handleLogout = async () => {
    try {
      await authApi.logout();
    } catch {
      // Clear local session even if token already expired on the server
    }
    clearSession();
    setIsLoggedIn(false);
    setUserRole(null);
    setMustChangePassword(false);
    setMobileMenuOpen(false);
    router.push("/login");
  };

  const isLinkActive = (link: NavLinkItem): boolean => {
    if (link.excludePrefixes?.some((prefix) => pathname.startsWith(prefix))) {
      return false;
    }
    if (link.matchPrefixes?.some((prefix) => pathname === prefix || pathname.startsWith(prefix))) {
      return true;
    }
    return link.exact ? pathname === link.href : pathname.startsWith(link.href);
  };

  useEffect(() => {
    if (!mobileMenuOpen) return;
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") setMobileMenuOpen(false);
    };
    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [mobileMenuOpen]);

  const getRoleNavLinks = (): NavLinkItem[] => {
    if (userRole === "head_admin") {
      return [
        {
          href: "/admin",
          label: "Admin Console",
          icon: Shield,
          exact: false,
          matchPrefixes: ["/admin"],
        },
        { href: "/my-learning", label: "My Learning", icon: BookOpen, exact: false, matchPrefixes: ["/my-learning", "/today", "/curriculum", "/plan"] },
        { href: "/assistant", label: "AI Assistant", icon: Bot, exact: true },
        { href: "/ideas", label: "Idea Board", icon: Lightbulb, exact: false },
        { href: "/community", label: "Problem Hub", icon: Code2, exact: true },
      ];
    }
    if (userRole === "college_admin") {
      return [
        { href: "/college/dashboard", label: "Campus Roster", icon: GraduationCap, exact: true },
        { href: "/assistant", label: "AI Assistant", icon: Bot, exact: true },
        { href: "/admin/shortlists", label: "Shortlists", icon: CheckCircle, exact: true },
        { href: "/college/ideas", label: "Ideas & Moderation", icon: Lightbulb, exact: true },
        { href: "/community", label: "Problem Hub", icon: Code2, exact: true },
      ];
    }
    if (userRole === "hr") {
      return [
        { href: "/hr/dashboard", label: "Recruiter Hub", icon: Briefcase, exact: true },
        { href: "/hr/requests/new", label: "Post Drive", icon: Plus, exact: true },
      ];
    }
    if (userRole === "hr_pending") {
      return [
        { href: "/hr/pending", label: "Verification Status", icon: Clock, exact: true },
      ];
    }
    if (userRole === "student" && admissionStatus !== "APPROVED") {
      return [
        { href: "/pending-approval", label: "Approval Status", icon: Clock, exact: true },
      ];
    }
    // student default — complete end-to-end learning & career journey
    return [
      { href: "/dashboard", label: "Dashboard", icon: LayoutDashboard, exact: true },
      {
        href: "/my-learning",
        label: "My Learning",
        title: "Today, Weekly Plan and Full Syllabus in one place",
        icon: BookOpen,
        exact: false,
        matchPrefixes: ["/my-learning", "/today", "/curriculum", "/plan"],
      },
      { href: "/projects", label: "Projects", icon: FolderKanban, exact: false },
      {
        href: "/portfolio",
        label: "Portfolio",
        title: "Verified Portfolio & Credentials",
        icon: Award,
        exact: false,
        matchPrefixes: ["/portfolio", "/verify"],
      },
      { href: "/recruitment", label: "Placements", icon: Briefcase, exact: false },
      { href: "/ideas", label: "Ideas", icon: Lightbulb, exact: false },
      { href: "/community", label: "Community", icon: Code2, exact: true },
      { href: "/assistant", label: "AI Assistant", icon: Bot, exact: true },
      { href: "/profile", label: "Profile", icon: User, exact: true },
    ];
  };

  const roleLinks = isLoggedIn ? getRoleNavLinks() : [];

  return (
    <header className="border-b border-slate-200/90 bg-white/95 backdrop-blur shadow-2xs sticky top-0 z-50">
      <div className="max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between gap-4">
        {/* Brand Logo */}
        <Link href="/" className="flex items-center gap-2 shrink-0 group">
          <div className="w-8 h-8 rounded-lg bg-indigo-600 flex items-center justify-center text-white font-bold text-lg shadow-xs group-hover:bg-indigo-700 transition-colors">
            O
          </div>
          <span className="font-bold text-lg xl:text-xl tracking-tight text-slate-900">
            Opportunity<span className="text-indigo-600">AI</span>
          </span>
        </Link>

        {/* Desktop Navigation Links (>= 1280px) */}
        <nav aria-label="Primary navigation" className="hidden xl:flex items-center gap-0.5 2xl:gap-1 min-w-0">
          {isLoggedIn ? (
            <>
              {mustChangePassword && (
                <Link
                  href="/change-password"
                  className="inline-flex items-center gap-1.5 text-xs font-semibold px-2.5 py-1 bg-amber-50 text-amber-800 rounded-full border border-amber-300 animate-pulse mr-1 whitespace-nowrap shrink-0"
                >
                  <KeyRound className="w-3.5 h-3.5 text-amber-600" />
                  <span>Update Password</span>
                </Link>
              )}

              {roleLinks.map((link) => {
                const Icon = link.icon;
                const isActive = isLinkActive(link);
                return (
                  <Link
                    key={link.href}
                    href={link.href}
                    title={link.title || link.label}
                    aria-current={isActive ? "page" : undefined}
                    className={`inline-flex items-center gap-1 text-xs font-semibold px-2 2xl:px-2.5 py-1.5 rounded-lg transition-colors whitespace-nowrap shrink-0 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 ${
                      isActive
                        ? "bg-indigo-50 text-indigo-700 border border-indigo-200/80 shadow-2xs"
                        : "text-slate-600 hover:text-slate-900 hover:bg-slate-100/80"
                    }`}
                  >
                    <Icon className={`w-3.5 h-3.5 ${isActive ? "text-indigo-600" : "text-slate-500"}`} />
                    <span>{link.label}</span>
                  </Link>
                );
              })}

              <Link
                href="/settings"
                title="Settings"
                aria-label="Settings"
                aria-current={pathname === "/settings" ? "page" : undefined}
                className={`inline-flex items-center justify-center p-2 rounded-lg transition-colors shrink-0 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 ${
                  pathname === "/settings"
                    ? "bg-indigo-50 text-indigo-700 border border-indigo-200/80 shadow-2xs"
                    : "text-slate-600 hover:text-slate-900 hover:bg-slate-100/80"
                }`}
              >
                <Settings className={`w-4 h-4 ${pathname === "/settings" ? "text-indigo-600" : "text-slate-500"}`} />
                <span className="sr-only">Settings</span>
              </Link>

              <div className="pl-1 pr-1 border-l border-slate-200 shrink-0">
                <NotificationBell />
              </div>

              <button
                onClick={handleLogout}
                className="inline-flex items-center gap-1 text-xs font-semibold text-rose-700 hover:text-rose-800 bg-rose-50 hover:bg-rose-100/80 border border-rose-200/80 px-2.5 py-1.5 rounded-lg transition-colors shadow-2xs whitespace-nowrap shrink-0 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-rose-500"
              >
                <LogOut className="w-3.5 h-3.5 text-rose-600" />
                <span>Log Out</span>
              </button>
            </>
          ) : (
            <>
              <Link
                href="/login"
                className="inline-flex items-center gap-1.5 text-xs font-semibold text-slate-700 hover:text-slate-900 hover:bg-slate-100/80 px-3 py-1.5 rounded-lg transition-colors whitespace-nowrap shrink-0"
              >
                <LogIn className="w-3.5 h-3.5 text-slate-500" />
                <span>Log In</span>
              </Link>
              <Link
                href="/signup"
                className="inline-flex items-center gap-1.5 text-xs font-semibold text-white bg-indigo-600 hover:bg-indigo-700 px-3.5 py-1.5 rounded-lg transition-colors shadow-xs whitespace-nowrap shrink-0"
              >
                <UserPlus className="w-3.5 h-3.5" />
                <span>Sign Up</span>
              </Link>
            </>
          )}
        </nav>

        {/* Mobile & Tablet Header Right Controls (< 1280px) */}
        <div className="flex xl:hidden items-center gap-2">
          {isLoggedIn && <NotificationBell />}
          <button
            onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
            aria-label="Toggle navigation menu"
            aria-expanded={mobileMenuOpen}
            aria-controls="mobile-nav-drawer"
            className="p-2 text-slate-700 hover:text-slate-900 hover:bg-slate-100 rounded-lg transition-colors border border-slate-200/80 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500"
          >
            {mobileMenuOpen ? <X className="w-5 h-5 text-slate-700" /> : <Menu className="w-5 h-5 text-slate-700" />}
          </button>
        </div>
      </div>

      {/* Mobile & Tablet Drawer / Dropdown Navigation (< 1280px) */}
      {mobileMenuOpen && (
        <div id="mobile-nav-drawer" className="xl:hidden border-t border-slate-200/90 bg-white px-4 py-3.5 space-y-1.5 shadow-lg max-h-[calc(100vh-4rem)] overflow-y-auto">
          {isLoggedIn ? (
            <>
              {mustChangePassword && (
                <Link
                  href="/change-password"
                  onClick={() => setMobileMenuOpen(false)}
                  className="flex items-center gap-2 text-xs font-semibold px-3 py-2 bg-amber-50 text-amber-800 rounded-lg border border-amber-300"
                >
                  <KeyRound className="w-4 h-4 text-amber-600" />
                  <span>Update Password Required</span>
                </Link>
              )}

              {roleLinks.map((link) => {
                const Icon = link.icon;
                const isActive = isLinkActive(link);
                return (
                  <Link
                    key={link.href}
                    href={link.href}
                    aria-current={isActive ? "page" : undefined}
                    onClick={() => setMobileMenuOpen(false)}
                    className={`flex items-center gap-2.5 text-sm font-semibold px-3 py-2 rounded-lg transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 ${
                      isActive
                        ? "bg-indigo-50 text-indigo-700 border border-indigo-200/80"
                        : "text-slate-700 hover:bg-slate-50"
                    }`}
                  >
                    <Icon className={`w-4 h-4 ${isActive ? "text-indigo-600" : "text-slate-500"}`} />
                    <span>{link.title || link.label}</span>
                  </Link>
                );
              })}

              <Link
                href="/settings"
                onClick={() => setMobileMenuOpen(false)}
                className={`flex items-center gap-2.5 text-sm font-semibold px-3 py-2 rounded-lg transition-colors ${
                  pathname === "/settings"
                    ? "bg-indigo-50 text-indigo-700 border border-indigo-200/80"
                    : "text-slate-700 hover:bg-slate-50"
                }`}
              >
                <Settings className={`w-4 h-4 ${pathname === "/settings" ? "text-indigo-600" : "text-slate-500"}`} />
                <span>Settings</span>
              </Link>

              <div className="pt-2 border-t border-slate-100">
                <button
                  onClick={handleLogout}
                  className="w-full flex items-center justify-center gap-2 text-sm font-semibold text-rose-700 bg-rose-50 hover:bg-rose-100 border border-rose-200/80 px-3 py-2 rounded-lg transition-colors"
                >
                  <LogOut className="w-4 h-4 text-rose-600" />
                  <span>Log Out</span>
                </button>
              </div>
            </>
          ) : (
            <div className="grid grid-cols-2 gap-2 pt-1">
              <Link
                href="/login"
                onClick={() => setMobileMenuOpen(false)}
                className="flex items-center justify-center gap-1.5 text-sm font-semibold text-slate-700 bg-slate-50 hover:bg-slate-100 border border-slate-200/80 px-3 py-2 rounded-lg transition-colors"
              >
                <LogIn className="w-4 h-4 text-slate-500" />
                <span>Log In</span>
              </Link>
              <Link
                href="/signup"
                onClick={() => setMobileMenuOpen(false)}
                className="flex items-center justify-center gap-1.5 text-sm font-semibold text-white bg-indigo-600 hover:bg-indigo-700 px-3 py-2 rounded-lg transition-colors shadow-xs"
              >
                <UserPlus className="w-4 h-4" />
                <span>Sign Up</span>
              </Link>
            </div>
          )}
        </div>
      )}
    </header>
  );
}
