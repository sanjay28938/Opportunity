"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { Bot } from "lucide-react";
import { isAuthenticated, getUser } from "@/lib/auth";

const ALLOWED_AGENT_ROLES = new Set(["student", "college_admin", "head_admin"]);
const HIDDEN_ROUTES = ["/login", "/signup", "/forgot-password", "/reset-password", "/pending-approval", "/agents", "/change-password", "/privacy"];

export default function AgentDockButton() {
  const pathname = usePathname();
  const [visible, setVisible] = useState(false);

  useEffect(() => {
    const loggedIn = isAuthenticated();
    const user = getUser();
    if (
      !loggedIn ||
      !user ||
      !ALLOWED_AGENT_ROLES.has(user.role) ||
      (user.role === "student" && user.admission_status && user.admission_status !== "APPROVED")
    ) {
      setVisible(false);
      return;
    }
    const hide = HIDDEN_ROUTES.some((r) => pathname === r || pathname.startsWith("/verify"));
    setVisible(!hide);
  }, [pathname]);

  if (!visible) return null;

  return (
    <Link
      href={`/agents?route=${encodeURIComponent(pathname || "/dashboard")}`}
      aria-label="Open Multi-Agent Control Plane"
      className="fixed bottom-5 right-5 z-40 inline-flex items-center gap-2 rounded-full bg-indigo-600 hover:bg-indigo-700 text-white px-4 py-2.5 text-xs font-semibold shadow-lg border border-indigo-500/40 transition-colors focus:outline-none focus:ring-2 focus:ring-indigo-500/40"
    >
      <Bot className="w-4 h-4 shrink-0" />
      <span>Agent Console</span>
    </Link>
  );
}
