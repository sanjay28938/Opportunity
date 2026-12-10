"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { adminApi } from "@/lib/api";
import { getUser } from "@/lib/auth";
import AdminNav from "@/components/AdminNav";
import {
  CohortOverviewResponse,
  StudentPilotSummary,
  TechnicalProblemReport,
  CollegeInfo,
} from "@/types";
import {
  Users,
  AlertTriangle,
  CheckCircle2,
  Clock,
  Sparkles,
  RefreshCw,
  Search,
  Filter,
  ShieldAlert,
  ArrowRight,
  TrendingUp,
  MessageSquare,
  Activity,
  Award,
  Bug,
  HelpCircle,
  Building2,
} from "lucide-react";

export default function AdminPilotMonitoringPage() {
  const router = useRouter();
  const [currentUser, setCurrentUser] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [data, setData] = useState<CohortOverviewResponse | null>(null);

  // Filters
  const [selectedCollegeId, setSelectedCollegeId] = useState<string>("all");
  const [selectedDomain, setSelectedDomain] = useState<string>("all");
  const [searchQuery, setSearchQuery] = useState("");
  const [tab, setTab] = useState<"stuck" | "all_students" | "feedback" | "issues">("stuck");

  useEffect(() => {
    const user = getUser();
    if (!user) {
      router.push("/login");
      return;
    }
    setCurrentUser(user);
    // Admin access check: only head_admin or college_admin allowed
    if (user.role !== "head_admin" && user.role !== "college_admin") {
      setError("Access Denied: This dashboard is strictly restricted to Head and College Administrators.");
      setLoading(false);
      return;
    }
    loadCohortData("all");
  }, [router]);

  const loadCohortData = async (collegeIdOverride?: string) => {
    try {
      setLoading(true);
      setError(null);
      const targetCollege = collegeIdOverride !== undefined ? collegeIdOverride : selectedCollegeId;
      const cId = targetCollege === "all" ? null : Number(targetCollege);
      const res = await adminApi.getPilotCohortOverview(undefined, cId);
      setData(res);
    } catch (err: any) {
      setError(err.message || "Failed to load pilot cohort overview data.");
    } finally {
      setLoading(false);
    }
  };

  const handleCollegeChange = (newCollegeId: string) => {
    setSelectedCollegeId(newCollegeId);
    loadCohortData(newCollegeId);
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-slate-50 py-8 px-4 sm:px-6 lg:px-8">
        <AdminNav />
        <div className="max-w-7xl mx-auto py-24 text-center">
          <div className="w-10 h-10 border-3 border-indigo-200 border-t-indigo-600 rounded-full animate-spin mx-auto mb-4" />
          <h2 className="text-sm font-bold text-slate-700">Loading Pilot Cohort Telemetry...</h2>
          <p className="text-xs text-slate-500 mt-1">Aggregating real-time student velocity and feedback</p>
        </div>
      </div>
    );
  }

  if (error && !data) {
    return (
      <div className="min-h-screen bg-slate-50 py-8 px-4 sm:px-6 lg:px-8">
        <AdminNav />
        <div className="max-w-2xl mx-auto py-16 text-center">
          <div className="p-8 bg-white rounded-2xl border border-rose-200 shadow-xs">
            <div className="w-12 h-12 rounded-2xl bg-rose-50 border border-rose-200 text-rose-600 flex items-center justify-center mx-auto mb-4">
              <ShieldAlert className="w-6 h-6" />
            </div>
            <h2 className="text-base font-bold text-slate-900 mb-2">Access or Telemetry Error</h2>
            <p className="text-xs text-rose-700 mb-6">{error}</p>
            <div className="flex items-center justify-center gap-3">
              <button
                onClick={() => loadCohortData()}
                className="px-4 py-2 bg-indigo-600 hover:bg-indigo-700 text-white rounded-xl text-xs font-bold transition flex items-center gap-2"
              >
                <RefreshCw className="w-3.5 h-3.5" />
                Retry Telemetry
              </button>
              <Link
                href="/admin"
                className="px-4 py-2 bg-slate-100 hover:bg-slate-200 text-slate-700 rounded-xl text-xs font-semibold transition"
              >
                Back to Admin Overview
              </Link>
            </div>
          </div>
        </div>
      </div>
    );
  }

  const summary = data?.cohort_summary;
  const students = data?.students || [];
  const technicalProblems = data?.recent_technical_problems || [];
  const stuckStudents = students.filter((s) => s.is_stuck);

  // Filtered students for list view
  const filteredStudents = students.filter((s) => {
    const matchesDomain =
      selectedDomain === "all" ||
      (s.active_domain && s.active_domain.toLowerCase().includes(selectedDomain.toLowerCase()));
    const matchesSearch =
      searchQuery.trim() === "" ||
      s.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
      s.email.toLowerCase().includes(searchQuery.toLowerCase()) ||
      (s.college_name && s.college_name.toLowerCase().includes(searchQuery.toLowerCase()));
    return matchesDomain && matchesSearch;
  });

  const avgFeedback = summary?.average_feedback;

  return (
    <div className="min-h-screen bg-slate-50/50 py-8 px-4 sm:px-6 lg:px-8 space-y-8">
      <AdminNav />

      {/* Header & Controls */}
      <div className="max-w-7xl mx-auto flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2 mb-1">
            <span className="px-2.5 py-0.5 rounded-full bg-indigo-100 text-indigo-700 font-bold text-[10px] tracking-wide uppercase">
              14-Day Pilot Live
            </span>
            <span className="text-xs text-slate-400">•</span>
            <span className="text-xs text-slate-500 font-medium">Real-Time Cohort Telemetry</span>
          </div>
          <h1 className="text-2xl font-black text-slate-900 tracking-tight">
            Pilot Cohort Monitoring & Early Intervention
          </h1>
          <p className="text-xs text-slate-600 mt-1 max-w-2xl">
            Track student velocity, identify students stuck on multi-attempt tasks, and analyze 9-dimension daily curriculum feedback.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-3">
          {/* Head Admin College Selector */}
          {currentUser?.role === "head_admin" && (
            <div className="flex items-center gap-2 bg-white border border-slate-200/90 rounded-xl px-3 py-1.5 shadow-2xs">
              <Building2 className="w-4 h-4 text-indigo-600 shrink-0" />
              <div className="flex flex-col">
                <span className="text-[9px] font-bold uppercase tracking-wider text-slate-400">College Filter</span>
                <select
                  value={selectedCollegeId}
                  onChange={(e) => handleCollegeChange(e.target.value)}
                  className="text-xs font-semibold text-slate-800 bg-transparent focus:outline-hidden cursor-pointer"
                >
                  <option value="all">
                    All Colleges ({data?.available_colleges?.reduce((acc, c) => acc + c.student_count, 0) || summary?.total_students || 0} students)
                  </option>
                  {data?.available_colleges?.map((c) => (
                    <option key={c.id} value={c.id.toString()}>
                      {c.name} ({c.college_code}) — {c.student_count} student{c.student_count === 1 ? "" : "s"}
                    </option>
                  ))}
                </select>
              </div>
            </div>
          )}

          {/* College Admin Assigned College Badge */}
          {currentUser?.role === "college_admin" && (
            <div className="flex items-center gap-2.5 bg-white border border-slate-200/90 rounded-xl px-3.5 py-2 shadow-2xs">
              <Building2 className="w-4 h-4 text-indigo-600 shrink-0" />
              <div>
                <p className="text-[9px] font-bold uppercase tracking-wider text-slate-400">Assigned College</p>
                <p className="text-xs font-bold text-slate-900">
                  {summary?.selected_college_name || "My College"}{" "}
                  {summary?.selected_college_code && (
                    <span className="text-indigo-600 font-semibold">({summary.selected_college_code})</span>
                  )}
                </p>
              </div>
            </div>
          )}

          <button
            onClick={() => loadCohortData()}
            className="px-3.5 py-2 bg-white border border-slate-200 text-slate-700 hover:bg-slate-50 rounded-xl text-xs font-semibold shadow-2xs transition flex items-center gap-1.5"
          >
            <RefreshCw className="w-3.5 h-3.5 text-slate-500" />
            <span>Refresh</span>
          </button>
        </div>
      </div>

      {/* Selected College Scope Notice */}
      {summary?.selected_college_id && (
        <div className="max-w-7xl mx-auto px-4 py-2.5 bg-indigo-50/70 border border-indigo-200/60 rounded-xl flex items-center justify-between text-xs shadow-2xs">
          <div className="flex items-center gap-2 text-indigo-950 font-medium">
            <Building2 className="w-4 h-4 text-indigo-600 shrink-0" />
            <span>
              Filtered by College: <strong className="font-bold text-indigo-900">{summary.selected_college_name}</strong>{" "}
              {summary.selected_college_code && (
                <span className="text-indigo-600 font-mono text-[11px]">[{summary.selected_college_code}]</span>
              )}
            </span>
          </div>
          <span className="px-2.5 py-0.5 rounded-full bg-indigo-100 text-indigo-800 font-bold text-[11px]">
            {summary.total_students} Enrolled Student{summary.total_students === 1 ? "" : "s"}
          </span>
        </div>
      )}

      {/* Top Telemetry Stat Cards */}
      <div className="max-w-7xl mx-auto grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {/* Total Students */}
        <div className="p-5 bg-white rounded-2xl border border-slate-200/80 shadow-2xs">
          <div className="flex items-center justify-between">
            <span className="text-xs font-bold text-slate-500">Enrolled Students</span>
            <div className="w-8 h-8 rounded-xl bg-indigo-50 text-indigo-600 flex items-center justify-center">
              <Users className="w-4 h-4" />
            </div>
          </div>
          <div className="mt-3 flex items-baseline gap-2">
            <span className="text-2xl font-black text-slate-900">{summary?.total_students || 0}</span>
            <span className="text-[11px] text-slate-500 font-medium">pilot participants</span>
          </div>
        </div>

        {/* Active Students */}
        <div className="p-5 bg-white rounded-2xl border border-slate-200/80 shadow-2xs">
          <div className="flex items-center justify-between">
            <span className="text-xs font-bold text-slate-500">Active Students</span>
            <div className="w-8 h-8 rounded-xl bg-emerald-50 text-emerald-600 flex items-center justify-center">
              <TrendingUp className="w-4 h-4" />
            </div>
          </div>
          <div className="mt-3 flex items-baseline gap-2">
            <span className="text-2xl font-black text-emerald-600">{summary?.active_students || 0}</span>
            <span className="text-[11px] text-slate-500 font-medium">active within 7 days</span>
          </div>
        </div>

        {/* Stuck Students Alert */}
        <div className="p-5 bg-white rounded-2xl border border-amber-200 bg-amber-50/20 shadow-2xs">
          <div className="flex items-center justify-between">
            <span className="text-xs font-bold text-amber-800">Stuck / At-Risk</span>
            <div className="w-8 h-8 rounded-xl bg-amber-100 text-amber-700 flex items-center justify-center">
              <AlertTriangle className="w-4 h-4" />
            </div>
          </div>
          <div className="mt-3 flex items-baseline gap-2">
            <span className="text-2xl font-black text-amber-700">{summary?.stuck_students || 0}</span>
            <span className="text-[11px] text-amber-700 font-semibold">requires intervention</span>
          </div>
        </div>

        {/* Feedback Submissions */}
        <div className="p-5 bg-white rounded-2xl border border-slate-200/80 shadow-2xs">
          <div className="flex items-center justify-between">
            <span className="text-xs font-bold text-slate-500">Feedback Reports</span>
            <div className="w-8 h-8 rounded-xl bg-purple-50 text-purple-600 flex items-center justify-center">
              <MessageSquare className="w-4 h-4" />
            </div>
          </div>
          <div className="mt-3 flex items-baseline gap-2">
            <span className="text-2xl font-black text-slate-900">
              {avgFeedback?.total_feedback_submissions || 0}
            </span>
            <span className="text-[11px] text-slate-500 font-medium">submissions</span>
          </div>
        </div>
      </div>

      {/* Navigation Tabs */}
      <div className="max-w-7xl mx-auto border-b border-slate-200">
        <nav className="flex space-x-6">
          <button
            onClick={() => setTab("stuck")}
            className={`pb-3 text-xs font-bold flex items-center gap-2 border-b-2 transition ${
              tab === "stuck"
                ? "border-amber-600 text-amber-700"
                : "border-transparent text-slate-500 hover:text-slate-800"
            }`}
          >
            <AlertTriangle className="w-4 h-4" />
            <span>Stuck Students & Interventions</span>
            {stuckStudents.length > 0 && (
              <span className="px-2 py-0.5 rounded-full text-[10px] bg-amber-100 text-amber-800">
                {stuckStudents.length}
              </span>
            )}
          </button>

          <button
            onClick={() => setTab("all_students")}
            className={`pb-3 text-xs font-bold flex items-center gap-2 border-b-2 transition ${
              tab === "all_students"
                ? "border-indigo-600 text-indigo-600"
                : "border-transparent text-slate-500 hover:text-slate-800"
            }`}
          >
            <Users className="w-4 h-4" />
            <span>All Students Progress</span>
            <span className="px-2 py-0.5 rounded-full text-[10px] bg-slate-100 text-slate-600">
              {students.length}
            </span>
          </button>

          <button
            onClick={() => setTab("feedback")}
            className={`pb-3 text-xs font-bold flex items-center gap-2 border-b-2 transition ${
              tab === "feedback"
                ? "border-indigo-600 text-indigo-600"
                : "border-transparent text-slate-500 hover:text-slate-800"
            }`}
          >
            <Sparkles className="w-4 h-4" />
            <span>9-Dimension Feedback Analytics</span>
          </button>

          <button
            onClick={() => setTab("issues")}
            className={`pb-3 text-xs font-bold flex items-center gap-2 border-b-2 transition ${
              tab === "issues"
                ? "border-rose-600 text-rose-700"
                : "border-transparent text-slate-500 hover:text-slate-800"
            }`}
          >
            <Bug className="w-4 h-4" />
            <span>Reported Technical Issues</span>
            {technicalProblems.length > 0 && (
              <span className="px-2 py-0.5 rounded-full text-[10px] bg-rose-100 text-rose-800">
                {technicalProblems.length}
              </span>
            )}
          </button>
        </nav>
      </div>

      {/* TAB CONTENT 1: STUCK STUDENTS */}
      {tab === "stuck" && (
        <div className="max-w-7xl mx-auto space-y-4">
          {stuckStudents.length === 0 ? (
            <div className="p-12 bg-white rounded-2xl border border-slate-200/80 text-center">
              <div className="w-12 h-12 rounded-2xl bg-emerald-50 text-emerald-600 flex items-center justify-center mx-auto mb-3">
                <CheckCircle2 className="w-6 h-6" />
              </div>
              <h3 className="text-sm font-bold text-slate-900">Zero Stuck Students</h3>
              <p className="text-xs text-slate-500 mt-1 max-w-md mx-auto">
                No students currently have ≥3 consecutive task failures or multi-day inactivity blocks. All cohort participants are progressing normally.
              </p>
            </div>
          ) : (
            <div className="bg-white rounded-2xl border border-amber-200/80 overflow-hidden shadow-xs">
              <div className="px-6 py-4 bg-amber-50/40 border-b border-amber-200/60 flex items-center justify-between">
                <div>
                  <h3 className="text-sm font-bold text-amber-900">Immediate Intervention Queue</h3>
                  <p className="text-xs text-amber-700">
                    Students flagged by auto-grader failure telemetry or inactivity monitors.
                  </p>
                </div>
                <span className="text-xs font-bold text-amber-800 bg-amber-100 px-3 py-1 rounded-lg">
                  {stuckStudents.length} Students Flagged
                </span>
              </div>

              <div className="overflow-x-auto">
                <table className="w-full text-left border-collapse">
                  <thead>
                    <tr className="border-b border-slate-100 bg-slate-50/50 text-[11px] font-bold text-slate-500 uppercase tracking-wider">
                      <th className="py-3 px-6">Student</th>
                      <th className="py-3 px-4">Domain</th>
                      <th className="py-3 px-4">Progress</th>
                      <th className="py-3 px-6">Stuck Reason</th>
                      <th className="py-3 px-4 text-right">Action</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100 text-xs">
                    {stuckStudents.map((s) => (
                      <tr key={s.student_id} className="hover:bg-amber-50/20 transition">
                        <td className="py-4 px-6">
                          <p className="font-bold text-slate-900">{s.name}</p>
                          <p className="text-[11px] text-slate-500">{s.email}</p>
                          {s.college_name && (
                            <span className="inline-block mt-1 text-[10px] font-medium text-slate-600 bg-slate-100 border border-slate-200/80 px-1.5 py-0.5 rounded">
                              {s.college_name}
                            </span>
                          )}
                        </td>
                        <td className="py-4 px-4 text-slate-700 font-medium">
                          {s.active_domain || "Unassigned"}
                        </td>
                        <td className="py-4 px-4">
                          <span className="font-semibold text-slate-800">{s.days_completed} / 14</span> Days
                          <p className="text-[11px] text-slate-400">{s.tasks_passed} tasks passed</p>
                        </td>
                        <td className="py-4 px-6">
                          <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg bg-amber-50 border border-amber-200 text-amber-800 font-medium text-xs">
                            <AlertTriangle className="w-3.5 h-3.5 text-amber-600 shrink-0" />
                            {s.stuck_reason}
                          </span>
                        </td>
                        <td className="py-4 px-4 text-right">
                          <a
                            href={`mailto:${s.email}?subject=OpportunityAI Pilot Support: Day ${s.days_completed + 1} Assistance`}
                            className="inline-flex items-center gap-1 px-3 py-1.5 bg-indigo-50 hover:bg-indigo-100 text-indigo-700 font-semibold rounded-lg text-xs transition"
                          >
                            <span>Reach Out</span>
                            <ArrowRight className="w-3 h-3" />
                          </a>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}
        </div>
      )}

      {/* TAB CONTENT 2: ALL STUDENTS PROGRESS */}
      {tab === "all_students" && (
        <div className="max-w-7xl mx-auto space-y-4">
          {/* Controls / Filter Bar */}
          <div className="bg-white p-4 rounded-2xl border border-slate-200/80 shadow-2xs flex flex-col sm:flex-row items-center justify-between gap-3">
            <div className="relative w-full sm:w-80">
              <Search className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
              <input
                type="text"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                placeholder="Search student by name or email..."
                className="w-full text-xs pl-9 pr-3 py-2 rounded-xl border border-slate-200 focus:outline-hidden focus:ring-2 focus:ring-indigo-500"
              />
            </div>

            <div className="flex items-center gap-2 w-full sm:w-auto">
              <Filter className="w-3.5 h-3.5 text-slate-500" />
              <select
                value={selectedDomain}
                onChange={(e) => setSelectedDomain(e.target.value)}
                className="text-xs py-2 px-3 rounded-xl border border-slate-200 bg-white font-medium text-slate-700 focus:outline-hidden focus:ring-2 focus:ring-indigo-500"
              >
                <option value="all">All Domains</option>
                <option value="python">Python Developer</option>
                <option value="java">Java Developer</option>
                <option value="full stack">Full Stack Web</option>
                <option value="data analyst">Data Analyst</option>
              </select>
            </div>
          </div>

          {/* Students Table */}
          <div className="bg-white rounded-2xl border border-slate-200/80 overflow-hidden shadow-xs">
            <div className="overflow-x-auto">
              <table className="w-full text-left border-collapse">
                <thead>
                  <tr className="border-b border-slate-100 bg-slate-50/50 text-[11px] font-bold text-slate-500 uppercase tracking-wider">
                    <th className="py-3 px-6">Student</th>
                    <th className="py-3 px-4">Domain</th>
                    <th className="py-3 px-4">Days Completed</th>
                    <th className="py-3 px-4">Tasks Passed</th>
                    <th className="py-3 px-4">Attempts</th>
                    <th className="py-3 px-4">Feedback Given</th>
                    <th className="py-3 px-6 text-right">Status</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 text-xs">
                  {filteredStudents.length === 0 ? (
                    <tr>
                      <td colSpan={7} className="py-8 text-center text-slate-500">
                        No students match the selected filter.
                      </td>
                    </tr>
                  ) : (
                    filteredStudents.map((s) => (
                      <tr key={s.student_id} className="hover:bg-slate-50/60 transition">
                        <td className="py-4 px-6">
                          <p className="font-bold text-slate-900">{s.name}</p>
                          <p className="text-[11px] text-slate-500">{s.email}</p>
                          {s.college_name && (
                            <span className="inline-block mt-1 text-[10px] font-medium text-slate-600 bg-slate-100 border border-slate-200/80 px-1.5 py-0.5 rounded">
                              {s.college_name}
                            </span>
                          )}
                        </td>
                        <td className="py-4 px-4 text-slate-700 font-medium">
                          {s.active_domain || "Unassigned"}
                        </td>
                        <td className="py-4 px-4 font-semibold text-slate-900">
                          {s.days_completed} / 14
                        </td>
                        <td className="py-4 px-4">
                          <span className="font-semibold text-emerald-600">{s.tasks_passed}</span>
                          <span className="text-slate-400"> / {s.tasks_passed + s.tasks_pending}</span>
                        </td>
                        <td className="py-4 px-4 text-slate-600">{s.total_attempts}</td>
                        <td className="py-4 px-4">
                          <span className="px-2 py-0.5 rounded-full text-[11px] font-semibold bg-purple-50 text-purple-700">
                            {s.feedback_count} Days
                          </span>
                        </td>
                        <td className="py-4 px-6 text-right">
                          {s.is_stuck ? (
                            <span className="px-2.5 py-1 rounded-full text-[10px] font-bold bg-amber-100 text-amber-800">
                              Stuck
                            </span>
                          ) : (
                            <span className="px-2.5 py-1 rounded-full text-[10px] font-bold bg-emerald-100 text-emerald-800">
                              On Track
                            </span>
                          )}
                        </td>
                      </tr>
                    ))
                  )}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}

      {/* TAB CONTENT 3: 9-DIMENSION FEEDBACK ANALYTICS */}
      {tab === "feedback" && (
        <div className="max-w-7xl mx-auto space-y-6">
          <div className="p-6 bg-white rounded-2xl border border-slate-200/80 shadow-xs">
            <h3 className="text-sm font-bold text-slate-900 mb-1">
              Curriculum Health & Pedagogical Quality (1-5 Scale)
            </h3>
            <p className="text-xs text-slate-500 mb-6">
              Aggregated across all daily feedback submissions from the 14-day cohort.
            </p>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {[
                { label: "Lesson Clarity", score: avgFeedback?.lesson_clarity || 0.0, desc: "Explanation accessibility" },
                { label: "Topic Difficulty", score: avgFeedback?.topic_difficulty || 0.0, desc: "Conceptual challenge level" },
                { label: "Practical Usefulness", score: avgFeedback?.practical_usefulness || 0.0, desc: "Real-world engineering relevance" },
                { label: "Task Difficulty", score: avgFeedback?.task_difficulty || 0.0, desc: "Coding drill complexity" },
                { label: "Hints Quality", score: avgFeedback?.hints_quality || 0.0, desc: "Progressive hint effectiveness" },
                { label: "Auto-Grader Feedback", score: avgFeedback?.evaluation_feedback_quality || 0.0, desc: "Actionable failure diagnostics" },
                { label: "Concept Confidence", score: avgFeedback?.concept_confidence || 0.0, desc: "Independent application mastery" },
              ].map((dim, idx) => {
                const percentage = Math.min(100, Math.max(0, (dim.score / 5.0) * 100));
                return (
                  <div key={idx} className="p-4 rounded-xl border border-slate-100 bg-slate-50/50 space-y-2">
                    <div className="flex items-center justify-between">
                      <span className="text-xs font-bold text-slate-800">{dim.label}</span>
                      <span className="text-sm font-black text-indigo-600">{dim.score.toFixed(1)} / 5.0</span>
                    </div>
                    <p className="text-[11px] text-slate-500">{dim.desc}</p>
                    <div className="w-full bg-slate-200 h-2 rounded-full overflow-hidden">
                      <div
                        className="bg-indigo-600 h-full rounded-full transition-all duration-500"
                        style={{ width: `${percentage}%` }}
                      />
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        </div>
      )}

      {/* TAB CONTENT 4: REPORTED TECHNICAL ISSUES */}
      {tab === "issues" && (
        <div className="max-w-7xl mx-auto space-y-4">
          <div className="bg-white rounded-2xl border border-slate-200/80 overflow-hidden shadow-xs">
            <div className="px-6 py-4 bg-slate-50/60 border-b border-slate-100">
              <h3 className="text-sm font-bold text-slate-900">Student-Reported Technical Obstacles</h3>
              <p className="text-xs text-slate-500">
                Direct feedback from daily submissions detailing runner slowdowns, environment issues, or syntax ambiguities.
              </p>
            </div>

            {technicalProblems.length === 0 ? (
              <div className="p-12 text-center text-xs text-slate-500">
                No technical obstacles have been reported by students yet.
              </div>
            ) : (
              <div className="divide-y divide-slate-100">
                {technicalProblems.map((issue, idx) => (
                  <div key={idx} className="p-6 hover:bg-slate-50/50 transition">
                    <div className="flex items-start justify-between gap-4 mb-2">
                      <div>
                        <span className="text-xs font-bold text-slate-900">{issue.student_name}</span>
                        <span className="text-xs text-slate-400 mx-2">•</span>
                        <span className="text-xs text-slate-500">{issue.student_email}</span>
                        <span className="text-xs text-slate-400 mx-2">•</span>
                        <span className="px-2 py-0.5 rounded-md bg-indigo-50 text-indigo-700 text-[10px] font-semibold">
                          {issue.domain_name || "Domain"} — Day {issue.day_number || 1}
                        </span>
                      </div>
                      <span className="text-[11px] text-slate-400">
                        {new Date(issue.created_at).toLocaleDateString()}
                      </span>
                    </div>
                    <p className="text-xs text-slate-700 bg-slate-50 p-3 rounded-xl border border-slate-200/60 font-mono">
                      {issue.technical_problems}
                    </p>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
