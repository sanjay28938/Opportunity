"use client";

import { useEffect, useState } from "react";
import { PlanStepResponse, PracticeAttemptItem, RoadmapStep } from "@/types";
import { hintApi, activityApi } from "@/lib/api";
import {
  AlertTriangle,
  BookOpen,
  CheckCircle2,
  Code2,
  Copy,
  Flame,
  HelpCircle,
  Lightbulb,
  Map,
  Pin,
  Puzzle,
  Search,
  Send,
  Sparkles,
  Target,
  Zap,
} from "lucide-react";

interface StepItemProps {
  step: PlanStepResponse;
  roadmapStep?: RoadmapStep;
  keyTopics?: string[];
  practiceTasks?: string[];
  verificationCheck?: string | null;
  onToggle: (stepId: number) => void;
  disabled?: boolean;
}

const getLevelMeta = (level: number) => {
  switch (level) {
    case 1:
      return {
        title: "Guiding Question",
        badge: "bg-blue-50 text-blue-800 border-blue-200",
        cardBg: "bg-blue-50/40 border-blue-200/80",
        icon: <HelpCircle className="w-3.5 h-3.5 inline" />,
      };
    case 2:
      return {
        title: "Concept Nudge",
        badge: "bg-indigo-50 text-indigo-800 border-indigo-200",
        cardBg: "bg-indigo-50/40 border-indigo-200/80",
        icon: <Lightbulb className="w-3.5 h-3.5 inline" />,
      };
    case 3:
      return {
        title: "Partial Hint",
        badge: "bg-amber-50 text-amber-800 border-amber-200",
        cardBg: "bg-amber-50/40 border-amber-200/80",
        icon: <Puzzle className="w-3.5 h-3.5 inline" />,
      };
    case 4:
      return {
        title: "Approach Outline",
        badge: "bg-purple-50 text-purple-800 border-purple-200",
        cardBg: "bg-purple-50/40 border-purple-200/80",
        icon: <Map className="w-3.5 h-3.5 inline" />,
      };
    default:
      return {
        title: "Hint",
        badge: "bg-slate-50 text-slate-800 border-slate-200",
        cardBg: "bg-slate-50/40 border-slate-200",
        icon: <Lightbulb className="w-3.5 h-3.5 inline" />,
      };
  }
};

interface PracticeProblemCardProps {
  stepId: number;
  problemIndex: number;
  problemTask: string;
  existingHints: PracticeAttemptItem[];
  onHintUnlocked: (newHint: PracticeAttemptItem) => void;
}

function PracticeProblemCard({
  stepId,
  problemIndex,
  problemTask,
  existingHints,
  onHintUnlocked,
}: PracticeProblemCardProps) {
  const [copied, setCopied] = useState(false);
  const [attemptText, setAttemptText] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [isCoachOpen, setIsCoachOpen] = useState(false);

  const highestLevel = existingHints.reduce(
    (max, h) => Math.max(max, h.hint_level_used),
    0
  );
  const nextLevel = highestLevel + 1;
  const isComplete = highestLevel >= 4;

  const handleCopy = (e: React.MouseEvent) => {
    e.stopPropagation();
    navigator.clipboard.writeText(problemTask);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const handleRequestHint = async (e: React.FormEvent) => {
    e.preventDefault();
    if (attemptText.trim().length < 30 || isLoading) return;

    setIsLoading(true);
    setError(null);
    try {
      const res = await hintApi.requestHint(stepId, {
        problem_index: problemIndex,
        attempt_text: attemptText.trim(),
        level: nextLevel,
        problem_text: problemTask,
      });

      onHintUnlocked({
        id: res.id,
        plan_step_id: res.plan_step_id,
        problem_index: res.problem_index,
        attempt_text: attemptText.trim(),
        hint_level_used: res.hint_level_used,
        hint_text: res.hint_text,
        created_at: res.created_at,
      });

      setAttemptText("");
      setIsCoachOpen(false);
    } catch (err: any) {
      setError(err.message || "Failed to get hint. Please try again in a minute.");
    } finally {
      setIsLoading(false);
    }
  };

  const nextMeta = getLevelMeta(nextLevel);

  return (
    <div className="p-3.5 bg-white rounded-xl border border-slate-200 shadow-2xs hover:border-slate-300 transition">
      {/* Problem Header */}
      <div className="flex flex-wrap items-center justify-between gap-2 mb-2">
        <div className="flex items-center gap-2">
          <span className="text-[11px] font-bold uppercase tracking-wider text-indigo-700 bg-indigo-50 px-2 py-0.5 rounded border border-indigo-100">
            Problem {problemIndex + 1}
          </span>
          <span className="text-[11px] font-semibold px-2 py-0.5 rounded-full border bg-slate-50 border-slate-200 text-slate-600">
            Hints used: {existingHints.length}
          </span>
        </div>

        <button
          type="button"
          onClick={handleCopy}
          className="text-[11px] font-medium text-slate-600 hover:text-indigo-600 flex items-center gap-1 transition px-2 py-0.5 rounded hover:bg-slate-50"
        >
          {copied ? (
            <span className="text-emerald-600 font-semibold flex items-center gap-1">
              <CheckCircle2 className="w-3.5 h-3.5" />
              <span>Copied!</span>
            </span>
          ) : (
            <span className="flex items-center gap-1 text-slate-500 hover:text-slate-800">
              <svg className="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={2}
                  d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z"
                />
              </svg>
              Copy Problem
            </span>
          )}
        </button>
      </div>

      {/* Problem Statement */}
      <p className="text-xs text-slate-800 font-medium leading-relaxed bg-slate-50/80 p-2.5 rounded-lg border border-slate-100 mb-3">
        {problemTask}
      </p>

      {/* Unlocked Hints Ladder */}
      {existingHints.length > 0 && (
        <div className="space-y-2 mb-3">
          <div className="flex items-center gap-1.5 text-[11px] font-bold text-slate-700 uppercase tracking-wider">
            <span>🪜</span> Unlocked Hints ({existingHints.length}/4)
          </div>

          {existingHints
            .sort((a, b) => a.hint_level_used - b.hint_level_used)
            .map((h) => {
              const meta = getLevelMeta(h.hint_level_used);
              return (
                <div
                  key={h.id}
                  className={`p-3 rounded-lg border text-xs text-slate-800 ${meta.cardBg} transition-all duration-200`}
                >
                  <div className="flex items-center justify-between gap-2 mb-1.5">
                    <span
                      className={`text-[10px] font-bold uppercase tracking-wider px-2 py-0.5 rounded border ${meta.badge}`}
                    >
                      {meta.icon} Level {h.hint_level_used}: {meta.title}
                    </span>
                    <span className="text-[10px] text-slate-400 font-medium">
                      Unlocked
                    </span>
                  </div>
                  <p className="leading-relaxed text-slate-700">{h.hint_text}</p>
                </div>
              );
            })}
        </div>
      )}

      {/* Hint Ladder Coach Request Box */}
      {!isComplete ? (
        <div className="border border-indigo-100 rounded-lg p-3 bg-indigo-50/30">
          {!isCoachOpen ? (
            <button
              type="button"
              onClick={() => setIsCoachOpen(true)}
              className="w-full py-2 px-3 rounded-lg text-xs font-semibold text-indigo-700 hover:text-indigo-800 bg-white border border-indigo-200 hover:border-indigo-300 shadow-2xs flex items-center justify-center gap-1.5 transition"
            >
              <span>{nextMeta.icon}</span>
              <span>Need help? Get Level {nextLevel} Hint: {nextMeta.title}</span>
            </button>
          ) : (
            <form onSubmit={handleRequestHint} className="space-y-2.5">
              <div className="flex items-center justify-between">
                <label className="text-xs font-bold text-slate-900 flex items-center gap-1.5">
                  <span>{nextMeta.icon}</span>
                  <span>What have you tried so far?</span>
                </label>
                <button
                  type="button"
                  onClick={() => setIsCoachOpen(false)}
                  className="text-[11px] text-slate-400 hover:text-slate-600"
                >
                  Cancel
                </button>
              </div>

              <textarea
                value={attemptText}
                onChange={(e) => setAttemptText(e.target.value)}
                rows={3}
                placeholder="Explain what approach, code logic, or data structure you tried so far (minimum 30 characters)..."
                className="w-full text-xs p-2.5 rounded-lg border border-slate-300 focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 bg-white"
              />

              {/* Character Counter & Validation Feedback */}
              <div className="flex items-center justify-between text-[11px]">
                <span
                  className={`font-medium inline-flex items-center gap-1 ${
                    attemptText.trim().length >= 30
                      ? "text-emerald-600"
                      : "text-amber-600"
                  }`}
                >
                  {attemptText.trim().length >= 30 ? (
                    <>
                      <CheckCircle2 className="w-3.5 h-3.5" />
                      <span>{attemptText.trim().length}/30 characters - Ready to submit</span>
                    </>
                  ) : (
                    <span>{attemptText.trim().length}/30 characters (need {30 - attemptText.trim().length} more)</span>
                  )}
                </span>

                <span className="text-slate-400 text-[10px]">
                  Unlocks Level {nextLevel}: {nextMeta.title}
                </span>
              </div>

              {/* Error Alert */}
              {error && (
                <div className="p-2 bg-rose-50 border border-rose-200 text-rose-700 rounded-md text-[11px] leading-snug flex items-center gap-1.5">
                  <AlertTriangle className="w-3.5 h-3.5 shrink-0" />
                  <span>{error}</span>
                </div>
              )}

              {/* Submit Button */}
              <button
                type="submit"
                disabled={attemptText.trim().length < 30 || isLoading}
                className="w-full py-2 px-3 rounded-lg text-xs font-semibold text-white bg-indigo-600 hover:bg-indigo-700 disabled:bg-slate-300 disabled:cursor-not-allowed shadow-xs flex items-center justify-center gap-1.5 transition"
              >
                {isLoading ? (
                  <>
                    <div className="w-3.5 h-3.5 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                    <span>Asking Hint Coach...</span>
                  </>
                ) : (
                  <>
                    <span>Get a hint (Level {nextLevel})</span>
                  </>
                )}
              </button>
            </form>
          )}
        </div>
      ) : (
        <div className="p-2.5 bg-emerald-50/80 border border-emerald-200 rounded-lg text-center text-xs font-semibold text-emerald-800 flex items-center justify-center gap-1.5">
          <Sparkles className="w-3.5 h-3.5 text-emerald-600 shrink-0" />
          <span>All 4 hint levels unlocked for this problem! You have the complete strategy.</span>
        </div>
      )}
    </div>
  );
}

export default function StepItem({
  step,
  roadmapStep,
  keyTopics,
  practiceTasks,
  verificationCheck,
  onToggle,
  disabled = false,
}: StepItemProps) {
  const [isExpanded, setIsExpanded] = useState(false);
  const [hints, setHints] = useState<PracticeAttemptItem[]>([]);
  const [hasFetchedHints, setHasFetchedHints] = useState(false);
  const [showAnswer, setShowAnswer] = useState(false);
  const [codeCopied, setCodeCopied] = useState(false);

  const topics = keyTopics ?? roadmapStep?.key_topics ?? step.key_topics ?? [];
  const tasks = practiceTasks ?? roadmapStep?.practice_tasks ?? step.practice_tasks ?? [];
  const verification =
    verificationCheck ?? roadmapStep?.verification_check ?? step.verification_check;
  const theoryQuestion = roadmapStep?.theory_question ?? step.theory_question;
  const theoryAnswer = roadmapStep?.theory_answer ?? step.theory_answer;
  const codingProblem = roadmapStep?.coding_problem ?? step.coding_problem;

  const hasDetails =
    topics.length > 0 ||
    tasks.length > 0 ||
    !!verification ||
    !!theoryQuestion ||
    !!codingProblem;

  // Lazy-load existing hints when accordion is opened
  useEffect(() => {
    if (isExpanded && !hasFetchedHints) {
      hintApi
        .getStepHints(step.id)
        .then((data) => {
          setHints(data || []);
          setHasFetchedHints(true);
        })
        .catch(() => {
          // If step has no attempts yet or fails, default to empty array
          setHasFetchedHints(true);
        });
    }
  }, [isExpanded, hasFetchedHints, step.id]);

  const handleHintUnlocked = (newHint: PracticeAttemptItem) => {
    setHints((prev) => [...prev, newHint]);
  };

  // Daily Task Submission State
  const [theorySubmission, setTheorySubmission] = useState("");
  const [isSubmittingTheory, setIsSubmittingTheory] = useState(false);
  const [theorySuccessMsg, setTheorySuccessMsg] = useState<string | null>(null);
  const [theoryErrorMsg, setTheoryErrorMsg] = useState<string | null>(null);

  const [codingSubmission, setCodingSubmission] = useState("");
  const [isSubmittingCoding, setIsSubmittingCoding] = useState(false);
  const [codingSuccessMsg, setCodingSuccessMsg] = useState<string | null>(null);
  const [codingErrorMsg, setCodingErrorMsg] = useState<string | null>(null);

  const handleSubmitTheory = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!theorySubmission.trim() || isSubmittingTheory) return;

    try {
      setIsSubmittingTheory(true);
      setTheoryErrorMsg(null);
      const res = await activityApi.submitTask(step.id, {
        activity_type: "theory_drill",
        submission_content: theorySubmission.trim(),
      });
      setTheorySuccessMsg(`Task submitted (${res.current_streak}-Day Streak active)`);
      if (!step.is_done) {
        onToggle(step.id);
      }
    } catch (err: any) {
      setTheoryErrorMsg(err.message || "Failed to submit daily theory task.");
    } finally {
      setIsSubmittingTheory(false);
    }
  };

  const handleSubmitCoding = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!codingSubmission.trim() || isSubmittingCoding) return;

    try {
      setIsSubmittingCoding(true);
      setCodingErrorMsg(null);
      const res = await activityApi.submitTask(step.id, {
        activity_type: "coding_problem",
        submission_content: codingSubmission.trim(),
      });
      setCodingSuccessMsg(`Code submitted (${res.current_streak}-Day Streak active)`);
      if (!step.is_done) {
        onToggle(step.id);
      }
    } catch (err: any) {
      setCodingErrorMsg(err.message || "Failed to submit daily coding task.");
    } finally {
      setIsSubmittingCoding(false);
    }
  };

  const getTypeBadgeClass = (type: string) => {
    switch (type.toLowerCase()) {
      case "learn":
        return "bg-blue-50 text-blue-700 border-blue-200";
      case "practice":
        return "bg-amber-50 text-amber-700 border-amber-200";
      case "project":
        return "bg-purple-50 text-purple-700 border-purple-200";
      default:
        return "bg-slate-100 text-slate-700 border-slate-200";
    }
  };

  return (
    <div
      className={`p-4 rounded-xl border transition-all duration-200 ${
        step.is_done
          ? "bg-slate-50/80 border-slate-200 text-slate-500"
          : "bg-white border-slate-200 hover:border-slate-300 shadow-sm"
      }`}
    >
      <div className="flex items-start gap-3.5">
        {/* Interactive Checkbox */}
        <div className="pt-0.5 flex-shrink-0">
          <input
            id={`step-${step.id}`}
            type="checkbox"
            checked={step.is_done}
            disabled={disabled}
            onChange={() => onToggle(step.id)}
            className="w-5 h-5 rounded border-slate-300 text-indigo-600 focus:ring-indigo-500 focus:ring-offset-0 transition cursor-pointer disabled:cursor-not-allowed disabled:opacity-50"
          />
        </div>

        {/* Step Body */}
        <div className="flex-1 min-w-0">
          <div
            onClick={() => onToggle(step.id)}
            className="cursor-pointer select-none"
          >
            <div className="flex flex-wrap items-center gap-2 mb-1">
              <span
                className={`text-sm font-semibold transition-colors ${
                  step.is_done ? "line-through text-slate-400" : "text-slate-900"
                }`}
              >
                {step.title}
              </span>

              <span
                className={`text-[11px] font-semibold uppercase tracking-wider px-2 py-0.5 rounded-md border ${getTypeBadgeClass(
                  step.step_type
                )}`}
              >
                {step.step_type}
              </span>

              <span className="text-xs text-slate-500 font-medium bg-slate-100 px-2 py-0.5 rounded-md">
                ~{step.estimated_hours}h
              </span>
            </div>

            <p
              className={`text-xs leading-relaxed ${
                step.is_done ? "text-slate-400" : "text-slate-600"
              }`}
            >
              {step.description}
            </p>

            {step.completed_at && step.is_done && (
              <span className="inline-flex items-center gap-1 mt-2 text-[10px] text-emerald-600 font-medium">
                <CheckCircle2 className="w-3 h-3" />
                <span>
                  Completed on{" "}
                  {new Date(step.completed_at).toLocaleDateString("en-US", {
                    month: "short",
                    day: "numeric",
                  })}
                </span>
              </span>
            )}
          </div>

          {/* Expandable Syllabus & Practice Problems Trigger */}
          {hasDetails && (
            <div className="mt-3 pt-2.5 border-t border-slate-100 flex flex-wrap items-center justify-between gap-2">
              <button
                type="button"
                onClick={() => setIsExpanded(!isExpanded)}
                className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold transition-all border ${
                  isExpanded
                    ? "bg-indigo-50 border-indigo-300 text-indigo-800 shadow-sm"
                    : "bg-slate-50 hover:bg-indigo-50/50 border-slate-200 text-slate-700 hover:text-indigo-700"
                }`}
              >
                <BookOpen className="w-3.5 h-3.5" />
                <span>{isExpanded ? "Collapse Study Guide" : "View Syllabus, Tasks & Daily Drills"}</span>
                <span className="text-[10px] bg-indigo-100 text-indigo-700 px-1.5 py-0.5 rounded-full font-bold">
                  {theoryQuestion ? "Theory Drill • " : ""}
                  {codingProblem ? "Coding Task • " : ""}
                  {topics.length > 0 ? `${topics.length} topics` : ""}
                  {topics.length > 0 && tasks.length > 0 ? " • " : ""}
                  {tasks.length > 0 ? `${tasks.length} challenges` : ""}
                </span>
                <svg
                  className={`w-3.5 h-3.5 transition-transform duration-200 ${
                    isExpanded ? "rotate-180" : ""
                  }`}
                  fill="none"
                  stroke="currentColor"
                  viewBox="0 0 24 24"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M19 9l-7 7-7-7"
                  />
                </svg>
              </button>
            </div>
          )}

          {/* Expanded Content Accordion */}
          {hasDetails && isExpanded && (
            <div className="mt-3.5 space-y-4 pt-3 pb-1 px-3.5 bg-slate-50/70 border border-indigo-100/80 rounded-xl animate-in fade-in duration-200">
              {/* Daily Conceptual Question & Answer Drill */}
              {theoryQuestion && (
                <div className="p-3.5 rounded-xl bg-gradient-to-br from-amber-50/80 to-orange-50/60 border border-amber-200/90 shadow-2xs">
                  <div className="flex items-center justify-between gap-2 mb-2">
                    <div className="flex items-center gap-1.5 text-xs font-bold text-amber-950 uppercase tracking-wider">
                      <Lightbulb className="w-3.5 h-3.5 text-amber-700" />
                      <span>Day Conceptual Verification Drill</span>
                    </div>
                    <span className="text-[10px] font-semibold text-amber-800 bg-amber-100/90 px-2 py-0.5 rounded-full border border-amber-200">
                      Theory Question
                    </span>
                  </div>
                  <p className="text-xs font-semibold text-slate-900 leading-relaxed mb-3">
                    {theoryQuestion}
                  </p>
                  {theoryAnswer && (
                    <div>
                      {!showAnswer ? (
                        <button
                          type="button"
                          onClick={() => setShowAnswer(true)}
                          className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold text-amber-950 bg-amber-100/90 hover:bg-amber-200/90 border border-amber-300 transition-all shadow-2xs"
                        >
                          <Search className="w-3.5 h-3.5" />
                          <span>Reveal Verified Answer &amp; Conceptual Takeaway</span>
                        </button>
                      ) : (
                        <div className="p-3 bg-white/95 border border-amber-200 rounded-lg text-xs text-slate-800 space-y-1.5 animate-in fade-in duration-150">
                          <div className="flex items-center justify-between">
                            <span className="text-[11px] font-bold text-emerald-700 uppercase tracking-wider flex items-center gap-1">
                              <CheckCircle2 className="w-3.5 h-3.5" />
                              <span>Standard Model Answer:</span>
                            </span>
                            <button
                              type="button"
                              onClick={() => setShowAnswer(false)}
                              className="text-[10px] font-medium text-slate-400 hover:text-slate-600 underline"
                            >
                              Hide
                            </button>
                          </div>
                          <p className="leading-relaxed text-slate-700 font-medium">
                            {theoryAnswer}
                          </p>
                        </div>
                      )}
                    </div>
                  )}
                  {/* Task Submission Form */}
                  <form onSubmit={handleSubmitTheory} className="mt-3 pt-3 border-t border-amber-200/60">
                    <label className="block text-[11px] font-bold text-amber-950 uppercase tracking-wider mb-1.5">
                      Submit Your Response &amp; Verify Knowledge
                    </label>
                    <textarea
                      rows={2}
                      value={theorySubmission}
                      onChange={(e) => setTheorySubmission(e.target.value)}
                      placeholder="Summarize your conceptual takeaway or answer in your own words..."
                      className="w-full text-xs p-2.5 rounded-lg border border-amber-300 bg-white/95 focus:ring-2 focus:ring-amber-500 focus:outline-none text-slate-800 placeholder-slate-400"
                    />
                    <div className="flex items-center justify-between mt-2 gap-2">
                      {theorySuccessMsg ? (
                        <span className="text-xs font-bold text-emerald-700 animate-in fade-in inline-flex items-center gap-1">
                          <CheckCircle2 className="w-3.5 h-3.5 shrink-0" />
                          <span>{theorySuccessMsg}</span>
                        </span>
                      ) : (
                        <span className="text-[10px] text-amber-800 inline-flex items-center gap-1">
                          <Flame className="w-3 h-3 text-amber-600 shrink-0" />
                          <span>Auto-marks step complete and increments your daily streak</span>
                        </span>
                      )}
                      <button
                        type="submit"
                        disabled={isSubmittingTheory || !theorySubmission.trim()}
                        className="px-3 py-1.5 rounded-lg bg-amber-600 hover:bg-amber-700 disabled:opacity-50 text-white text-xs font-semibold transition shadow-2xs flex items-center gap-1.5"
                      >
                        <Send className="w-3.5 h-3.5" />
                        <span>{isSubmittingTheory ? "Submitting..." : "Submit Theory Drill"}</span>
                      </button>
                    </div>
                    {theoryErrorMsg && (
                      <div className="mt-2 p-2 bg-rose-50 border border-rose-200 text-rose-700 rounded-lg text-[11px] flex items-center gap-1.5">
                        <AlertTriangle className="w-3.5 h-3.5 shrink-0" />
                        <span>{theoryErrorMsg}</span>
                      </div>
                    )}
                  </form>
                </div>
              )}

              {/* Daily Hands-On Coding Problem */}
              {codingProblem && (
                <div className="p-3.5 rounded-xl bg-white text-slate-900 border border-slate-200 shadow-xs space-y-2.5">
                  <div className="flex items-center justify-between gap-2">
                    <div className="flex items-center gap-2">
                      <span className="w-2.5 h-2.5 rounded-full bg-emerald-600"></span>
                      <h4 className="text-xs font-bold tracking-wider uppercase text-emerald-700 font-mono">
                        Day Coding Problem &amp; Implementation Task
                      </h4>
                    </div>
                    <button
                      type="button"
                      onClick={() => {
                        navigator.clipboard.writeText(codingProblem);
                        setCodeCopied(true);
                        setTimeout(() => setCodeCopied(false), 2000);
                      }}
                      className="px-2.5 py-1 text-[11px] font-medium rounded-md bg-slate-100 hover:bg-slate-200 text-slate-700 border border-slate-200 transition flex items-center gap-1"
                    >
                      {codeCopied ? (
                        <span className="text-emerald-700 font-semibold inline-flex items-center gap-1">
                          <CheckCircle2 className="w-3 h-3" />
                          <span>Copied</span>
                        </span>
                      ) : (
                        <span className="inline-flex items-center gap-1">
                          <Copy className="w-3 h-3" />
                          <span>Copy Task</span>
                        </span>
                      )}
                    </button>
                  </div>
                  <div className="p-3 bg-slate-50 rounded-lg border border-slate-200 font-mono text-xs text-slate-800 leading-relaxed overflow-x-auto whitespace-pre-wrap">
                    {codingProblem}
                  </div>
                  <p className="text-[11px] text-slate-600 flex items-center gap-1.5">
                    <Zap className="w-3.5 h-3.5 text-amber-600 shrink-0" />
                    <span>Solve this in your local IDE or compiler using today&apos;s architectural concept to solidify your hands-on problem solving.</span>
                  </p>

                  {/* Coding Submission Form */}
                  <form onSubmit={handleSubmitCoding} className="mt-3 pt-3 border-t border-slate-200 space-y-2">
                    <label className="block text-[11px] font-bold text-indigo-700 uppercase tracking-wider font-mono">
                      Submit Solution Code or GitHub Gist Link
                    </label>
                    <textarea
                      rows={3}
                      value={codingSubmission}
                      onChange={(e) => setCodingSubmission(e.target.value)}
                      placeholder="// Paste your solution code, terminal test output, or GitHub link here..."
                      className="w-full text-xs font-mono p-2.5 rounded-lg border border-slate-300 bg-white focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-500 focus:outline-none text-slate-900 placeholder-slate-400"
                    />
                    <div className="flex items-center justify-between gap-2">
                      {codingSuccessMsg ? (
                        <span className="text-xs font-bold text-emerald-700 animate-in fade-in font-mono inline-flex items-center gap-1">
                          <CheckCircle2 className="w-3.5 h-3.5 shrink-0" />
                          <span>{codingSuccessMsg}</span>
                        </span>
                      ) : (
                        <span className="text-[10px] text-slate-600 font-mono inline-flex items-center gap-1">
                          <Flame className="w-3 h-3 text-amber-600 shrink-0" />
                          <span>Auto-completes day task and records streak</span>
                        </span>
                      )}
                      <button
                        type="submit"
                        disabled={isSubmittingCoding || !codingSubmission.trim()}
                        className="px-3.5 py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-700 disabled:opacity-50 text-white font-bold text-xs transition shadow-2xs font-mono flex items-center gap-1.5"
                      >
                        <Zap className="w-3.5 h-3.5" />
                        <span>{isSubmittingCoding ? "Syncing..." : "Submit Code & Complete Task"}</span>
                      </button>
                    </div>
                    {codingErrorMsg && (
                      <div className="mt-2 p-2 bg-rose-50 border border-rose-200 text-rose-700 rounded-lg text-[11px] flex items-center gap-1.5">
                        <AlertTriangle className="w-3.5 h-3.5 shrink-0" />
                        <span>{codingErrorMsg}</span>
                      </div>
                    )}
                  </form>
                </div>
              )}
              {/* 1. Topics / Syllabus to Prepare */}
              {topics.length > 0 && (
                <div>
                  <div className="flex items-center gap-2 mb-2">
                    <Pin className="w-3.5 h-3.5 text-indigo-600" />
                    <h4 className="text-xs font-bold text-slate-900 uppercase tracking-wider">
                      Syllabus & Core Concepts to Prepare
                    </h4>
                  </div>
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
                    {topics.map((topic, idx) => (
                      <div
                        key={idx}
                        className="flex items-start gap-2 p-2.5 rounded-lg bg-white border border-slate-200/80 text-xs text-slate-700 shadow-2xs hover:border-indigo-200 transition"
                      >
                        <span className="text-indigo-600 font-bold mt-0.5">•</span>
                        <span className="leading-snug">{topic}</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* 2. Practice Problems with Hint Ladder Coach */}
              {tasks.length > 0 && (
                <div>
                  <div className="flex items-center justify-between gap-2 mb-2">
                    <div className="flex items-center gap-2">
                      <Code2 className="w-3.5 h-3.5 text-indigo-600" />
                      <h4 className="text-xs font-bold text-slate-900 uppercase tracking-wider">
                        Practice Problems & Hint Ladder Coach
                      </h4>
                    </div>
                    <span className="text-[10px] text-slate-500 font-medium">
                      Unlock progressive hints (Levels 1-4)
                    </span>
                  </div>

                  <div className="space-y-3">
                    {tasks.map((task, idx) => (
                      <PracticeProblemCard
                        key={idx}
                        stepId={step.id}
                        problemIndex={idx}
                        problemTask={task}
                        existingHints={hints.filter((h) => h.problem_index === idx)}
                        onHintUnlocked={handleHintUnlocked}
                      />
                    ))}
                  </div>
                </div>
              )}

              {/* 3. Verification Criteria */}
              {verification && (
                <div className="p-3 bg-emerald-50/80 border border-emerald-200/80 rounded-lg flex items-start gap-2.5 text-xs text-emerald-950">
                  <Target className="w-4 h-4 text-emerald-700 mt-0.5 shrink-0" />
                  <div className="flex-1">
                    <strong className="block font-bold text-emerald-950 mb-0.5 text-xs">
                      Checkpoint Verification Criteria:
                    </strong>
                    <span className="text-slate-700 leading-relaxed">{verification}</span>
                  </div>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
