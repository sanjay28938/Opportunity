"use client";

import { useEffect, useState, useMemo } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { adminApi } from "@/lib/api";
import { enforceRoleAccess } from "@/lib/auth";
import {
  CollegeDashboardResponse,
  CollegeAnalyticsResponse,
  StudentPlacementItem,
  CollegeWeakConceptsResponse,
  StudentEnrichedDetailResponse,
} from "@/types";
import CollegeNav from "@/components/CollegeNav";
import CollegeStudentRankingsSection from "@/components/college/CollegeStudentRankingsSection";
import {
  GraduationCap,
  MapPin,
  Copy,
  Check,
  Calendar,
  MessageSquare,
  Target,
  BarChart3,
  Clock,
  AlertTriangle,
  Download,
  Info,
  Lock,
  X,
  ArrowRight,
  Search,
  AlertCircle,
  CheckCircle2,
  Loader2,
  Users,
} from "lucide-react";

export default function CollegeDashboardPage() {
  const router = useRouter();
  const [data, setData] = useState<CollegeDashboardResponse | null>(null);
  const [analytics, setAnalytics] = useState<CollegeAnalyticsResponse | null>(null);
  const [weakConcepts, setWeakConcepts] = useState<CollegeWeakConceptsResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [actionError, setActionError] = useState<string | null>(null);

  // Student Detail Modal state (writes audit log on inspection)
  const [selectedStudentDetail, setSelectedStudentDetail] = useState<StudentEnrichedDetailResponse | null>(null);
  const [loadingStudentDetail, setLoadingStudentDetail] = useState(false);

  // Filters & search
  const [search, setSearch] = useState("");
  const [tierFilter, setTierFilter] = useState<string>("all");
  const [statusFilter, setStatusFilter] = useState<string>("all");
  const [levelFilter, setLevelFilter] = useState<string>("all");
  const [domainFilter, setDomainFilter] = useState<string>("all");
  const [copied, setCopied] = useState(false);
  const [exportingCsv, setExportingCsv] = useState(false);

  useEffect(() => {
    if (!enforceRoleAccess(router, ["college_admin", "head_admin"])) {
      return;
    }
    loadData();
  }, [router]);

  const loadData = async () => {
    try {
      setLoading(true);
      setError(null);
      const [res, analyticsRes, weakRes] = await Promise.all([
        adminApi.getMyCollege(),
        adminApi.getCollegeAnalytics().catch(() => null),
        adminApi.getCollegeWeakConcepts().catch(() => null),
      ]);
      setData(res);
      setAnalytics(analyticsRes);
      setWeakConcepts(weakRes);
    } catch (err: any) {
      setError(err.message || "Failed to load college details.");
    } finally {
      setLoading(false);
    }
  };

  const copyCode = () => {
    if (!data?.college.college_code) return;
    navigator.clipboard.writeText(data.college.college_code);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  // Filter students
  const filteredStudents = useMemo(() => {
    if (!analytics?.students) return [];

    return analytics.students.filter((s: StudentPlacementItem) => {
      // Search
      const matchesSearch =
        s.full_name.toLowerCase().includes(search.toLowerCase()) ||
        s.email.toLowerCase().includes(search.toLowerCase()) ||
        (s.target_role && s.target_role.toLowerCase().includes(search.toLowerCase()));

      // Tier
      const matchesTier =
        tierFilter === "all" || s.readiness_tier.toLowerCase() === tierFilter.toLowerCase();

      // Status
      const studentStatus = (s.status || "on_track").toLowerCase();
      const matchesStatus = statusFilter === "all" || studentStatus === statusFilter.toLowerCase();

      // Starting Level
      const studentLevel = (s.starting_level || "beginner").toLowerCase();
      const matchesLevel = levelFilter === "all" || studentLevel === levelFilter.toLowerCase();

      // Domain
      const matchesDomain =
        domainFilter === "all" ||
        (s.target_role && s.target_role.toLowerCase() === domainFilter.toLowerCase());

      return matchesSearch && matchesTier && matchesStatus && matchesLevel && matchesDomain;
    });
  }, [analytics?.students, search, tierFilter, statusFilter, levelFilter, domainFilter]);

  // Audited CSV Export from backend
  const handleExportCSV = async () => {
    try {
      setExportingCsv(true);
      setActionError(null);
      await adminApi.downloadCollegeStudentsCsv();
    } catch (err: any) {
      setActionError(err.message || "Failed to download student placement roster CSV.");
    } finally {
      setExportingCsv(false);
    }
  };

  const handleOpenStudentDetail = async (studentId: number) => {
    try {
      setLoadingStudentDetail(true);
      setActionError(null);
      const detail = await adminApi.getStudentDetail(studentId);
      setSelectedStudentDetail(detail);
    } catch (err: any) {
      setActionError(err.message || "Failed to load student details");
    } finally {
      setLoadingStudentDetail(false);
    }
  };

  const getTierBadge = (tier: string) => {
    switch (tier) {
      case "Campus Ready":
        return "bg-emerald-50 text-emerald-800 border-emerald-300 font-bold";
      case "In Progress":
        return "bg-blue-50 text-blue-800 border-blue-300 font-semibold";
      case "Needs Guidance":
      default:
        return "bg-rose-50 text-rose-800 border-rose-200 font-medium";
    }
  };

  const getStatusBadge = (status?: string) => {
    switch (status) {
      case "needs_support":
        return "bg-rose-50 text-rose-700 border-rose-200 font-bold";
      case "behind":
        return "bg-amber-50 text-amber-700 border-amber-200 font-semibold";
      case "on_track":
      default:
        return "bg-emerald-50 text-emerald-700 border-emerald-200 font-semibold";
    }
  };

  const getStatusLabel = (status?: string) => {
    switch (status) {
      case "needs_support":
        return "Needs Support";
      case "behind":
        return "Behind";
      case "on_track":
      default:
        return "On Track";
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[60vh]">
        <div className="w-10 h-10 border-4 border-indigo-200 border-t-indigo-600 rounded-full animate-spin" />
      </div>
    );
  }

  if (error || !data) {
    return (
      <div className="max-w-4xl mx-auto py-12 px-4">
        <div className="p-4 bg-rose-50 border border-rose-200 text-rose-700 text-sm rounded-xl">
          {error || "College record could not be loaded."}
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-7xl mx-auto py-8 px-4 sm:px-6 space-y-8">
      <CollegeNav collegeName={data.college.name} />

      {/* ========================================================
          TOP INSTITUTIONAL BANNER
          ======================================================== */}
      <div className="bg-white rounded-3xl p-6 sm:p-8 shadow-sm border border-slate-200/80">
        <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-6">
          <div>
            <div className="flex items-center gap-2 mb-2">
              <span className="inline-flex items-center gap-1.5 px-3 py-0.5 rounded-full text-xs font-bold bg-indigo-50 text-indigo-700 uppercase tracking-wider border border-indigo-200">
                <GraduationCap className="w-3.5 h-3.5" />
                <span>Campus Placement &amp; TPO Portal</span>
              </span>
              <span className="text-xs font-semibold px-2.5 py-0.5 rounded-full bg-emerald-50 text-emerald-700 border border-emerald-200 capitalize">
                Status: {data.college.status}
              </span>
            </div>
            <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight">
              {data.college.name}
            </h1>
            <p className="text-sm text-slate-500 mt-1 flex items-center gap-1.5">
              <MapPin className="w-3.5 h-3.5 text-slate-400" />
              <span>{data.college.city}</span>
              <span className="text-slate-300">•</span>
              <span>Registered Code: {data.college.college_code}</span>
            </p>
          </div>

          {/* Student Invite Code Card */}
          <div className="bg-slate-50 p-4 rounded-2xl border border-slate-200/80 flex flex-col items-start md:items-end">
            <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider">
              Student Registration Code
            </span>
            <div className="flex items-center gap-2 mt-1.5">
              <span className="font-mono text-lg font-bold text-indigo-600 bg-white px-3 py-1 rounded-xl border border-slate-200 shadow-2xs">
                {data.college.college_code}
              </span>
              <button
                onClick={copyCode}
                className="px-3 py-1.5 bg-indigo-600 hover:bg-indigo-700 text-white rounded-xl text-xs font-semibold transition shadow-sm shadow-indigo-600/20 flex items-center gap-1.5"
              >
                {copied ? <Check className="w-3.5 h-3.5" /> : <Copy className="w-3.5 h-3.5" />}
                <span>{copied ? "Copied" : "Copy Code"}</span>
              </button>
            </div>
            <p className="text-[11px] text-slate-400 mt-1">
              Distribute to students for batch onboarding.
            </p>
          </div>
        </div>

        {/* ========================================================
            QUICK NAVIGATION / SHORTCUTS ROW
            ======================================================== */}
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 mt-6 pt-6 border-t border-slate-100">
          <Link
            href="/college/cohorts"
            className="flex items-center justify-between p-3.5 bg-indigo-50/60 hover:bg-indigo-50 rounded-2xl border border-indigo-100 transition group"
          >
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-xl bg-indigo-100 flex items-center justify-center text-indigo-600 shrink-0">
                <Calendar className="w-5 h-5" />
              </div>
              <div>
                <p className="text-xs font-bold text-indigo-950">Cohort Test Calendars &amp; Windows</p>
                <p className="text-[11px] text-indigo-600">
                  {analytics?.active_cohorts_count || 0} Active Cohorts • Manage dates, modes, &amp; early openings
                </p>
              </div>
            </div>
            <span className="text-xs font-bold text-indigo-600 group-hover:translate-x-0.5 transition-transform flex items-center gap-1">
              <span>Manage</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </span>
          </Link>

          <Link
            href="/community"
            className="flex items-center justify-between p-3.5 bg-emerald-50/60 hover:bg-emerald-50 rounded-2xl border border-emerald-100 transition group"
          >
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-xl bg-emerald-100 flex items-center justify-center text-emerald-600 shrink-0">
                <MessageSquare className="w-5 h-5" />
              </div>
              <div>
                <p className="text-xs font-bold text-emerald-950">Campus Problem Board</p>
                <p className="text-[11px] text-emerald-700">
                  Student Q&amp;A, peer solutions, and campus community moderation
                </p>
              </div>
            </div>
            <span className="text-xs font-bold text-emerald-700 group-hover:translate-x-0.5 transition-transform flex items-center gap-1">
              <span>View Board</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </span>
          </Link>
        </div>

        {/* ========================================================
            KPI METRIC STAT CARDS
            ======================================================== */}
        {analytics && (
          <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3.5 mt-6 pt-6 border-t border-slate-100">
            {/* Registered Students */}
            <div className="p-4 bg-slate-50 rounded-2xl border border-slate-100">
              <span className="text-[11px] font-bold text-slate-500 uppercase tracking-wider">
                Registered Students
              </span>
              <p className="text-2xl font-black text-slate-900 mt-1">
                {analytics.total_students}
              </p>
              <span className="text-[10px] text-slate-400">Total institutional batch</span>
            </div>

            {/* Profiles Completed */}
            <div className="p-4 bg-slate-50 rounded-2xl border border-slate-100">
              <span className="text-[11px] font-bold text-slate-500 uppercase tracking-wider">
                Profiles Completed
              </span>
              <p className="text-2xl font-black text-slate-900 mt-1">
                {analytics.profiles_completed_count ?? 0}
              </p>
              <span className="text-[10px] text-slate-400">Target role &amp; track set</span>
            </div>

            {/* Starting Tests Taken */}
            <div className="p-4 bg-indigo-50/70 rounded-2xl border border-indigo-200/80">
              <span className="text-[11px] font-bold text-indigo-900 uppercase tracking-wider">
                Starting Tests Taken
              </span>
              <p className="text-2xl font-black text-indigo-700 mt-1">
                {analytics.starting_tests_taken_count ?? 0}
              </p>
              <span className="text-[10px] text-indigo-600 font-semibold">Diagnostic benchmark</span>
            </div>

            {/* Active Cohorts */}
            <div className="p-4 bg-slate-50 rounded-2xl border border-slate-100">
              <span className="text-[11px] font-bold text-slate-500 uppercase tracking-wider">
                Active Cohorts
              </span>
              <p className="text-2xl font-black text-slate-900 mt-1">
                {analytics.active_cohorts_count ?? 0}
              </p>
              <span className="text-[10px] text-slate-400">Running schedules</span>
            </div>

            {/* Batch PRI Score */}
            <div className="p-4 bg-emerald-50/70 rounded-2xl border border-emerald-200/80">
              <span className="text-[11px] font-bold text-emerald-900 uppercase tracking-wider">
                Batch PRI Score
              </span>
              <p className="text-2xl font-black text-emerald-700 mt-1">
                {Math.round(analytics.average_pri)}%
              </p>
              <span className="text-[10px] text-emerald-600 font-semibold">Readiness Index</span>
            </div>

            {/* Curriculum Completion */}
            <div className="p-4 bg-slate-50 rounded-2xl border border-slate-100">
              <span className="text-[11px] font-bold text-slate-500 uppercase tracking-wider">
                Roadmap Completion
              </span>
              <p className="text-2xl font-black text-slate-800 mt-1">
                {Math.round(analytics.average_progress)}%
              </p>
              <span className="text-[10px] text-slate-400">Curriculum Avg</span>
            </div>
          </div>
        )}
      </div>

      {/* ========================================================
          STARTING-LEVEL BREAKDOWN & DOMAIN DISTRIBUTION
          ======================================================== */}
      {analytics && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Starting-Level Distribution */}
          <div className="bg-white rounded-3xl p-6 shadow-sm border border-slate-200/80">
            <h3 className="text-base font-bold text-slate-900 flex items-center gap-2 mb-1">
              <Target className="w-4 h-4 text-indigo-600" />
              <span>Starting-Level Distribution</span>
            </h3>
            <p className="text-xs text-slate-500 mb-4">
              Baseline placement assessment outcomes across enrolled students.
            </p>

            <div className="space-y-3">
              {analytics.level_breakdown && analytics.level_breakdown.length > 0 ? (
                analytics.level_breakdown.map((lvl) => {
                  const levelColors: Record<string, { bar: string; badge: string }> = {
                    beginner: { bar: "bg-blue-500", badge: "bg-blue-50 text-blue-700 border-blue-200" },
                    intermediate: { bar: "bg-indigo-500", badge: "bg-indigo-50 text-indigo-700 border-indigo-200" },
                    advanced: { bar: "bg-emerald-500", badge: "bg-emerald-50 text-emerald-700 border-emerald-200" },
                  };
                  const colors = levelColors[lvl.level.toLowerCase()] || {
                    bar: "bg-slate-500",
                    badge: "bg-slate-50 text-slate-700 border-slate-200",
                  };
                  return (
                    <div key={lvl.level} className="p-3 bg-slate-50 rounded-2xl border border-slate-100">
                      <div className="flex items-center justify-between text-xs mb-1.5">
                        <span className={`px-2 py-0.5 rounded-md font-bold uppercase tracking-wider text-[10px] border ${colors.badge}`}>
                          {lvl.level}
                        </span>
                        <span className="font-bold text-slate-800">
                          {lvl.count} students ({Math.round(lvl.percentage)}%)
                        </span>
                      </div>
                      <div className="w-full bg-slate-200 rounded-full h-2 overflow-hidden">
                        <div
                          className={`h-2 rounded-full ${colors.bar} transition-all duration-300`}
                          style={{ width: `${Math.max(3, lvl.percentage)}%` }}
                        />
                      </div>
                    </div>
                  );
                })
              ) : (
                <div className="text-xs text-slate-400 italic py-4 text-center">
                  No starting level assessment data recorded yet.
                </div>
              )}
            </div>
          </div>

          {/* Domain Track Distribution */}
          <div className="bg-white rounded-3xl p-6 shadow-sm border border-slate-200/80">
            <h3 className="text-base font-bold text-slate-900 flex items-center gap-2 mb-1">
              <BarChart3 className="w-4 h-4 text-indigo-600" />
              <span>Domain Track Distribution</span>
            </h3>
            <p className="text-xs text-slate-500 mb-4">
              Career specialization tracks chosen by students in your institution.
            </p>

            <div className="space-y-3">
              {analytics.domain_breakdown.length === 0 ? (
                <p className="text-xs text-slate-400 italic py-4 text-center">No domain data yet.</p>
              ) : (
                analytics.domain_breakdown.map((item, idx) => (
                  <div key={idx} className="space-y-1">
                    <div className="flex items-center justify-between text-xs">
                      <span className="font-semibold text-slate-800">{item.domain_name}</span>
                      <span className="text-slate-500 font-medium">
                        {item.count} ({Math.round(item.percentage)}%)
                      </span>
                    </div>
                    <div className="w-full bg-slate-100 rounded-full h-2 overflow-hidden">
                      <div
                        className="bg-indigo-600 h-2 rounded-full transition-all duration-300"
                        style={{ width: `${Math.max(4, item.percentage)}%` }}
                      />
                    </div>
                  </div>
                ))
              )}
            </div>
          </div>

          {/* 20-Day Milestone Funnel */}
          <div className="bg-white rounded-3xl p-6 shadow-sm border border-slate-200/80">
            <h3 className="text-base font-bold text-slate-900 flex items-center gap-2 mb-1">
              <Clock className="w-4 h-4 text-indigo-600" />
              <span>20-Day Milestone Funnel</span>
            </h3>
            <p className="text-xs text-slate-500 mb-4">
              Pass funnel tracking student progression across sequential milestone exams.
            </p>

            <div className="space-y-3">
              {analytics.checkpoint_funnel.length === 0 ? (
                <p className="text-xs text-slate-400 italic py-4 text-center">No milestone data recorded yet.</p>
              ) : (
                analytics.checkpoint_funnel.map((item, idx) => (
                  <div key={idx} className="space-y-1">
                    <div className="flex items-center justify-between text-xs">
                      <div className="flex items-center gap-1.5">
                        <span className="w-4 h-4 rounded bg-indigo-100 text-indigo-700 font-bold text-[9px] flex items-center justify-center">
                          {item.checkpoint_index}
                        </span>
                        <span className="font-medium text-slate-800">{item.label}</span>
                      </div>
                      <span className="font-semibold text-emerald-700">
                        {item.passed_count} Passed ({Math.round(item.pass_rate_percentage)}%)
                      </span>
                    </div>
                    <div className="w-full bg-slate-100 rounded-full h-2 overflow-hidden">
                      <div
                        className="bg-emerald-500 h-2 rounded-full transition-all duration-300"
                        style={{ width: `${Math.max(2, item.pass_rate_percentage)}%` }}
                      />
                    </div>
                  </div>
                ))
              )}
            </div>
          </div>
        </div>
      )}

      {/* ========================================================
          WEAK / STRUGGLING CONCEPTS SECTION
          ======================================================== */}
      <div className="bg-white rounded-3xl p-6 sm:p-7 shadow-sm border border-slate-200/80">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 mb-4">
          <div>
            <h3 className="text-base font-bold text-slate-900 flex items-center gap-2">
              <AlertTriangle className="w-4 h-4 text-amber-600" />
              <span>Struggling Concepts (Formative Signals)</span>
            </h3>
            <p className="text-xs text-slate-500 mt-0.5">
              Identifies checkpoint questions where students repeatedly struggled. Use this formative signal to organize targeted campus workshops or mentor sessions.
            </p>
          </div>
          <span className="text-[11px] font-semibold text-slate-500 px-2.5 py-1 bg-slate-50 rounded-lg border border-slate-200 self-start">
            Aggregates Only • Answer Keys Hidden
          </span>
        </div>

        {weakConcepts && weakConcepts.weak_concepts.length > 0 ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3.5">
            {weakConcepts.weak_concepts.map((wc, idx) => (
              <div
                key={idx}
                className="p-4 bg-slate-50 rounded-2xl border border-slate-200/80 space-y-2 hover:border-indigo-200 transition"
              >
                <div className="flex items-center justify-between text-xs">
                  <span className="text-[10px] font-bold uppercase tracking-wider px-2 py-0.5 bg-indigo-50 text-indigo-700 rounded border border-indigo-200">
                    {wc.domain_name}
                  </span>
                  <span className="font-bold text-rose-600 text-xs">
                    {Math.round(wc.failure_rate)}% Failure Rate
                  </span>
                </div>
                <h4 className="font-bold text-slate-900 text-xs line-clamp-2">
                  {wc.concept}
                </h4>
                <div className="flex items-center justify-between text-[11px] text-slate-500 pt-1 border-t border-slate-200">
                  <span>Students struggling:</span>
                  <span className="font-bold text-slate-800">{wc.struggling_students_count}</span>
                </div>
              </div>
            ))}
          </div>
        ) : (
          <div className="p-6 bg-slate-50 rounded-2xl border border-slate-100 text-center text-xs text-slate-400">
            No struggling concepts flagged across recent milestone assessments. Student performance meets standard criteria.
          </div>
        )}
      </div>

      {/* ========================================================
          UNDERSTANDING-FIRST STUDENT PERFORMANCE RANKINGS (CUI)
          ======================================================== */}
      <CollegeStudentRankingsSection />

      {/* ========================================================
          STUDENT PLACEMENT READINESS ROSTER TABLE
          ======================================================== */}
      <div className="bg-white rounded-3xl shadow-sm border border-slate-200/80 overflow-hidden">
        {/* Table Filter & Export Header */}
        <div className="p-6 border-b border-slate-100 space-y-4">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div>
              <h2 className="text-lg font-bold text-slate-900">
                Student Placement Readiness Roster ({filteredStudents.length})
              </h2>
              <p className="text-xs text-slate-500 mt-0.5">
                Formative tracking of diagnostic placement, 20-day milestones, and cohort readiness.
              </p>
            </div>

            {/* Backend Audited CSV Export Button */}
            <button
              onClick={handleExportCSV}
              disabled={exportingCsv || filteredStudents.length === 0}
              className="px-4 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 disabled:opacity-50 text-white text-xs font-semibold transition shadow-sm shadow-emerald-600/20 flex items-center gap-2 self-start"
            >
              {exportingCsv ? (
                <Loader2 className="w-3.5 h-3.5 animate-spin" />
              ) : (
                <Download className="w-3.5 h-3.5" />
              )}
              <span>{exportingCsv ? "Exporting Audited CSV..." : "Export Placement Report (CSV)"}</span>
            </button>
          </div>

          {/* Action error banner if any */}
          {actionError && (
            <div className="p-3.5 rounded-xl bg-rose-50 border border-rose-200 text-rose-700 text-xs flex items-center justify-between">
              <div className="flex items-center gap-2">
                <AlertCircle className="w-4 h-4 text-rose-600 shrink-0" />
                <span>{actionError}</span>
              </div>
              <button
                onClick={() => setActionError(null)}
                className="p-1 text-rose-400 hover:text-rose-600 rounded-lg hover:bg-rose-100 transition"
              >
                <X className="w-4 h-4" />
              </button>
            </div>
          )}

          {/* Filter Bar */}
          <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-3 pt-2">
            {/* Search Input */}
            <div className="w-full lg:w-72 relative">
              <Search className="w-3.5 h-3.5 text-slate-400 absolute left-3.5 top-3 pointer-events-none" />
              <input
                type="text"
                placeholder="Search student, email, or domain..."
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                className="w-full pl-9 pr-3.5 py-2 text-xs border border-slate-200 rounded-xl focus:bg-white focus:outline-none focus:ring-2 focus:ring-indigo-500 placeholder-slate-400 bg-slate-50 transition"
              />
            </div>

            {/* Filter Tabs: Status, Level, Tier */}
            <div className="flex items-center gap-2 flex-wrap">
              {/* Status Filter */}
              <div className="flex items-center gap-1 bg-slate-100 p-1 rounded-xl text-xs">
                <span className="text-[10px] font-bold text-slate-400 px-1 uppercase">Status:</span>
                {[
                  { key: "all", label: "All" },
                  { key: "on_track", label: "On Track" },
                  { key: "behind", label: "Behind" },
                  { key: "needs_support", label: "Needs Support" },
                ].map((st) => (
                  <button
                    key={st.key}
                    onClick={() => setStatusFilter(st.key)}
                    className={`px-2.5 py-1 rounded-lg text-xs font-medium transition ${
                      statusFilter === st.key
                        ? "bg-white text-indigo-700 font-bold shadow-2xs"
                        : "text-slate-600 hover:text-slate-900"
                    }`}
                  >
                    {st.label}
                  </button>
                ))}
              </div>

              {/* Starting Level Filter */}
              <div className="flex items-center gap-1 bg-slate-100 p-1 rounded-xl text-xs">
                <span className="text-[10px] font-bold text-slate-400 px-1 uppercase">Level:</span>
                {[
                  { key: "all", label: "All" },
                  { key: "beginner", label: "Beginner" },
                  { key: "intermediate", label: "Intermediate" },
                  { key: "advanced", label: "Advanced" },
                ].map((lvl) => (
                  <button
                    key={lvl.key}
                    onClick={() => setLevelFilter(lvl.key)}
                    className={`px-2.5 py-1 rounded-lg text-xs font-medium transition ${
                      levelFilter === lvl.key
                        ? "bg-white text-indigo-700 font-bold shadow-2xs"
                        : "text-slate-600 hover:text-slate-900"
                    }`}
                  >
                    {lvl.label}
                  </button>
                ))}
              </div>
            </div>
          </div>
        </div>

        {/* Formative Indicator Notice Banner */}
        <div className="bg-amber-50/70 border-b border-amber-200/60 px-6 py-2.5 text-[11px] text-amber-900 flex items-center gap-2">
          <Info className="w-4 h-4 text-amber-600 shrink-0" />
          <span>
            <strong>Formative Progress Indicator:</strong> Scores, statuses (<em>On Track</em> / <em>Behind</em> / <em>Needs Support</em>), and milestone percentages represent formative diagnostic checkpoints along student learning paths, not absolute skill ratings.
          </span>
        </div>

        {/* Table with horizontal scroll affordance and sticky student info column */}
        <div className="overflow-x-auto relative scrollbar-thin scrollbar-thumb-slate-200">
          <table className="w-full text-left border-collapse text-xs">
            <thead>
              <tr className="bg-slate-50 text-slate-500 font-bold uppercase tracking-wider border-b border-slate-200">
                <th className="py-3.5 px-6 sticky left-0 bg-slate-50 z-10 shadow-[2px_0_5px_-2px_rgba(0,0,0,0.06)]">Student Info</th>
                <th className="py-3.5 px-6">Target Track</th>
                <th className="py-3.5 px-6 text-center">Starting Level</th>
                <th className="py-3.5 px-6 text-center">Curriculum Drill</th>
                <th className="py-3.5 px-6 text-center">Latest Checkpoint</th>
                <th className="py-3.5 px-6 text-center">Checkpoints Passed</th>
                <th className="py-3.5 px-6 text-center">Status / Pacing</th>
                <th className="py-3.5 px-6">Roadmap Progress</th>
                <th className="py-3.5 px-6">Placement Readiness Index</th>
                <th className="py-3.5 px-6 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {filteredStudents.length === 0 ? (
                <tr>
                  <td colSpan={10} className="py-12 text-center text-slate-400">
                    {search || statusFilter !== "all" || levelFilter !== "all" || tierFilter !== "all"
                      ? "No students match the selected filters."
                      : "No students registered with this college code yet."}
                  </td>
                </tr>
              ) : (
                filteredStudents.map((s) => (
                  <tr key={s.id} className="group hover:bg-slate-50/70 transition-colors">
                    {/* Student Info (Sticky Column) */}
                    <td className="py-4 px-6 sticky left-0 bg-white group-hover:bg-slate-50/90 z-10 shadow-[2px_0_5px_-2px_rgba(0,0,0,0.06)] transition-colors">
                      <div className="font-bold text-slate-900 text-xs">{s.full_name}</div>
                      <div className="text-[11px] text-slate-500 mt-0.5">{s.email}</div>
                      {(s.course || s.year_of_study) && (
                        <div className="text-[10px] text-slate-400 mt-0.5">
                          {s.course ? `${s.course} • ` : ""}Year {s.year_of_study || "N/A"}
                        </div>
                      )}
                    </td>

                    {/* Target Track */}
                    <td className="py-4 px-6">
                      <div className="font-medium text-slate-800">
                        {s.target_role || "Not Configured"}
                      </div>
                      <div className="text-[10px] text-slate-400 mt-0.5">
                        {s.duration_months || 6} Months Track
                      </div>
                    </td>

                    {/* Starting Level */}
                    <td className="py-4 px-6 text-center">
                      <span className="inline-block px-2.5 py-0.5 rounded-full text-[10px] font-bold uppercase tracking-wider bg-slate-100 text-slate-700 border border-slate-200 capitalize">
                        {s.starting_level || "beginner"}
                      </span>
                    </td>

                    {/* Curriculum Drill & Progress */}
                    <td className="py-4 px-6 text-center">
                      <div className="font-bold text-slate-800 text-xs">
                        {s.current_week ? `W${s.current_week} · D${s.current_day || 1}` : "W1 · D1"}
                      </div>
                      <div className="text-[10px] text-slate-400 mt-0.5">
                        {s.days_completed ?? 0} days done
                      </div>
                    </td>

                    {/* Latest Checkpoint Score */}
                    <td className="py-4 px-6 text-center">
                      {s.latest_checkpoint_score !== null && s.latest_checkpoint_score !== undefined ? (
                        <span
                          className={`inline-block px-2 py-0.5 rounded text-[11px] font-bold ${
                            s.latest_checkpoint_score >= 50
                              ? "bg-emerald-50 text-emerald-700 border border-emerald-200"
                              : "bg-rose-50 text-rose-700 border border-rose-200"
                          }`}
                        >
                          {s.latest_checkpoint_score}%
                        </span>
                      ) : (
                        <span className="text-slate-400 italic text-[11px]">Pending</span>
                      )}
                    </td>

                    {/* Checkpoints Passed */}
                    <td className="py-4 px-6 text-center">
                      <span className="font-bold text-indigo-700 text-xs">
                        {s.checkpoints_passed}
                      </span>
                      <span className="text-slate-400 text-[11px]">
                        /{s.total_checkpoints || 0}
                      </span>
                    </td>

                    {/* Status / Pacing Badge */}
                    <td className="py-4 px-6 text-center">
                      <span
                        className={`inline-block px-2.5 py-0.5 rounded-full text-[10px] uppercase font-bold tracking-wider border ${
                          s.on_track_status === "behind" || s.status === "behind"
                            ? "bg-amber-50 text-amber-700 border-amber-200"
                            : "bg-emerald-50 text-emerald-700 border-emerald-200"
                        }`}
                      >
                        {s.on_track_status === "behind" || s.status === "behind" ? "Behind" : "On Track"}
                      </span>
                    </td>

                    {/* Roadmap Progress */}
                    <td className="py-4 px-6">
                      <div className="w-28 space-y-1">
                        <div className="flex justify-between text-[11px] font-semibold text-slate-700">
                          <span>{s.roadmap_progress}%</span>
                          <span className="text-[10px] text-slate-400 font-normal">
                            {s.completed_steps}/{s.total_steps}
                          </span>
                        </div>
                        <div className="w-full bg-slate-100 rounded-full h-2 overflow-hidden">
                          <div
                            className="bg-indigo-600 h-2 rounded-full"
                            style={{ width: `${s.roadmap_progress}%` }}
                          />
                        </div>
                      </div>
                    </td>

                    {/* Placement Readiness Index */}
                    <td className="py-4 px-6">
                      <div className="flex items-center gap-2">
                        <span className="font-black text-slate-900 text-xs w-8">
                          {Math.round(s.placement_readiness_index)}%
                        </span>
                        <div className="w-16 bg-slate-100 rounded-full h-2 overflow-hidden">
                          <div
                            className={`h-2 rounded-full ${
                              s.placement_readiness_index >= 70
                                ? "bg-emerald-500"
                                : s.placement_readiness_index >= 40
                                ? "bg-blue-500"
                                : "bg-rose-500"
                            }`}
                            style={{ width: `${Math.max(4, s.placement_readiness_index)}%` }}
                          />
                        </div>
                        <span
                          className={`text-[9px] uppercase px-1.5 py-0.5 rounded font-bold border ${getTierBadge(
                            s.readiness_tier
                          )}`}
                        >
                          {s.readiness_tier === "Campus Ready"
                            ? "Ready"
                            : s.readiness_tier === "In Progress"
                            ? "In Prog"
                            : "Guidance"}
                        </span>
                      </div>
                    </td>

                    {/* Actions */}
                    <td className="py-4 px-6 text-right">
                      <button
                        onClick={() => handleOpenStudentDetail(s.id)}
                        disabled={loadingStudentDetail}
                        className="px-3 py-1.5 rounded-xl bg-indigo-50 hover:bg-indigo-100 disabled:opacity-50 text-indigo-700 font-semibold text-xs transition border border-indigo-200 inline-flex items-center gap-1 shadow-2xs"
                      >
                        <span>Inspect</span>
                        <ArrowRight className="w-3.5 h-3.5" />
                      </button>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* ========================================================
          STUDENT DETAIL AUDITED INSPECTION MODAL
          ======================================================== */}
      {selectedStudentDetail && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/40 backdrop-blur-sm animate-in fade-in duration-150">
          <div className="bg-white w-full max-w-3xl rounded-3xl p-6 sm:p-8 shadow-2xl border border-slate-200/80 max-h-[90vh] overflow-y-auto space-y-6 animate-in zoom-in-95 duration-150">
            <div className="flex items-start justify-between pb-4 border-b border-slate-100">
              <div>
                <div className="flex items-center gap-2 mb-1">
                  <span className="text-xs font-bold text-indigo-700 bg-indigo-50 px-2.5 py-0.5 rounded-full uppercase tracking-wider border border-indigo-200">
                    Student Profile Detail
                  </span>
                  <span className="text-xs text-slate-400">
                    ID #{selectedStudentDetail.student.id}
                  </span>
                </div>
                <h3 className="text-2xl font-black text-slate-900">
                  {selectedStudentDetail.student.full_name}
                </h3>
                <p className="text-xs text-slate-500 mt-0.5">
                  {selectedStudentDetail.student.email} • {selectedStudentDetail.student.college_name || "Assigned Institution"}
                </p>
              </div>
              <button
                onClick={() => setSelectedStudentDetail(null)}
                className="p-1.5 rounded-xl text-slate-400 hover:text-slate-600 hover:bg-slate-100 transition"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            {/* Audited Event Notice */}
            <div className="p-3 bg-amber-50 rounded-xl border border-amber-200 text-amber-800 text-xs flex items-center gap-2.5">
              <Lock className="w-4 h-4 text-amber-700 shrink-0" />
              <span>
                <strong>Audited View:</strong> This inspection event was recorded in the institutional audit log with your administrator ID and timestamp.
              </span>
            </div>

            {/* Profile Info Grid */}
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
              <div className="p-3 bg-slate-50 rounded-xl border border-slate-200">
                <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider">
                  Target Domain
                </span>
                <p className="text-xs font-bold text-indigo-700 mt-0.5">
                  {selectedStudentDetail.profile?.target_role || "Unspecified"}
                </p>
              </div>

              <div className="p-3 bg-slate-50 rounded-xl border border-slate-200">
                <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider">
                  Duration &amp; Hours
                </span>
                <p className="text-xs font-bold text-slate-800 mt-0.5">
                  {selectedStudentDetail.profile?.duration_months || 6} mos • {selectedStudentDetail.profile?.hours_per_week || 10}h/wk
                </p>
              </div>

              <div className="p-3 bg-slate-50 rounded-xl border border-slate-200">
                <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider">
                  Starting Level
                </span>
                <p className="text-xs font-bold text-slate-800 mt-0.5 uppercase">
                  {selectedStudentDetail.profile?.starting_level || "Beginner"}
                </p>
              </div>

              <div className="p-3 bg-slate-50 rounded-xl border border-slate-200">
                <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider">
                  Progress Status
                </span>
                <div className="mt-1">
                  <span className={`inline-block px-2 py-0.5 rounded text-[10px] uppercase font-bold border ${getStatusBadge(selectedStudentDetail.status)}`}>
                    {getStatusLabel(selectedStudentDetail.status)}
                  </span>
                </div>
              </div>
            </div>

            {/* Roadmap Progress Bar */}
            {selectedStudentDetail.roadmap_progress && (
              <div className="p-4 bg-slate-50 rounded-2xl border border-slate-200 space-y-2">
                <div className="flex items-center justify-between text-xs">
                  <span className="font-bold text-slate-700">Curriculum Progress</span>
                  <span className="font-bold text-indigo-700">
                    {selectedStudentDetail.roadmap_progress.completed_steps} / {selectedStudentDetail.roadmap_progress.total_steps} Steps ({selectedStudentDetail.roadmap_progress.progress_percentage}%)
                  </span>
                </div>
                <div className="w-full bg-slate-200 rounded-full h-2.5 overflow-hidden">
                  <div
                    className="bg-indigo-600 h-2.5 rounded-full"
                    style={{ width: `${selectedStudentDetail.roadmap_progress.progress_percentage}%` }}
                  />
                </div>
              </div>
            )}

            {/* Assessment & Milestone Score History (Aggregates Only - No Answer Keys) */}
            <div>
              <div className="flex items-center justify-between mb-2">
                <h4 className="text-xs font-bold text-slate-700 uppercase tracking-wider">
                  Assessment Score History (Formative Benchmarks Only)
                </h4>
                <span className="text-[10px] text-slate-400 font-semibold">
                  Privacy Protected: Answer Keys Hidden
                </span>
              </div>

              {selectedStudentDetail.score_history.length === 0 ? (
                <div className="p-4 bg-slate-50 rounded-xl text-center text-xs text-slate-400 italic">
                  No diagnostic or milestone assessment attempts recorded yet.
                </div>
              ) : (
                <div className="border border-slate-200 rounded-xl overflow-hidden divide-y divide-slate-100">
                  {selectedStudentDetail.score_history.map((sc, idx) => (
                    <div key={idx} className="p-3 flex items-center justify-between text-xs bg-white">
                      <div>
                        <div className="font-bold text-slate-800 flex items-center gap-1.5">
                          <span className={`px-1.5 py-0.5 rounded font-mono text-[10px] uppercase font-bold ${
                            sc.assessment_type === "diagnostic"
                              ? "bg-purple-50 text-purple-700 border border-purple-200"
                              : "bg-indigo-50 text-indigo-700 border border-indigo-200"
                          }`}>
                            {sc.assessment_type}
                          </span>
                          <span>{sc.title}</span>
                        </div>
                        <div className="text-[11px] text-slate-400 mt-0.5">
                          Completed: {sc.completed_at ? new Date(sc.completed_at).toLocaleString() : "N/A"}
                        </div>
                      </div>
                      <div className="text-right">
                        <span className={`inline-flex items-center gap-1 px-2.5 py-0.5 rounded text-[11px] font-bold ${
                          sc.passed === true
                            ? "bg-emerald-50 text-emerald-700 border border-emerald-200"
                            : sc.passed === false
                            ? "bg-rose-50 text-rose-700 border border-rose-200"
                            : "bg-slate-100 text-slate-700"
                        }`}>
                          <span>{sc.score}/{sc.total_questions} ({sc.percentage}%)</span>
                          {sc.passed === true && (
                            <span className="flex items-center gap-0.5 text-emerald-700">
                              <Check className="w-3 h-3" />
                              <span>Passed</span>
                            </span>
                          )}
                          {sc.passed === false && (
                            <span className="flex items-center gap-0.5 text-rose-700">
                              <X className="w-3 h-3" />
                              <span>Failed</span>
                            </span>
                          )}
                        </span>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>

            {/* Notification History */}
            <div>
              <h4 className="text-xs font-bold text-slate-700 uppercase tracking-wider mb-2">
                Recent Student Notifications ({selectedStudentDetail.notification_history.length})
              </h4>
              {selectedStudentDetail.notification_history.length === 0 ? (
                <div className="p-4 bg-slate-50 rounded-xl text-center text-xs text-slate-400 italic">
                  No automated cohort notifications dispatched to this student yet.
                </div>
              ) : (
                <div className="border border-slate-200 rounded-xl overflow-hidden divide-y divide-slate-100 max-h-48 overflow-y-auto">
                  {selectedStudentDetail.notification_history.map((notif) => (
                    <div key={notif.id} className="p-3 text-xs bg-white space-y-1">
                      <div className="flex items-center justify-between">
                        <span className="font-bold text-slate-800">{notif.title}</span>
                        <span className="text-[10px] text-slate-400">
                          {new Date(notif.created_at).toLocaleString()}
                        </span>
                      </div>
                      <p className="text-[11px] text-slate-600">{notif.message}</p>
                    </div>
                  ))}
                </div>
              )}
            </div>

            <div className="pt-2 flex justify-end">
              <button
                onClick={() => setSelectedStudentDetail(null)}
                className="px-5 py-2 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-700 font-semibold text-xs transition"
              >
                Close Window
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
