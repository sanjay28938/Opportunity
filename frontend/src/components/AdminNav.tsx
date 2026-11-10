"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import NotificationBell from "./NotificationBell";

export default function AdminNav() {
  const pathname = usePathname();

  const links = [
    { href: "/admin", label: "📊 Overview" },
    { href: "/admin/syllabus", label: "🗺️ Roadmap & Domains" },
    { href: "/admin/colleges", label: "🏛️ Colleges" },
    { href: "/admin/admins", label: "👤 Administrators" },
    { href: "/admin/approvals", label: "📋 Approvals" },
    { href: "/admin/milestones", label: "🎯 Milestone Exams" },
    { href: "/admin/audit", label: "🛡️ Audit Trail" },
    { href: "/admin/test-sets", label: "📝 Question Bank" },
  ];

  return (
    <div className="bg-slate-900 border-b border-slate-800 -mt-6 -mx-4 sm:-mx-6 lg:-mx-8 mb-8 px-4 sm:px-6 lg:px-8 py-3.5">
      <div className="max-w-7xl mx-auto flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3">
        <div className="flex items-center gap-2">
          <span className="w-2.5 h-2.5 rounded-full bg-emerald-400 animate-pulse" />
          <span className="text-xs font-mono font-bold uppercase tracking-wider text-slate-300">
            Head Admin Console
          </span>
        </div>

        <div className="flex items-center gap-3 w-full sm:w-auto justify-between sm:justify-end">
          <nav className="flex items-center gap-1.5 sm:gap-2 overflow-x-auto pb-1 sm:pb-0 [scrollbar-width:none] [-ms-overflow-style:none] [&::-webkit-scrollbar]:hidden">
            {links.map((link) => {
              const isActive = pathname === link.href;
              return (
                <Link
                  key={link.href}
                  href={link.href}
                  className={`text-xs font-semibold px-3 py-1.5 rounded-lg transition shrink-0 ${
                    isActive
                      ? "bg-indigo-600 text-white shadow-2xs"
                      : "text-slate-400 hover:text-white hover:bg-slate-800"
                  }`}
                >
                  {link.label}
                </Link>
              );
            })}
          </nav>
          <div className="border-l border-slate-800 pl-2">
            <NotificationBell />
          </div>
        </div>
      </div>
    </div>
  );
}
