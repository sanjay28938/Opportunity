"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import NotificationBell from "./NotificationBell";
import { GraduationCap, Calendar, Lightbulb } from "lucide-react";

export default function CollegeNav({ collegeName }: { collegeName?: string }) {
  const pathname = usePathname();

  const links = [
    { href: "/college/dashboard", label: "Campus Roster & Placement Analytics", icon: GraduationCap },
    { href: "/college/cohorts", label: "Cohorts & Test Calendar", icon: Calendar },
    { href: "/college/ideas", label: "Idea Board & Moderation", icon: Lightbulb },
  ];

  return (
    <div className="bg-white border-b border-slate-200/90 -mt-6 -mx-4 sm:-mx-6 lg:-mx-8 mb-8 px-4 sm:px-6 lg:px-8 py-2.5 shadow-2xs">
      <div className="max-w-7xl mx-auto flex flex-col md:flex-row items-start md:items-center justify-between gap-3">
        <div className="flex items-center gap-2 shrink-0">
          <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md bg-teal-50 border border-teal-200/80 text-teal-800 text-xs font-semibold tracking-wide uppercase font-mono">
            <GraduationCap className="w-3.5 h-3.5 text-teal-600" />
            <span>{collegeName ? `${collegeName} · College Admin` : "College Admin Portal"}</span>
          </span>
        </div>

        <div className="flex items-center gap-3 w-full md:w-auto justify-between md:justify-end min-w-0">
          <nav className="flex items-center gap-1.5 sm:gap-2 overflow-x-auto pb-1 md:pb-0 [scrollbar-width:none] [-ms-overflow-style:none] [&::-webkit-scrollbar]:hidden w-full md:w-auto">
            {links.map((link) => {
              const Icon = link.icon;
              const isActive = pathname === link.href;
              return (
                <Link
                  key={link.href}
                  href={link.href}
                  className={`inline-flex items-center gap-1.5 text-xs font-semibold px-3 py-1.5 rounded-lg transition-colors shrink-0 ${
                    isActive
                      ? "bg-teal-50 text-teal-800 border border-teal-200/90 shadow-2xs"
                      : "text-slate-600 hover:text-slate-900 hover:bg-slate-50 border border-transparent"
                  }`}
                >
                  <Icon className={`w-3.5 h-3.5 ${isActive ? "text-teal-600" : "text-slate-500"}`} />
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
