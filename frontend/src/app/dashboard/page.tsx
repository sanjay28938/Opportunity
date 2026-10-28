"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { planApi, profileApi, authApi } from "@/lib/api";
import { isAuthenticated, getUser } from "@/lib/auth";
import {
  PlanSummaryResponse,
  PlanResponse,
  PlanStepResponse,
  PlanQuotaResponse,
  Profile,
  User,
} from "@/types";
import PlanCard from "@/components/PlanCard";

export default function DashboardPage() {
  const router = useRouter();
  const [currentUser, setCurrentUser] = useState<User | null>(null);
  const [profile, setProfile] = useState<Profile | null>(null);
  const [plans, setPlans] = useState<PlanSummaryResponse[]>([]);
  const [fullLatestPlan, setFullLatestPlan] = useState<PlanResponse | null>(null);
  const [quota, setQuota] = useState<PlanQuotaResponse | null>(null);
  const [initialLoading, setInitialLoading] = useState(true);
  const [generating, setGenerating] = useState(false);
  const [togglingStepId, setTogglingStepId] = useState<number | null>(null);
  const [error, setError] = useState<string | null>(null);

  const loadData = async () => {
    try {
      setInitialLoading(true);
      setError(null);

      // 1. Verify user profile exists; if not, redirect to /onboarding
      const userProfile = await profileApi.getProfile();
      if (!userProfile) {
        router.push("/onboarding");
        return;
      }
      setProfile(userProfile);

      // 2. Fetch current user info
      const cachedUser = getUser();
      if (cachedUser) {
        setCurrentUser(cachedUser);
      } else {
        const remoteUser = await authApi.getMe();
        setCurrentUser(remoteUser);
      }

      // 3. Fetch user's plans and daily quota in parallel
      const [userPlans, userQuota] = await Promise.all([
        planApi.listPlans(),
        planApi.getQuota().catch(() => ({ used_today: 0, max_per_day: 5, remaining: 5 })),
      ]);
      setPlans(userPlans);
      setQuota(userQuota);

      // 4. If there's at least one plan, fetch full details for the latest plan
      if (userPlans.length > 0) {
        const latestDetail = await planApi.getPlan(userPlans[0].id);
        setFullLatestPlan(latestDetail);
      } else {
        setFullLatestPlan(null);
      }
    } catch (err: any) {
      if (err.status === 401) {
        router.push("/login");
        return;
      }
      setError(
        err.message || "Failed to load dashboard data. Please try again."
      );
    } finally {
      setInitialLoading(false);
    }
  };

  useEffect(() => {
    if (!isAuthenticated()) {
      router.push("/login");
      return;
    }
    loadData();
  }, [router]);

  const handleGeneratePlan = async () => {
    try {
      setGenerating(true);
      setError(null);
      const newPlan = await planApi.generatePlan();
      // Redirect directly to the full results page of the newly generated plan
      router.push(`/plan/${newPlan.id}`);
    } catch (err: any) {
      const friendlyMessage =
        err.message || "Our AI is busy right now. Please try again in a minute.";
      setError(friendlyMessage);
      setGenerating(false);
    }
  };

  const handleToggleNextStep = async (stepId: number) => {
    if (!fullLatestPlan) return;
    setTogglingStepId(stepId);

    // Optimistically toggle step in fullLatestPlan
    const originalSteps = fullLatestPlan.steps;
    const updatedSteps = originalSteps.map((s) =>
      s.id === stepId
        ? { ...s, is_done: true, completed_at: new Date().toISOString() }
        : s
    );

    setFullLatestPlan({
      ...fullLatestPlan,
      steps: updatedSteps,
    });

    // Also update summary in plans list
    setPlans((prev) =>
      prev.map((p, idx) =>
        idx === 0
          ? { ...p, completed_steps: Math.min(p.total_steps, p.completed_steps + 1) }
          : p
      )
    );

    try {
      const serverUpdated = await planApi.toggleStep(stepId);
      setFullLatestPlan((prev) =>
        prev
          ? {
              ...prev,
              steps: prev.steps.map((s) => (s.id === stepId ? serverUpdated : s)),
            }
          : prev
      );
    } catch (err: any) {
      // Rollback on failure
      setFullLatestPlan((prev) =>
        prev ? { ...prev, steps: originalSteps } : prev
      );
      setError("Failed to update step progress. Please try again.");
    } finally {
      setTogglingStepId(null);
    }
  };

  if (initialLoading) {
    return (
      <div className="max-w-4xl mx-auto py-24 text-center">
        <div className="w-10 h-10 border-4 border-indigo-200 border-t-indigo-600 rounded-full animate-spin mx-auto mb-4" />
        <p className="text-slate-500 font-medium text-sm">
          Loading your career dashboard...
        </p>
      </div>
    );
  }

  // --- Generation In-Progress Overlay/State ---
  if (generating) {
    return (
      <div className="max-w-xl mx-auto my-16 bg-white p-10 rounded-2xl border border-indigo-100 shadow-lg text-center">
        <div className="relative w-16 h-16 mx-auto mb-6">
          <div className="absolute inset-0 rounded-full bg-indigo-100 animate-ping opacity-75" />
          <div className="relative w-16 h-16 rounded-full bg-indigo-600 flex items-center justify-center text-white text-2xl shadow-md">
            ✨
          </div>
        </div>

        <h2 className="text-2xl font-bold text-slate-900 mb-2">
          Building your personalized plan
        </h2>
        <p className="text-slate-600 text-sm mb-6 max-w-md mx-auto leading-relaxed">
          This can take up to a minute. We are analyzing your role fit,
          calculating skill gaps, pacing your week-by-week roadmap, and designing
          resume-worthy projects.
        </p>

        {/* Pulsing indicator */}
        <div className="w-full bg-slate-100 rounded-full h-2 overflow-hidden mb-4">
          <div className="bg-indigo-600 h-2 rounded-full w-2/3 animate-pulse" />
        </div>

        <p className="text-xs text-slate-400">
          Target Role:{" "}
          <strong className="text-slate-700">{profile?.target_role}</strong>{" "}
          &middot; {profile?.hours_per_week} hrs/week
        </p>
      </div>
    );
  }

  const latestPlan = plans.length > 0 ? plans[0] : null;
  const previousPlans = plans.slice(1);
  const overallPercent =
    latestPlan && latestPlan.total_steps > 0
      ? Math.round((latestPlan.completed_steps / latestPlan.total_steps) * 100)
      : 0;

  // Next recommended step is the very first uncompleted step in sequential order
  const nextStep: PlanStepResponse | undefined = fullLatestPlan?.steps.find(
    (s) => !s.is_done
  );

  // Group steps by phase for phase-by-phase momentum indicator
  const phaseMap = new Map<string, { total: number; done: number }>();
  if (fullLatestPlan?.steps) {
    for (const step of fullLatestPlan.steps) {
      const current = phaseMap.get(step.phase_name) || { total: 0, done: 0 };
      current.total += 1;
      if (step.is_done) current.done += 1;
      phaseMap.set(step.phase_name, current);
    }
  }

  return (
    <div className="max-w-5xl mx-auto pb-16">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 mb-8">
        <div>
          <h1 className="text-3xl font-extrabold text-slate-900 tracking-tight">
            Career Dashboard
          </h1>
          <p className="text-slate-600 text-sm mt-1">
            Welcome back,{" "}
            <span className="font-semibold text-slate-800">
              {currentUser?.full_name || profile?.college_name || "Student"}
            </span>
          </p>
        </div>

        <div className="flex items-center gap-3">
          <Link
            href="/profile"
            className="text-xs font-semibold px-3.5 py-2 rounded-lg border border-slate-200 bg-white text-slate-700 hover:bg-slate-50 transition-colors shadow-sm"
          >
            Edit Profile
          </Link>
          {latestPlan && (
            <button
              onClick={handleGeneratePlan}
              disabled={generating || (quota !== null && quota.remaining <= 0)}
              className="text-xs font-semibold px-4 py-2 rounded-lg bg-indigo-600 text-white hover:bg-indigo-700 transition-colors shadow-sm disabled:opacity-50 inline-flex items-center gap-1.5"
            >
              <span>🔄</span>
              <span>
                Regenerate Plan
                {quota ? ` (${quota.remaining} of ${quota.max_per_day} left today)` : ""}
              </span>
            </button>
          )}
        </div>
      </div>

      {/* Error Banner with Retry */}
      {error && (
        <div className="mb-8 p-4 bg-rose-50 border border-rose-200 rounded-xl flex flex-col sm:flex-row sm:items-center justify-between gap-3 text-rose-800 text-sm">
          <div className="flex items-center gap-2">
            <span className="text-lg">⚠️</span>
            <span>{error}</span>
          </div>
          <button
            onClick={handleGeneratePlan}
            className="text-xs font-bold px-3 py-1.5 bg-rose-600 text-white rounded-lg hover:bg-rose-700 transition-colors w-fit"
          >
            Try Again
          </button>
        </div>
      )}

      {/* Empty State: No Plan Yet */}
      {!latestPlan ? (
        <div className="bg-white rounded-2xl border border-slate-200 p-8 sm:p-12 text-center shadow-sm max-w-2xl mx-auto my-6">
          <div className="w-16 h-16 rounded-2xl bg-indigo-50 border border-indigo-100 flex items-center justify-center text-3xl mx-auto mb-5 shadow-sm">
            🎯
          </div>
          <h2 className="text-2xl font-bold text-slate-900 mb-2">
            Ready to generate your personalized career plan?
          </h2>
          <p className="text-slate-600 text-sm max-w-md mx-auto mb-6 leading-relaxed">
            OpportunityAI will evaluate your profile for{" "}
            <strong className="text-indigo-600">{profile?.target_role}</strong>,
            identify your critical skill gaps, pace your week-by-week learning
            roadmap ({profile?.hours_per_week}h/week), and suggest 3
            resume-worthy projects.
          </p>

          <button
            onClick={handleGeneratePlan}
            disabled={generating}
            className="px-6 py-3.5 rounded-xl bg-indigo-600 text-white font-semibold hover:bg-indigo-700 transition-all shadow-md hover:shadow-indigo-500/25 inline-flex items-center gap-2"
          >
            <span>✨</span> Generate my plan
          </button>
        </div>
      ) : (
        <div className="space-y-8">
          {/* Subtle Banner if Latest Plan was Generated from Template */}
          {latestPlan.source === "template" && (
            <div className="p-4 bg-amber-50/90 border border-amber-200 rounded-xl flex items-center justify-between gap-3 text-xs text-amber-900 shadow-sm">
              <div className="flex items-center gap-2.5">
                <span className="text-base">📌</span>
                <p>
                  <strong>Standard Roadmap:</strong> Generated from our curated curriculum while our AI was busy. You can regenerate whenever you&apos;d like.
                </p>
              </div>
              <button
                onClick={handleGeneratePlan}
                disabled={generating || (quota !== null && quota.remaining <= 0)}
                className="shrink-0 font-semibold underline hover:text-amber-950 disabled:opacity-50"
              >
                Regenerate now &rarr;
              </button>
            </div>
          )}

          {/* Next Recommended Step Card */}
          {nextStep ? (
            <div className="bg-gradient-to-r from-indigo-900 to-indigo-800 text-white rounded-2xl p-6 sm:p-7 shadow-md">
              <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-4">
                <div className="space-y-2 max-w-2xl">
                  <div className="flex items-center gap-2">
                    <span className="px-2.5 py-0.5 rounded-full text-[11px] font-bold uppercase tracking-wider bg-indigo-700/80 text-indigo-100 border border-indigo-600">
                      Next Recommended Step
                    </span>
                    <span className="text-xs text-indigo-200">
                      in {nextStep.phase_name}
                    </span>
                  </div>
                  <h3 className="text-xl font-bold tracking-tight text-white">
                    {nextStep.title}
                  </h3>
                  <p className="text-xs text-indigo-100 leading-relaxed">
                    {nextStep.description}
                  </p>
                  <div className="flex items-center gap-3 pt-1 text-xs text-indigo-200">
                    <span>⏱️ Est. {nextStep.estimated_hours} hours</span>
                    <span>&middot;</span>
                    <span className="capitalize">Type: {nextStep.step_type}</span>
                  </div>
                </div>

                <div className="shrink-0 sm:self-center">
                  <button
                    onClick={() => handleToggleNextStep(nextStep.id)}
                    disabled={togglingStepId === nextStep.id}
                    className="px-5 py-3 rounded-xl bg-white text-indigo-900 font-bold text-xs hover:bg-indigo-50 transition-colors shadow-sm disabled:opacity-60 flex items-center gap-2"
                  >
                    {togglingStepId === nextStep.id ? (
                      <span className="w-4 h-4 border-2 border-indigo-600 border-t-transparent rounded-full animate-spin" />
                    ) : (
                      <span>✓</span>
                    )}
                    Mark as done
                  </button>
                </div>
              </div>
            </div>
          ) : (
            <div className="bg-emerald-50 border border-emerald-200 rounded-2xl p-6 text-center text-emerald-900">
              <span className="text-3xl block mb-2">🎉</span>
              <h3 className="font-bold text-lg">All Roadmap Steps Completed!</h3>
              <p className="text-xs text-emerald-700 mt-1">
                You have completed every step in this roadmap. Ready to build portfolio projects or generate an advanced plan!
              </p>
            </div>
          )}

          {/* Active Plan Overall Card */}
          <div className="bg-white rounded-2xl border border-slate-200 p-6 sm:p-8 shadow-sm">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 mb-6 pb-6 border-b border-slate-100">
              <div>
                <div className="flex items-center gap-2">
                  <span className="text-xs font-semibold uppercase tracking-wider text-indigo-600 bg-indigo-50 px-2.5 py-1 rounded-md border border-indigo-200">
                    Active Roadmap
                  </span>
                  <span
                    className={`text-[11px] font-semibold px-2 py-0.5 rounded-full border ${
                      latestPlan.source === "template"
                        ? "bg-amber-50 text-amber-800 border-amber-200"
                        : "bg-purple-50 text-purple-700 border-purple-200"
                    }`}
                  >
                    {latestPlan.source === "template" ? "Standard Roadmap" : "AI Plan"}
                  </span>
                </div>
                <h2 className="text-2xl font-bold text-slate-900 mt-2">
                  {latestPlan.target_role} Track
                </h2>
                <p className="text-xs text-slate-500 mt-0.5">
                  Generated on{" "}
                  {new Date(latestPlan.created_at).toLocaleDateString("en-US", {
                    month: "long",
                    day: "numeric",
                    year: "numeric",
                  })}
                </p>
              </div>

              <Link
                href={`/plan/${latestPlan.id}`}
                className="px-5 py-2.5 rounded-xl bg-indigo-600 text-white text-sm font-semibold hover:bg-indigo-700 transition-colors shadow-sm text-center"
              >
                Open Full Plan &rarr;
              </Link>
            </div>

            {/* Overall Progress Section */}
            <div className="mb-6">
              <div className="flex justify-between items-center text-sm font-medium mb-2">
                <span className="text-slate-700 font-semibold">Overall Progress</span>
                <span className="text-slate-900 font-bold">
                  {latestPlan.completed_steps} of {latestPlan.total_steps} steps
                  completed ({overallPercent}%)
                </span>
              </div>
              <div className="w-full bg-slate-100 rounded-full h-3.5 overflow-hidden">
                <div
                  className={`h-3.5 rounded-full transition-all duration-500 ${
                    overallPercent === 100 ? "bg-emerald-500" : "bg-indigo-600"
                  }`}
                  style={{ width: `${overallPercent}%` }}
                />
              </div>
            </div>

            {/* Phase-by-Phase Momentum Breakdown */}
            {phaseMap.size > 0 && (
              <div className="mb-6 pt-5 border-t border-slate-100">
                <h4 className="text-xs font-bold uppercase tracking-wider text-slate-500 mb-3">
                  Phase Progress Breakdown
                </h4>
                <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-3">
                  {Array.from(phaseMap.entries()).map(([phaseName, pData], idx) => {
                    const phasePercent =
                      pData.total > 0
                        ? Math.round((pData.done / pData.total) * 100)
                        : 0;
                    const isPhaseDone = pData.done === pData.total;

                    return (
                      <div
                        key={phaseName}
                        className="p-3 bg-slate-50 rounded-xl border border-slate-100 flex flex-col justify-between"
                      >
                        <div className="mb-2">
                          <div className="flex items-center justify-between text-xs mb-1">
                            <span className="font-bold text-slate-800 line-clamp-1">
                              Phase {idx + 1}
                            </span>
                            <span
                              className={`text-[10px] font-bold px-1.5 py-0.5 rounded ${
                                isPhaseDone
                                  ? "bg-emerald-100 text-emerald-800"
                                  : "bg-slate-200 text-slate-700"
                              }`}
                            >
                              {pData.done}/{pData.total}
                            </span>
                          </div>
                          <p className="text-[11px] text-slate-500 line-clamp-1">
                            {phaseName}
                          </p>
                        </div>
                        <div className="w-full bg-slate-200 rounded-full h-1.5 overflow-hidden">
                          <div
                            className={`h-1.5 rounded-full transition-all duration-300 ${
                              isPhaseDone ? "bg-emerald-500" : "bg-indigo-600"
                            }`}
                            style={{ width: `${phasePercent}%` }}
                          />
                        </div>
                      </div>
                    );
                  })}
                </div>
              </div>
            )}

            {/* Quick Metrics Grid */}
            <div className="grid grid-cols-3 gap-3 text-center pt-4 border-t border-slate-100">
              <div className="p-3 bg-slate-50 rounded-xl">
                <span className="block text-2xl font-extrabold text-slate-900">
                  {latestPlan.total_steps}
                </span>
                <span className="text-xs text-slate-500 font-medium">
                  Total Steps
                </span>
              </div>
              <div className="p-3 bg-slate-50 rounded-xl">
                <span className="block text-2xl font-extrabold text-emerald-600">
                  {latestPlan.completed_steps}
                </span>
                <span className="text-xs text-slate-500 font-medium">
                  Completed
                </span>
              </div>
              <div className="p-3 bg-slate-50 rounded-xl">
                <span className="block text-2xl font-extrabold text-indigo-600">
                  {latestPlan.total_steps - latestPlan.completed_steps}
                </span>
                <span className="text-xs text-slate-500 font-medium">
                  Remaining
                </span>
              </div>
            </div>
          </div>

          {/* Previous Plans (if any) */}
          {previousPlans.length > 0 && (
            <div>
              <h3 className="text-lg font-bold text-slate-900 mb-4">
                Previous Plans ({previousPlans.length})
              </h3>
              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
                {previousPlans.map((p) => (
                  <PlanCard key={p.id} plan={p} />
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
