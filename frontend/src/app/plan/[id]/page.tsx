"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { planApi } from "@/lib/api";
import { isAuthenticated } from "@/lib/auth";
import { PlanResponse, PlanStepResponse, PriorityLevel, FitLevel } from "@/types";
import StepItem from "@/components/StepItem";

export default function PlanDetailPage() {
  const router = useRouter();
  const params = useParams();
  const planId = Number(params?.id);

  const [plan, setPlan] = useState<PlanResponse | null>(null);
  const [steps, setSteps] = useState<PlanStepResponse[]>([]);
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
        const data = await planApi.getPlan(planId);
        setPlan(data);
        setSteps(data.steps || []);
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
      <div className="max-w-xl mx-auto my-12 bg-white p-8 rounded-2xl border border-slate-200 text-center shadow-sm">
        <div className="w-12 h-12 bg-rose-50 text-rose-600 rounded-full flex items-center justify-center mx-auto mb-4 text-xl">
          ⚠️
        </div>
        <h2 className="text-xl font-bold text-slate-900 mb-2">Plan Not Found</h2>
        <p className="text-sm text-slate-600 mb-6">{error || "Unable to load plan."}</p>
        <Link
          href="/dashboard"
          className="px-5 py-2.5 rounded-lg bg-indigo-600 text-white font-medium hover:bg-indigo-700 transition-colors inline-block text-sm"
        >
          &larr; Back to Dashboard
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

  return (
    <div className="max-w-5xl mx-auto pb-20">
      {/* Toast Error Alert */}
      {toastError && (
        <div className="fixed bottom-6 right-6 z-50 bg-rose-900 text-white px-4 py-3 rounded-xl shadow-xl border border-rose-700 flex items-center gap-3 text-sm animate-bounce">
          <span>⚠️ {toastError}</span>
          <button
            onClick={() => setToastError(null)}
            className="text-white hover:text-rose-200 font-bold ml-2"
          >
            &times;
          </button>
        </div>
      )}

      {/* Top Navigation & Breadcrumbs */}
      <div className="mb-6 flex items-center justify-between">
        <Link
          href="/dashboard"
          className="text-sm font-medium text-slate-500 hover:text-indigo-600 transition-colors inline-flex items-center gap-1.5"
        >
          &larr; Back to Dashboard
        </Link>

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
        <div className="mb-8 p-3.5 bg-amber-50 border border-amber-200 rounded-xl flex items-center gap-2.5 text-xs text-amber-900 shadow-sm">
          <span className="text-base">📌</span>
          <p className="font-medium">
            <strong>Standard Roadmap:</strong> Generated from our standard roadmap because our AI was busy. You can regenerate later.
          </p>
        </div>
      ) : (
        <div className="mb-8 p-3.5 bg-indigo-50/80 border border-indigo-200/80 rounded-xl flex items-center gap-2.5 text-xs text-indigo-900 shadow-sm">
          <span className="text-base">✨</span>
          <p className="font-medium">
            <strong>AI Career Plan:</strong> Generated specifically for your profile using Google Gemini.
          </p>
        </div>
      )}


      {/* Plan Header Card */}
      <div className="bg-white rounded-2xl border border-slate-200 p-6 sm:p-8 shadow-sm mb-10">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 mb-6">
          <div>
            <div className="flex items-center gap-2 mb-2">
              <span className="px-3 py-1 rounded-full text-xs font-bold uppercase tracking-wider bg-indigo-50 text-indigo-700 border border-indigo-200">
                {plan.target_role === "Web Developer" ? "🌐" : "🤖"} {plan.target_role}
              </span>
              <span className="text-xs text-slate-500 font-medium bg-slate-100 px-2.5 py-1 rounded-md">
                Prompt {plan.prompt_version}
              </span>
            </div>
            <h1 className="text-3xl font-extrabold text-slate-900 tracking-tight">
              Personalized Career Roadmap
            </h1>
          </div>

          <div className="text-right">
            <span className="text-3xl font-black text-indigo-600">
              {overallPercent}%
            </span>
            <span className="block text-xs text-slate-500 font-medium">
              Overall Completed
            </span>
          </div>
        </div>

        {/* Overall Progress Bar */}
        <div className="mb-4">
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

      {/* ========================================================
          SECTION 1: BEST-FIT ROLES
          ======================================================== */}
      <section className="mb-12">
        <div className="mb-4">
          <h2 className="text-xl font-bold text-slate-900 flex items-center gap-2">
            <span>🎯</span> 1. Target Role Fit Analysis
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
                          className="text-xs font-medium bg-emerald-50 text-emerald-800 border border-emerald-200 px-2.5 py-1 rounded-md"
                        >
                          ✓ {str}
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
            <span>🧩</span> 2. Technical Skill Gaps & Strengths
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
          SECTION 3: ROADMAP & PROGRESS CHECKLIST
          ======================================================== */}
      <section className="mb-12">
        <div className="mb-4">
          <div className="flex flex-wrap items-center justify-between gap-2 mb-1">
            <h2 className="text-xl font-bold text-slate-900 flex items-center gap-2">
              <span>🗺️</span> 3. Week-by-Week Learning Roadmap
            </h2>
            <span className="text-xs font-semibold px-2.5 py-1 rounded-md bg-indigo-50 text-indigo-700 border border-indigo-200">
              {result.roadmap.total_weeks} Weeks Duration
            </span>
          </div>
          <p className="text-xs text-slate-500">
            Tick steps as you complete them to track your weekly progress.
          </p>
        </div>

        {/* Roadmap Summary Callout */}
        <div className="bg-slate-50 rounded-xl p-4 border border-slate-200 mb-6 text-xs text-slate-700 leading-relaxed">
          <strong className="text-slate-900 block mb-1">Mentor Assessment:</strong>
          {result.roadmap.summary}
        </div>

        {/* Sequential Phases */}
        <div className="space-y-6">
          {result.roadmap.phases.map((phase, pIdx) => {
            const phaseSteps = steps.filter((s) => s.phase_name === phase.name);
            const phaseDone = phaseSteps.filter((s) => s.is_done).length;
            const phaseTotal = phaseSteps.length;
            const phasePct = phaseTotal > 0 ? Math.round((phaseDone / phaseTotal) * 100) : 0;

            const weeksStr = phase.weeks.length === 1
              ? `Week ${phase.weeks[0]}`
              : `Weeks ${phase.weeks.join(", ")}`;

            return (
              <div
                key={phase.name}
                className="bg-white rounded-2xl border border-slate-200 overflow-hidden shadow-sm"
              >
                {/* Phase Header */}
                <div className="p-5 bg-slate-50/70 border-b border-slate-200">
                  <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 mb-2">
                    <div className="flex items-center gap-2.5">
                      <span className="w-6 h-6 rounded-full bg-indigo-600 text-white text-xs font-bold flex items-center justify-center">
                        {pIdx + 1}
                      </span>
                      <h3 className="font-bold text-slate-900 text-base">
                        {phase.name}
                      </h3>
                    </div>

                    <div className="flex items-center gap-3">
                      <span className="text-xs font-semibold px-2.5 py-0.5 rounded-md bg-white border border-slate-200 text-slate-700">
                        {weeksStr}
                      </span>
                      <span className="text-xs font-bold text-slate-800">
                        {phaseDone} / {phaseTotal} ({phasePct}%)
                      </span>
                    </div>
                  </div>

                  <p className="text-xs text-slate-600">
                    <strong className="text-slate-800">Milestone:</strong> {phase.goal}
                  </p>

                  {/* Phase Mini Progress Bar */}
                  <div className="w-full bg-slate-200 rounded-full h-1.5 mt-3 overflow-hidden">
                    <div
                      className={`h-1.5 rounded-full transition-all duration-300 ${
                        phasePct === 100 ? "bg-emerald-500" : "bg-indigo-600"
                      }`}
                      style={{ width: `${phasePct}%` }}
                    />
                  </div>
                </div>

                {/* Steps List */}
                <div className="p-4 space-y-3">
                  {phaseSteps.map((step, sIdx) => {
                    const roadmapStep =
                      phase.steps.find(
                        (rs) =>
                          rs.title.trim().toLowerCase() ===
                          step.title.trim().toLowerCase()
                      ) || phase.steps[sIdx];
                    return (
                      <StepItem
                        key={step.id}
                        step={step}
                        roadmapStep={roadmapStep}
                        onToggle={handleToggleStep}
                      />
                    );
                  })}
                </div>
              </div>
            );
          })}
        </div>
      </section>

      {/* ========================================================
          SECTION 4: RESUME-WORTHY PROJECTS
          ======================================================== */}
      <section className="mb-12">
        <div className="mb-4">
          <h2 className="text-xl font-bold text-slate-900 flex items-center gap-2">
            <span>🚀</span> 4. Resume-Worthy Project Concepts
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
                <span className="text-base">💼</span>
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

