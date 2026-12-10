"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useCallback, useEffect, useRef, useState } from "react";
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
  Activity,
  ChevronLeft,
  ChevronRight,
} from "lucide-react";

export default function AdminNav() {
  const pathname = usePathname();
  const navRef = useRef<HTMLElement>(null);
  const [canScrollLeft, setCanScrollLeft] = useState(false);
  const [canScrollRight, setCanScrollRight] = useState(false);

  const checkScroll = useCallback(() => {
    const nav = navRef.current;
    if (!nav) return;
    const { scrollLeft, scrollWidth, clientWidth } = nav;
    // 4px tolerance for subpixel rounding across display scalings
    setCanScrollLeft(scrollLeft > 4);
    setCanScrollRight(scrollLeft + clientWidth < scrollWidth - 4);
  }, []);

  const handleScroll = (direction: "left" | "right") => {
    const nav = navRef.current;
    if (!nav) return;
    const scrollAmount = direction === "left" ? -220 : 220;
    nav.scrollBy({ left: scrollAmount, behavior: "smooth" });
  };

  useEffect(() => {
    checkScroll();
    const handleResize = () => checkScroll();
    window.addEventListener("resize", handleResize);
    return () => window.removeEventListener("resize", handleResize);
  }, [checkScroll]);

  // Ensure active route is visible without disruptive jumps
  useEffect(() => {
    const nav = navRef.current;
    if (!nav) return;
    const activeEl = nav.querySelector<HTMLElement>('[data-active="true"]');
    if (activeEl) {
      const navRect = nav.getBoundingClientRect();
      const activeRect = activeEl.getBoundingClientRect();
      if (activeRect.left < navRect.left || activeRect.right > navRect.right) {
        activeEl.scrollIntoView({ behavior: "smooth", inline: "nearest", block: "nearest" });
      }
    }
    checkScroll();
  }, [pathname, checkScroll]);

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
          <div className="relative flex items-center min-w-0 w-full md:w-auto">
            {/* Left Scroll Indicator & Button */}
            <div
              className={`absolute left-0 top-0 bottom-0 z-10 flex items-center pl-0.5 bg-gradient-to-r from-white via-white/80 to-transparent pr-4 pointer-events-none transition-opacity duration-200 ${
                canScrollLeft ? "opacity-100" : "opacity-0"
              }`}
              aria-hidden={!canScrollLeft}
            >
              <button
                type="button"
                onClick={() => handleScroll("left")}
                disabled={!canScrollLeft}
                aria-label="Scroll navigation left"
                className={`p-1 rounded-full bg-white shadow-2xs border border-slate-200 text-slate-500 hover:text-indigo-600 hover:bg-slate-50 focus:outline-none focus:ring-2 focus:ring-indigo-500/25 transition-all ${
                  canScrollLeft ? "pointer-events-auto" : "pointer-events-none"
                }`}
              >
                <ChevronLeft className="w-3.5 h-3.5" />
              </button>
            </div>

            <nav
              ref={navRef}
              onScroll={checkScroll}
              aria-label="Admin sub-navigation"
              className="flex items-center gap-1 sm:gap-1.5 overflow-x-auto pb-1 md:pb-0 [scrollbar-width:none] [-ms-overflow-style:none] [&::-webkit-scrollbar]:hidden w-full md:w-auto scroll-smooth"
            >
              {links.map((link) => {
                const Icon = link.icon;
                const isActive = pathname === link.href;
                return (
                  <Link
                    key={link.href}
                    href={link.href}
                    data-active={isActive ? "true" : "false"}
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

            {/* Right Scroll Indicator & Button */}
            <div
              className={`absolute right-0 top-0 bottom-0 z-10 flex items-center justify-end pr-0.5 bg-gradient-to-l from-white via-white/80 to-transparent pl-4 pointer-events-none transition-opacity duration-200 ${
                canScrollRight ? "opacity-100" : "opacity-0"
              }`}
              aria-hidden={!canScrollRight}
            >
              <button
                type="button"
                onClick={() => handleScroll("right")}
                disabled={!canScrollRight}
                aria-label="Scroll navigation right"
                className={`p-1 rounded-full bg-white shadow-2xs border border-slate-200 text-slate-500 hover:text-indigo-600 hover:bg-slate-50 focus:outline-none focus:ring-2 focus:ring-indigo-500/25 transition-all ${
                  canScrollRight ? "pointer-events-auto" : "pointer-events-none"
                }`}
              >
                <ChevronRight className="w-3.5 h-3.5" />
              </button>
            </div>
          </div>

          <div className="hidden md:block border-l border-slate-200 pl-2 shrink-0">
            <NotificationBell />
          </div>
        </div>
      </div>
    </div>
  );
}
