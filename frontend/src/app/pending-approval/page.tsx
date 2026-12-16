"use client";

import { useCallback, useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { admissionApi, authApi, profileApi } from "@/lib/api";
import { clearSession, setUser } from "@/lib/auth";
import { StudentAdmissionStatusResponse } from "@/types";
import Card from "@/components/ui/Card";
import Button from "@/components/ui/Button";
import AlertBanner from "@/components/ui/AlertBanner";
import {
  Building2,
  CheckCircle2,
  Clock,
  Hash,
  LogOut,
  RefreshCw,
  ShieldAlert,
  UserCheck,
  XCircle,
  ArrowRight,
} from "lucide-react";

export default function PendingApprovalPage() {
  const router = useRouter();
  const [statusData, setStatusData] = useState<StudentAdmissionStatusResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const loadStatus = useCallback(
    async (isManualRefresh = false) => {
      try {
        if (isManualRefresh) setRefreshing(true);
        else setLoading(true);
        setError(null);

        const [me, admStatus] = await Promise.all([
          authApi.getMe(),
          admissionApi.getMyStatus(),
        ]);
        setUser(me);
        setStatusData(admStatus);

        if (me.role !== "student") {
          router.replace("/dashboard");
          return;
        }
      } catch (err: any) {
        if (err?.status === 401) {
          clearSession();
          router.replace("/login");
          return;
        }
        setError(err?.message || "Unable to load admission status.");
      } finally {
        setLoading(false);
        setRefreshing(false);
      }
    },
    [router]
  );

  useEffect(() => {
    loadStatus(false);
  }, [loadStatus]);

  const handleContinueAfterApproval = async () => {
    try {
      const profile = await profileApi.getProfile().catch(() => null);
      if (profile && profile.onboarding_completed) {
        router.push("/dashboard");
      } else {
        router.push("/onboarding");
      }
    } catch {
      router.push("/onboarding");
    }
  };

  const handleLogout = async () => {
    try {
      await authApi.logout();
    } catch {
      // Clear local session state even if server token already invalidated
    }
    clearSession();
    router.replace("/login");
  };

  if (loading) {
    return (
      <div className="min-h-[60vh] flex items-center justify-center">
        <div className="text-center space-y-3">
          <div className="w-10 h-10 border-4 border-indigo-200 border-t-indigo-600 rounded-full animate-spin mx-auto" />
          <p className="text-sm font-semibold text-slate-600">Checking your admission status...</p>
        </div>
      </div>
    );
  }

  const admStatus = statusData?.admission_status || "PENDING_APPROVAL";

  const statusMeta =
    admStatus === "APPROVED"
      ? {
          title: "Admission Approved",
          subtitle: "Your college mapping and learning access are now active.",
          icon: CheckCircle2,
          iconWrap: "bg-emerald-50 border-emerald-200 text-emerald-600",
          badge: "bg-emerald-50 text-emerald-700 border-emerald-200",
        }
      : admStatus === "REJECTED"
      ? {
          title: "Application Not Approved",
          subtitle: "Onboarding and learning access remain locked for this account.",
          icon: XCircle,
          iconWrap: "bg-rose-50 border-rose-200 text-rose-600",
          badge: "bg-rose-50 text-rose-700 border-rose-200",
        }
      : admStatus === "SUSPENDED"
      ? {
          title: "Student Access Suspended",
          subtitle: "Your approval is currently paused by platform administration.",
          icon: ShieldAlert,
          iconWrap: "bg-rose-50 border-rose-200 text-rose-600",
          badge: "bg-rose-50 text-rose-700 border-rose-200",
        }
      : {
          title: "Awaiting Head Admin Approval",
          subtitle:
            "Your registration has been submitted. Onboarding, diagnostics, and learning sets stay locked until verified.",
          icon: Clock,
          iconWrap: "bg-amber-50 border-amber-200 text-amber-600",
          badge: "bg-amber-50 text-amber-800 border-amber-200",
        };

  const StatusIcon = statusMeta.icon;

  return (
    <div className="max-w-xl mx-auto my-8 sm:my-12 px-4">
      <Card className="border-slate-200/90 shadow-xs" padding="lg">
        <div className="text-center mb-6">
          <div
            className={`w-14 h-14 rounded-2xl border flex items-center justify-center mx-auto mb-3 shadow-2xs ${statusMeta.iconWrap}`}
          >
            <StatusIcon className="w-7 h-7" />
          </div>
          <span
            className={`inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-mono font-bold uppercase tracking-wider border mb-2 ${statusMeta.badge}`}
          >
            {admStatus.replace(/_/g, " ")}
          </span>
          <h1 className="text-2xl font-extrabold text-slate-900 tracking-tight">
            {statusMeta.title}
          </h1>
          <p className="text-sm text-slate-500 mt-1.5 leading-relaxed">{statusMeta.subtitle}</p>
        </div>

        {error && (
          <div className="mb-4">
            <AlertBanner variant="error" onDismiss={() => setError(null)}>
              {error}
            </AlertBanner>
          </div>
        )}

        {statusData && (
          <div className="space-y-4">
            <div
              className={`p-4 rounded-2xl border text-xs sm:text-sm leading-relaxed ${
                admStatus === "APPROVED"
                  ? "bg-emerald-50/70 border-emerald-200 text-emerald-900"
                  : admStatus === "PENDING_APPROVAL"
                  ? "bg-amber-50/70 border-amber-200 text-amber-900"
                  : "bg-rose-50/70 border-rose-200 text-rose-900"
              }`}
            >
              {statusData.message}
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 bg-slate-50 p-4 rounded-2xl border border-slate-200/80 text-xs">
              <div>
                <span className="text-slate-400 font-semibold uppercase tracking-wider block">
                  Applicant Name
                </span>
                <span className="text-slate-900 font-bold text-sm mt-0.5 flex items-center gap-1.5">
                  <UserCheck className="w-3.5 h-3.5 text-indigo-600" />
                  <span>{statusData.full_name}</span>
                </span>
              </div>
              <div>
                <span className="text-slate-400 font-semibold uppercase tracking-wider block">
                  University Reg. Number
                </span>
                <span className="text-slate-900 font-mono font-bold text-sm mt-0.5 flex items-center gap-1.5">
                  <Hash className="w-3.5 h-3.5 text-indigo-600" />
                  <span>{statusData.university_registration_number || "Not recorded"}</span>
                </span>
              </div>
              <div>
                <span className="text-slate-400 font-semibold uppercase tracking-wider block">
                  Submitted Campus Code
                </span>
                <span className="text-indigo-700 font-mono font-bold text-sm mt-0.5 block">
                  {statusData.submitted_college_code || "Pending verification"}
                </span>
              </div>
              <div>
                <span className="text-slate-400 font-semibold uppercase tracking-wider block">
                  Assigned Institution
                </span>
                <span className="text-slate-900 font-semibold text-sm mt-0.5 flex items-center gap-1.5">
                  <Building2 className="w-3.5 h-3.5 text-teal-600" />
                  <span>{statusData.college_name || "Awaiting backend assignment"}</span>
                </span>
              </div>
            </div>

            {statusData.decision_reason && (
              <div className="p-3.5 rounded-xl bg-slate-50 border border-slate-200 text-xs text-slate-700">
                <span className="font-bold text-slate-900 block mb-0.5">Administrator Note</span>
                <span>{statusData.decision_reason}</span>
              </div>
            )}
          </div>
        )}

        <div className="mt-6 pt-5 border-t border-slate-100 flex flex-col sm:flex-row items-center justify-between gap-3">
          {admStatus === "APPROVED" ? (
            <Button
              variant="primary"
              size="md"
              className="w-full sm:w-auto"
              onClick={handleContinueAfterApproval}
              rightIcon={<ArrowRight className="w-4 h-4" />}
            >
              Start Onboarding &amp; Learning
            </Button>
          ) : (
            <Button
              variant="secondary"
              size="md"
              className="w-full sm:w-auto"
              isLoading={refreshing}
              onClick={() => loadStatus(true)}
              leftIcon={<RefreshCw className="w-4 h-4" />}
            >
              Check Updated Status
            </Button>
          )}

          <Button
            variant="outline"
            size="md"
            className="w-full sm:w-auto text-rose-700 border-rose-200 hover:bg-rose-50"
            onClick={handleLogout}
            leftIcon={<LogOut className="w-4 h-4" />}
          >
            Sign Out
          </Button>
        </div>
      </Card>
    </div>
  );
}
