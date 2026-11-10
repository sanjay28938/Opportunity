"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { planApi, profileApi, authApi, domainApi, activityApi, diagnosticApi, checkpointApi, cohortApi, curriculumApi } from "@/lib/api";
import { isAuthenticated, getUser } from "@/lib/auth";
import {
  PlanSummaryResponse,
  PlanResponse,
  PlanStepResponse,
  PlanQuotaResponse,
  Profile,
  User,
  Domain,
  StreakResponse,
  DiagnosticResult,
  CheckpointSummaryResponse,
} from "@/types";
import { TodaysDrillResponse } from "@/types/curriculum";
import PlanCard from "@/components/PlanCard";
import DomainDiscoveryModal from "@/components/DomainDiscoveryModal";

export default function DashboardPage() {
  const router = useRouter();
  const [currentUser, setCurrentUser] = useState<User | null>(null);
  const [profile, setProfile] = useState<Profile | null>(null);
  const [todayDrill, setTodayDrill] = useState<TodaysDrillResponse | null>(null);
  const [domains, setDomains] = useState<Domain[]>([]);
  const [plans, setPlans] = useState<PlanSummaryResponse[]>([]);
  const [fullLatestPlan, setFullLatestPlan] = useState<PlanResponse | null>(null);
  const [checkpointSummary, setCheckpointSummary] = useState<CheckpointSummaryResponse | null>(null);
  const [activeOpenCheckpoint, setActiveOpenCheckpoint] = useState<any | null>(null);
  const [quota, setQuota] = useState<PlanQuotaResponse | null>(null);
  const [streakData, setStreakData] = useState<StreakResponse | null>(null);
  const [diagnosticResult, setDiagnosticResult] = useState<DiagnosticResult | null>(null);
  const [initialLoading, setInitialLoading] = useState(true);
  const [generating, setGenerating] = useState(false);
  const [togglingStepId, setTogglingStepId] = useState<number | null>(null);
  const [error, setError] = useState<string | null>(null);

  // Domain change modal state
  const [showChangeDomainModal, setShowChangeDomainModal] = useState(false);
  const [showDiscoveryModal, setShowDiscoveryModal] = useState(false);
  const [newDomainId, setNewDomainId] = useState<number | null>(null);
  const [changingDomain, setChangingDomain] = useState(false);

  const loadData = async () => {
    try {
      setInitialLoading(true);
      setError(null);

      // 1. Verify user profile exists and onboarding is complete; if not, redirect to /onboarding
      const userProfile = await profileApi.getProfile();
      if (!userProfile || !userProfile.onboarding_completed) {
        router.push("/onboarding");
        return;
      }
      setProfile(userProfile);

      // 2. Fetch current user info and available domains
      const [remoteUser, domainList] = await Promise.all([
        getUser() ? Promise.resolve(getUser()!) : authApi.getMe(),
        domainApi.list().catch(() => []),
      ]);
      setCurrentUser(remoteUser);
      setDomains(domainList);

      // 3. Fetch user's plans, daily quota, and learning streak in parallel
      const [userPlans, userQuota, userStreak] = await Promise.all([
        planApi.listPlans(),
        planApi.getQuota().catch(() => ({ used_today: 0, max_per_day: 5, remaining: 5 })),
        activityApi.getStreak().catch(() => null),
      ]);
      setPlans(userPlans);
      setQuota(userQuota);
      setStreakData(userStreak);

      // 4. If there's at least one plan, fetch full details for the latest plan
      if (userPlans.length > 0) {
        const [latestDetail, cpSummary] = await Promise.all([
          planApi.getPlan(userPlans[0].id),
          checkpointApi.getSummary(userPlans[0].id).catch(() => null),
        ]);
        setFullLatestPlan(latestDetail);
        setCheckpointSummary(cpSummary);
      } else {
        setFullLatestPlan(null);
        setCheckpointSummary(null);
      }

      // 5. Fetch diagnostic benchmark result if student attended starting test
      try {
        const testSession = await diagnosticApi.getCurrent();
        if (testSession.completed && testSession.test_id) {
          const diagResult = await diagnosticApi.getResult(testSession.test_id);
          setDiagnosticResult(diagResult);
        }
      } catch (e) {
        // Diagnostic test not yet attempted or unavailable
      }

      // 6. Fetch active open checkpoints for student's cohort
      try {
        const activeCps = await cohortApi.getStudentActiveCheckpoints();
        if (activeCps && activeCps.length > 0) {
          setActiveOpenCheckpoint(activeCps[0]);
        } else {
          setActiveOpenCheckpoint(null);
        }
      } catch (e) {
        // Not associated with a college cohort or no active checkpoints
        setActiveOpenCheckpoint(null);
      }

      // 7. Fetch today's curriculum drill
      try {
        const drill = await curriculumApi.getTodayDrill();
        setTodayDrill(drill);
      } catch (e) {
        setTodayDrill(null);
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

  const handleChangeDomain = async () => {
    if (!newDomainId) return;
    try {
      setChangingDomain(true);
      await profileApi.changeDomain(newDomainId);
      setShowChangeDomainModal(false);
      // Navigate to onboarding to rate domain skills
      router.push("/onboarding?step=3");
    } catch (err: any) {
      setError(err.message || "Failed to switch domain track.");
      setChangingDomain(false);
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
          Target Track:{" "}
          <strong className="text-slate-700">{profile?.target_role}</strong>{" "}
          &middot; {profile?.duration_months || 5} Months Track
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

  // Check if nextStep is locked behind an unpassed checkpoint exam
  const roadmapPhases = fullLatestPlan?.result_json?.roadmap?.phases || [];
  const nextStepPhaseIndex = nextStep
    ? roadmapPhases.findIndex((p: any) => p.name === nextStep.phase_name)
    : -1;

  const passedCheckpointSet = new Set<number>();
  if (checkpointSummary?.checkpoints) {
    checkpointSummary.checkpoints.forEach((cp) => {
      if (cp.status === "passed") {
        passedCheckpointSet.add(cp.checkpoint_index);
      }
    });
  }

  const isNextStepLocked =
    nextStepPhaseIndex > 0 && !passedCheckpointSet.has(nextStepPhaseIndex);
  const requiredCheckpointIndex = nextStepPhaseIndex;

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
          <button
            onClick={() => {
              const other = domains.find((d) => d.id !== profile?.domain_id);
              if (other) setNewDomainId(other.id);
              setShowChangeDomainModal(true);
            }}
            className="text-xs font-semibold px-3.5 py-2 rounded-lg border border-indigo-200 bg-indigo-50 text-indigo-700 hover:bg-indigo-100 transition-colors shadow-xs flex items-center gap-1.5"
          >
            <span>🔄</span>
            <span>Change Domain</span>
          </button>
          <Link
            href="/onboarding"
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
              {generating ? (
                <>
                  <span className="w-3.5 h-3.5 border-2 border-white border-t-transparent rounded-full animate-spin" />
                  <span>Generating Roadmap...</span>
                </>
              ) : (
                <>
                  <span>🔄</span>
                  <span>
                    Regenerate Plan
                    {quota ? ` (${quota.remaining} of ${quota.max_per_day} left today)` : ""}
                  </span>
                </>
              )}
            </button>
          )}
        </div>
      </div>

      {/* Active Checkpoint Open Banner */}
      {activeOpenCheckpoint && plans.length > 0 && (
        <div className="mb-8 p-5 bg-gradient-to-r from-emerald-600 to-teal-700 rounded-2xl shadow-md text-white flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div className="flex items-center gap-3.5">
            <span className="text-3xl shrink-0">🚀</span>
            <div>
              <div className="flex items-center gap-2">
                <span className="text-[10px] font-black uppercase tracking-wider bg-white/20 px-2.5 py-0.5 rounded-full">
                  Milestone Evaluation Active
                </span>
                {activeOpenCheckpoint.mode === "supervised" && (
                  <span className="text-[10px] font-black uppercase tracking-wider bg-amber-400 text-slate-900 px-2 py-0.5 rounded-full">
                    🔒 Supervised Lab Mode
                  </span>
                )}
              </div>
              <h3 className="text-base font-extrabold mt-1">
                Checkpoint #{activeOpenCheckpoint.checkpoint_index} Exam is Now Open!
              </h3>
              <p className="text-xs text-emerald-100 mt-0.5">
                {activeOpenCheckpoint.mode === "supervised"
                  ? "Invigilated Lab Session: Please request the 6-character lab code from your instructor to launch the exam."
                  : "Open Window: Complete this 10-question evaluation to unlock your next phase."}
              </p>
            </div>
          </div>
          <Link
            href={`/plan/${plans[0].id}/checkpoint/${activeOpenCheckpoint.checkpoint_index}`}
            className="px-5 py-2.5 bg-white hover:bg-emerald-50 text-emerald-900 font-extrabold text-xs rounded-xl transition shadow-sm self-start sm:self-auto shrink-0 flex items-center gap-1.5"
          >
            <span>Start Test</span>
            <span>&rarr;</span>
          </Link>
        </div>
      )}

      {/* Active Generating Status Banner */}
      {generating && (
        <div className="mb-8 p-5 bg-gradient-to-r from-indigo-50 to-purple-50 border border-indigo-200 rounded-2xl shadow-sm flex items-center gap-4">
          <div className="w-8 h-8 border-3 border-indigo-200 border-t-indigo-600 rounded-full animate-spin shrink-0" />
          <div>
            <h3 className="text-sm font-bold text-indigo-950">Generating your customized career plan...</h3>
            <p className="text-xs text-indigo-700 mt-0.5">
              Calibrating your diagnostic score &amp; designing your 20-day checkpoint milestones. This usually takes just a few seconds.
            </p>
          </div>
        </div>
      )}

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
            roadmap ({profile?.duration_months || 5}-month program), and suggest 3
            resume-worthy projects.
          </p>

          <button
            onClick={handleGeneratePlan}
            disabled={generating}
            className="px-6 py-3.5 rounded-xl bg-indigo-600 text-white font-semibold hover:bg-indigo-700 transition-all shadow-md hover:shadow-indigo-500/25 inline-flex items-center gap-2 disabled:opacity-60"
          >
            {generating ? (
              <>
                <span className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin" />
                <span>Generating your plan...</span>
              </>
            ) : (
              <>
                <span>✨</span>
                <span>Generate my plan</span>
              </>
            )}
          </button>
        </div>
      ) : (
        <div className="space-y-8">
          {/* Today's Curriculum Drill Card */}
          {todayDrill && todayDrill.has_active_plan && (
            <div className="bg-gradient-to-br from-indigo-900 via-indigo-800 to-slate-900 rounded-2xl p-6 sm:p-7 text-white shadow-xl relative overflow-hidden border border-indigo-700/50">
              <div className="absolute top-0 right-0 w-96 h-96 bg-indigo-500/10 rounded-full blur-3xl pointer-events-none" />
              <div className="relative z-10 flex flex-col md:flex-row md:items-center justify-between gap-6">
                <div className="space-y-3 max-w-xl">
                  <div className="flex items-center gap-2.5 flex-wrap">
                    <span className="px-3 py-1 rounded-full text-xs font-bold uppercase tracking-wider bg-white/15 text-indigo-100 border border-white/10 backdrop-blur-xs">
                      ⚡ Day-by-Day Drill
                    </span>
                    <span className="px-2.5 py-0.5 rounded-full text-xs font-semibold bg-indigo-500/30 text-indigo-200">
                      Week {todayDrill.week_number} · Day {todayDrill.day_number}
                    </span>
                    {todayDrill.status === "on_track" ? (
                      <span className="px-2.5 py-0.5 rounded-full text-xs font-bold bg-emerald-500/20 text-emerald-300 border border-emerald-500/30 flex items-center gap-1">
                        <span>●</span> On Track
                      </span>
                    ) : (
                      <span className="px-2.5 py-0.5 rounded-full text-xs font-bold bg-amber-500/20 text-amber-300 border border-amber-500/30 flex items-center gap-1">
                        <span>⚠️</span> {todayDrill.days_behind} {todayDrill.days_behind === 1 ? "day" : "days"} behind
                      </span>
                    )}
                    {todayDrill.estimated_minutes && (
                      <span className="text-xs text-indigo-300 flex items-center gap-1">
                        <span>⏱️</span> ~{todayDrill.estimated_minutes} mins
                      </span>
                    )}
                  </div>

                  <div>
                    <h2 className="text-2xl font-black text-white tracking-tight">
                      {todayDrill.day_title || `Day ${todayDrill.day_number} Drill`}
                    </h2>
                    {todayDrill.day_goal && (
                      <p className="text-sm text-indigo-200/90 mt-1 line-clamp-2">
                        {todayDrill.day_goal}
                      </p>
                    )}
                  </div>

                  <div className="flex items-center gap-4 text-xs text-indigo-200 pt-1">
                    <div className="flex items-center gap-1.5">
                      <span className="w-2 h-2 rounded-full bg-indigo-400" />
                      <span>Concepts: <strong className="text-white">{todayDrill.completed_concepts_count}/{todayDrill.concepts_count}</strong></span>
                    </div>
                    <div className="flex items-center gap-1.5">
                      <span className="w-2 h-2 rounded-full bg-emerald-400" />
                      <span>Tasks: <strong className="text-white">{todayDrill.completed_tasks_count}/{todayDrill.tasks_count}</strong></span>
                    </div>
                    {todayDrill.day_status === "completed" && (
                      <span className="text-emerald-400 font-bold flex items-center gap-1">
                        ✓ Completed
                      </span>
                    )}
                  </div>
                </div>

                <div className="flex flex-col sm:flex-row md:flex-col gap-3 shrink-0">
                  <Link
                    href="/today"
                    className="px-6 py-3.5 bg-indigo-500 hover:bg-indigo-400 text-white font-bold text-sm rounded-xl transition-all shadow-lg hover:shadow-indigo-500/25 text-center flex items-center justify-center gap-2 group"
                  >
                    <span>{todayDrill.day_status === "completed" ? "Review Today's Drill" : "Start Today's Drill"}</span>
                    <span className="group-hover:translate-x-1 transition-transform">&rarr;</span>
                  </Link>
                  <Link
                    href="/curriculum"
                    className="px-4 py-2 bg-white/10 hover:bg-white/15 text-indigo-100 font-semibold text-xs rounded-lg transition text-center border border-white/10"
                  >
                    View Full Curriculum Roadmap &rarr;
                  </Link>
                </div>
              </div>
            </div>
          )}

          {/* Subtle Banner if Latest Plan was Generated from Template */}
          {latestPlan.source === "template" && (
            <div className="p-4 bg-gradient-to-r from-amber-50 to-orange-50 border border-amber-200/80 rounded-xl flex items-center justify-between gap-3 text-xs text-amber-900 shadow-sm">
              <div className="flex items-center gap-2.5">
                <span className="text-base">🎯</span>
                <p>
                  <strong>Curated Expert Roadmap ({latestPlan.roadmap_pattern === "pattern_1" ? "Pattern 1 · Mastery Track" : "Pattern 2 · Foundation Builder"}):</strong> Professionally designed based on your diagnostic score. You can regenerate whenever you&apos;d like.
                </p>
              </div>
              <button
                onClick={handleGeneratePlan}
                disabled={generating || (quota !== null && quota.remaining <= 0)}
                className="shrink-0 font-semibold underline hover:text-amber-950 disabled:opacity-50"
              >
                Regenerate &rarr;
              </button>
            </div>
          )}

          {/* Diagnostic Benchmark & Track Summary Card */}
          <div className="bg-white rounded-2xl border border-indigo-100 p-6 sm:p-7 shadow-sm">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
              <div className="flex items-start gap-4">
                <div className="w-12 h-12 rounded-xl bg-indigo-50 border border-indigo-200 text-indigo-600 flex items-center justify-center text-2xl shrink-0">
                  📊
                </div>
                <div>
                  <div className="flex items-center gap-2 flex-wrap mb-1">
                    <span className="px-2.5 py-0.5 rounded-full text-[10px] font-bold uppercase tracking-wider bg-indigo-50 text-indigo-700 border border-indigo-200">
                      Starting Benchmark Score
                    </span>
                    {diagnosticResult ? (
                      <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-emerald-100 text-emerald-800">
                        {diagnosticResult.score}/{diagnosticResult.total_questions} Correct ({diagnosticResult.percentage}%)
                      </span>
                    ) : (
                      <span className="px-2 py-0.5 rounded text-[10px] font-semibold bg-slate-100 text-slate-700">
                        Assessed via Onboarding
                      </span>
                    )}
                    <span className={`px-2 py-0.5 rounded text-[10px] font-bold uppercase ${
                      latestPlan.roadmap_pattern === "pattern_1"
                        ? "bg-emerald-50 text-emerald-800 border border-emerald-200"
                        : "bg-blue-50 text-blue-800 border border-blue-200"
                    }`}>
                      {latestPlan.roadmap_pattern === "pattern_1" ? "Pattern 1 · Mastery Track (≥50%)" : "Pattern 2 · Foundation Builder (<50%)"}
                    </span>
                    <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-purple-50 text-purple-700 border border-purple-200">
                      {latestPlan.duration_months || profile?.duration_months || 5} Months Track
                    </span>
                  </div>
                  <h3 className="text-base font-bold text-slate-900">
                    Track: {latestPlan.target_role}
                  </h3>
                  <p className="text-xs text-slate-500 mt-0.5">
                    {diagnosticResult?.starting_level ? (
                      <>
                        Assessed Starting Level: <strong className="text-slate-700 capitalize">{diagnosticResult.starting_level.replace("_", " ")}</strong>. Progression steps from basics to advanced production skills.
                      </>
                    ) : (
                      <>Personalized roadmap calibrated to your starting level and domain competencies.</>
                    )}
                  </p>
                </div>
              </div>

              {diagnosticResult ? (
                <div className="shrink-0 sm:self-center">
                  <Link
                    href={`/diagnostic/result/${diagnosticResult.test_id}`}
                    className="text-xs font-bold px-3 py-2 rounded-lg bg-indigo-50 hover:bg-indigo-100 text-indigo-700 border border-indigo-200 transition-colors inline-flex items-center gap-1.5"
                  >
                    <span>View Benchmark Scorecard</span>
                    <span>&rarr;</span>
                  </Link>
                </div>
              ) : (
                <div className="shrink-0 sm:self-center">
                  <Link
                    href="/diagnostic"
                    className="text-xs font-bold px-3 py-2 rounded-lg bg-indigo-50 hover:bg-indigo-100 text-indigo-700 border border-indigo-200 transition-colors inline-flex items-center gap-1.5"
                  >
                    <span>Attend Diagnostic Test</span>
                    <span>&rarr;</span>
                  </Link>
                </div>
              )}
            </div>
          </div>

          {/* Today's Recommended Step & Task Drill */}
          {nextStep ? (
            isNextStepLocked ? (
              <div className="bg-gradient-to-r from-amber-950 via-amber-900 to-amber-800 text-white rounded-2xl p-6 sm:p-7 shadow-md border border-amber-700/60">
                <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-4">
                  <div className="space-y-2 max-w-2xl">
                    <div className="flex items-center gap-2 flex-wrap">
                      <span className="px-2.5 py-0.5 rounded-full text-[11px] font-bold uppercase tracking-wider bg-amber-700/90 text-amber-100 border border-amber-600">
                        🎯 Milestone Checkpoint Gate Required
                      </span>
                      <span className="text-xs text-amber-200">
                        Unlock {nextStep.phase_name}
                      </span>
                    </div>
                    <h3 className="text-xl font-bold tracking-tight text-white flex items-center gap-2">
                      <span>🔒 Pass Checkpoint {requiredCheckpointIndex} Exam (Day {requiredCheckpointIndex * 20})</span>
                    </h3>
                    <p className="text-xs text-amber-100 leading-relaxed">
                      You completed the learning drills for the prior phase! To unlock <strong>{nextStep.phase_name}</strong> and begin <em>&quot;{nextStep.title}&quot;</em>, you must verify your concept retention by passing the 20-day checkpoint exam with &ge; 60%.
                    </p>
                    <div className="flex items-center gap-3 pt-1 text-xs text-amber-200">
                      <span>📝 Checkpoint {requiredCheckpointIndex} Milestone Assessment</span>
                      <span>&middot;</span>
                      <span>Passing Score: &ge; 60%</span>
                    </div>
                  </div>

                  <div className="shrink-0 sm:self-center flex flex-col sm:flex-row items-stretch sm:items-center gap-2.5">
                    <Link
                      href={`/plan/${fullLatestPlan?.id || latestPlan.id}/checkpoint/${requiredCheckpointIndex}`}
                      className="px-5 py-3 rounded-xl bg-white text-amber-950 font-bold text-xs hover:bg-amber-50 transition-colors shadow-sm flex items-center justify-center gap-2 text-center"
                    >
                      <span>✍️ Take Checkpoint {requiredCheckpointIndex} Exam &rarr;</span>
                    </Link>
                    <Link
                      href={`/plan/${fullLatestPlan?.id || latestPlan.id}`}
                      className="px-4 py-3 rounded-xl bg-amber-850/80 hover:bg-amber-800/80 text-amber-100 font-semibold text-xs border border-amber-600 transition-colors shadow-sm flex items-center justify-center gap-1.5 text-center"
                    >
                      <span>🗺️ View Roadmap</span>
                    </Link>
                  </div>
                </div>
              </div>
            ) : (
              <div className="bg-gradient-to-r from-indigo-900 to-indigo-800 text-white rounded-2xl p-6 sm:p-7 shadow-md">
                <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-4">
                  <div className="space-y-2 max-w-2xl">
                    <div className="flex items-center gap-2">
                      <span className="px-2.5 py-0.5 rounded-full text-[11px] font-bold uppercase tracking-wider bg-indigo-700/80 text-indigo-100 border border-indigo-600">
                        Today&apos;s Focus &amp; Task Drill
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

                  <div className="shrink-0 sm:self-center flex flex-col sm:flex-row items-stretch sm:items-center gap-2.5">
                    <Link
                      href={`/plan/${fullLatestPlan?.id || latestPlan.id}/day/${nextStep.id}`}
                      className="px-5 py-3 rounded-xl bg-white text-indigo-900 font-bold text-xs hover:bg-indigo-50 transition-colors shadow-sm flex items-center justify-center gap-2 text-center"
                    >
                      <span>🚀</span>
                      <span>Start Today&apos;s Drill &rarr;</span>
                    </Link>
                    <button
                      onClick={() => handleToggleNextStep(nextStep.id)}
                      disabled={togglingStepId === nextStep.id}
                      className="px-4 py-3 rounded-xl bg-indigo-800/80 hover:bg-indigo-700/80 text-indigo-100 font-semibold text-xs border border-indigo-600 transition-colors shadow-sm disabled:opacity-60 flex items-center justify-center gap-1.5"
                    >
                      {togglingStepId === nextStep.id ? (
                        <span className="w-3.5 h-3.5 border-2 border-indigo-200 border-t-transparent rounded-full animate-spin" />
                      ) : (
                        <span>✓</span>
                      )}
                      Mark done
                    </button>
                  </div>
                </div>
              </div>
            )
          ) : (
            <div className="bg-emerald-50 border border-emerald-200 rounded-2xl p-6 text-center text-emerald-900">
              <span className="text-3xl block mb-2">🎉</span>
              <h3 className="font-bold text-lg">All Roadmap Steps Completed!</h3>
              <p className="text-xs text-emerald-700 mt-1">
                You have completed every step in this roadmap. Ready to build portfolio projects or generate an advanced plan!
              </p>
            </div>
          )}

          {/* Modular Navigation Launchpad Hub */}
          <div className="bg-slate-50/80 border border-slate-200 rounded-2xl p-6 shadow-sm">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 mb-5">
              <div>
                <h2 className="text-lg font-bold text-slate-900 flex items-center gap-2">
                  <span>🧭</span> Learning Hubs &amp; Launchpad
                </h2>
                <p className="text-xs text-slate-500">
                  Switch between your phases roadmap, dedicated domain syllabus, campus problem solving hub, and milestones.
                </p>
              </div>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
              {/* Hub 1: Learning Phases & Roadmap */}
              <Link
                href={`/plan/${latestPlan.id}`}
                className="group p-5 bg-white rounded-xl border border-slate-200 hover:border-indigo-400 hover:shadow-md transition-all flex flex-col justify-between"
              >
                <div>
                  <div className="w-10 h-10 rounded-lg bg-indigo-50 group-hover:bg-indigo-600 text-indigo-600 group-hover:text-white flex items-center justify-center text-xl transition-colors mb-3">
                    🗺️
                  </div>
                  <h3 className="font-bold text-slate-900 group-hover:text-indigo-600 text-sm mb-1 transition-colors">
                    Learning Phases Timeline
                  </h3>
                  <p className="text-xs text-slate-500 leading-relaxed mb-4">
                    Phase-by-phase chronological roadmap tracking your {latestPlan.duration_months || 5}-month journey with daily task drills.
                  </p>
                </div>
                <div className="flex items-center text-xs font-bold text-indigo-600 group-hover:translate-x-1 transition-transform">
                  <span>Open Phases Timeline</span>
                  <span className="ml-1">&rarr;</span>
                </div>
              </Link>

              {/* Hub 2: Full Domain Syllabus */}
              <Link
                href={`/plan/${latestPlan.id}/syllabus`}
                className="group p-5 bg-white rounded-xl border border-slate-200 hover:border-purple-400 hover:shadow-md transition-all flex flex-col justify-between"
              >
                <div>
                  <div className="w-10 h-10 rounded-lg bg-purple-50 group-hover:bg-purple-600 text-purple-600 group-hover:text-white flex items-center justify-center text-xl transition-colors mb-3">
                    📖
                  </div>
                  <h3 className="font-bold text-slate-900 group-hover:text-purple-600 text-sm mb-1 transition-colors">
                    Full Domain Syllabus
                  </h3>
                  <p className="text-xs text-slate-500 leading-relaxed mb-4">
                    Standalone curriculum guide with topics, hands-on drills, and printable reference format.
                  </p>
                </div>
                <div className="flex items-center text-xs font-bold text-purple-600 group-hover:translate-x-1 transition-transform">
                  <span>View Full Syllabus</span>
                  <span className="ml-1">&rarr;</span>
                </div>
              </Link>

              {/* Hub 3: Campus Problem Solving Hub */}
              <Link
                href="/community"
                className="group p-5 bg-white rounded-xl border border-slate-200 hover:border-emerald-400 hover:shadow-md transition-all flex flex-col justify-between"
              >
                <div>
                  <div className="w-10 h-10 rounded-lg bg-emerald-50 group-hover:bg-emerald-600 text-emerald-600 group-hover:text-white flex items-center justify-center text-xl transition-colors mb-3">
                    🤝
                  </div>
                  <div className="flex items-center gap-2 mb-1">
                    <h3 className="font-bold text-slate-900 group-hover:text-emerald-600 text-sm transition-colors">
                      Problem Solving Hub
                    </h3>
                    <span className="text-[10px] font-bold px-1.5 py-0.5 rounded bg-emerald-100 text-emerald-800">
                      College Q&amp;A
                    </span>
                  </div>
                  <p className="text-xs text-slate-500 leading-relaxed mb-4">
                    Ask coding doubts, post issues, and collaborate exclusively with students and faculty from {currentUser?.college_name || "your college"}.
                  </p>
                </div>
                <div className="flex items-center text-xs font-bold text-emerald-600 group-hover:translate-x-1 transition-transform">
                  <span>Explore Problem Hub</span>
                  <span className="ml-1">&rarr;</span>
                </div>
              </Link>

              {/* Hub 4: 20-Day Assessment Checkpoints */}
              <Link
                href={`/plan/${latestPlan.id}#checkpoints`}
                className="group p-5 bg-white rounded-xl border border-slate-200 hover:border-amber-400 hover:shadow-md transition-all flex flex-col justify-between"
              >
                <div>
                  <div className="w-10 h-10 rounded-lg bg-amber-50 group-hover:bg-amber-600 text-amber-600 group-hover:text-white flex items-center justify-center text-xl transition-colors mb-3">
                    ⏱️
                  </div>
                  <h3 className="font-bold text-slate-900 group-hover:text-amber-600 text-sm mb-1 transition-colors">
                    20-Day Checkpoints
                  </h3>
                  <p className="text-xs text-slate-500 leading-relaxed mb-4">
                    Scheduled milestone exams every 20 days to verify mastery over newly acquired concepts before advancing.
                  </p>
                </div>
                <div className="flex items-center text-xs font-bold text-amber-600 group-hover:translate-x-1 transition-transform">
                  <span>Milestone Exams</span>
                  <span className="ml-1">&rarr;</span>
                </div>
              </Link>

              {/* Hub 5: Portfolio & Resume Builder */}
              <Link
                href={`/plan/${latestPlan.id}/portfolio`}
                className="group p-5 bg-white rounded-xl border border-slate-200 hover:border-blue-400 hover:shadow-md transition-all flex flex-col justify-between sm:col-span-2 lg:col-span-2"
              >
                <div>
                  <div className="w-10 h-10 rounded-lg bg-blue-50 group-hover:bg-blue-600 text-blue-600 group-hover:text-white flex items-center justify-center text-xl transition-colors mb-3">
                    💼
                  </div>
                  <div className="flex items-center gap-2 mb-1">
                    <h3 className="font-bold text-slate-900 group-hover:text-blue-600 text-sm transition-colors">
                      Portfolio &amp; Resume Builder
                    </h3>
                    <span className="text-[10px] font-bold px-1.5 py-0.5 rounded bg-blue-100 text-blue-800">
                      Placement Differentiator
                    </span>
                  </div>
                  <p className="text-xs text-slate-500 leading-relaxed mb-4">
                    Generate recruiter-ready GitHub README documentation, architecture diagrams, and high-impact resume bullets tailored for placement drives.
                  </p>
                </div>
                <div className="flex items-center text-xs font-bold text-blue-600 group-hover:translate-x-1 transition-transform">
                  <span>Open Portfolio Builder</span>
                  <span className="ml-1">&rarr;</span>
                </div>
              </Link>
            </div>
          </div>

          {/* Next 20-Day Checkpoint Assessment Card */}
          {fullLatestPlan?.next_checkpoint && (
            <div className="bg-white rounded-2xl border border-indigo-100 p-6 sm:p-7 shadow-sm">
              <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-4">
                <div className="space-y-2">
                  <div className="flex items-center gap-2 flex-wrap">
                    <span className="px-2.5 py-0.5 rounded-full text-xs font-bold uppercase tracking-wider bg-indigo-50 text-indigo-700 border border-indigo-200">
                      🎯 Checkpoint {fullLatestPlan.next_checkpoint.checkpoint_index} of {fullLatestPlan.checkpoint_schedule?.length || Math.round((fullLatestPlan.duration_months || 5) * 1.5)}
                    </span>
                    <span className="text-xs font-semibold px-2.5 py-0.5 rounded-md bg-slate-100 text-slate-700">
                      Day {fullLatestPlan.next_checkpoint.day_number}
                    </span>
                    <span className="text-xs font-medium text-slate-500">
                      Target Date: {new Date(fullLatestPlan.next_checkpoint.scheduled_date).toLocaleDateString("en-US", {
                        month: "short",
                        day: "numeric",
                        year: "numeric",
                      })}
                    </span>
                  </div>

                  <h3 className="text-lg font-bold text-slate-900">
                    Next Evaluation: {fullLatestPlan.next_checkpoint.phase_name}
                  </h3>

                  <p className="text-xs text-slate-600 max-w-2xl">
                    Every 20 days, an assessment checks your mastery over core concepts learned before advancing to the next phase.
                  </p>

                  <div className="pt-2">
                    <span className="text-[11px] font-semibold text-slate-400 uppercase tracking-wider block mb-1.5">
                      Target Concepts for this Checkpoint:
                    </span>
                    <div className="flex flex-wrap gap-1.5">
                      {fullLatestPlan.next_checkpoint.target_concepts.map((concept, idx) => (
                        <span
                          key={idx}
                          className="text-xs font-medium bg-indigo-50/80 text-indigo-800 border border-indigo-200/60 px-2.5 py-1 rounded-md"
                        >
                          {concept}
                        </span>
                      ))}
                    </div>
                  </div>
                </div>

                <div className="shrink-0 sm:self-center flex flex-col sm:items-end gap-2">
                  <Link
                    href={`/plan/${fullLatestPlan.id}/checkpoint/${fullLatestPlan.next_checkpoint.checkpoint_index}`}
                    className="px-4 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-700 text-white font-bold text-xs transition-colors shadow-sm inline-flex items-center gap-1.5"
                  >
                    <span>✍️</span>
                    <span>Take Checkpoint Exam</span>
                  </Link>
                  <Link
                    href={`/plan/${fullLatestPlan.id}#checkpoints`}
                    className="text-xs text-indigo-600 hover:text-indigo-800 font-semibold underline"
                  >
                    View All Milestones
                  </Link>
                </div>
              </div>
            </div>
          )}

          {/* Daily Streak & Activity Heatmap Card */}
          <div className="bg-white rounded-2xl border border-slate-200 p-6 sm:p-7 shadow-sm">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 mb-6 pb-5 border-b border-slate-100">
              <div className="flex items-center gap-3">
                <div className="w-12 h-12 rounded-xl bg-gradient-to-tr from-amber-500 to-orange-400 text-white flex items-center justify-center text-2xl shadow-sm">
                  🔥
                </div>
                <div>
                  <div className="flex items-center gap-2">
                    <h2 className="text-lg font-bold text-slate-900">
                      Learning Streak &amp; Consistency
                    </h2>
                    <span className="px-2.5 py-0.5 rounded-full text-[10px] font-bold uppercase tracking-wider bg-orange-50 text-orange-700 border border-orange-200">
                      {streakData?.current_streak ? `${streakData.current_streak}-Day Streak` : "Start Your Streak"}
                    </span>
                  </div>
                  <p className="text-xs text-slate-500 mt-0.5">
                    Submitting daily conceptual verification drills, coding problems, or checkpoint exams keeps your streak alive.
                  </p>
                </div>
              </div>

              {/* Streak Stats Badges */}
              <div className="flex items-center gap-4 text-center sm:text-right">
                <div className="p-3 bg-slate-50 rounded-xl border border-slate-100">
                  <span className="block text-xl font-black text-orange-600">
                    {streakData?.current_streak || 0}
                  </span>
                  <span className="text-[10px] font-semibold text-slate-500 uppercase tracking-wider">
                    Current Streak
                  </span>
                </div>

                <div className="p-3 bg-slate-50 rounded-xl border border-slate-100">
                  <span className="block text-xl font-black text-indigo-600">
                    {streakData?.longest_streak || 0}
                  </span>
                  <span className="text-[10px] font-semibold text-slate-500 uppercase tracking-wider">
                    Best Streak
                  </span>
                </div>

                <div className="p-3 bg-slate-50 rounded-xl border border-slate-100">
                  <span className="block text-xl font-black text-emerald-600">
                    {streakData?.total_activities || 0}
                  </span>
                  <span className="text-[10px] font-semibold text-slate-500 uppercase tracking-wider">
                    Total Tasks
                  </span>
                </div>
              </div>
            </div>

            {/* 60-Day GitHub-style Contribution Heatmap */}
            <div>
              <div className="flex items-center justify-between text-xs text-slate-500 mb-2">
                <span className="font-semibold text-slate-700">60-Day Activity Heatmap</span>
                <div className="flex items-center gap-1.5 text-[11px]">
                  <span>Less</span>
                  <div className="w-2.5 h-2.5 rounded-xs bg-slate-200/80" />
                  <div className="w-2.5 h-2.5 rounded-xs bg-emerald-300" />
                  <div className="w-2.5 h-2.5 rounded-xs bg-emerald-500" />
                  <div className="w-2.5 h-2.5 rounded-xs bg-emerald-700" />
                  <span>More</span>
                </div>
              </div>

              <div className="flex flex-wrap gap-1.5 p-3.5 bg-slate-50/70 border border-slate-200/80 rounded-xl overflow-x-auto">
                {streakData?.activity_calendar && streakData.activity_calendar.length > 0 ? (
                  streakData.activity_calendar.map((item, idx) => {
                    let cellColor = "bg-slate-200/80 hover:border-slate-400";
                    if (item.count === 1) cellColor = "bg-emerald-300 hover:bg-emerald-400";
                    else if (item.count === 2) cellColor = "bg-emerald-500 hover:bg-emerald-600";
                    else if (item.count >= 3) cellColor = "bg-emerald-700 hover:bg-emerald-800";

                    return (
                      <div
                        key={idx}
                        title={`${item.date}: ${item.count} activity completed`}
                        className={`w-3.5 h-3.5 rounded-xs transition-transform hover:scale-125 cursor-pointer ${cellColor}`}
                      />
                    );
                  })
                ) : (
                  <p className="text-xs text-slate-400 italic py-2">
                    Complete your first learning task to light up your activity heatmap.
                  </p>
                )}
              </div>
            </div>
          </div>

          {/* Active Plan Overall Card */}
          <div className="bg-white rounded-2xl border border-slate-200 p-6 sm:p-8 shadow-sm">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 mb-6 pb-6 border-b border-slate-100">
              <div>
                <div className="flex items-center gap-2 flex-wrap">
                  <span className="text-xs font-semibold uppercase tracking-wider text-indigo-600 bg-indigo-50 px-2.5 py-1 rounded-md border border-indigo-200">
                    Active Roadmap
                  </span>
                  <span
                    className={`text-xs font-semibold uppercase tracking-wider px-2.5 py-1 rounded-md border flex items-center gap-1 ${
                      latestPlan.roadmap_pattern === "pattern_1"
                        ? "bg-emerald-50 text-emerald-800 border-emerald-300"
                        : "bg-blue-50 text-blue-800 border-blue-300"
                    }`}
                  >
                    {latestPlan.roadmap_pattern === "pattern_1"
                      ? "🚀 Pattern 1 · Mastery (≥50%)"
                      : "🌱 Pattern 2 · Foundation (<50%)"}
                  </span>
                  <span className="text-xs font-semibold uppercase tracking-wider text-purple-700 bg-purple-50 px-2.5 py-1 rounded-md border border-purple-200">
                    {latestPlan.duration_months || 5} Months Track
                  </span>
                  {latestPlan.starting_level && (
                    <span className="text-xs font-semibold uppercase tracking-wider text-teal-700 bg-teal-50 px-2.5 py-1 rounded-md border border-teal-200">
                      🎯 {latestPlan.starting_level.replace("_", " ")}
                    </span>
                  )}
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

      {/* Change Domain Modal */}
      {showChangeDomainModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/50 backdrop-blur-xs p-4">
          <div className="bg-white rounded-2xl max-w-lg w-full p-6 sm:p-8 shadow-xl border border-slate-200 animate-in fade-in zoom-in-95 duration-150">
            <div className="w-12 h-12 rounded-xl bg-indigo-50 text-indigo-600 flex items-center justify-center text-2xl mb-4">
              🔄
            </div>
            <h2 className="text-xl font-bold text-slate-900 mb-1">
              Switch Career Domain Track
            </h2>
            <p className="text-xs text-slate-500 mb-4">
              Current Track: <strong className="text-slate-800">{profile?.target_role}</strong>
            </p>
            <div className="p-3.5 bg-blue-50 border border-blue-200 rounded-xl text-xs text-blue-900 mb-4 leading-relaxed">
              💡 <strong>All progress preserved:</strong> Switching domains begins a fresh track where you can rate core skills and benchmark readiness, while your past roadmaps and milestones remain in your dashboard history.
            </div>

            <div className="flex items-center justify-between mb-2.5">
              <span className="text-[11px] font-bold uppercase tracking-wider text-slate-500">
                Available Career Domains
              </span>
              <button
                type="button"
                onClick={() => {
                  setShowChangeDomainModal(false);
                  setShowDiscoveryModal(true);
                }}
                className="text-xs font-semibold text-indigo-600 hover:text-indigo-800 underline flex items-center gap-1"
              >
                <span>🧭 AI Discovery Quiz</span>
              </button>
            </div>

            <div className="space-y-2 mb-6 max-h-60 overflow-y-auto pr-1">
              {domains.map((d) => (
                <label
                  key={d.id}
                  className={`flex items-start justify-between p-3.5 rounded-xl border-2 cursor-pointer transition-all ${
                    newDomainId === d.id
                      ? "border-indigo-600 bg-indigo-50/40"
                      : "border-slate-200 hover:border-indigo-200 bg-white"
                  }`}
                >
                  <div className="flex items-start gap-3">
                    <input
                      type="radio"
                      name="new_domain"
                      checked={newDomainId === d.id}
                      onChange={() => setNewDomainId(d.id)}
                      className="mt-0.5 text-indigo-600 focus:ring-indigo-500"
                    />
                    <div>
                      <span className="text-xs font-bold text-slate-900 block">
                        {d.name}
                      </span>
                      <span className="text-[11px] text-slate-500 line-clamp-1">
                        {d.description}
                      </span>
                    </div>
                  </div>
                </label>
              ))}
            </div>

            <div className="flex items-center justify-end gap-3">
              <button
                type="button"
                onClick={() => setShowChangeDomainModal(false)}
                disabled={changingDomain}
                className="px-4 py-2 text-xs font-semibold text-slate-600 hover:bg-slate-100 rounded-lg transition-colors"
              >
                Cancel
              </button>
              <button
                type="button"
                onClick={handleChangeDomain}
                disabled={changingDomain || !newDomainId}
                className="px-5 py-2 text-xs font-semibold bg-indigo-600 hover:bg-indigo-700 text-white rounded-lg transition-colors shadow-sm disabled:opacity-50 flex items-center gap-1.5"
              >
                {changingDomain ? "Switching..." : "Confirm & Switch Track"}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* AI Domain Discovery Quiz Modal */}
      <DomainDiscoveryModal
        isOpen={showDiscoveryModal}
        onClose={() => setShowDiscoveryModal(false)}
        domains={domains}
        onSelectDomain={async (domainId) => {
          try {
            setChangingDomain(true);
            await profileApi.changeDomain(domainId);
            router.push("/onboarding?step=3");
          } catch (e: any) {
            setError(e.message || "Failed to switch domain.");
          } finally {
            setChangingDomain(false);
          }
        }}
      />
    </div>
  );
}
