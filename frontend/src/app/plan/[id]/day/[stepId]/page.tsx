"use client";

import { useEffect, useState, useCallback } from "react";
import { useParams, useRouter } from "next/navigation";
import Link from "next/link";
import { planApi, activityApi, hintApi, checkpointApi } from "@/lib/api";
import { isAuthenticated } from "@/lib/auth";
import {
  PlanResponse,
  PlanStepResponse,
  PracticeAttemptItem,
  CheckpointSummaryResponse,
} from "@/types";

const getLevelMeta = (level: number) => {
  switch (level) {
    case 1:
      return { title: "Guiding Question", badge: "bg-blue-50 text-blue-800 border-blue-200", icon: "❓" };
    case 2:
      return { title: "Concept Nudge", badge: "bg-indigo-50 text-indigo-800 border-indigo-200", icon: "💡" };
    case 3:
      return { title: "Partial Hint", badge: "bg-amber-50 text-amber-800 border-amber-200", icon: "🧩" };
    case 4:
      return { title: "Approach Outline", badge: "bg-purple-50 text-purple-800 border-purple-200", icon: "🗺️" };
    default:
      return { title: "Hint", badge: "bg-slate-50 text-slate-800 border-slate-200", icon: "💡" };
  }
};

export default function DayTaskDrillPage() {
  const router = useRouter();
  const params = useParams();
  const planId = Number(params?.id);
  const stepId = Number(params?.stepId);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [plan, setPlan] = useState<PlanResponse | null>(null);
  const [step, setStep] = useState<PlanStepResponse | null>(null);
  const [checkpointSummary, setCheckpointSummary] = useState<CheckpointSummaryResponse | null>(null);

  // Active view tab: 'syllabus' | 'theory' | 'coding' | 'hints'
  const [activeTab, setActiveTab] = useState<"syllabus" | "theory" | "coding" | "hints">("syllabus");

  // Theory Drill State
  const [showTheoryAnswer, setShowTheoryAnswer] = useState(false);
  const [theorySubmission, setTheorySubmission] = useState("");
  const [isSubmittingTheory, setIsSubmittingTheory] = useState(false);
  const [theorySuccessMsg, setTheorySuccessMsg] = useState<string | null>(null);

  // Coding Drill State
  const [codeCopied, setCodeCopied] = useState(false);
  const [codingSubmission, setCodingSubmission] = useState("");
  const [isSubmittingCoding, setIsSubmittingCoding] = useState(false);
  const [codingSuccessMsg, setCodingSuccessMsg] = useState<string | null>(null);

  // Hints State
  const [hints, setHints] = useState<PracticeAttemptItem[]>([]);
  const [attemptText, setAttemptText] = useState("");
  const [isRequestingHint, setIsRequestingHint] = useState(false);

  const loadStepData = useCallback(async () => {
    if (!isAuthenticated()) {
      router.push("/login");
      return;
    }

    if (isNaN(planId) || isNaN(stepId)) {
      setError("Invalid plan ID or step ID.");
      setLoading(false);
      return;
    }

    try {
      setLoading(true);
      setError(null);
      const [planData, cpSummary] = await Promise.all([
        planApi.getPlan(planId),
        checkpointApi.getSummary(planId).catch(() => null),
      ]);
      setPlan(planData);
      setCheckpointSummary(cpSummary);

      const target = planData.steps.find((s) => s.id === stepId);
      if (!target) {
        setError(`Day task #${stepId} was not found in this curriculum.`);
        setLoading(false);
        return;
      }

      // Robust hydration from result_json if any step property is missing
      const rjPhases = planData.result_json?.roadmap?.phases || [];
      for (const ph of rjPhases) {
        const matchingStep = ph.steps?.find((st: any) => st.title === target.title);
        if (matchingStep) {
          if (!target.key_topics || target.key_topics.length === 0) {
            target.key_topics = matchingStep.key_topics || [];
          }
          if (!target.practice_tasks || target.practice_tasks.length === 0) {
            target.practice_tasks = matchingStep.practice_tasks || [];
          }
          if (!target.theory_question) {
            target.theory_question = matchingStep.theory_question;
          }
          if (!target.theory_answer) {
            target.theory_answer = matchingStep.theory_answer;
          }
          if (!target.coding_problem) {
            target.coding_problem = matchingStep.coding_problem;
          }
          if (!target.verification_check) {
            target.verification_check = matchingStep.verification_check;
          }
          break;
        }
      }

      setStep({ ...target });

      // Load existing hints for this step
      try {
        const stepHints = await hintApi.getStepHints(stepId);
        setHints(stepHints || []);
      } catch {
        setHints([]);
      }
    } catch (err: any) {
      if (err.status === 401) {
        router.push("/login");
        return;
      }
      setError(err.message || "Failed to load day task.");
    } finally {
      setLoading(false);
    }
  }, [planId, stepId, router]);

  useEffect(() => {
    loadStepData();
  }, [loadStepData]);

  // Submit Theory
  const handleSubmitTheory = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!theorySubmission.trim() || isSubmittingTheory || !step) return;

    try {
      setIsSubmittingTheory(true);
      const res = await activityApi.submitTask(step.id, {
        activity_type: "theory_drill",
        submission_content: theorySubmission.trim(),
      });
      setTheorySuccessMsg(`✓ Verified! (🔥 ${res.current_streak}-Day Streak active)`);
      if (!step.is_done) {
        const updated = await planApi.toggleStep(step.id);
        setStep(updated);
      }
    } catch (err: any) {
      alert(err.message || "Failed to submit theory drill.");
    } finally {
      setIsSubmittingTheory(false);
    }
  };

  // Submit Coding
  const handleSubmitCoding = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!codingSubmission.trim() || isSubmittingCoding || !step) return;

    try {
      setIsSubmittingCoding(true);
      const res = await activityApi.submitTask(step.id, {
        activity_type: "coding_problem",
        submission_content: codingSubmission.trim(),
      });
      setCodingSuccessMsg(`✓ Solution Recorded! (🔥 ${res.current_streak}-Day Streak active)`);
      if (!step.is_done) {
        const updated = await planApi.toggleStep(step.id);
        setStep(updated);
      }
    } catch (err: any) {
      alert(err.message || "Failed to submit coding challenge.");
    } finally {
      setIsSubmittingCoding(false);
    }
  };

  // Request Hint
  const handleRequestHint = async (problemIdx: number, problemTask: string) => {
    if (!step || attemptText.trim().length < 25 || isRequestingHint) return;

    const highest = hints
      .filter((h) => h.problem_index === problemIdx)
      .reduce((max, h) => Math.max(max, h.hint_level_used), 0);
    const nextLevel = highest + 1;

    try {
      setIsRequestingHint(true);
      const res = await hintApi.requestHint(step.id, {
        problem_index: problemIdx,
        attempt_text: attemptText.trim(),
        level: nextLevel,
        problem_text: problemTask,
      });
      setHints((prev) => [
        ...prev,
        {
          id: res.id,
          plan_step_id: res.plan_step_id,
          problem_index: res.problem_index,
          attempt_text: attemptText.trim(),
          hint_level_used: res.hint_level_used,
          hint_text: res.hint_text,
          created_at: res.created_at,
        },
      ]);
      setAttemptText("");
    } catch (err: any) {
      alert(err.message || "Could not retrieve hint.");
    } finally {
      setIsRequestingHint(false);
    }
  };

  // Toggle step complete
  const handleToggleStep = async () => {
    if (!step) return;
    try {
      const updated = await planApi.toggleStep(step.id);
      setStep(updated);
    } catch (err: any) {
      alert(err.message || "Failed to toggle step.");
    }
  };

  if (loading) {
    return (
      <div className="max-w-4xl mx-auto py-24 text-center">
        <div className="w-12 h-12 border-4 border-indigo-200 border-t-indigo-600 rounded-full animate-spin mx-auto mb-4" />
        <h2 className="text-lg font-bold text-slate-800">Loading Day Task &amp; Drill...</h2>
        <p className="text-sm text-slate-500 mt-1">Preparing your syllabus and problem sets...</p>
      </div>
    );
  }

  if (error || !plan || !step) {
    return (
      <div className="max-w-xl mx-auto my-12 bg-white p-8 rounded-2xl border border-slate-200 text-center shadow-sm">
        <div className="w-12 h-12 bg-rose-50 text-rose-600 rounded-full flex items-center justify-center mx-auto mb-4 text-xl">
          ⚠️
        </div>
        <h2 className="text-xl font-bold text-slate-900 mb-2">Task Unavailable</h2>
        <p className="text-sm text-slate-600 mb-6">{error || "Could not load this day's task."}</p>
        <Link
          href={`/plan/${planId}`}
          className="px-5 py-2.5 rounded-lg bg-indigo-600 text-white font-medium hover:bg-indigo-700 transition-colors inline-block text-sm"
        >
          &larr; Back to Learning Phases
        </Link>
      </div>
    );
  }

  const phases = plan.result_json?.roadmap?.phases || [];
  const phaseIndex = phases.findIndex((p: any) => p.name === step.phase_name);

  const passedCheckpointSet = new Set<number>();
  if (checkpointSummary?.checkpoints) {
    checkpointSummary.checkpoints.forEach((cp) => {
      if (cp.status === "passed") {
        passedCheckpointSet.add(cp.checkpoint_index);
      }
    });
  }

  const isLocked = phaseIndex > 0 && !passedCheckpointSet.has(phaseIndex);
  const requiredCheckpointIndex = phaseIndex;

  if (isLocked) {
    const targetCheckpoint = checkpointSummary?.checkpoints?.find(
      (cp) => cp.checkpoint_index === requiredCheckpointIndex
    );
    const checkpointStatus = targetCheckpoint?.status;
    const lastScore = targetCheckpoint?.last_score;

    return (
      <div className="max-w-2xl mx-auto my-12 bg-white p-8 sm:p-10 rounded-3xl border border-slate-200 text-center shadow-md">
        <div className="w-16 h-16 bg-amber-50 text-amber-600 rounded-2xl flex items-center justify-center mx-auto mb-5 text-3xl border border-amber-200/80 shadow-2xs">
          🔒
        </div>
        <span className="inline-block px-3 py-1 rounded-full text-xs font-extrabold uppercase tracking-wider bg-amber-100 text-amber-900 border border-amber-300 mb-3">
          Phase Locked Gate
        </span>
        <h2 className="text-2xl font-extrabold text-slate-900 mb-3">
          {step.phase_name} is Locked
        </h2>
        <p className="text-sm text-slate-600 mb-6 leading-relaxed">
          This daily task drill belongs to <strong>Phase {phaseIndex + 1}</strong>.
          To ensure strong foundational mastery before advancing, you must pass the{" "}
          <strong>Checkpoint {requiredCheckpointIndex} Exam (Day {requiredCheckpointIndex * 20})</strong> with a score of <strong>60% or higher</strong>.
        </p>

        {checkpointStatus === "failed" && (
          <div className="mb-6 p-4 bg-rose-50 border border-rose-200 rounded-2xl text-xs text-rose-800 text-left">
            <p className="font-bold mb-1">Previous Checkpoint Score: {lastScore}% (Minimum required: 60%)</p>
            <p className="text-rose-700">Review your prior phase concepts and retake the checkpoint exam to unlock this phase.</p>
          </div>
        )}

        <div className="flex flex-col sm:flex-row items-center justify-center gap-3">
          <Link
            href={`/plan/${planId}/checkpoint/${requiredCheckpointIndex}`}
            className="w-full sm:w-auto px-6 py-3 rounded-xl bg-indigo-600 hover:bg-indigo-700 text-white font-bold text-sm shadow-sm transition flex items-center justify-center gap-2"
          >
            <span>✍️ Take Checkpoint {requiredCheckpointIndex} Exam</span>
          </Link>
          <Link
            href={`/plan/${planId}`}
            className="w-full sm:w-auto px-6 py-3 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-700 font-bold text-sm transition flex items-center justify-center gap-1.5"
          >
            <span>&larr; Back to Learning Phases</span>
          </Link>
        </div>
      </div>
    );
  }

  const stepList = plan.steps;
  const currentStepIndex = stepList.findIndex((s) => s.id === step.id);
  const nextStep = currentStepIndex >= 0 && currentStepIndex < stepList.length - 1 ? stepList[currentStepIndex + 1] : null;
  const prevStep = currentStepIndex > 0 ? stepList[currentStepIndex - 1] : null;

  const nextStepPhaseIndex = nextStep
    ? phases.findIndex((p: any) => p.name === nextStep.phase_name)
    : -1;
  const isNextStepLocked =
    nextStepPhaseIndex > 0 && !passedCheckpointSet.has(nextStepPhaseIndex);

  const rawTopics = step.key_topics || [];
  const hasValidTopics =
    rawTopics.length > 0 &&
    !rawTopics.some((t: string) => t.toLowerCase().includes("core concept"));

  const displayTopics = hasValidTopics
    ? rawTopics
    : [
        `${step.title}: Core Architectural Foundations & Theory`,
        "Syntax Rules, Primitive/Reference Types & Memory Allocation",
        "Defensive Input Validation, Exceptions & Boundary Handling",
        "Production Best Practices & Clean Code Guidelines",
      ];

  const rawTasks = step.practice_tasks || [];
  const displayTasks =
    rawTasks.length > 0
      ? rawTasks
      : [
          `Write working code implementing ${step.title}`,
          "Test boundary conditions and edge cases defensively",
          "Review clean code structure, error handling, and comments",
        ];

  const activeTheoryQuestion =
    step.theory_question ||
    `Q: In ${step.title}, explain the architectural purpose of ${displayTopics[0]} and the key technical trade-offs involved in its implementation.`;

  const activeTheoryAnswer =
    step.theory_answer ||
    step.verification_check ||
    `Self-Check: Verify that you can explain ${step.title} clearly, describe how it interacts with related components, and identify common pitfalls.`;

  const activeCodingProblem =
    step.coding_problem ||
    `Problem: Write a clean, working program demonstrating ${step.title}. Handle edge cases, provide inline comments explaining key logic, and test with representative inputs.`;

  const topics = displayTopics;
  const tasks = displayTasks;

  return (
    <div className="max-w-5xl mx-auto pb-20 px-4 sm:px-6 space-y-6">
      {/* Top Breadcrumbs & Phase Navigator */}
      <div className="flex items-center justify-between gap-4">
        <Link
          href={`/plan/${planId}`}
          className="text-sm font-semibold text-slate-500 hover:text-indigo-600 transition inline-flex items-center gap-1.5"
        >
          &larr; Back to Learning Phases
        </Link>
        <div className="flex items-center gap-2">
          <span className="text-xs font-bold px-3 py-1 rounded-full bg-indigo-50 text-indigo-700 border border-indigo-200">
            Day Task {currentStepIndex + 1} of {stepList.length}
          </span>
          <span className="text-xs font-medium text-slate-400">
            {step.phase_name}
          </span>
        </div>
      </div>

      {/* Hero Task Banner */}
      <div className="bg-white rounded-3xl border border-slate-200 p-6 sm:p-8 shadow-sm">
        <div className="flex flex-col md:flex-row md:items-start justify-between gap-6">
          <div className="space-y-2 max-w-2xl">
            <div className="flex items-center gap-2 flex-wrap">
              <span className="px-2.5 py-0.5 rounded-full text-xs font-bold uppercase tracking-wider bg-indigo-100 text-indigo-800">
                {step.step_type}
              </span>
              <span className="text-xs text-slate-500 font-medium bg-slate-100 px-2.5 py-0.5 rounded-full">
                ⏱️ ~{step.estimated_hours} Hours
              </span>
              {step.is_done && (
                <span className="px-2.5 py-0.5 rounded-full text-xs font-bold bg-emerald-50 text-emerald-700 border border-emerald-200">
                  ✓ Completed
                </span>
              )}
            </div>
            <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight">
              {step.title}
            </h1>
            <p className="text-xs sm:text-sm text-slate-600 leading-relaxed">
              {step.description}
            </p>
          </div>

          <div className="shrink-0 flex sm:flex-col items-center sm:items-end justify-between gap-3">
            <button
              onClick={handleToggleStep}
              className={`px-5 py-2.5 rounded-xl text-xs font-bold transition flex items-center gap-2 border shadow-2xs ${
                step.is_done
                  ? "bg-emerald-50 text-emerald-800 border-emerald-300 hover:bg-emerald-100"
                  : "bg-indigo-600 hover:bg-indigo-700 text-white border-indigo-600"
              }`}
            >
              <span>{step.is_done ? "✓ Completed" : "Mark as Done"}</span>
            </button>
            {nextStep && (
              isNextStepLocked ? (
                <Link
                  href={`/plan/${planId}/checkpoint/${nextStepPhaseIndex}`}
                  className="text-xs text-amber-700 hover:text-amber-800 font-semibold flex items-center gap-1 bg-amber-50 px-2.5 py-1 rounded-lg border border-amber-200"
                >
                  <span>🔒 Pass Checkpoint {nextStepPhaseIndex} Exam &rarr;</span>
                </Link>
              ) : (
                <Link
                  href={`/plan/${planId}/day/${nextStep.id}`}
                  className="text-xs text-indigo-600 hover:text-indigo-800 font-semibold underline"
                >
                  Skip to Next Day &rarr;
                </Link>
              )
            )}
          </div>
        </div>

        {/* Tab Navigation Controls */}
        <div className="flex items-center gap-2 mt-8 pt-6 border-t border-slate-100 overflow-x-auto pb-1">
          <button
            onClick={() => setActiveTab("syllabus")}
            className={`px-4 py-2.5 rounded-xl text-xs font-bold transition flex items-center gap-2 shrink-0 border ${
              activeTab === "syllabus"
                ? "bg-indigo-600 text-white border-indigo-600 shadow-2xs"
                : "bg-slate-50 hover:bg-slate-100 text-slate-700 border-slate-200"
            }`}
          >
            <span>📚 1. What to Learn (Syllabus)</span>
            <span className={`text-[10px] px-1.5 py-0.5 rounded-full ${
              activeTab === "syllabus" ? "bg-white/20" : "bg-slate-200 text-slate-700"
            }`}>
              {displayTopics.length}
            </span>
          </button>

          <button
            onClick={() => setActiveTab("theory")}
            className={`px-4 py-2.5 rounded-xl text-xs font-bold transition flex items-center gap-2 shrink-0 border ${
              activeTab === "theory"
                ? "bg-amber-600 text-white border-amber-600 shadow-2xs"
                : "bg-amber-50 hover:bg-amber-100/70 text-amber-900 border-amber-200"
            }`}
          >
            <span>💡 2. Theory Drill</span>
            <span className={`text-[10px] px-1.5 py-0.5 rounded-full ${
              activeTab === "theory" ? "bg-white/20" : "bg-amber-200 text-amber-900"
            }`}>
              Q&amp;A
            </span>
          </button>

          <button
            onClick={() => setActiveTab("coding")}
            className={`px-4 py-2.5 rounded-xl text-xs font-bold transition flex items-center gap-2 shrink-0 border ${
              activeTab === "coding"
                ? "bg-slate-900 text-emerald-300 border-slate-900 shadow-2xs"
                : "bg-slate-900/90 hover:bg-slate-900 text-slate-200 border-slate-800"
            }`}
          >
            <span>💻 3. Coding Challenge</span>
            <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
          </button>

          {displayTasks.length > 0 && (
            <button
              onClick={() => setActiveTab("hints")}
              className={`px-4 py-2.5 rounded-xl text-xs font-bold transition flex items-center gap-2 shrink-0 border ${
                activeTab === "hints"
                  ? "bg-purple-600 text-white border-purple-600 shadow-2xs"
                  : "bg-purple-50 hover:bg-purple-100 text-purple-900 border-purple-200"
              }`}
            >
              <span>❓ 4. Guided Hint Ladder</span>
              <span className={`text-[10px] px-1.5 py-0.5 rounded-full ${
                activeTab === "hints" ? "bg-white/20" : "bg-purple-200 text-purple-900"
              }`}>
                {displayTasks.length}
              </span>
            </button>
          )}
        </div>
      </div>

      {/* ========================================================
          TAB 1: WHAT TO LEARN (SYLLABUS & CORE CONCEPTS)
          ======================================================== */}
      {activeTab === "syllabus" && (
        <div className="bg-white rounded-3xl border border-slate-200 p-6 sm:p-8 shadow-sm space-y-6 animate-in fade-in duration-200">
          <div>
            <span className="text-xs font-bold uppercase tracking-wider text-indigo-600">
              Curriculum Specification
            </span>
            <h2 className="text-xl font-bold text-slate-900 mt-1">
              What to Learn Today: Core Concepts
            </h2>
            <p className="text-xs text-slate-500 mt-0.5">
              Review and understand these specific topics before starting the daily drills.
            </p>
          </div>

          {/* Today's Learning Objective */}
          <div className="p-4 sm:p-5 rounded-2xl bg-indigo-50/70 border border-indigo-100 flex items-start gap-3.5">
            <span className="text-2xl shrink-0">🎯</span>
            <div className="text-xs leading-relaxed space-y-1">
              <strong className="block font-bold text-indigo-950 text-sm">
                Today&apos;s Learning Objective
              </strong>
              <p className="text-indigo-900/90 font-medium">
                Master the core constructs of <strong>{step.title}</strong> by thoroughly reviewing each topic below, testing your mental model in the Theory Drill, and submitting verified code in the Coding Challenge.
              </p>
            </div>
          </div>

          {displayTopics.length > 0 ? (
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3.5">
              {displayTopics.map((topic, idx) => (
                <div
                  key={idx}
                  className="p-4 rounded-2xl bg-slate-50 border border-slate-200 flex items-start gap-3 hover:border-indigo-300 hover:bg-white transition shadow-2xs group"
                >
                  <span className="w-6 h-6 rounded-lg bg-indigo-600 text-white font-bold text-xs flex items-center justify-center shrink-0 mt-0.5 group-hover:bg-indigo-700 transition">
                    {idx + 1}
                  </span>
                  <div>
                    <h3 className="font-bold text-slate-900 text-xs sm:text-sm">
                      {topic}
                    </h3>
                    <p className="text-[11px] text-slate-500 mt-0.5">
                      Understand core rules, memory/runtime implications, and best practices.
                    </p>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <p className="text-xs text-slate-400 italic">No specific sub-topics listed for this step.</p>
          )}

          {activeTheoryAnswer && (
            <div className="p-4 bg-emerald-50/80 border border-emerald-200 rounded-2xl flex items-start gap-3 text-xs text-emerald-950">
              <span className="text-xl">🏆</span>
              <div>
                <strong className="block font-bold mb-0.5 text-emerald-900">
                  Concept Mastery Benchmark:
                </strong>
                <p className="leading-relaxed text-slate-700">
                  {step.verification_check || activeTheoryAnswer}
                </p>
              </div>
            </div>
          )}

          <div className="pt-4 flex items-center justify-end">
            <button
              onClick={() => setActiveTab("theory")}
              className="px-5 py-2.5 rounded-xl bg-amber-600 hover:bg-amber-700 text-white text-xs font-bold transition shadow-2xs flex items-center gap-1.5"
            >
              <span>Next: Take Theory Drill &rarr;</span>
            </button>
          </div>
        </div>
      )}

      {/* ========================================================
          TAB 2: DAILY THEORY VERIFICATION DRILL
          ======================================================== */}
      {activeTab === "theory" && (
        <div className="bg-white rounded-3xl border border-slate-200 p-6 sm:p-8 shadow-sm space-y-6 animate-in fade-in duration-200">
          <div>
            <div className="flex items-center justify-between">
              <span className="text-xs font-bold uppercase tracking-wider text-amber-600">
                Daily Theory Verification Drill
              </span>
              <span className="text-[10px] font-bold px-2 py-0.5 rounded-full bg-amber-100 text-amber-900">
                Conceptual Check
              </span>
            </div>
            <h2 className="text-xl font-bold text-slate-900 mt-1">
              Test Your Architectural &amp; Conceptual Understanding
            </h2>
          </div>

          {activeTheoryQuestion ? (
            <div className="p-5 rounded-2xl bg-gradient-to-br from-amber-50 to-orange-50 border border-amber-200/90 space-y-4">
              <div className="space-y-1">
                <span className="text-[10px] font-bold uppercase tracking-wider text-amber-900">
                  Question for Today:
                </span>
                <p className="text-sm font-semibold text-slate-900 leading-relaxed">
                  {activeTheoryQuestion}
                </p>
              </div>

              {activeTheoryAnswer && (
                <div>
                  {!showTheoryAnswer ? (
                    <button
                      type="button"
                      onClick={() => setShowTheoryAnswer(true)}
                      className="px-4 py-2 rounded-xl bg-amber-200/80 hover:bg-amber-200 text-amber-950 font-bold text-xs transition shadow-2xs"
                    >
                      🔍 Reveal Verified Model Answer &amp; Key Takeaway
                    </button>
                  ) : (
                    <div className="p-4 bg-white/95 rounded-xl border border-amber-300 text-xs text-slate-800 space-y-2 animate-in fade-in">
                      <div className="flex items-center justify-between">
                        <span className="font-bold text-emerald-700 flex items-center gap-1">
                          <span>✓</span> Verified Explanation:
                        </span>
                        <button
                          type="button"
                          onClick={() => setShowTheoryAnswer(false)}
                          className="text-[10px] text-slate-400 hover:text-slate-600 underline"
                        >
                          Hide
                        </button>
                      </div>
                      <p className="leading-relaxed text-slate-700 font-medium">
                        {activeTheoryAnswer}
                      </p>
                    </div>
                  )}
                </div>
              )}

              {/* Theory Submission Form */}
              <form onSubmit={handleSubmitTheory} className="pt-4 border-t border-amber-200/80 space-y-3">
                <label className="block text-xs font-bold text-amber-950 uppercase tracking-wider">
                  Write Your Response or Key Summary:
                </label>
                <textarea
                  rows={3}
                  value={theorySubmission}
                  onChange={(e) => setTheorySubmission(e.target.value)}
                  placeholder="Summarize your conceptual takeaway or answer in your own words to verify your grasp..."
                  className="w-full text-xs p-3.5 rounded-xl border border-amber-300 bg-white focus:ring-2 focus:ring-amber-500 focus:outline-none text-slate-800"
                />
                <div className="flex items-center justify-between">
                  {theorySuccessMsg ? (
                    <span className="text-xs font-bold text-emerald-700 animate-in fade-in">
                      {theorySuccessMsg}
                    </span>
                  ) : (
                    <span className="text-[10px] text-amber-900">
                      Submitting auto-marks step done and updates your active streak 🔥
                    </span>
                  )}
                  <button
                    type="submit"
                    disabled={isSubmittingTheory || !theorySubmission.trim()}
                    className="px-4 py-2.5 rounded-xl bg-amber-600 hover:bg-amber-700 disabled:opacity-50 text-white text-xs font-bold transition shadow-2xs"
                  >
                    {isSubmittingTheory ? "Submitting..." : "Submit Theory Drill 🚀"}
                  </button>
                </div>
              </form>
            </div>
          ) : (
            <p className="text-xs text-slate-400 italic">No conceptual theory drill for this step.</p>
          )}

          <div className="pt-4 flex items-center justify-between">
            <button
              onClick={() => setActiveTab("syllabus")}
              className="text-xs font-semibold text-slate-500 hover:text-slate-800"
            >
              &larr; Back to Syllabus
            </button>
            <button
              onClick={() => setActiveTab("coding")}
              className="px-5 py-2.5 rounded-xl bg-slate-900 hover:bg-slate-800 text-emerald-300 text-xs font-bold transition shadow-2xs flex items-center gap-1.5"
            >
              <span>Next: Solve Coding Challenge &rarr;</span>
            </button>
          </div>
        </div>
      )}

      {/* ========================================================
          TAB 3: DAILY HANDS-ON CODING CHALLENGE
          ======================================================== */}
      {activeTab === "coding" && (
        <div className="bg-white rounded-3xl border border-slate-200 p-6 sm:p-8 shadow-sm space-y-6 animate-in fade-in duration-200">
          <div>
            <div className="flex items-center justify-between">
              <span className="text-xs font-bold uppercase tracking-wider text-emerald-600 font-mono">
                Day Hands-On Coding Problem
              </span>
              <span className="text-[10px] font-bold px-2 py-0.5 rounded-full bg-slate-900 text-emerald-300 font-mono">
                Code &amp; Debug
              </span>
            </div>
            <h2 className="text-xl font-bold text-slate-900 mt-1">
              Hands-On Problem Solving &amp; Implementation
            </h2>
          </div>

          {activeCodingProblem ? (
            <div className="rounded-2xl bg-slate-950 text-slate-100 p-5 sm:p-6 border border-slate-800 space-y-4">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <span className="w-2.5 h-2.5 rounded-full bg-emerald-400 animate-pulse" />
                  <span className="text-xs font-mono font-bold text-emerald-400 uppercase tracking-wider">
                    Problem Specification
                  </span>
                </div>
                <button
                  type="button"
                  onClick={() => {
                    navigator.clipboard.writeText(activeCodingProblem);
                    setCodeCopied(true);
                    setTimeout(() => setCodeCopied(false), 2000);
                  }}
                  className="px-3 py-1.5 text-xs font-mono font-medium rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 hover:text-white transition flex items-center gap-1.5"
                >
                  {codeCopied ? "✓ Copied" : "📋 Copy Task"}
                </button>
              </div>

              <div className="p-4 bg-slate-900 rounded-xl border border-slate-800 font-mono text-xs text-emerald-300 leading-relaxed whitespace-pre-wrap overflow-x-auto">
                {activeCodingProblem}
              </div>

              {/* Code Submission Form */}
              <form onSubmit={handleSubmitCoding} className="pt-4 border-t border-slate-800 space-y-3">
                <label className="block text-xs font-mono font-bold text-emerald-400 uppercase tracking-wider">
                  Submit Your Solution Code / Terminal Output / GitHub Link:
                </label>
                <textarea
                  rows={4}
                  value={codingSubmission}
                  onChange={(e) => setCodingSubmission(e.target.value)}
                  placeholder="// Paste your solution code, test output, or GitHub link here..."
                  className="w-full text-xs font-mono p-3.5 rounded-xl border border-slate-700 bg-slate-900 focus:ring-2 focus:ring-emerald-500 focus:outline-none text-emerald-200 placeholder-slate-500"
                />
                <div className="flex items-center justify-between">
                  {codingSuccessMsg ? (
                    <span className="text-xs font-mono font-bold text-emerald-400 animate-in fade-in">
                      {codingSuccessMsg}
                    </span>
                  ) : (
                    <span className="text-[10px] text-slate-400 font-mono">
                      Submitting records your daily activity and keeps your streak alive 🔥
                    </span>
                  )}
                  <button
                    type="submit"
                    disabled={isSubmittingCoding || !codingSubmission.trim()}
                    className="px-4 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-500 disabled:opacity-50 text-slate-950 font-mono font-bold text-xs transition shadow-2xs"
                  >
                    {isSubmittingCoding ? "Syncing..." : "Submit Code &amp; Complete Task ⚡"}
                  </button>
                </div>
              </form>
            </div>
          ) : (
            <p className="text-xs text-slate-400 italic">No specific coding challenge for this step.</p>
          )}

          <div className="pt-4 flex items-center justify-between">
            <button
              onClick={() => setActiveTab("theory")}
              className="text-xs font-semibold text-slate-500 hover:text-slate-800"
            >
              &larr; Back to Theory Drill
            </button>
            {tasks.length > 0 && (
              <button
                onClick={() => setActiveTab("hints")}
                className="px-5 py-2.5 rounded-xl bg-purple-600 hover:bg-purple-700 text-white text-xs font-bold transition shadow-2xs flex items-center gap-1.5"
              >
                <span>Need Hints? Open Hint Coach &rarr;</span>
              </button>
            )}
          </div>
        </div>
      )}

      {/* ========================================================
          TAB 4: GUIDED PRACTICE PROBLEMS & HINT LADDER COACH
          ======================================================== */}
      {activeTab === "hints" && tasks.length > 0 && (
        <div className="bg-white rounded-3xl border border-slate-200 p-6 sm:p-8 shadow-sm space-y-6 animate-in fade-in duration-200">
          <div>
            <span className="text-xs font-bold uppercase tracking-wider text-purple-600">
              Progressive Hint Ladder Coach
            </span>
            <h2 className="text-xl font-bold text-slate-900 mt-1">
              Guided Practice Exercises
            </h2>
            <p className="text-xs text-slate-500 mt-0.5">
              Unlock progressive hints (Guiding Question &rarr; Concept Nudge &rarr; Partial Hint &rarr; Approach Outline).
            </p>
          </div>

          <div className="space-y-4">
            {tasks.map((task, pIdx) => {
              const problemHints = hints.filter((h) => h.problem_index === pIdx);
              const highestLevel = problemHints.reduce((max, h) => Math.max(max, h.hint_level_used), 0);

              return (
                <div key={pIdx} className="p-5 rounded-2xl bg-purple-50/50 border border-purple-200 space-y-4">
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-bold text-purple-900">
                      Problem #{pIdx + 1}
                    </span>
                    <span className="text-[10px] font-semibold px-2 py-0.5 rounded-full bg-purple-100 text-purple-800">
                      Level {highestLevel} of 4 unlocked
                    </span>
                  </div>

                  <p className="text-xs font-medium text-slate-800 leading-relaxed">
                    {task}
                  </p>

                  {/* Unlocked Hints List */}
                  {problemHints.length > 0 && (
                    <div className="space-y-2 pt-2 border-t border-purple-200/80">
                      {problemHints.map((h, hIdx) => {
                        const meta = getLevelMeta(h.hint_level_used);
                        return (
                          <div key={hIdx} className="p-3 bg-white rounded-xl border border-purple-200 text-xs space-y-1">
                            <span className={`inline-block text-[10px] font-bold uppercase px-2 py-0.5 rounded border ${meta.badge}`}>
                              {meta.icon} {meta.title}
                            </span>
                            <p className="text-slate-700 leading-relaxed">
                              {h.hint_text}
                            </p>
                          </div>
                        );
                      })}
                    </div>
                  )}

                  {/* Request Next Hint Form */}
                  {highestLevel < 4 && (
                    <div className="pt-2">
                      <textarea
                        rows={2}
                        value={attemptText}
                        onChange={(e) => setAttemptText(e.target.value)}
                        placeholder="Explain what you have attempted so far to unlock the next progressive hint..."
                        className="w-full text-xs p-3 rounded-xl border border-purple-300 bg-white focus:ring-2 focus:ring-purple-500 focus:outline-none text-slate-800 mb-2"
                      />
                      <button
                        type="button"
                        disabled={attemptText.trim().length < 25 || isRequestingHint}
                        onClick={() => handleRequestHint(pIdx, task)}
                        className="px-4 py-2 rounded-xl bg-purple-600 hover:bg-purple-700 disabled:opacity-50 text-white text-xs font-bold transition shadow-2xs"
                      >
                        {isRequestingHint ? "Unlocking Hint..." : `Unlock Hint Level ${highestLevel + 1}`}
                      </button>
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        </div>
      )}

      {/* ========================================================
          BOTTOM STEP NAVIGATION BAR
          ======================================================== */}
      <div className="p-6 bg-white rounded-3xl border border-slate-200 shadow-sm flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        {prevStep ? (
          <Link
            href={`/plan/${planId}/day/${prevStep.id}`}
            className="px-4 py-2.5 rounded-xl border border-slate-200 text-slate-700 hover:bg-slate-50 text-xs font-semibold transition"
          >
            &larr; Previous Day ({prevStep.title.slice(0, 24)}...)
          </Link>
        ) : (
          <span className="text-xs text-slate-400">Day 1 of Curriculum</span>
        )}

        <div className="flex items-center gap-3">
          <Link
            href={`/plan/${planId}`}
            className="px-4 py-2.5 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-700 text-xs font-semibold transition"
          >
            View Phases
          </Link>
          {nextStep ? (
            <Link
              href={`/plan/${planId}/day/${nextStep.id}`}
              className="px-5 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-700 text-white text-xs font-bold transition shadow-2xs flex items-center gap-1.5"
            >
              <span>Next Day: {nextStep.title.slice(0, 20)}... &rarr;</span>
            </Link>
          ) : (
            <Link
              href={`/plan/${planId}/portfolio`}
              className="px-5 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-bold transition shadow-2xs"
            >
              🚀 View Portfolio &amp; Resume
            </Link>
          )}
        </div>
      </div>
    </div>
  );
}
