"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { planApi, profileApi, checkpointApi } from "@/lib/api";
import { isAuthenticated } from "@/lib/auth";
import {
  PlanResponse,
  PlanStepResponse,
  PriorityLevel,
  FitLevel,
  CheckpointSummaryResponse,
} from "@/types";
import {
  AlertCircle,
  Target,
  Sparkles,
  Globe,
  Bot,
  Compass,
  Sprout,
  Calendar,
  BookOpen,
  Users,
  Briefcase,
  CheckCircle2,
  Layers,
  Edit3,
  FileText,
  MapPin,
  Lock,
  Clock,
  ArrowRight,
  ArrowLeft,
  X,
  Check,
  TrendingUp,
  Award,
} from "lucide-react";

export default function PlanDetailPage() {
  const router = useRouter();
  const params = useParams();
  const planId = Number(params?.id);

  const [plan, setPlan] = useState<PlanResponse | null>(null);
  const [steps, setSteps] = useState<PlanStepResponse[]>([]);
  const [checkpointSummary, setCheckpointSummary] = useState<CheckpointSummaryResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [toastError, setToastError] = useState<string | null>(null);

  useEffect(() => {
    if (!isAuthenticated()) {
      router.push("/login");
      return;
    }

    if (isNaN(planId)) {
      setError("Invalid plan ID.");
      setLoading(false);
      return;
    }

    const fetchPlan = async () => {
      try {
        setLoading(true);
        setError(null);
        const [profile, data, cpSummary] = await Promise.all([
          profileApi.getProfile(),
          planApi.getPlan(planId),
          checkpointApi.getSummary(planId).catch(() => null),
        ]);
        if (!profile || !profile.onboarding_completed) {
          router.push("/onboarding");
          return;
        }
        setPlan(data);
        setSteps(data.steps || []);
        setCheckpointSummary(cpSummary);
      } catch (err: any) {
        if (err.status === 401) {
          router.push("/login");
          return;
        }
        setError(
          err.message || "Failed to load plan details. It may not exist or belong to another account."
        );
      } finally {
        setLoading(false);
      }
    };

    fetchPlan();
  }, [planId, router]);

  // --- Optimistic Step Toggling ---
  const handleToggleStep = async (stepId: number) => {
    const targetStep = steps.find((s) => s.id === stepId);
    if (!targetStep) return;

    const previousIsDone = targetStep.is_done;
    const newIsDone = !previousIsDone;

    // 1. Optimistic local update
    setSteps((prev) =>
      prev.map((s) =>
        s.id === stepId
          ? {
              ...s,
              is_done: newIsDone,
              completed_at: newIsDone ? new Date().toISOString() : null,
            }
          : s
      )
    );

    // 2. Dispatch network update
    try {
      const serverUpdated = await planApi.toggleStep(stepId);
      setSteps((prev) => prev.map((s) => (s.id === stepId ? serverUpdated : s)));
    } catch (err: any) {
      // 3. Rollback on failure
      setSteps((prev) =>
        prev.map((s) =>
          s.id === stepId
            ? {
                ...s,
                is_done: previousIsDone,
                completed_at: targetStep.completed_at,
              }
            : s
        )
      );
      setToastError(
        err.message || "Failed to save step progress. Please check your connection."
      );
      setTimeout(() => setToastError(null), 4000);
    }
  };

  if (loading) {
    return (
      <div className="max-w-4xl mx-auto py-24 text-center">
        <div className="w-10 h-10 border-4 border-indigo-200 border-t-indigo-600 rounded-full animate-spin mx-auto mb-4" />
        <p className="text-slate-500 font-medium text-sm">
          Loading your personalized career plan...
        </p>
      </div>
    );
  }

  if (error || !plan) {
    return (
      <div className="max-w-xl mx-auto my-12 bg-white p-8 rounded-2xl border border-slate-200 text-center shadow-xs">
        <div className="w-12 h-12 bg-rose-50 text-rose-600 rounded-full flex items-center justify-center mx-auto mb-4">
          <AlertCircle className="w-6 h-6 text-rose-600" />
        </div>
        <h2 className="text-xl font-bold text-slate-900 mb-2">Plan Not Found</h2>
        <p className="text-sm text-slate-600 mb-6">{error || "Unable to load plan."}</p>
        <Link
          href="/dashboard"
          className="px-5 py-2.5 rounded-xl bg-indigo-600 text-white font-medium hover:bg-indigo-700 transition-colors inline-flex items-center gap-2 text-sm shadow-xs"
        >
          <ArrowLeft className="w-4 h-4" />
          <span>Back to Dashboard</span>
        </Link>
      </div>
    );
  }

  const result = plan.result_json;
  const totalStepsCount = steps.length;
  const completedStepsCount = steps.filter((s) => s.is_done).length;
  const overallPercent =
    totalStepsCount > 0
      ? Math.round((completedStepsCount / totalStepsCount) * 100)
      : 0;

  const getFitBadge = (level: FitLevel) => {
    switch (level) {
      case "high":
        return "bg-emerald-50 text-emerald-700 border-emerald-200";
      case "medium":
        return "bg-amber-50 text-amber-700 border-amber-200";
      case "low":
        return "bg-slate-100 text-slate-700 border-slate-200";
    }
  };

  const getPriorityBadge = (priority: PriorityLevel) => {
    switch (priority) {
      case "high":
        return "bg-rose-50 text-rose-700 border-rose-200";
      case "medium":
        return "bg-amber-50 text-amber-700 border-amber-200";
      case "low":
        return "bg-slate-100 text-slate-600 border-slate-200";
    }
  };

  const durationMonths = plan.duration_months || plan.result_json?.duration_months || 5;
  const startingLevel = plan.starting_level || plan.result_json?.starting_level;
  const checkpointSchedule = plan.checkpoint_schedule || plan.result_json?.checkpoint_schedule || [];
  const roadmapPattern = plan.roadmap_pattern || plan.result_json?.roadmap_pattern || "pattern_2";
  const isPattern1 = roadmapPattern === "pattern_1";

  const getStartingLevelBadge = (level?: string) => {
    switch (level?.toLowerCase()) {
      case "advanced":
        return "bg-purple-50 text-purple-700 border-purple-200";
      case "intermediate":
        return "bg-indigo-50 text-indigo-700 border-indigo-200";
      case "beginner_plus":
        return "bg-teal-50 text-teal-700 border-teal-200";
      case "beginner":
      default:
        return "bg-sky-50 text-sky-700 border-sky-200";
    }
  };

  const formatStartingLevel = (level?: string) => {
    switch (level?.toLowerCase()) {
      case "advanced":
        return "Advanced Track";
      case "intermediate":
        return "Intermediate Track";
      case "beginner_plus":
        return "Beginner+ Track";
      case "beginner":
        return "Beginner Track";
      default:
        return "Assessed Track";
    }
  };

  return (
    <div className="max-w-5xl mx-auto pb-20">
      {/* Toast Error Alert */}
      {toastError && (
        <div className="fixed bottom-6 right-6 z-50 bg-rose-50 text-rose-900 px-4 py-3 rounded-xl shadow-lg border border-rose-200 flex items-center gap-3 text-sm animate-in fade-in">
          <AlertCircle className="w-4 h-4 text-rose-600 shrink-0" />
          <span className="font-medium">{toastError}</span>
          <button
            onClick={() => setToastError(null)}
            className="text-rose-600 hover:text-rose-900 font-bold ml-2 p-1"
            aria-label="Dismiss error"
          >
            <X className="w-4 h-4" />
          </button>
        </div>
      )}

      {/* Top Navigation & Breadcrumbs */}
      <div className="mb-6 flex flex-wrap items-center justify-between gap-3">
        <div className="flex flex-wrap items-center gap-3">
          <Link
            href="/dashboard"
            className="text-sm font-medium text-slate-500 hover:text-indigo-600 transition-colors inline-flex items-center gap-1.5"
          >
            <ArrowLeft className="w-4 h-4" />
            <span>Back to Dashboard</span>
          </Link>
          <span className="text-slate-300">|</span>
          <Link
            href="/curriculum"
            className="text-xs font-semibold text-indigo-700 bg-indigo-50 border border-indigo-200 px-2.5 py-1 rounded-lg hover:bg-indigo-100 transition-colors"
          >
            Semester Curriculum
          </Link>
          <Link
            href="/today"
            className="text-xs font-semibold text-slate-700 bg-white border border-slate-200 px-2.5 py-1 rounded-lg hover:bg-slate-50 transition-colors"
          >
            Today&apos;s Drill
          </Link>
          <Link
            href={`/plan/${plan.id}/syllabus`}
            className="text-xs font-semibold text-slate-700 bg-white border border-slate-200 px-2.5 py-1 rounded-lg hover:bg-slate-50 transition-colors"
          >
            Full Syllabus
          </Link>
          <Link
            href={`/plan/${plan.id}/portfolio`}
            className="text-xs font-semibold text-slate-700 bg-white border border-slate-200 px-2.5 py-1 rounded-lg hover:bg-slate-50 transition-colors"
          >
            Resume &amp; Portfolio
          </Link>
        </div>

        <span className="text-xs text-slate-500">
          Generated on{" "}
          {new Date(plan.created_at).toLocaleDateString("en-US", {
            month: "short",
            day: "numeric",
            year: "numeric",
          })}
        </span>
      </div>

      {/* Source Notice Banner */}
      {plan.source === "template" ? (
        <div className="mb-8 p-4 bg-white border border-slate-200/80 rounded-2xl flex items-center justify-between gap-3 text-xs text-slate-800 shadow-xs">
          <div className="flex items-center gap-2.5">
            <Target className="w-5 h-5 text-indigo-600 shrink-0" />
            <div>
              <p className="font-semibold text-slate-900">
                Curated Curriculum &bull; {isPattern1 ? "Pattern 1 (Mastery & Acceleration Track)" : "Pattern 2 (Foundation Builder Track)"}
              </p>
              <p className="text-slate-600 text-[11px] mt-0.5">
                Calibrated to your diagnostic benchmark score. Professionally structured by senior curriculum architects to advance your career.
              </p>
            </div>
          </div>
          <span className="shrink-0 px-2.5 py-1 bg-slate-100 text-slate-700 rounded-full font-bold text-[10px] uppercase tracking-wider border border-slate-200">
            Standard Track
          </span>
        </div>
      ) : (
        <div className="mb-8 p-4 bg-white border border-slate-200/80 rounded-2xl flex items-center justify-between gap-3 text-xs text-slate-800 shadow-xs">
          <div className="flex items-center gap-2.5">
            <Sparkles className="w-5 h-5 text-indigo-600 shrink-0" />
            <div>
              <p className="font-semibold text-slate-900">
                AI Personalized Roadmap &bull; {isPattern1 ? "Pattern 1 (Mastery & Acceleration Track)" : "Pattern 2 (Foundation Builder Track)"}
              </p>
              <p className="text-slate-600 text-[11px] mt-0.5">
                Personalized with Google Gemini based on your diagnostic results and skill strengths.
              </p>
            </div>
          </div>
          <span className="shrink-0 px-2.5 py-1 bg-indigo-50 text-indigo-700 rounded-full font-bold text-[10px] uppercase tracking-wider border border-indigo-200">
            AI Generated
          </span>
        </div>
      )}

      {/* Plan Header Card */}
      <div className="bg-white rounded-2xl border border-slate-200 p-6 sm:p-8 shadow-sm mb-6">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 mb-6">
          <div>
            <div className="flex items-center gap-2 mb-2 flex-wrap">
              <span className="px-3 py-1 rounded-full text-xs font-bold uppercase tracking-wider bg-indigo-50 text-indigo-700 border border-indigo-200 flex items-center gap-1.5">
                {plan.target_role === "Web Developer" ? (
                  <Globe className="w-3.5 h-3.5" />
                ) : (
                  <Bot className="w-3.5 h-3.5" />
                )}
                <span>{plan.target_role}</span>
              </span>
              <span
                className={`px-3 py-1 rounded-full text-xs font-bold uppercase tracking-wider border flex items-center gap-1.5 ${
                  isPattern1
                    ? "bg-emerald-50 text-emerald-800 border-emerald-300"
                    : "bg-blue-50 text-blue-800 border-blue-300"
                }`}
              >
                {isPattern1 ? (
                  <TrendingUp className="w-3.5 h-3.5 text-emerald-600" />
                ) : (
                  <Sprout className="w-3.5 h-3.5 text-blue-600" />
                )}
                <span>
                  {isPattern1
                    ? "Pattern 1 · Mastery Track (≥50%)"
                    : "Pattern 2 · Foundation Builder (<50%)"}
                </span>
              </span>
              <span className="px-3 py-1 rounded-full text-xs font-bold uppercase tracking-wider bg-purple-50 text-purple-700 border border-purple-200 flex items-center gap-1.5">
                <Calendar className="w-3.5 h-3.5" />
                <span>{durationMonths} Months Track</span>
              </span>
              {startingLevel && (
                <span
                  className={`px-3 py-1 rounded-full text-xs font-bold uppercase tracking-wider border flex items-center gap-1.5 ${getStartingLevelBadge(
                    startingLevel
                  )}`}
                >
                  <Target className="w-3.5 h-3.5" />
                  <span>{formatStartingLevel(startingLevel)}</span>
                </span>
              )}
            </div>
            <h1 className="text-3xl font-extrabold text-slate-900 tracking-tight">
              Personalized Career Roadmap
            </h1>
          </div>

          <div className="flex flex-col sm:items-end gap-3">
            <div className="text-right">
              <span className="text-3xl font-black text-indigo-600">
                {overallPercent}%
              </span>
              <span className="block text-xs text-slate-500 font-medium">
                Overall Completed
              </span>
            </div>
          </div>
        </div>

        {/* Overall Progress Bar */}
        <div className="mb-2">
          <div className="flex justify-between items-center text-xs text-slate-600 font-medium mb-1.5">
            <span>Progress checklist</span>
            <span>
              {completedStepsCount} of {totalStepsCount} steps completed
            </span>
          </div>
          <div className="w-full bg-slate-100 rounded-full h-3 overflow-hidden">
            <div
              className={`h-3 rounded-full transition-all duration-300 ${
                overallPercent === 100 ? "bg-emerald-500" : "bg-indigo-600"
              }`}
              style={{ width: `${overallPercent}%` }}
            />
          </div>
        </div>
      </div>

      {/* Quick Navigation Hub */}
      <div className="bg-slate-50 border border-slate-200/80 rounded-2xl p-4 mb-8 flex flex-wrap items-center justify-between gap-3 shadow-xs">
        <div className="flex items-center gap-2">
          <Compass className="w-4 h-4 text-indigo-600" />
          <span className="text-xs font-bold text-slate-800">Direct Launchpad:</span>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <Link
            href={`/plan/${plan.id}/syllabus`}
            className="px-3.5 py-1.5 rounded-lg bg-white border border-slate-200 hover:border-purple-300 hover:bg-purple-50 text-slate-700 hover:text-purple-700 text-xs font-bold transition-colors shadow-xs flex items-center gap-1.5"
          >
            <BookOpen className="w-3.5 h-3.5 text-purple-600" />
            <span>Full Domain Syllabus</span>
          </Link>
          <Link
            href="/community"
            className="px-3.5 py-1.5 rounded-lg bg-white border border-slate-200 hover:border-emerald-300 hover:bg-emerald-50 text-slate-700 hover:text-emerald-700 text-xs font-bold transition-colors shadow-xs flex items-center gap-1.5"
          >
            <Users className="w-3.5 h-3.5 text-emerald-600" />
            <span>Campus Problem Hub</span>
          </Link>
          <a
            href="#checkpoints"
            className="px-3.5 py-1.5 rounded-lg bg-white border border-slate-200 hover:border-amber-300 hover:bg-amber-50 text-slate-700 hover:text-amber-700 text-xs font-bold transition-colors shadow-xs flex items-center gap-1.5"
          >
            <Clock className="w-3.5 h-3.5 text-amber-600" />
            <span>20-Day Checkpoints</span>
          </a>
          <Link
            href={`/plan/${plan.id}/portfolio`}
            className="px-3.5 py-1.5 rounded-lg bg-indigo-50 border border-indigo-200 hover:bg-indigo-100 text-indigo-700 text-xs font-bold transition-colors shadow-xs flex items-center gap-1.5"
          >
            <Briefcase className="w-3.5 h-3.5 text-indigo-600" />
            <span>Portfolio &amp; Resume Builder</span>
          </Link>
        </div>
      </div>

      {/* Pattern & Career Trajectory Banner */}
      <div
        className={`mb-10 p-6 rounded-2xl border ${
          isPattern1
            ? "bg-white border-emerald-200/80 ring-1 ring-emerald-500/10"
            : "bg-white border-blue-200/80 ring-1 ring-blue-500/10"
        } shadow-xs`}
      >
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div className="flex items-start gap-4">
            <div
              className={`w-12 h-12 rounded-xl flex items-center justify-center shrink-0 ${
                isPattern1 ? "bg-emerald-50 text-emerald-700 border border-emerald-200" : "bg-blue-50 text-blue-700 border border-blue-200"
              }`}
            >
              {isPattern1 ? (
                <TrendingUp className="w-6 h-6 text-emerald-600" />
              ) : (
                <Sprout className="w-6 h-6 text-blue-600" />
              )}
            </div>
            <div>
              <div className="flex items-center gap-2 flex-wrap">
                <h3 className="text-lg font-bold text-slate-900">
                  {isPattern1 ? "Pattern 1: Mastery & Acceleration Track" : "Pattern 2: Foundation Builder Track"}
                </h3>
                <span
                  className={`px-2 py-0.5 rounded text-[11px] font-bold uppercase tracking-wider ${
                    isPattern1
                      ? "bg-emerald-50 text-emerald-800 border border-emerald-200"
                      : "bg-blue-50 text-blue-800 border border-blue-200"
                  }`}
                >
                  {isPattern1 ? "Score ≥ 50% Verified" : "Score < 50% / Scaffolded"}
                </span>
              </div>
              <p className="text-sm text-slate-600 mt-1 max-w-2xl leading-relaxed">
                {isPattern1
                  ? "Based on your diagnostic score (≥ 50%), basic syntax was fast-tracked. Your curriculum focuses directly on production architecture, microservices, concurrency, high-performance database design, and recruiter-differentiating capstones."
                  : "Based on your diagnostic score (< 50%), this track provides systematic guided scaffolding. Phase 1 & 2 build rock-solid syntax and debugging confidence, progressively stepping up to full-stack integration and a complete capstone to launch your career."}
              </p>
            </div>
          </div>
          <div className="shrink-0 flex md:flex-col items-center md:items-end justify-between border-t md:border-t-0 pt-3 md:pt-0 border-slate-200/60">
            <span className="text-xs text-slate-500 font-medium">Domain Trajectory</span>
            <span className="text-sm font-bold text-slate-800">{plan.target_role}</span>
          </div>
        </div>
      </div>

      {/* ========================================================
          SECTION 1: BEST-FIT ROLES
          ======================================================== */}
      <section className="mb-12">
        <div className="mb-4">
          <h2 className="text-xl font-bold text-slate-900 flex items-center gap-2">
            <Target className="w-5 h-5 text-indigo-600" />
            <span>1. Target Role Fit Analysis</span>
          </h2>
          <p className="text-xs text-slate-500 mt-0.5">
            Qualitative fit evaluated against India entry-level benchmarks (no arbitrary percentage scores).
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
          {result.roles_analysis.roles.map((role) => {
            const isTarget = role.role_name === plan.target_role;
            return (
              <div
                key={role.role_name}
                className={`bg-white rounded-xl p-6 border shadow-sm flex flex-col justify-between ${
                  isTarget
                    ? "border-indigo-300 ring-2 ring-indigo-500/10"
                    : "border-slate-200"
                }`}
              >
                <div>
                  <div className="flex items-center justify-between mb-3">
                    <h3 className="font-bold text-slate-900 text-lg flex items-center gap-2">
                      {role.role_name}
                      {isTarget && (
                        <span className="text-[10px] font-bold uppercase tracking-wider bg-indigo-600 text-white px-2 py-0.5 rounded-full">
                          Selected
                        </span>
                      )}
                    </h3>

                    <span
                      className={`text-xs font-bold uppercase tracking-wider px-2.5 py-1 rounded-md border ${getFitBadge(
                        role.fit_level
                      )}`}
                    >
                      {role.fit_level} Fit
                    </span>
                  </div>

                  {/* Strengths */}
                  <div className="mb-4">
                    <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider block mb-2">
                      Transferrable Strengths
                    </span>
                    <div className="flex flex-wrap gap-1.5">
                      {role.strengths.map((str, idx) => (
                        <span
                          key={idx}
                          className="text-xs font-medium bg-emerald-50 text-emerald-800 border border-emerald-200 px-2.5 py-1 rounded-md inline-flex items-center gap-1"
                        >
                          <Check className="w-3 h-3 text-emerald-600" />
                          <span>{str}</span>
                        </span>
                      ))}
                    </div>
                  </div>

                  {/* Reasons */}
                  <div>
                    <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider block mb-2">
                      Evaluation Reasons
                    </span>
                    <ul className="space-y-1.5 text-xs text-slate-600">
                      {role.reasons.map((r, idx) => (
                        <li key={idx} className="flex items-start gap-1.5">
                          <span className="text-indigo-500 mt-0.5">•</span>
                          <span>{r}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      </section>

      {/* ========================================================
          SECTION 2: SKILL GAPS
          ======================================================== */}
      <section className="mb-12">
        <div className="mb-4">
          <h2 className="text-xl font-bold text-slate-900 flex items-center gap-2">
            <Layers className="w-5 h-5 text-indigo-600" />
            <span>2. Technical Skill Gaps & Strengths</span>
          </h2>
          <p className="text-xs text-slate-500 mt-0.5">
            Skills categorized into your existing baseline, partial exposure, and critical missing prerequisites.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
          {/* Existing Strengths */}
          <div className="bg-white rounded-xl border border-emerald-200 p-5 shadow-sm">
            <div className="flex items-center gap-2 mb-3 pb-3 border-b border-emerald-100">
              <span className="w-2.5 h-2.5 rounded-full bg-emerald-500" />
              <h3 className="font-bold text-emerald-900 text-sm">
                Existing Strengths ({result.skill_gaps.existing_strengths.length})
              </h3>
            </div>
            <p className="text-xs text-slate-500 mb-3">
              Skills you already possess that transfer directly.
            </p>
            {result.skill_gaps.existing_strengths.length === 0 ? (
              <p className="text-xs text-slate-400 italic">None identified (starting fresh).</p>
            ) : (
              <div className="space-y-2.5">
                {result.skill_gaps.existing_strengths.map((item, idx) => (
                  <div key={idx} className="p-2.5 bg-emerald-50/50 rounded-lg border border-emerald-100">
                    <div className="flex items-center justify-between mb-1">
                      <span className="font-semibold text-xs text-emerald-950">
                        {item.skill}
                      </span>
                      <span className={`text-[10px] font-bold uppercase px-1.5 py-0.5 rounded border ${getPriorityBadge(item.priority)}`}>
                        {item.priority}
                      </span>
                    </div>
                    <p className="text-[11px] text-slate-600 leading-snug">{item.reason}</p>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Partial Skills */}
          <div className="bg-white rounded-xl border border-amber-200 p-5 shadow-sm">
            <div className="flex items-center gap-2 mb-3 pb-3 border-b border-amber-100">
              <span className="w-2.5 h-2.5 rounded-full bg-amber-500" />
              <h3 className="font-bold text-amber-900 text-sm">
                Partial Skills ({result.skill_gaps.partial_skills.length})
              </h3>
            </div>
            <p className="text-xs text-slate-500 mb-3">
              Familiar topics that need deeper production depth.
            </p>
            {result.skill_gaps.partial_skills.length === 0 ? (
              <p className="text-xs text-slate-400 italic">No partial skills identified.</p>
            ) : (
              <div className="space-y-2.5">
                {result.skill_gaps.partial_skills.map((item, idx) => (
                  <div key={idx} className="p-2.5 bg-amber-50/50 rounded-lg border border-amber-100">
                    <div className="flex items-center justify-between mb-1">
                      <span className="font-semibold text-xs text-amber-950">
                        {item.skill}
                      </span>
                      <span className={`text-[10px] font-bold uppercase px-1.5 py-0.5 rounded border ${getPriorityBadge(item.priority)}`}>
                        {item.priority}
                      </span>
                    </div>
                    <p className="text-[11px] text-slate-600 leading-snug">{item.reason}</p>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Missing Skills */}
          <div className="bg-white rounded-xl border border-rose-200 p-5 shadow-sm">
            <div className="flex items-center gap-2 mb-3 pb-3 border-b border-rose-100">
              <span className="w-2.5 h-2.5 rounded-full bg-rose-500" />
              <h3 className="font-bold text-rose-900 text-sm">
                Critical Missing Skills ({result.skill_gaps.missing_skills.length})
              </h3>
            </div>
            <p className="text-xs text-slate-500 mb-3">
              Essential prerequisites required for entry-level roles.
            </p>
            <div className="space-y-2.5">
              {result.skill_gaps.missing_skills.map((item, idx) => (
                <div key={idx} className="p-2.5 bg-rose-50/40 rounded-lg border border-rose-100">
                  <div className="flex items-center justify-between mb-1">
                    <span className="font-semibold text-xs text-rose-950">
                      {item.skill}
                    </span>
                    <span className={`text-[10px] font-bold uppercase px-1.5 py-0.5 rounded border ${getPriorityBadge(item.priority)}`}>
                      {item.priority}
                    </span>
                  </div>
                  <p className="text-[11px] text-slate-600 leading-snug">{item.reason}</p>
                </div>
              ))}
            </div>
          </div>
        </div>
      </section>

      {/* ========================================================
          20-DAY ASSESSMENT CHECKPOINTS SCHEDULE
          ======================================================== */}
      {checkpointSchedule.length > 0 && (
        <section id="checkpoints" className="mb-12">
          <div className="mb-4">
            <div className="flex flex-wrap items-center justify-between gap-2 mb-1">
              <h2 className="text-xl font-bold text-slate-900 flex items-center gap-2">
                <Clock className="w-5 h-5 text-indigo-600" />
                <span>20-Day Assessment Checkpoints</span>
              </h2>
              <span className="text-xs font-semibold px-2.5 py-1 rounded-md bg-indigo-50 text-indigo-700 border border-indigo-200">
                {checkpointSchedule.length} Evaluation Milestones (Every 20 Days)
              </span>
            </div>
            <p className="text-xs text-slate-500">
              A checkpoint is a sealed milestone assessment of the phase you just completed. It verifies that you understand the
              phase topics before the next phase unlocks. Passing requires the administrator&apos;s published threshold; results are saved
              to your student record, and a failed attempt can be retried after reviewing the phase material. Your actual status and
              last score come from the assessment service — opening this section never marks a checkpoint complete.
            </p>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
            {checkpointSchedule.map((cp) => {
              const targetDate = new Date(cp.scheduled_date);
              const formattedDate = !isNaN(targetDate.getTime())
                ? targetDate.toLocaleDateString("en-US", {
                    month: "short",
                    day: "numeric",
                    year: "numeric",
                  })
                : cp.scheduled_date;

              const isNext = plan.next_checkpoint?.checkpoint_index === cp.checkpoint_index;
              const cpState = checkpointSummary?.checkpoints?.find(
                (item) => item.checkpoint_index === cp.checkpoint_index
              );
              const status = cpState?.status || (isNext ? "ready" : "locked");
              const phase = plan.result_json?.roadmap?.phases?.find(
                (p) => p.checkpoint_index === cp.checkpoint_index
              );
              const preparation = (phase?.steps || [])
                .filter((s) => s.type === "learn" || s.type === "practice")
                .slice(0, 2)
                .map((s) => s.title);
              const statusStyle =
                status === "passed"
                  ? "bg-emerald-50 text-emerald-700 border-emerald-200"
                  : status === "failed"
                    ? "bg-amber-50 text-amber-700 border-amber-200"
                    : status === "ready"
                      ? "bg-indigo-50 text-indigo-700 border-indigo-200"
                      : "bg-slate-50 text-slate-500 border-slate-200";
              const actionLabel =
                status === "passed" ? "Review result" :
                status === "failed" ? "Retake exam" :
                status === "ready" ? "Take exam" : "Locked";
              const nextAction =
                status === "passed"
                  ? "Continue to the next phase of the roadmap."
                  : status === "failed"
                    ? "Review the phase topics and retake this assessment."
                    : status === "ready"
                      ? "Complete the preparation steps, then take this assessment."
                      : "Complete earlier checkpoints and wait for administrator approval.";

              return (
                <div
                  key={cp.checkpoint_index}
                  className={`bg-white rounded-xl border p-5 shadow-sm transition-all ${
                    status === "ready" || status === "failed"
                      ? "border-indigo-400 ring-2 ring-indigo-500/20 shadow-md"
                      : "border-slate-200 hover:border-slate-300"
                  }`}
                >
                  <div className="flex items-center justify-between mb-3">
                    <div className="flex items-center gap-2">
                      <span className="w-7 h-7 rounded-lg bg-indigo-600 text-white font-bold text-xs flex items-center justify-center">
                        CP{cp.checkpoint_index}
                      </span>
                      <span className="text-xs font-bold uppercase tracking-wider text-slate-700">
                        Day {cp.day_number}
                      </span>
                    </div>
                    <span className={`text-[10px] font-bold uppercase tracking-wider px-2 py-0.5 rounded-full border ${statusStyle}`}>
                      {status}{isNext && status === "ready" ? " · Next Up" : ""}
                    </span>
                  </div>

                  <h3 className="font-semibold text-slate-900 text-sm mb-1.5">
                    {cp.phase_name}
                  </h3>
                  <p className="text-xs text-slate-600">{formattedDate}</p>

                  <div className="mt-3">
                    <span className="text-[10px] font-semibold text-slate-400 uppercase tracking-wider block mb-1.5">
                      Learning objectives
                    </span>
                    <p className="text-xs text-slate-700">
                      {phase?.goal || "Phase learning objectives are defined in your curriculum roadmap."}
                    </p>
                  </div>

                  {preparation.length > 0 && (
                    <div className="mt-3">
                      <span className="text-[10px] font-semibold text-slate-400 uppercase tracking-wider block mb-1.5">
                        Required preparation
                      </span>
                      <ul className="list-disc pl-4 text-[11px] text-slate-600 space-y-0.5">
                        {preparation.map((title, i) => <li key={i}>{title}</li>)}
                      </ul>
                    </div>
                  )}

                  <div className="mt-3 rounded-lg bg-slate-50 p-2">
                    <span className="text-[10px] font-semibold text-slate-400 uppercase tracking-wider block mb-1">
                      Assessment format
                    </span>
                    <p className="text-[11px] text-slate-700">
                      Multiple-choice milestone exam. Question count, duration and supervision mode appear when you open the exam.
                    </p>
                  </div>

                  {cpState?.last_score !== null && cpState?.last_score !== undefined && (
                    <p className="mt-3 text-xs font-medium text-slate-700">
                      Last score: {cpState.last_score}% · {status === "passed" ? "Passed" : "Not passed"}
                    </p>
                  )}
                  <p className="mt-2 text-[11px] text-slate-600">
                    <strong>Next:</strong> {nextAction}
                  </p>

                  <div className="mt-4 pt-3 border-t border-slate-100 flex items-center justify-between gap-2">
                    <span className="text-[11px] font-medium text-slate-500">
                      Checkpoint {cp.checkpoint_index} of {checkpointSchedule.length}
                    </span>
                    {status === "locked" ? (
                      <span className="inline-flex items-center gap-1 text-xs text-slate-400">
                        <Lock className="w-3.5 h-3.5" /> Locked
                      </span>
                    ) : (
                      <Link
                        href={`/plan/${plan.id}/checkpoint/${cp.checkpoint_index}`}
                        className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition flex items-center gap-1.5 ${
                          status === "ready" || status === "failed"
                            ? "bg-indigo-600 hover:bg-indigo-700 text-white"
                            : "bg-slate-100 hover:bg-indigo-50 text-slate-700 border border-slate-200"
                        }`}
                      >
                        {status === "passed" ? <CheckCircle2 className="w-3.5 h-3.5" /> : <Edit3 className="w-3.5 h-3.5" />}
                        <span>{actionLabel}</span>
                      </Link>
                    )}
                  </div>
                </div>
              );
            })}
          </div>
        </section>
      )}

      {/* ========================================================
          SECTION 3: ROADMAP & PROGRESS CHECKLIST
          ======================================================== */}
      <section className="mb-12">
        <div className="mb-4">
          <div className="flex flex-wrap items-center justify-between gap-2 mb-1">
            <h2 className="text-xl font-bold text-slate-900 flex items-center gap-2">
              <MapPin className="w-5 h-5 text-indigo-600" />
              <span>3. Week-by-Week Learning Roadmap</span>
            </h2>
            <div className="flex items-center gap-2">
              <Link
                href={`/plan/${plan.id}/syllabus`}
                className="text-xs font-bold px-3 py-1.5 rounded-lg bg-purple-50 text-purple-700 hover:bg-purple-100 border border-purple-200 transition-colors flex items-center gap-1.5"
              >
                <BookOpen className="w-3.5 h-3.5 text-purple-600" />
                <span>Full Domain Syllabus</span>
              </Link>
              <span className="text-xs font-semibold px-2.5 py-1 rounded-md bg-indigo-50 text-indigo-700 border border-indigo-200">
                {result.roadmap.total_weeks} Weeks Duration
              </span>
            </div>
          </div>
          <p className="text-xs text-slate-500">
            Tick steps as you complete them to track your weekly progress. Click &ldquo;Open Lesson &amp; Drill&rdquo; to access syllabus guides and practical drills for each day.
          </p>
        </div>

        {/* Roadmap Summary Callout */}
        <div className="bg-slate-50 rounded-xl p-4 border border-slate-200 mb-6 text-xs text-slate-700 leading-relaxed">
          <strong className="text-slate-900 block mb-1">Mentor Assessment:</strong>
          {result.roadmap.summary}
        </div>

        {/* Sequential Phases */}
        <div className="space-y-6">
          {(() => {
            const passedCheckpointSet = new Set<number>();
            if (checkpointSummary?.checkpoints) {
              checkpointSummary.checkpoints.forEach((cp) => {
                if (cp.status === "passed") {
                  passedCheckpointSet.add(cp.checkpoint_index);
                }
              });
            }

            return result.roadmap.phases.map((phase, pIdx) => {
              const phaseSteps = steps.filter((s) => s.phase_name === phase.name);
              const phaseDone = phaseSteps.filter((s) => s.is_done).length;
              const phaseTotal = phaseSteps.length;
              const phasePct = phaseTotal > 0 ? Math.round((phaseDone / phaseTotal) * 100) : 0;
              const cpIndex = phase.checkpoint_index || pIdx + 1;

              const isPhaseLocked = pIdx > 0 && !passedCheckpointSet.has(pIdx);
              const requiredCheckpointIndex = pIdx;

              const weeksStr = phase.weeks.length === 1
                ? `Week ${phase.weeks[0]}`
                : `Weeks ${phase.weeks.join(", ")}`;

              return (
                <div
                  key={phase.name}
                  className={`bg-white rounded-2xl border overflow-hidden shadow-sm transition-all ${
                    isPhaseLocked ? "border-slate-200/80 bg-slate-50/20" : "border-slate-200"
                  }`}
                >
                  {/* Phase Header */}
                  <div className={`p-5 border-b ${isPhaseLocked ? "bg-slate-100/70 border-slate-200" : "bg-slate-50/70 border-slate-200"}`}>
                    <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 mb-2">
                      <div className="flex items-center gap-2.5">
                        <span className={`w-6 h-6 rounded-full text-white text-xs font-bold flex items-center justify-center ${
                          isPhaseLocked ? "bg-slate-400" : "bg-indigo-600"
                        }`}>
                          {isPhaseLocked ? <Lock className="w-3.5 h-3.5 text-white" /> : pIdx + 1}
                        </span>
                        <h3 className={`font-bold text-base ${isPhaseLocked ? "text-slate-700" : "text-slate-900"}`}>
                          {phase.name}
                        </h3>
                      </div>

                      <div className="flex items-center gap-2 flex-wrap">
                        <span className="text-xs font-semibold px-2.5 py-0.5 rounded-md bg-white border border-slate-200 text-slate-700">
                          {weeksStr}
                        </span>
                        {isPhaseLocked ? (
                          <span className="text-xs font-bold px-2.5 py-0.5 rounded-full bg-slate-200 text-slate-700 border border-slate-300 flex items-center gap-1.5">
                            <Lock className="w-3 h-3 text-slate-500" />
                            <span>Locked Phase</span>
                          </span>
                        ) : (
                          <span className="text-xs font-bold px-2.5 py-0.5 rounded-full bg-indigo-50 text-indigo-700 border border-indigo-200 flex items-center gap-1.5">
                            <Target className="w-3 h-3 text-indigo-600" />
                            <span>Checkpoint {cpIndex} (Day {cpIndex * 20})</span>
                          </span>
                        )}
                        <span className="text-xs font-bold text-slate-800">
                          {phaseDone} / {phaseTotal} ({phasePct}%)
                        </span>
                      </div>
                    </div>

                    <p className="text-xs text-slate-600">
                      <strong className="text-slate-800">Milestone:</strong> {phase.goal}
                    </p>

                    {/* Locked Guidance Banner */}
                    {isPhaseLocked && (
                      <div className="mt-3 p-3.5 bg-amber-50/90 border border-amber-200 rounded-xl flex flex-col sm:flex-row sm:items-center justify-between gap-3 text-xs text-amber-950">
                        <div className="flex items-start gap-2.5">
                          <Lock className="w-5 h-5 text-amber-600 shrink-0 mt-0.5" />
                          <p className="leading-relaxed">
                            <strong>Phase Locked:</strong> Complete all earlier drills and achieve ≥ 60% on <strong>Checkpoint {requiredCheckpointIndex} Exam</strong> (Day {requiredCheckpointIndex * 20}) to unlock this phase.
                          </p>
                        </div>
                        <Link
                          href={`/plan/${plan.id}/checkpoint/${requiredCheckpointIndex}`}
                          className="shrink-0 px-3.5 py-2 bg-indigo-600 hover:bg-indigo-700 text-white rounded-lg font-bold text-xs transition shadow-2xs flex items-center justify-center gap-1.5 w-full sm:w-auto"
                        >
                          <Edit3 className="w-3.5 h-3.5" />
                          <span>Take Checkpoint {requiredCheckpointIndex} Exam</span>
                        </Link>
                      </div>
                    )}

                    {/* Phase Mini Progress Bar */}
                    {!isPhaseLocked && (
                      <div className="w-full bg-slate-200 rounded-full h-1.5 mt-3 overflow-hidden">
                        <div
                          className={`h-1.5 rounded-full transition-all duration-300 ${
                            phasePct === 100 ? "bg-emerald-500" : "bg-indigo-600"
                          }`}
                          style={{ width: `${phasePct}%` }}
                        />
                      </div>
                    )}
                  </div>

                  {/* Steps List */}
                  <div className="p-3 divide-y divide-slate-100">
                    {phaseSteps.map((step) => {
                      if (isPhaseLocked) {
                        return (
                          <div
                            key={step.id}
                            className="py-3.5 px-3 rounded-xl transition-colors flex flex-col sm:flex-row sm:items-center justify-between gap-3 opacity-60 bg-slate-50/30"
                          >
                            <div className="flex items-start gap-3.5 min-w-0">
                              <button
                                type="button"
                                disabled
                                className="mt-0.5 w-5 h-5 rounded flex items-center justify-center shrink-0 border border-slate-200 bg-slate-100 text-slate-400 cursor-not-allowed"
                                title="Phase is locked"
                              >
                                <Lock className="w-3 h-3 text-slate-400" />
                              </button>

                              <div className="min-w-0">
                                <div className="flex items-center gap-2 flex-wrap mb-1">
                                  <span className="text-[10px] font-bold px-2 py-0.5 rounded bg-slate-200 text-slate-600">
                                    Day {step.order_index + 1}
                                  </span>
                                  <span className="text-[10px] font-semibold px-2 py-0.5 rounded bg-slate-100 text-slate-500 uppercase tracking-wider">
                                    {step.step_type}
                                  </span>
                                  <span className="text-[11px] text-slate-400 inline-flex items-center gap-1">
                                    <Clock className="w-3 h-3 text-slate-400 inline" />
                                    <span>{step.estimated_hours}h</span>
                                  </span>
                                  <span className="text-[10px] font-bold px-1.5 py-0.5 rounded bg-slate-200 text-slate-600">
                                    Locked
                                  </span>
                                </div>
                                <h4 className="text-sm font-bold tracking-tight text-slate-600">
                                  {step.title}
                                </h4>
                                <p className="text-xs text-slate-400 line-clamp-1 mt-0.5">
                                  {step.description}
                                </p>
                              </div>
                            </div>

                            <div className="shrink-0 flex items-center gap-2 self-end sm:self-center">
                              <button
                                type="button"
                                onClick={() =>
                                  setToastError(
                                    `Phase ${pIdx + 1} is locked. You must pass Checkpoint ${requiredCheckpointIndex} Exam (Day ${requiredCheckpointIndex * 20}) to access these lessons.`
                                  )
                                }
                                className="px-3.5 py-2 rounded-lg bg-slate-100 text-slate-400 text-xs font-bold cursor-not-allowed flex items-center gap-1.5"
                              >
                                <Lock className="w-3 h-3 text-slate-400" />
                                <span>Locked</span>
                              </button>
                            </div>
                          </div>
                        );
                      }

                      return (
                        <div
                          key={step.id}
                          className={`py-3.5 px-3 rounded-xl transition-colors flex flex-col sm:flex-row sm:items-center justify-between gap-3 ${
                            step.is_done ? "bg-slate-50/70" : "hover:bg-slate-50/50"
                          }`}
                        >
                          <div className="flex items-start gap-3.5 min-w-0">
                            <button
                              type="button"
                              onClick={() => handleToggleStep(step.id)}
                              className={`mt-0.5 w-5 h-5 rounded flex items-center justify-center shrink-0 transition-colors border ${
                                step.is_done
                                  ? "bg-emerald-600 border-emerald-600 text-white"
                                  : "border-slate-300 hover:border-indigo-500 bg-white"
                              }`}
                              title={step.is_done ? "Mark as uncompleted" : "Mark as completed"}
                            >
                              {step.is_done && <Check className="w-3.5 h-3.5 text-white stroke-[3]" />}
                            </button>

                            <div className="min-w-0">
                              <div className="flex items-center gap-2 flex-wrap mb-1">
                                <span className="text-[10px] font-bold px-2 py-0.5 rounded bg-indigo-50 text-indigo-700 border border-indigo-200">
                                  Day {step.order_index + 1}
                                </span>
                                <span className="text-[10px] font-semibold px-2 py-0.5 rounded bg-slate-100 text-slate-600 uppercase tracking-wider">
                                  {step.step_type}
                                </span>
                                <span className="text-[11px] text-slate-400 inline-flex items-center gap-1">
                                  <Clock className="w-3 h-3 text-slate-400 inline" />
                                  <span>{step.estimated_hours}h</span>
                                </span>
                                {step.is_done && (
                                  <span className="text-[10px] font-bold px-1.5 py-0.5 rounded bg-emerald-100 text-emerald-800 inline-flex items-center gap-1">
                                    <span>Completed</span>
                                    <Check className="w-2.5 h-2.5" />
                                  </span>
                                )}
                              </div>
                              <h4
                                className={`text-sm font-bold tracking-tight ${
                                  step.is_done ? "line-through text-slate-400" : "text-slate-900"
                                }`}
                              >
                                {step.title}
                              </h4>
                              <p className="text-xs text-slate-500 line-clamp-1 mt-0.5">
                                {step.description}
                              </p>
                            </div>
                          </div>

                          <div className="shrink-0 flex items-center gap-2 self-end sm:self-center">
                            <Link
                              href={`/plan/${plan.id}/day/${step.id}`}
                              className="px-3.5 py-2 rounded-lg bg-indigo-50 hover:bg-indigo-600 text-indigo-700 hover:text-white text-xs font-bold transition-all shadow-2xs flex items-center gap-1.5"
                            >
                              <span>Open Lesson &amp; Drill</span>
                              <ArrowRight className="w-3.5 h-3.5" />
                            </Link>
                          </div>
                        </div>
                      );
                    })}
                  </div>
                </div>
              );
            });
          })()}
        </div>
      </section>

      {/* ========================================================
          SECTION 4: RESUME-WORTHY PROJECTS
          ======================================================== */}
      <section className="mb-12">
        <div className="mb-4">
          <h2 className="text-xl font-bold text-slate-900 flex items-center gap-2">
            <Award className="w-5 h-5 text-indigo-600" />
            <span>4. Resume-Worthy Project Concepts</span>
          </h2>
          <p className="text-xs text-slate-500 mt-0.5">
            Distinctive, practical software systems (no generic tutorial clones) tailored to exercise your skill gaps.
          </p>
        </div>

        <div className="space-y-6">
          {result.projects.projects.map((proj, idx) => (
            <div
              key={proj.title}
              className="bg-white rounded-2xl border border-slate-200 p-6 sm:p-7 shadow-sm hover:border-slate-300 transition-colors"
            >
              <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-3 mb-4">
                <div>
                  <span className="text-xs font-bold uppercase tracking-wider text-indigo-600 mb-1 block">
                    Project Concept #{idx + 1}
                  </span>
                  <h3 className="text-xl font-bold text-slate-900">
                    {proj.title}
                  </h3>
                </div>

                <div className="flex flex-wrap gap-1.5">
                  {proj.suggested_stack.map((tech) => (
                    <span
                      key={tech}
                      className="text-xs font-semibold bg-indigo-50 text-indigo-700 border border-indigo-200 px-2.5 py-1 rounded-md"
                    >
                      {tech}
                    </span>
                  ))}
                </div>
              </div>

              {/* Problem & Use Case */}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-5 text-xs">
                <div className="p-3.5 bg-slate-50 rounded-xl border border-slate-100">
                  <strong className="block text-slate-900 font-semibold mb-1">
                    Problem Statement:
                  </strong>
                  <p className="text-slate-600 leading-relaxed">
                    {proj.problem_statement}
                  </p>
                </div>

                <div className="p-3.5 bg-slate-50 rounded-xl border border-slate-100">
                  <strong className="block text-slate-900 font-semibold mb-1">
                    Real-World Context:
                  </strong>
                  <p className="text-slate-600 leading-relaxed">
                    {proj.real_world_use_case}
                  </p>
                </div>
              </div>

              {/* Key Features & Milestones */}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-5 text-xs">
                <div>
                  <strong className="text-slate-800 font-semibold block mb-2">
                    Key Features to Build:
                  </strong>
                  <ul className="space-y-1.5 text-slate-600">
                    {proj.key_features.map((feat, fIdx) => (
                      <li key={fIdx} className="flex items-start gap-1.5">
                        <span className="text-indigo-500 font-bold">•</span>
                        <span>{feat}</span>
                      </li>
                    ))}
                  </ul>
                </div>

                <div>
                  <strong className="text-slate-800 font-semibold block mb-2">
                    Implementation Milestones:
                  </strong>
                  <ol className="space-y-1.5 text-slate-600">
                    {proj.milestones.map((ms, mIdx) => (
                      <li key={mIdx} className="flex items-start gap-1.5">
                        <span className="text-indigo-600 font-semibold">{mIdx + 1}.</span>
                        <span>{ms}</span>
                      </li>
                    ))}
                  </ol>
                </div>
              </div>

              {/* Recruiter Appeal Callout */}
              <div className="p-3.5 bg-indigo-50/70 border border-indigo-100 rounded-xl text-xs text-indigo-950 flex items-start gap-2.5">
                <Briefcase className="w-4 h-4 text-indigo-600 shrink-0 mt-0.5" />
                <div>
                  <strong className="block font-semibold mb-0.5 text-indigo-900">
                    Why Resume-Worthy:
                  </strong>
                  <p className="leading-relaxed">{proj.why_resume_worthy}</p>
                </div>
              </div>
            </div>
          ))}
        </div>
      </section>

      {/* Footer Disclaimer */}
      <div className="p-4 bg-slate-100 rounded-xl text-center text-xs text-slate-500 border border-slate-200">
        {plan.source === "ai"
          ? "This plan is AI-generated guidance. Use your judgment and verify resources."
          : "This plan is generated from our standard curated roadmap. Use your judgment and verify resources."}
      </div>
    </div>
  );
}

