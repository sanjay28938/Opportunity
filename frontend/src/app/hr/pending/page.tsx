"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { authApi } from "@/lib/api";
import { getUser, clearSession } from "@/lib/auth";
import Card from "@/components/ui/Card";
import Button from "@/components/ui/Button";
import { Clock, Building2, ShieldCheck, Mail, LogOut, RefreshCw } from "lucide-react";

export default function HRPendingPage() {
  const router = useRouter();
  const [user, setUserState] = useState<any>(null);

  useEffect(() => {
    const u = getUser();
    if (!u) {
      router.push("/login");
      return;
    }
    if (u.role === "hr") {
      router.push("/hr/dashboard");
      return;
    }
    setUserState(u);
  }, [router]);

  const handleLogout = async () => {
    try {
      await authApi.logout();
    } catch {
      // Clear local session even if server token already expired
    }
    clearSession();
    router.push("/login");
  };

  return (
    <div className="max-w-xl mx-auto my-12 px-4">
      <Card className="border-slate-200/90 shadow-sm" padding="lg">
        <div className="text-center">
          <div className="w-16 h-16 rounded-2xl bg-amber-50 border border-amber-200/80 flex items-center justify-center mx-auto mb-4">
            <Clock className="w-8 h-8 text-amber-600 animate-pulse" />
          </div>
          <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-bold bg-amber-100/70 text-amber-800 mb-2">
            Verification Pending
          </span>
          <h1 className="text-2xl font-extrabold text-slate-900 tracking-tight">
            Institutional Access Review
          </h1>
          <p className="text-sm text-slate-600 mt-2 max-w-md mx-auto leading-relaxed">
            Welcome, <span className="font-semibold text-slate-900">{user?.full_name || "Recruiter"}</span>. Your corporate recruitment access request is currently undergoing administrator verification.
          </p>
        </div>

        <div className="mt-6 p-4 bg-slate-50 border border-slate-200/80 rounded-2xl space-y-3 text-xs text-slate-600">
          <div className="flex items-center gap-2 font-bold text-slate-900">
            <ShieldCheck className="w-4 h-4 text-indigo-600" />
            <span>Verification Checklist in Progress</span>
          </div>
          <div className="space-y-2">
            <div className="flex items-start gap-2">
              <span className="text-amber-600 font-bold">•</span>
              <span><strong>Corporate Identity:</strong> Validation of business domain, official email, and corporate presence.</span>
            </div>
            <div className="flex items-start gap-2">
              <span className="text-amber-600 font-bold">•</span>
              <span><strong>Campus Placement Authorization:</strong> Establishing authorized access to partner college talent pools.</span>
            </div>
            <div className="flex items-start gap-2">
              <span className="text-amber-600 font-bold">•</span>
              <span><strong>Platform Governance:</strong> Ensuring candidate data privacy and fair recruitment practices.</span>
            </div>
          </div>
        </div>

        <div className="mt-6 flex flex-col sm:flex-row gap-3">
          <Button
            variant="outline"
            size="md"
            className="flex-1"
            leftIcon={<RefreshCw className="w-4 h-4" />}
            onClick={() => window.location.reload()}
          >
            Check Status
          </Button>
          <Button
            variant="ghost"
            size="md"
            className="flex-1 text-slate-600 hover:text-rose-600"
            leftIcon={<LogOut className="w-4 h-4" />}
            onClick={handleLogout}
          >
            Sign Out
          </Button>
        </div>
      </Card>
    </div>
  );
}
