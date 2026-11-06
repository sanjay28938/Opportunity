"use client";

import { useEffect, useState, useRef, useCallback } from "react";
import { useParams, useRouter } from "next/navigation";
import Link from "next/link";
import { checkpointApi } from "@/lib/api";
import { isAuthenticated } from "@/lib/auth";
import {
  CheckpointExamResponse,
  CheckpointResultResponse,
  CheckpointQuestion,
} from "@/types";

export default function CheckpointExamPage() {
  const router = useRouter();
  const params = useParams();
  const planId = Number(params?.id);
  const checkpointIndex = Number(params?.index);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  // Exam state
  const [exam, setExam] = useState<CheckpointExamResponse | null>(null);
  const [currentQIndex, setCurrentQIndex] = useState(0);
  const [answers, setAnswers] = useState<Record<string, string>>({});
  const [result, setResult] = useState<CheckpointResultResponse | null>(null);

  // Timer state
  const [timeRemaining, setTimeRemaining] = useState<number>(15 * 60);
  const timerRef = useRef<NodeJS.Timeout | null>(null);

  // Supervised mode state
  const [sessionCode, setSessionCode] = useState<string>("");
  const [enteredCode, setEnteredCode] = useState<string>("");
  const [supervisedRequired, setSupervisedRequired] = useState<boolean>(false);
  const [supervisedError, setSupervisedError] = useState<string | null>(null);
  const [validatingCode, setValidatingCode] = useState<boolean>(false);

  // Load Exam
  const loadExam = useCallback(async (codeToUse?: string) => {
    if (!isAuthenticated()) {
      router.push("/login");
      return;
    }

    if (isNaN(planId) || isNaN(checkpointIndex)) {
      setError("Invalid plan ID or checkpoint index.");
      setLoading(false);
      return;
    }

    try {
      setLoading(true);
      setError(null);
      setResult(null);
      setAnswers({});
      setCurrentQIndex(0);

      const activeCode = codeToUse !== undefined ? codeToUse : sessionCode;
      const examData = await checkpointApi.getExam(planId, checkpointIndex, activeCode || undefined);
      setExam(examData);
      setTimeRemaining(examData.time_limit_minutes * 60);
      setSupervisedRequired(false);
      setSupervisedError(null);
      if (activeCode) {
        setSessionCode(activeCode);
      }
    } catch (err: any) {
      if (err.status === 401) {
        router.push("/login");
        return;
      }
      const msg = err.message || "";
      if (
        msg.toLowerCase().includes("supervised") ||
        msg.toLowerCase().includes("session code") ||
        err.status === 400
      ) {
        setSupervisedRequired(true);
        if (codeToUse) {
          setSupervisedError(msg || "Invalid session code. Please verify with your proctor.");
        }
      } else {
        setError(msg || "Failed to load checkpoint assessment questions.");
      }
    } finally {
      setLoading(false);
    }
  }, [planId, checkpointIndex, router, sessionCode]);

  useEffect(() => {
    loadExam();
  }, [loadExam]);

  // Timer countdown
  useEffect(() => {
    if (!exam || result || loading) return;

    timerRef.current = setInterval(() => {
      setTimeRemaining((prev) => {
        if (prev <= 1) {
          if (timerRef.current) clearInterval(timerRef.current);
          return 0;
        }
        return prev - 1;
      });
    }, 1000);

    return () => {
      if (timerRef.current) clearInterval(timerRef.current);
    };
  }, [exam, result, loading]);

  // Handle select answer
  const handleSelectOption = (questionId: string, optionValue: string) => {
    if (result || submitting) return;
    setAnswers((prev) => ({
      ...prev,
      [questionId]: optionValue,
    }));
  };

  // Submit exam
  const handleSubmit = async () => {
    if (!exam || submitting) return;

    const answeredCount = Object.keys(answers).length;
    const totalCount = exam.questions.length;

    if (answeredCount < totalCount) {
      const confirmed = window.confirm(
        `You have answered ${answeredCount} of ${totalCount} questions. Unanswered questions will be marked incorrect. Do you want to submit now?`
      );
      if (!confirmed) return;
    }

    try {
      setSubmitting(true);
      setError(null);
      const res = await checkpointApi.submitExam(planId, checkpointIndex, answers, sessionCode || undefined);
      setResult(res);
      if (timerRef.current) clearInterval(timerRef.current);
    } catch (err: any) {
      setError(err.message || "Failed to submit assessment. Please try again.");
    } finally {
      setSubmitting(false);
    }
  };

  const handleUnlockWithCode = async (code: string) => {
    setValidatingCode(true);
    setSupervisedError(null);
    try {
      await loadExam(code);
    } finally {
      setValidatingCode(false);
    }
  };

  const formatTimer = (seconds: number) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins.toString().padStart(2, "0")}:${secs.toString().padStart(2, "0")}`;
  };

  if (loading) {
    return (
      <div className="max-w-3xl mx-auto py-24 text-center">
        <div className="w-12 h-12 border-4 border-indigo-200 border-t-indigo-600 rounded-full animate-spin mx-auto mb-4" />
        <h2 className="text-lg font-bold text-slate-800">Preparing Checkpoint Assessment...</h2>
        <p className="text-sm text-slate-500 mt-1">
          Generating 10 targeted evaluation questions for Milestone #{checkpointIndex}...
        </p>
      </div>
    );
  }

  if (supervisedRequired && !exam) {
    return (
      <div className="max-w-md mx-auto my-16 bg-white p-8 rounded-2xl border border-slate-200 shadow-sm text-center">
        <div className="w-14 h-14 bg-amber-50 text-amber-600 rounded-2xl flex items-center justify-center mx-auto mb-4 text-2xl border border-amber-200 shadow-sm">
          🔒
        </div>
        <h2 className="text-xl font-bold text-slate-900 mb-2">Supervised Lab Session Active</h2>
        <p className="text-sm text-slate-600 mb-6 leading-relaxed">
          This milestone checkpoint is scheduled in <span className="font-semibold text-slate-900">Supervised Mode</span>. Please ask your College Lab Administrator or Proctor for today&apos;s session passcode to begin.
        </p>

        {supervisedError && (
          <div className="mb-4 p-3 rounded-lg bg-rose-50 border border-rose-200 text-xs font-medium text-rose-700">
            {supervisedError}
          </div>
        )}

        <form
          onSubmit={(e) => {
            e.preventDefault();
            if (!enteredCode.trim()) return;
            handleUnlockWithCode(enteredCode.trim());
          }}
          className="space-y-4"
        >
          <div>
            <label className="block text-xs font-semibold uppercase tracking-wider text-slate-500 mb-1.5 text-left">
              Session Passcode
            </label>
            <input
              type="text"
              value={enteredCode}
              onChange={(e) => setEnteredCode(e.target.value.toUpperCase())}
              placeholder="e.g. LAB-AB12CD"
              className="w-full text-center tracking-widest font-mono text-lg font-bold px-4 py-3 border border-slate-300 rounded-xl focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 outline-none uppercase"
              autoFocus
              required
            />
          </div>

          <div className="flex gap-3 pt-2">
            <Link
              href={`/plan/${planId}`}
              className="flex-1 px-4 py-2.5 rounded-xl border border-slate-300 text-slate-700 text-sm font-semibold hover:bg-slate-50 transition text-center"
            >
              Cancel
            </Link>
            <button
              type="submit"
              disabled={validatingCode || !enteredCode.trim()}
              className="flex-1 px-4 py-2.5 rounded-xl bg-indigo-600 text-white text-sm font-semibold hover:bg-indigo-700 transition disabled:opacity-50"
            >
              {validatingCode ? "Verifying..." : "Unlock Assessment"}
            </button>
          </div>
        </form>
      </div>
    );
  }

  if (error && !exam) {
    return (
      <div className="max-w-xl mx-auto my-12 bg-white p-8 rounded-2xl border border-slate-200 text-center shadow-sm">
        <div className="w-12 h-12 bg-rose-50 text-rose-600 rounded-full flex items-center justify-center mx-auto mb-4 text-xl">
          ⚠️
        </div>
        <h2 className="text-xl font-bold text-slate-900 mb-2">Assessment Unavailable</h2>
        <p className="text-sm text-slate-600 mb-6">{error}</p>
        <Link
          href={`/plan/${planId}`}
          className="px-5 py-2.5 rounded-lg bg-indigo-600 text-white font-medium hover:bg-indigo-700 transition-colors inline-block text-sm"
        >
          &larr; Back to Roadmap
        </Link>
      </div>
    );
  }

  if (!exam) return null;

  const currentQuestion: CheckpointQuestion | undefined = exam.questions[currentQIndex];
  const isSelected = (optText: string) => currentQuestion ? answers[currentQuestion.id] === optText : false;
  const answeredCount = Object.keys(answers).length;

  return (
    <div className="max-w-4xl mx-auto pb-20 px-4 sm:px-6">
      {/* Top Breadcrumb & Milestone Tag */}
      <div className="mb-6 flex items-center justify-between">
        <Link
          href={`/plan/${planId}`}
          className="text-sm font-medium text-slate-500 hover:text-indigo-600 transition-colors inline-flex items-center gap-1.5"
        >
          &larr; Back to Plan
        </Link>
        <span className="text-xs font-semibold px-2.5 py-1 rounded-full bg-indigo-50 text-indigo-700 border border-indigo-200">
          20-Day Milestone #{checkpointIndex} • Day {exam.day_number}
        </span>
      </div>

      {/* RESULT VIEW */}
      {result ? (
        <div className="space-y-6 animate-in fade-in duration-300">
          {/* Result Score Banner */}
          <div
            className={`p-6 sm:p-8 rounded-2xl border ${
              result.passed
                ? "bg-gradient-to-br from-emerald-50 via-teal-50 to-white border-emerald-300"
                : "bg-gradient-to-br from-amber-50 via-orange-50 to-white border-amber-300"
            } shadow-sm`}
          >
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-6">
              <div>
                <span
                  className={`inline-block px-3 py-1 rounded-full text-xs font-bold uppercase tracking-wider mb-2 border ${
                    result.passed
                      ? "bg-emerald-100 text-emerald-800 border-emerald-300"
                      : "bg-amber-100 text-amber-800 border-amber-300"
                  }`}
                >
                  {result.passed ? "✓ Milestone Benchmark Passed" : "⚠️ Benchmark Not Reached (< 60%)"}
                </span>
                <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight">
                  {result.phase_name}
                </h1>
                <p className="text-sm text-slate-600 mt-1 max-w-xl">
                  {result.passed
                    ? "Congratulations! You verified solid mastery of this phase's core curriculum concepts."
                    : "You scored below the 60% mastery threshold. Review the weak concepts below and retake the checkpoint when ready."}
                </p>
              </div>

              {/* Score Circular Metric */}
              <div className="shrink-0 text-center sm:text-right bg-white/80 p-5 rounded-2xl border border-slate-200/80 shadow-2xs">
                <span
                  className={`text-4xl font-black ${
                    result.passed ? "text-emerald-600" : "text-amber-600"
                  }`}
                >
                  {Math.round(result.percentage)}%
                </span>
                <span className="block text-xs font-semibold text-slate-500 mt-1">
                  {result.score} of {result.total_questions} Questions Correct
                </span>
              </div>
            </div>

            {/* Unlocked Milestone Badge */}
            {result.badge_unlocked && (
              <div className="mt-6 pt-5 border-t border-emerald-200/80 flex items-center gap-3">
                <div className="w-12 h-12 rounded-xl bg-emerald-100 text-emerald-700 flex items-center justify-center text-2xl shadow-inner shrink-0">
                  🏆
                </div>
                <div>
                  <span className="text-[10px] font-bold uppercase tracking-wider text-emerald-700">
                    Badge Unlocked &amp; Credited to Career Profile
                  </span>
                  <p className="text-sm font-bold text-emerald-950">
                    {result.badge_unlocked}
                  </p>
                </div>
              </div>
            )}
          </div>

          {/* Weak Concepts & Remediation Advice */}
          {result.weak_concepts && result.weak_concepts.length > 0 && (
            <div className="bg-white rounded-2xl border border-slate-200 p-6 sm:p-8 shadow-sm">
              <h2 className="text-lg font-bold text-slate-900 flex items-center gap-2 mb-2">
                <span>🎯</span> Targeted Concept Review List
              </h2>
              <p className="text-xs text-slate-500 mb-4">
                The questions you missed identified these specific concept gaps:
              </p>
              <div className="flex flex-wrap gap-2 mb-6">
                {result.weak_concepts.map((concept, idx) => (
                  <span
                    key={idx}
                    className="px-3 py-1 rounded-lg text-xs font-semibold bg-rose-50 text-rose-800 border border-rose-200"
                  >
                    • {concept}
                  </span>
                ))}
              </div>

              {/* Remediation Advice */}
              {result.remediation_advice && result.remediation_advice.length > 0 && (
                <div>
                  <h3 className="text-xs font-bold text-slate-700 uppercase tracking-wider mb-2">
                    Actionable Remediation Strategy
                  </h3>
                  <div className="space-y-2">
                    {result.remediation_advice.map((advice, idx) => (
                      <div
                        key={idx}
                        className="p-3 bg-slate-50 rounded-xl border border-slate-200 text-xs text-slate-700 flex items-start gap-2.5"
                      >
                        <span className="text-indigo-600 font-bold shrink-0">✓</span>
                        <span className="leading-relaxed">{advice}</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}

          {/* Actions Button Bar */}
          <div className="flex flex-wrap items-center justify-between gap-4 pt-4">
            <button
              onClick={() => loadExam()}
              className="px-5 py-2.5 rounded-xl border border-slate-300 bg-white hover:bg-slate-50 text-slate-800 font-semibold text-sm transition shadow-sm"
            >
              🔄 Retake Checkpoint Exam
            </button>

            <div className="flex items-center gap-3">
              <Link
                href={`/plan/${planId}/portfolio`}
                className="px-5 py-2.5 rounded-xl border border-indigo-300 bg-indigo-50 hover:bg-indigo-100 text-indigo-700 font-semibold text-sm transition"
              >
                🚀 View Portfolio &amp; Resume
              </Link>
              <Link
                href={`/plan/${planId}`}
                className="px-5 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-700 text-white font-semibold text-sm transition shadow-sm"
              >
                &larr; Return to Roadmap
              </Link>
            </div>
          </div>
        </div>
      ) : (
        /* ACTIVE EXAM RUNNER */
        <div className="space-y-6">
          {/* Header Card with Timer */}
          <div className="bg-white rounded-2xl border border-slate-200 p-6 shadow-sm flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div>
              <div className="flex items-center gap-2 mb-1">
                <span className="text-xs font-bold uppercase tracking-wider text-indigo-600">
                  Phase Assessment
                </span>
                <span className="text-slate-300">•</span>
                <span className="text-xs text-slate-500 font-medium">
                  {exam.total_questions} Questions
                </span>
              </div>
              <h1 className="text-xl sm:text-2xl font-bold text-slate-900">
                {exam.phase_name}
              </h1>
              {exam.target_concepts && exam.target_concepts.length > 0 && (
                <div className="flex flex-wrap gap-1.5 mt-2">
                  {exam.target_concepts.slice(0, 4).map((c, idx) => (
                    <span
                      key={idx}
                      className="text-[11px] font-medium bg-slate-100 text-slate-700 px-2 py-0.5 rounded"
                    >
                      {c}
                    </span>
                  ))}
                </div>
              )}
            </div>

            {/* Clock Widget */}
            <div className="shrink-0 flex items-center gap-3 bg-slate-50 px-4 py-2.5 rounded-xl border border-slate-200">
              <span className="text-xl">⏱️</span>
              <div>
                <span className="block text-[10px] font-bold uppercase tracking-wider text-slate-500">
                  Time Remaining
                </span>
                <span
                  className={`text-lg font-mono font-bold ${
                    timeRemaining < 180 ? "text-rose-600 animate-pulse" : "text-slate-800"
                  }`}
                >
                  {formatTimer(timeRemaining)}
                </span>
              </div>
            </div>
          </div>

          {/* Question Navigator Dots */}
          <div className="bg-white rounded-xl border border-slate-200 p-4 shadow-sm flex items-center justify-between gap-2 overflow-x-auto">
            <span className="text-xs font-semibold text-slate-500 shrink-0 mr-2">
              Questions:
            </span>
            <div className="flex items-center gap-2">
              {exam.questions.map((q, idx) => {
                const isAnswered = answers[q.id] !== undefined;
                const isCurrent = idx === currentQIndex;

                let btnClass = "bg-slate-100 text-slate-700 hover:bg-slate-200";
                if (isCurrent) {
                  btnClass = "bg-indigo-600 text-white ring-2 ring-indigo-400 font-bold";
                } else if (isAnswered) {
                  btnClass = "bg-emerald-500 text-white font-semibold";
                }

                return (
                  <button
                    key={idx}
                    type="button"
                    onClick={() => setCurrentQIndex(idx)}
                    className={`w-8 h-8 rounded-lg text-xs transition-all flex items-center justify-center shrink-0 ${btnClass}`}
                  >
                    {idx + 1}
                  </button>
                );
              })}
            </div>

            <span className="text-xs font-semibold text-slate-600 shrink-0 ml-2">
              {answeredCount}/{exam.total_questions} answered
            </span>
          </div>

          {/* Question Card */}
          {currentQuestion && (
            <div className="bg-white rounded-2xl border border-slate-200 p-6 sm:p-8 shadow-sm space-y-6">
              {/* Question Meta */}
              <div className="flex items-center justify-between border-b border-slate-100 pb-4">
                <span className="text-xs font-bold uppercase tracking-wider text-slate-400">
                  Question {currentQIndex + 1} of {exam.total_questions}
                </span>
                <div className="flex items-center gap-2">
                  <span className="text-xs font-semibold px-2.5 py-0.5 rounded-full bg-indigo-50 text-indigo-700 border border-indigo-200">
                    {currentQuestion.concept}
                  </span>
                  <span className="text-xs font-semibold px-2.5 py-0.5 rounded-full bg-slate-100 text-slate-600">
                    Multiple Choice
                  </span>
                </div>
              </div>

              {/* Question Text */}
              <h2 className="text-base sm:text-lg font-semibold text-slate-900 leading-relaxed">
                {currentQuestion.question_text}
              </h2>

              {/* Options List */}
              <div className="space-y-3">
                {currentQuestion.options.map((option, optIdx) => {
                  const selected = isSelected(option);
                  const optionLetters = ["A", "B", "C", "D"];

                  return (
                    <button
                      key={optIdx}
                      type="button"
                      onClick={() => handleSelectOption(currentQuestion.id, option)}
                      className={`w-full text-left p-4 rounded-xl border transition-all flex items-center gap-3.5 ${
                        selected
                          ? "bg-indigo-50/80 border-indigo-400 ring-2 ring-indigo-500/20 text-indigo-950 font-medium"
                          : "bg-white hover:bg-slate-50/80 border-slate-200 text-slate-800"
                      }`}
                    >
                      <span
                        className={`w-7 h-7 rounded-lg text-xs font-bold flex items-center justify-center shrink-0 border transition-colors ${
                          selected
                            ? "bg-indigo-600 text-white border-indigo-600"
                            : "bg-slate-100 text-slate-600 border-slate-200"
                        }`}
                      >
                        {optionLetters[optIdx] || optIdx + 1}
                      </span>
                      <span className="text-sm leading-relaxed flex-1">{option}</span>
                      {selected && (
                        <span className="text-indigo-600 font-bold text-sm shrink-0">
                          ✓
                        </span>
                      )}
                    </button>
                  );
                })}
              </div>

              {/* Bottom Nav Controls */}
              <div className="flex items-center justify-between pt-6 border-t border-slate-100">
                <button
                  type="button"
                  disabled={currentQIndex === 0}
                  onClick={() => setCurrentQIndex((prev) => Math.max(0, prev - 1))}
                  className="px-4 py-2 rounded-xl border border-slate-200 text-xs font-semibold text-slate-700 hover:bg-slate-50 disabled:opacity-40 disabled:cursor-not-allowed transition"
                >
                  &larr; Previous Question
                </button>

                {currentQIndex < exam.total_questions - 1 ? (
                  <button
                    type="button"
                    onClick={() =>
                      setCurrentQIndex((prev) =>
                        Math.min(exam.total_questions - 1, prev + 1)
                      )
                    }
                    className="px-5 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-700 text-white text-xs font-semibold transition shadow-sm"
                  >
                    Next Question &rarr;
                  </button>
                ) : (
                  <button
                    type="button"
                    disabled={submitting}
                    onClick={handleSubmit}
                    className="px-6 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-bold transition shadow-sm flex items-center gap-2"
                  >
                    {submitting ? (
                      <>
                        <div className="w-3.5 h-3.5 border-2 border-white border-t-transparent rounded-full animate-spin" />
                        <span>Evaluating...</span>
                      </>
                    ) : (
                      <>
                        <span>Submit Milestone Exam 🚀</span>
                      </>
                    )}
                  </button>
                )}
              </div>
            </div>
          )}

          {/* Quick Submit bar on bottom if user wants to submit early */}
          <div className="flex items-center justify-between p-4 bg-slate-50 rounded-xl border border-slate-200 text-xs text-slate-500">
            <span>
              Passing criterion: <strong>60%</strong> (6/10 questions correct) to earn milestone badge.
            </span>
            <button
              type="button"
              disabled={submitting}
              onClick={handleSubmit}
              className="text-xs font-bold text-indigo-600 hover:text-indigo-800 underline disabled:opacity-50"
            >
              Submit Exam Now
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
