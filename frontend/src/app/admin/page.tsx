"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { adminApi, admissionApi } from "@/lib/api";
import { getUser } from "@/lib/auth";
import AdminNav from "@/components/AdminNav";
import AdmissionsReviewSection from "@/components/admin/AdmissionsReviewSection";
import CollegeAccessSection from "@/components/admin/CollegeAccessSection";
import CrossCollegeRankingsSection from "@/components/admin/CrossCollegeRankingsSection";
import {
  College,
  HeadAdminOverviewResponse,
  HeadAdminHealthResponse,
  CollegeAnalyticsResponse,
} from "@/types";
import {
  Building2,
  Users,
  CheckCircle2,
  Clock,
  Download,
  ArrowRight,
  X,
  ShieldCheck,
  AlertCircle,
  Activity,
  UserCheck,
  Sliders,
  Trophy,
  LayoutDashboard,
} from "lucide-react";

export default function HeadAdminDashboardPage() {
  const router = useRouter();
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [activeSection, setActiveSection] = useState<"overview" | "admissions" | "access" | "rankings">("overview");

  useEffect(() => {
    if (typeof window === "undefined") return;
    const param = new URLSearchParams(window.location.search).get("section");
    if (param === "admissions" || param === "access" || param === "rankings" || param === "overview") {
      setActiveSection(param);
    }
  }, []);

  const selectSection = (nextSection: "overview" | "admissions" | "access" | "rankings") => {
    setActiveSection(nextSection);
    if (typeof window !== "undefined") {
      const url = new URL(window.location.href);
      if (nextSection === "overview") {
        url.searchParams.delete("section");
      } else {
        url.searchParams.set("section", nextSection);
      }
      window.history.replaceState({}, "", url.pathname + url.search);
    }
  };

  const [overview, setOverview] = useState<HeadAdminOverviewResponse | null>(null);
  const [health, setHealth] = useState<HeadAdminHealthResponse | null>(null);
  const [collegesList, setCollegesList] = useState<College[]>([]);
  const [pendingAdmissionsCount, setPendingAdmissionsCount] = useState(0);
  const [exporting, setExporting] = useState(false);

  // College Inspection Modal state (audited read-only view)
  const [inspectingCollegeId, setInspectingCollegeId] = useState<number | null>(null);
  const [inspectData, setInspectData] = useState<CollegeAnalyticsResponse | null>(null);
  const [inspectLoading, setInspectLoading] = useState(false);

  useEffect(() => {
    const user = getUser();
    if (!user) {
      router.push("/login");
      return;
    }
    if (user.role !== "head_admin") {
      router.push("/dashboard");
      return;
    }
    loadData();
  }, [router]);

  const loadData = async () => {
    try {
      setLoading(true);
      setError(null);
      const [ovRes, healthRes, colRes, admRes] = await Promise.all([
        adminApi.getHeadAdminOverview(),
        adminApi.getHeadAdminHealth(),
        adminApi.listColleges().catch(() => []),
        admissionApi.listApplications({ status: "PENDING_APPROVAL", page: 1, page_size: 1 }).catch(() => null),
      ]);
      setOverview(ovRes);
      setHealth(healthRes);
      setCollegesList(Array.isArray(colRes) ? colRes : []);
      if (admRes) {
        setPendingAdmissionsCount(admRes.pending_count);
      }
    } catch (err: any) {
      setError(err.message || "Failed to load head admin overview.");
    } finally {
      setLoading(false);
    }
  };

  const handleExportAll = async () => {
    try {
      setExporting(true);
      setError(null);
      await adminApi.downloadAllCollegesCsv();
    } catch (err: any) {
      setError(err.message || "Failed to export cross-college roster.");
    } finally {
      setExporting(false);
    }
  };

  const handleInspectCollege = async (collegeId: number) => {
    try {
      setInspectingCollegeId(collegeId);
      setInspectLoading(true);
      setError(null);
      const res = await adminApi.inspectCollegeDashboard(collegeId);
      setInspectData(res);
    } catch (err: any) {
      setError(err.message || "Failed to inspect college dashboard.");
      setInspectingCollegeId(null);
    } finally {
      setInspectLoading(false);
    }
  };

  const closeInspection = () => {
    setInspectingCollegeId(null);
    setInspectData(null);
  };

  if (loading) {
    return (
      <div className="max-w-7xl mx-auto py-12 px-4 text-center">
        <div className="w-10 h-10 border-4 border-indigo-200 border-t-indigo-600 rounded-full animate-spin mx-auto mb-4" />
        <p className="text-sm font-semibold text-slate-600">Loading Central System Dashboard...</p>
      </div>
    );
  }

  return (
    <div className="space-y-6 min-w-0">
      <AdminNav />

      {/* TOP HEADER */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 bg-white p-5 sm:p-7 rounded-3xl border border-slate-200/80 shadow-xs">
        <div>
          <div className="flex items-center gap-2 mb-1.5">
            <span className="w-2.5 h-2.5 rounded-full bg-emerald-500" />
            <span className="text-xs font-mono font-bold uppercase tracking-wider text-indigo-600">
              Platform Administration
            </span>
          </div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight">
            Institutional Network Overview
          </h1>
          <p className="text-sm text-slate-500 mt-1">
            Real-time multi-campus metrics, program progress, question bank health, and audit logs.
          </p>
        </div>

        <div className="flex items-center gap-3">
          <button
            onClick={handleExportAll}
            disabled={exporting}
            className="px-5 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-700 text-white text-sm font-semibold transition shadow-xs flex items-center gap-2 disabled:opacity-50"
          >
            {exporting ? (
              <>
                <div className="w-4 h-4 border-2 border-white/20 border-t-white rounded-full animate-spin" />
                <span>Generating CSV...</span>
              </>
            ) : (
              <>
                <Download className="w-4 h-4" />
                <span>Export All Colleges (CSV)</span>
              </>
            )}
          </button>
        </div>
      </div>

      {error && (
        <div className="p-4 rounded-2xl bg-rose-50 border border-rose-200 text-rose-700 text-sm font-medium flex items-center justify-between">
          <div className="flex items-center gap-2">
            <AlertCircle className="w-4 h-4 shrink-0 text-rose-600" />
            <span>{error}</span>
          </div>
          <button onClick={() => setError(null)} className="text-xs font-bold text-rose-700 hover:underline">
            Dismiss
          </button>
        </div>
      )}

      {/* INTEGRATED HEAD ADMIN WORKSPACE TABS */}
      <div
        role="tablist"
        aria-label="Head Admin dashboard views"
        className="flex flex-wrap items-center gap-1.5 sm:gap-2 bg-white p-2 rounded-2xl border border-slate-200/80 shadow-2xs"
      >
        {[
          { key: "overview", label: "Network Overview", icon: LayoutDashboard },
          {
            key: "admissions",
            label: `Student Admissions${pendingAdmissionsCount > 0 ? ` (${pendingAdmissionsCount})` : ""}`,
            icon: UserCheck,
          },
          { key: "access", label: "Domain & Set Releases", icon: Sliders },
          { key: "rankings", label: "College & Domain Rankings", icon: Trophy },
        ].map((tab) => {
          const Icon = tab.icon;
          const isActive = activeSection === tab.key;
          return (
            <button
              key={tab.key}
              type="button"
              role="tab"
              aria-selected={isActive}
              onClick={() => selectSection(tab.key as "overview" | "admissions" | "access" | "rankings")}
              className={`inline-flex items-center gap-2 px-3.5 sm:px-4 py-2 rounded-xl text-xs sm:text-sm font-semibold transition focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 ${
                isActive
                  ? "bg-indigo-600 text-white shadow-xs"
                  : "text-slate-600 hover:text-slate-900 hover:bg-slate-50"
              }`}
            >
              <Icon className="w-4 h-4 shrink-0" />
              <span>{tab.label}</span>
            </button>
          );
        })}
      </div>

      {activeSection === "admissions" && (
        <AdmissionsReviewSection colleges={collegesList} onAdmissionUpdated={loadData} />
      )}

      {activeSection === "access" && <CollegeAccessSection colleges={collegesList} />}

      {activeSection === "rankings" && <CrossCollegeRankingsSection colleges={collegesList} />}

      {/* 4 HIGH-LEVEL METRIC TILES */}
      {activeSection === "overview" && overview && (
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 sm:gap-6">
          <div className="bg-white p-6 rounded-2xl border border-slate-200/80 shadow-xs flex flex-col justify-between">
            <div className="flex items-center justify-between">
              <span className="text-xs font-bold uppercase tracking-wider text-slate-500">Partner Colleges</span>
              <Building2 className="w-4 h-4 text-slate-400" />
            </div>
            <div className="text-3xl font-extrabold text-slate-900 mt-3">{overview.total_colleges}</div>
            <p className="text-xs text-slate-400 mt-1">Active institutional campuses</p>
          </div>

          <div className="bg-white p-6 rounded-2xl border border-slate-200/80 shadow-xs flex flex-col justify-between">
            <div className="flex items-center justify-between">
              <span className="text-xs font-bold uppercase tracking-wider text-indigo-600">Total Enrolled</span>
              <Users className="w-4 h-4 text-indigo-500" />
            </div>
            <div className="text-3xl font-extrabold text-indigo-700 mt-3">{overview.total_students}</div>
            <p className="text-xs text-slate-400 mt-1">Registered across all colleges</p>
          </div>

          <div className="bg-white p-6 rounded-2xl border border-slate-200/80 shadow-xs flex flex-col justify-between">
            <div className="flex items-center justify-between">
              <span className="text-xs font-bold uppercase tracking-wider text-emerald-600">Active Cohorts</span>
              <Activity className="w-4 h-4 text-emerald-500" />
            </div>
            <div className="text-3xl font-extrabold text-emerald-700 mt-3">{overview.total_active_cohorts}</div>
            <p className="text-xs text-slate-400 mt-1">Programs actively in training</p>
          </div>

          <div className="bg-white p-6 rounded-2xl border border-slate-200/80 shadow-xs flex flex-col justify-between">
            <div className="flex items-center justify-between">
              <span className="text-xs font-bold uppercase tracking-wider text-amber-600">Pending Approvals</span>
              <Clock className="w-4 h-4 text-amber-500" />
            </div>
            <div className="text-3xl font-extrabold text-amber-700 mt-3">{overview.total_pending_requests}</div>
            <Link
              href="/admin/approvals"
              className="text-xs font-semibold text-indigo-600 hover:text-indigo-800 transition inline-flex items-center gap-1 mt-1"
            >
              <span>Review launch requests</span>
              <ArrowRight className="w-3 h-3" />
            </Link>
          </div>
        </div>
      )}

      {/* ALL COLLEGES OVERVIEW TABLE */}
      {activeSection === "overview" && overview && (
        <div className="bg-white rounded-3xl border border-slate-200/80 shadow-xs overflow-hidden min-w-0">
          <div className="p-6 border-b border-slate-100 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div>
              <h2 className="text-lg font-bold text-slate-900">Partner Institutions Roster</h2>
              <p className="text-xs text-slate-500 mt-0.5">
                Overview across all institutions. Click any college to inspect its live analytics dashboard (writes an audit log).
              </p>
            </div>
            <span className="text-xs font-mono font-semibold text-slate-600 bg-slate-50 px-3 py-1.5 rounded-xl border border-slate-200">
              {overview.colleges.length} Institutions Registered
            </span>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="bg-slate-50 text-slate-500 text-xs uppercase font-semibold border-b border-slate-200">
                <tr>
                  <th className="py-3.5 px-6">College / Campus</th>
                  <th className="py-3.5 px-6">Invite Code</th>
                  <th className="py-3.5 px-6">City</th>
                  <th className="py-3.5 px-6 text-center">Status</th>
                  <th className="py-3.5 px-6 text-center">Students</th>
                  <th className="py-3.5 px-6 text-center">Active Cohorts</th>
                  <th className="py-3.5 px-6 text-center">Avg Score</th>
                  <th className="py-3.5 px-6 text-center">Pending</th>
                  <th className="py-3.5 px-6 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {overview.colleges.map((col) => (
                  <tr key={col.id} className="hover:bg-slate-50/70 transition">
                    <td className="py-4 px-6 font-semibold text-slate-900">{col.name}</td>
                    <td className="py-4 px-6 font-mono text-xs text-indigo-700 font-bold">{col.college_code}</td>
                    <td className="py-4 px-6 text-slate-600">{col.city}</td>
                    <td className="py-4 px-6 text-center">
                      <span
                        className={`inline-block px-2.5 py-0.5 rounded-full text-xs font-bold uppercase tracking-wider ${
                          col.status === "active"
                            ? "bg-emerald-50 text-emerald-700 border border-emerald-200"
                            : "bg-slate-100 text-slate-600 border border-slate-200"
                        }`}
                      >
                        {col.status}
                      </span>
                    </td>
                    <td className="py-4 px-6 text-center font-bold text-slate-800">{col.student_count}</td>
                    <td className="py-4 px-6 text-center font-bold text-slate-800">{col.active_cohorts_count}</td>
                    <td className="py-4 px-6 text-center font-bold text-indigo-700">
                      {col.average_score > 0 ? `${col.average_score}%` : "—"}
                    </td>
                    <td className="py-4 px-6 text-center">
                      {col.pending_requests_count > 0 ? (
                        <span className="inline-block px-2 py-0.5 rounded-full bg-amber-50 text-amber-700 border border-amber-200 font-bold text-xs">
                          {col.pending_requests_count} pending
                        </span>
                      ) : (
                        <span className="text-slate-400 text-xs">0</span>
                      )}
                    </td>
                    <td className="py-4 px-6 text-right">
                      <button
                        onClick={() => handleInspectCollege(col.id)}
                        className="px-3.5 py-1.5 rounded-xl border border-indigo-200 bg-indigo-50 hover:bg-indigo-100 text-indigo-700 font-semibold text-xs transition inline-flex items-center gap-1 shadow-2xs"
                      >
                        <span>Inspect Dashboard</span>
                        <ArrowRight className="w-3.5 h-3.5" />
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* SYSTEM HEALTH: QUESTION BANK & AI TELEMETRY */}
      {activeSection === "overview" && health && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 min-w-0">
          {/* QUESTION BANK HEALTH */}
          <div className="bg-white rounded-3xl border border-slate-200/80 shadow-xs p-5 sm:p-6 space-y-4 min-w-0">
            <div className="flex items-center justify-between pb-3 border-b border-slate-100">
              <div>
                <h3 className="text-base font-bold text-slate-900">Question Bank Health</h3>
                <p className="text-xs text-slate-500">Approved questions &amp; active test sets per domain</p>
              </div>
              <Link
                href="/admin/test-sets"
                className="text-xs font-semibold text-indigo-600 hover:text-indigo-800 transition inline-flex items-center gap-1"
              >
                <span>Manage Sets</span>
                <ArrowRight className="w-3 h-3" />
              </Link>
            </div>

            <div className="overflow-x-auto">
              <table className="w-full text-xs text-left">
                <thead className="bg-slate-50 text-slate-500 uppercase font-semibold">
                  <tr>
                    <th className="py-2.5 px-3">Domain</th>
                    <th className="py-2.5 px-2 text-center">Basic</th>
                    <th className="py-2.5 px-2 text-center">Inter</th>
                    <th className="py-2.5 px-2 text-center">Adv</th>
                    <th className="py-2.5 px-3 text-center">Approved</th>
                    <th className="py-2.5 px-3 text-center">Test Sets</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {health.question_bank_health.map((q) => (
                    <tr key={q.domain_id} className="hover:bg-slate-50/50">
                      <td className="py-2.5 px-3 font-semibold text-slate-800">{q.domain_name}</td>
                      <td className="py-2.5 px-2 text-center text-slate-600">{q.beginner_count}</td>
                      <td className="py-2.5 px-2 text-center text-slate-600">{q.intermediate_count}</td>
                      <td className="py-2.5 px-2 text-center text-slate-600">{q.advanced_count}</td>
                      <td className="py-2.5 px-3 text-center font-bold text-emerald-700">{q.total_approved}</td>
                      <td className="py-2.5 px-3 text-center font-bold text-indigo-700">{q.active_test_sets_count}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          {/* AI ENGINE TELEMETRY */}
          <div className="bg-white rounded-3xl border border-slate-200/80 shadow-xs p-5 sm:p-6 space-y-4 min-w-0">
            <div className="flex items-center justify-between pb-3 border-b border-slate-100">
              <div>
                <h3 className="text-base font-bold text-slate-900">AI Engine Telemetry &amp; Reliability</h3>
                <p className="text-xs text-slate-500">Plan generation metrics (Zero personal data recorded)</p>
              </div>
              <span className="text-[10px] font-bold uppercase tracking-wider px-2 py-0.5 rounded-full bg-emerald-50 text-emerald-700 border border-emerald-200 flex items-center gap-1">
                <CheckCircle2 className="w-3 h-3 text-emerald-600" />
                <span>100% Privacy Compliant</span>
              </span>
            </div>

            <div className="grid grid-cols-2 gap-4 pt-2">
              <div className="p-4 rounded-2xl bg-slate-50 border border-slate-200/80">
                <span className="text-[11px] font-semibold text-slate-500 uppercase tracking-wider block">
                  Total Roadmaps Generated
                </span>
                <span className="text-2xl font-black text-slate-900 mt-1 block">
                  {health.ai_telemetry.total_plans_generated}
                </span>
              </div>

              <div className="p-4 rounded-2xl bg-indigo-50/70 border border-indigo-200/80">
                <span className="text-[11px] font-semibold text-indigo-700 uppercase tracking-wider block">
                  AI Model Generations
                </span>
                <span className="text-2xl font-black text-indigo-900 mt-1 block">
                  {health.ai_telemetry.gemini_generated_count}
                </span>
              </div>

              <div className="p-4 rounded-2xl bg-amber-50/70 border border-amber-200/80">
                <span className="text-[11px] font-semibold text-amber-700 uppercase tracking-wider block">
                  Deterministic Fallbacks
                </span>
                <span className="text-2xl font-black text-amber-900 mt-1 block">
                  {health.ai_telemetry.template_fallback_count}
                </span>
              </div>

              <div className="p-4 rounded-2xl bg-slate-50 border border-slate-200/80">
                <span className="text-[11px] font-semibold text-slate-500 uppercase tracking-wider block">
                  Fallback Rate
                </span>
                <span className="text-2xl font-black text-slate-800 mt-1 block">
                  {health.ai_telemetry.fallback_percentage}%
                </span>
              </div>
            </div>

            <p className="text-[11px] text-slate-400 italic">
              * Note: In case of LLM rate limits or schema verification delays, the engine automatically falls back to deterministic expert templates with zero user downtime.
            </p>
          </div>
        </div>
      )}

      {/* RECENT AUDIT ACTIVITY STREAM */}
      {activeSection === "overview" && health && health.recent_audit_logs && (
        <div className="bg-white rounded-3xl border border-slate-200/80 shadow-xs p-6 space-y-4">
          <div className="flex items-center justify-between pb-3 border-b border-slate-100">
            <div className="flex items-center gap-2">
              <ShieldCheck className="w-5 h-5 text-indigo-600" />
              <div>
                <h3 className="text-base font-bold text-slate-900">Recent Platform Audit Trail</h3>
                <p className="text-xs text-slate-500">Live feed of administrative actions, inspections, and exports</p>
              </div>
            </div>
            <Link
              href="/admin/audit"
              className="text-xs font-semibold text-indigo-600 hover:text-indigo-800 transition inline-flex items-center gap-1"
            >
              <span>Full Audit Trail</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </Link>
          </div>

          <div className="space-y-2">
            {health.recent_audit_logs.slice(0, 5).map((log) => (
              <div
                key={log.id}
                className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 p-3 rounded-xl bg-slate-50 border border-slate-100 text-xs min-w-0"
              >
                <div className="flex flex-wrap items-center gap-2 min-w-0">
                  <span className="font-mono font-bold uppercase text-[10px] px-2 py-0.5 rounded bg-slate-200 text-slate-700 shrink-0">
                    {log.action}
                  </span>
                  <span className="font-medium text-slate-800 break-all">{log.actor_email}</span>
                  <span className="text-slate-400 shrink-0">({log.actor_role})</span>
                </div>
                <span className="text-slate-400 text-[11px] shrink-0">
                  {new Date(log.created_at).toLocaleString()}
                </span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* READ-ONLY COLLEGE INSPECTION MODAL (Audited) */}
      {inspectingCollegeId !== null && (
        <div className="fixed inset-0 z-50 bg-slate-900/40 backdrop-blur-xs flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl max-w-4xl w-full max-h-[90vh] overflow-y-auto p-6 sm:p-8 space-y-6 shadow-2xl border border-slate-200 animate-in fade-in">
            <div className="flex items-center justify-between pb-4 border-b border-slate-200">
              <div>
                <span className="text-xs font-mono font-bold uppercase text-indigo-600 block">
                  Read-Only Head Admin Inspection (Audit Logged)
                </span>
                <h3 className="text-xl font-bold text-slate-900 mt-0.5">
                  {inspectData ? inspectData.college_name : "Loading College Dashboard..."}
                </h3>
              </div>
              <button
                onClick={closeInspection}
                className="w-9 h-9 rounded-full bg-slate-100 hover:bg-slate-200 text-slate-600 flex items-center justify-center font-bold text-sm transition"
                aria-label="Close Inspection Modal"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            {inspectLoading ? (
              <div className="py-12 text-center">
                <div className="w-8 h-8 border-4 border-indigo-200 border-t-indigo-600 rounded-full animate-spin mx-auto mb-2" />
                <p className="text-xs font-semibold text-slate-500">Querying live campus analytics...</p>
              </div>
            ) : inspectData ? (
              <div className="space-y-6">
                {/* 3 Summary metrics */}
                <div className="grid grid-cols-3 gap-4">
                  <div className="p-4 rounded-2xl bg-slate-50 border border-slate-200 text-center">
                    <span className="text-xs text-slate-500 uppercase font-bold block">Enrolled Students</span>
                    <span className="text-2xl font-black text-slate-900 mt-1 block">{inspectData.total_students}</span>
                  </div>
                  <div className="p-4 rounded-2xl bg-emerald-50 border border-emerald-200 text-center">
                    <span className="text-xs text-emerald-700 uppercase font-bold block">Campus Ready</span>
                    <span className="text-2xl font-black text-emerald-900 mt-1 block">{inspectData.campus_ready_count}</span>
                  </div>
                  <div className="p-4 rounded-2xl bg-indigo-50 border border-indigo-200 text-center">
                    <span className="text-xs text-indigo-700 uppercase font-bold block">Average PRI</span>
                    <span className="text-2xl font-black text-indigo-900 mt-1 block">{inspectData.average_pri}</span>
                  </div>
                </div>

                {/* Domain Breakdown */}
                <div>
                  <h4 className="text-xs font-bold uppercase tracking-wider text-slate-500 mb-2">
                    Enrolled Tracks Breakdown
                  </h4>
                  <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
                    {inspectData.domain_breakdown.map((d, i) => (
                      <div key={i} className="p-3.5 rounded-2xl bg-slate-50 border border-slate-200 text-xs">
                        <span className="font-semibold text-slate-800 block truncate">{d.domain_name}</span>
                        <span className="text-slate-500 mt-0.5 block">
                          {d.count} students ({d.percentage}%)
                        </span>
                      </div>
                    ))}
                  </div>
                </div>

                {/* Milestone Progress Funnel */}
                <div>
                  <h4 className="text-xs font-bold uppercase tracking-wider text-slate-500 mb-2">
                    20-Day Checkpoint Funnel Pass Rates
                  </h4>
                  <div className="space-y-2">
                    {inspectData.checkpoint_funnel.map((cf) => (
                      <div key={cf.checkpoint_index} className="space-y-1">
                        <div className="flex justify-between text-xs font-medium text-slate-700">
                          <span>{cf.label}</span>
                          <span>{cf.passed_count} passed ({cf.pass_rate_percentage}%)</span>
                        </div>
                        <div className="w-full h-2 rounded-full bg-slate-100 overflow-hidden">
                          <div
                            className="h-full bg-indigo-600 rounded-full"
                            style={{ width: `${Math.min(100, cf.pass_rate_percentage)}%` }}
                          />
                        </div>
                      </div>
                    ))}
                  </div>
                </div>

                <div className="flex justify-end pt-4 border-t border-slate-100">
                  <button
                    onClick={closeInspection}
                    className="px-5 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-700 text-white font-semibold text-sm transition"
                  >
                    Close Inspection
                  </button>
                </div>
              </div>
            ) : null}
          </div>
        </div>
      )}
    </div>
  );
}
