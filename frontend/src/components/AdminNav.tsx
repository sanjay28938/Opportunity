"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useState } from "react";
import {
  LayoutDashboard,
  Compass,
  Building2,
  Users,
  CheckSquare,
  Award,
  ScrollText,
  HelpCircle,
  Shield,
  Briefcase,
  CheckCircle,
  ChevronDown,
} from "lucide-react";

const ADMIN_LINKS = [
  { href: "/admin", label: "Overview", icon: LayoutDashboard },
  { href: "/admin/syllabus", label: "Roadmap & Domains", icon: Compass },
  { href: "/admin/colleges", label: "Colleges", icon: Building2 },
  { href: "/admin/admins", label: "Administrators", icon: Users },
  { href: "/admin/approvals", label: "Approvals", icon: CheckSquare },
  { href: "/admin/milestones", label: "Milestone Exams", icon: Award },
  { href: "/admin/audit", label: "Audit Trail", icon: ScrollText },
  { href: "/admin/test-sets", label: "Question Bank", icon: HelpCircle },
  { href: "/admin/hr-approvals", label: "HR Approvals", icon: Briefcase },
  { href: "/admin/shortlists", label: "Shortlists", icon: CheckCircle },
];

export default function AdminNav() {
  const pathname = usePathname();
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  useEffect(() => {
    setMobileMenuOpen(false);
  }, [pathname]);

  const activeLink =
    ADMIN_LINKS.find((link) =>
      link.href === "/admin" ? pathname === "/admin" : pathname === link.href || pathname.startsWith(`${link.href}/`)
    ) || ADMIN_LINKS[0];

  const ActiveIcon = activeLink.icon;

  return (
    <nav
      aria-label="Head Admin sections"
      className="bg-white rounded-2xl border border-slate-200/80 shadow-2xs p-2 mb-6"
    >
      {/* Mobile collapsible section switcher (< 640px) */}
      <div className="sm:hidden">
        <button
          type="button"
          onClick={() => setMobileMenuOpen((prev) => !prev)}
          aria-expanded={mobileMenuOpen}
          aria-controls="admin-mobile-nav"
          className="w-full flex items-center justify-between gap-2 px-3 py-2 rounded-xl bg-slate-50 border border-slate-200/80 text-xs font-semibold text-slate-800 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500"
        >
          <span className="inline-flex items-center gap-2 min-w-0">
            <Shield className="w-3.5 h-3.5 text-indigo-600 shrink-0" />
            <span className="text-slate-500 font-normal">Section:</span>
            <ActiveIcon className="w-3.5 h-3.5 text-indigo-600 shrink-0" />
            <span className="truncate font-bold text-slate-900">{activeLink.label}</span>
          </span>
          <ChevronDown
            className={`w-4 h-4 text-slate-500 shrink-0 transition-transform ${
              mobileMenuOpen ? "rotate-180" : ""
            }`}
          />
        </button>

        {mobileMenuOpen && (
          <div id="admin-mobile-nav" className="mt-2 grid grid-cols-2 gap-1.5 pt-2 border-t border-slate-100">
            {ADMIN_LINKS.map((link) => {
              const Icon = link.icon;
              const isActive =
                link.href === "/admin"
                  ? pathname === "/admin"
                  : pathname === link.href || pathname.startsWith(`${link.href}/`);
              return (
                <Link
                  key={link.href}
                  href={link.href}
                  data-active={isActive ? "true" : "false"}
                  aria-current={isActive ? "page" : undefined}
                  onClick={() => setMobileMenuOpen(false)}
                  className={`inline-flex items-center gap-1.5 text-xs font-semibold px-2.5 py-2 rounded-xl transition-colors min-w-0 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 ${
                    isActive
                      ? "bg-indigo-50 text-indigo-700 border border-indigo-200/90"
                      : "text-slate-600 hover:text-slate-900 hover:bg-slate-50 border border-transparent"
                  }`}
                >
                  <Icon className={`w-3.5 h-3.5 shrink-0 ${isActive ? "text-indigo-600" : "text-slate-500"}`} />
                  <span className="truncate">{link.label}</span>
                </Link>
              );
            })}
          </div>
        )}
      </div>

      {/* Tablet & Desktop cohesive wrapping sub-navigation (>= 640px) — zero clipped items */}
      <div className="hidden sm:flex flex-wrap items-center gap-1">
        {ADMIN_LINKS.map((link) => {
          const Icon = link.icon;
          const isActive =
            link.href === "/admin"
              ? pathname === "/admin"
              : pathname === link.href || pathname.startsWith(`${link.href}/`);
          return (
            <Link
              key={link.href}
              href={link.href}
              data-active={isActive ? "true" : "false"}
              aria-current={isActive ? "page" : undefined}
              className={`inline-flex items-center gap-1.5 text-xs font-semibold px-2.5 py-1.5 rounded-xl transition-colors whitespace-nowrap focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 ${
                isActive
                  ? "bg-indigo-50 text-indigo-700 border border-indigo-200/90 shadow-2xs"
                  : "text-slate-600 hover:text-slate-900 hover:bg-slate-50 border border-transparent"
              }`}
            >
              <Icon className={`w-3.5 h-3.5 shrink-0 ${isActive ? "text-indigo-600" : "text-slate-500"}`} />
              <span>{link.label}</span>
            </Link>
          );
        })}
      </div>
    </nav>
  );
}
