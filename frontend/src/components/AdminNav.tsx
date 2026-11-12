"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import NotificationBell from "./NotificationBell";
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
} from "lucide-react";

export default function AdminNav() {
  const pathname = usePathname();

  const links = [
    { href: "/admin", label: "Overview", icon: LayoutDashboard },
    { href: "/admin/syllabus", label: "Roadmap & Domains", icon: Compass },
    { href: "/admin/colleges", label: "Colleges", icon: Building2 },
    { href: "/admin/admins", label: "Administrators", icon: Users },
    { href: "/admin/approvals", label: "Approvals", icon: CheckSquare },
    { href: "/admin/milestones", label: "Milestone Exams", icon: Award },
    { href: "/admin/audit", label: "Audit Trail", icon: ScrollText },
    { href: "/admin/test-sets", label: "Question Bank", icon: HelpCircle },
  ];

  return (
    <div className="bg-white border-b border-slate-200/90 -mt-6 -mx-4 sm:-mx-6 lg:-mx-8 mb-8 px-4 sm:px-6 lg:px-8 py-2.5 shadow-2xs">
      <div className="max-w-7xl mx-auto flex flex-col md:flex-row items-start md:items-center justify-between gap-3">
        <div className="flex items-center gap-2 shrink-0">
          <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md bg-indigo-50 border border-indigo-200/80 text-indigo-700 text-xs font-semibold tracking-wide uppercase font-mono">
            <Shield className="w-3.5 h-3.5 text-indigo-600" />
            <span>Head Admin Console</span>
          </span>
        </div>

        <div className="flex items-center gap-3 w-full md:w-auto justify-between md:justify-end min-w-0">
          <nav className="flex items-center gap-1 sm:gap-1.5 overflow-x-auto pb-1 md:pb-0 [scrollbar-width:none] [-ms-overflow-style:none] [&::-webkit-scrollbar]:hidden w-full md:w-auto">
            {links.map((link) => {
              const Icon = link.icon;
              const isActive = pathname === link.href;
              return (
                <Link
                  key={link.href}
                  href={link.href}
                  className={`inline-flex items-center gap-1.5 text-xs font-semibold px-2.5 sm:px-3 py-1.5 rounded-lg transition-colors shrink-0 ${
                    isActive
                      ? "bg-indigo-50 text-indigo-700 border border-indigo-200/90 shadow-2xs"
                      : "text-slate-600 hover:text-slate-900 hover:bg-slate-50 border border-transparent"
                  }`}
                >
                  <Icon className={`w-3.5 h-3.5 ${isActive ? "text-indigo-600" : "text-slate-500"}`} />
                  <span>{link.label}</span>
                </Link>
              );
            })}
          </nav>
          <div className="hidden md:block border-l border-slate-200 pl-2 shrink-0">
            <NotificationBell />
          </div>
        </div>
      </div>
    </div>
  );
}
