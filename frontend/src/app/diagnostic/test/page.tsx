"use client";

import { useEffect, useState, useRef, useCallback } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import {
  Clock,
  ShieldAlert,
  AlertCircle,
  CheckCircle2,
  ArrowRight,
  X,
  Compass,
} from "lucide-react";
import { diagnosticApi } from "@/lib/api";
import { isAuthenticated } from "@/lib/auth";
import { QuestionPublic, DiagnosticStartResponse } from "@/types";

export default function DiagnosticTestRunnerPage() {
  const router = useRouter();

  // Test session state
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [testId, setTestId] = useState<number | null>(null);
  const [domainName, setDomainName] = useState<string>("");
  const [currentQuestion, setCurrentQuestion] = useState<QuestionPublic | null>(null);
  const [currentIndex, setCurrentIndex] = useState<number>(1);
  const [totalQuestions, setTotalQuestions] = useState<number>(30);
  const [selectedOption, setSelectedOption] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  // Timer state
  const [timeRemaining, setTimeRemaining] = useState<number>(30 * 60);
  const [timeLimitMinutes, setTimeLimitMinutes] = useState<number>(30);
  const questionStartTimeRef = useRef<number>(Date.now());
  const timerIntervalRef = useRef<NodeJS.Timeout | null>(null);

  // Anti-cheat tab switch monitoring
  const [tabSwitches, setTabSwitches] = useState<number>(0);
  const [showTabWarning, setShowTabWarning] = useState<boolean>(false);

  // Initialize or resume test
  const initializeTest = useCallback(async () => {
    if (!isAuthenticated()) {
      router.push("/login");
      return;
    }

    try {
      setLoading(true);
      setError(null);

      // Check if there is an active or completed session first
      const current = await diagnosticApi.getCurrent();
      if (current.active && current.test_id && current.question) {
        setTestId(current.test_id);
        setDomainName(current.domain_name || "Domain Assessment");
        setCurrentQuestion(current.question);
        setCurrentIndex(current.current_question_index || 1);
        setTotalQuestions(current.total_questions || 30);
        setTimeLimitMinutes(current.time_limit_minutes || 30);
        setTimeRemaining(current.time_remaining_seconds || 30 * 60);
        questionStartTimeRef.current = Date.now();
        setLoading(false);
        return;
      }

      if (current.completed && current.test_id) {
        router.push(`/diagnostic/result/${current.test_id}`);
        return;
      }

      // Start new test
      const startRes: DiagnosticStartResponse = await diagnosticApi.start();
      setTestId(startRes.test_id);
      setDomainName(startRes.domain_name);
      setCurrentQuestion(startRes.question);
      setCurrentIndex(startRes.current_question_index);
      setTotalQuestions(startRes.total_questions);
      setTimeLimitMinutes(startRes.time_limit_minutes);
      setTimeRemaining(startRes.time_remaining_seconds);
      questionStartTimeRef.current = Date.now();
    } catch (err: any) {
      console.error("Failed to start diagnostic test:", err);
      const msg = err.message || "Failed to initialize test session.";
      setError(msg);
    } finally {
      setLoading(false);
    }
  }, [router]);

  useEffect(() => {
    initializeTest();
  }, [initializeTest]);

  // Anti-cheat tab switch listener
  useEffect(() => {
    if (!testId) return;

    const handleVisibilityChange = async () => {
      if (document.hidden) {
        setTabSwitches((prev) => prev + 1);
        setShowTabWarning(true);
        try {
          await diagnosticApi.recordTabSwitch(testId, 1);
        } catch (e) {
          console.error("Failed to record tab switch event", e);
        }
      }
    };

    document.addEventListener("visibilitychange", handleVisibilityChange);
    return () => {
      document.removeEventListener("visibilitychange", handleVisibilityChange);
    };
  }, [testId]);

  // Countdown timer
  useEffect(() => {
    if (!testId || loading || !currentQuestion) return;

    timerIntervalRef.current = setInterval(() => {
      setTimeRemaining((prev) => {
        if (prev <= 1) {
          if (timerIntervalRef.current) clearInterval(timerIntervalRef.current);
          handleTimeExpired();
          return 0;
        }
        return prev - 1;
      });
    }, 1000);

    return () => {
      if (timerIntervalRef.current) clearInterval(timerIntervalRef.current);
    };
  }, [testId, loading, currentQuestion]);

  // Handle timer expiration
  const handleTimeExpired = async () => {
    if (!testId || !currentQuestion) return;
    try {
      const timeSpent = Math.round((Date.now() - questionStartTimeRef.current) / 1000);
      const res = await diagnosticApi.submitAnswer(testId, {
        question_id: currentQuestion.id,
        selected_answer: selectedOption,
        time_spent_seconds: timeSpent,
      });
      router.push(`/diagnostic/result/${testId}`);
    } catch (e) {
      router.push(`/diagnostic/result/${testId}`);
    }
  };

  // Submit answer and move forward
  const handleSubmitAnswer = async () => {
    if (!testId || !currentQuestion || submitting) return;

    try {
      setSubmitting(true);
      const timeSpent = Math.round((Date.now() - questionStartTimeRef.current) / 1000);

      const res = await diagnosticApi.submitAnswer(testId, {
        question_id: currentQuestion.id,
        selected_answer: selectedOption,
        time_spent_seconds: timeSpent,
      });

      if (res.completed) {
        router.push(`/diagnostic/result/${testId}`);
        return;
      }

      // Next question
      if (res.question && res.next_question_index) {
        setCurrentQuestion(res.question);
        setCurrentIndex(res.next_question_index);
        setSelectedOption(null);
        setTimeRemaining(res.time_remaining_seconds);
        questionStartTimeRef.current = Date.now();
      }
    } catch (err: any) {
      console.error("Failed to submit question answer:", err);
      alert(err.message || "Failed to submit answer. Please try again.");
    } finally {
      setSubmitting(false);
    }
  };

  // Format time mm:ss
  const formatTime = (seconds: number) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins.toString().padStart(2, "0")}:${secs.toString().padStart(2, "0")}`;
  };

  const getPatternBadge = (pattern: string) => {
    switch (pattern) {
      case "concept_mcq":
        return <span className="px-2.5 py-0.5 rounded-full bg-blue-50 text-blue-700 text-xs font-semibold border border-blue-200">Concept MCQ</span>;
      case "output_prediction":
        return <span className="px-2.5 py-0.5 rounded-full bg-purple-50 text-purple-700 text-xs font-semibold border border-purple-200">Output Prediction</span>;
      case "spot_the_error":
        return <span className="px-2.5 py-0.5 rounded-full bg-rose-50 text-rose-700 text-xs font-semibold border border-rose-200">Spot the Error</span>;
      case "complete_the_code":
        return <span className="px-2.5 py-0.5 rounded-full bg-amber-50 text-amber-700 text-xs font-semibold border border-amber-200">Complete Code</span>;
      default:
        return <span className="px-2.5 py-0.5 rounded-full bg-slate-100 text-slate-700 text-xs font-semibold">{pattern}</span>;
    }
  };

  const getDifficultyBadge = (difficulty: string) => {
    switch (difficulty.toLowerCase()) {
      case "basic":
        return <span className="px-2.5 py-0.5 rounded-full bg-emerald-50 text-emerald-700 text-xs font-semibold border border-emerald-200">Basic</span>;
      case "intermediate":
        return <span className="px-2.5 py-0.5 rounded-full bg-sky-50 text-sky-700 text-xs font-semibold border border-sky-200">Intermediate</span>;
      case "advanced":
        return <span className="px-2.5 py-0.5 rounded-full bg-violet-50 text-violet-700 text-xs font-semibold border border-violet-200">Advanced</span>;
      default:
        return null;
    }
  };

  // Loading state
  if (loading) {
    return (
      <div className="min-h-[70vh] flex items-center justify-center text-slate-500">
        <div className="text-center">
          <div className="w-12 h-12 border-4 border-indigo-600 border-t-transparent rounded-full animate-spin mx-auto mb-4"></div>
          <p className="text-sm font-semibold text-slate-700">Loading diagnostic assessment...</p>
          <p className="text-xs text-slate-400 mt-1">Calibrating question set & deterministic seeds</p>
        </div>
      </div>
    );
  }

  // Refusal or Error state
  if (error) {
    return (
      <div className="max-w-2xl mx-auto py-12 px-4">
        <div className="bg-white rounded-2xl border border-rose-200 p-8 shadow-xs text-center">
          <div className="w-12 h-12 bg-rose-50 border border-rose-200 text-rose-600 rounded-2xl flex items-center justify-center text-xl mx-auto mb-4">
            <AlertCircle className="w-6 h-6" />
          </div>
          <h2 className="text-xl font-bold text-slate-900 mb-2">Diagnostic Test Unavailable</h2>
          <p className="text-sm text-slate-600 mb-6 leading-relaxed">{error}</p>
          <div className="flex flex-col sm:flex-row items-center justify-center gap-3">
            <Link
              href="/dashboard"
              className="px-5 py-2.5 bg-indigo-600 text-white rounded-xl text-sm font-semibold hover:bg-indigo-700 transition-colors shadow-xs"
            >
              Go to Dashboard
            </Link>
            <Link
              href="/onboarding"
              className="px-5 py-2.5 bg-slate-100 text-slate-700 rounded-xl text-sm font-semibold hover:bg-slate-200 transition-colors border border-slate-200"
            >
              Review Profile Track
            </Link>
          </div>
        </div>
      </div>
    );
  }

  const progressPercent = Math.round((currentIndex / totalQuestions) * 100);
  const isTimeCritical = timeRemaining < 300; // < 5 mins

  return (
    <div className="max-w-3xl mx-auto py-6 px-4">
      {/* Anti-cheat tab warning toast */}
      {showTabWarning && (
        <div className="mb-4 bg-amber-50 border border-amber-200/90 rounded-xl p-3.5 flex items-center justify-between text-amber-900 text-xs shadow-2xs">
          <div className="flex items-center gap-2.5">
            <ShieldAlert className="w-4 h-4 text-amber-600 shrink-0" />
            <span>
              <strong className="font-semibold text-amber-950">Integrity Notice:</strong> Window/tab switches are recorded ({tabSwitches} detected). Stay focused on this window.
            </span>
          </div>
          <button
            type="button"
            onClick={() => setShowTabWarning(false)}
            className="text-amber-700 hover:text-amber-950 p-1 rounded-md hover:bg-amber-100/60 transition-colors"
            title="Dismiss notice"
          >
            <X className="w-3.5 h-3.5" />
          </button>
        </div>
      )}

      {/* Assessment Header Bar */}
      <div className="bg-white rounded-2xl border border-slate-200/80 shadow-xs p-4 sm:p-5 mb-6">
        <div className="flex flex-wrap items-center justify-between gap-4 mb-3">
          <div>
            <div className="inline-flex items-center gap-1.5 text-xs font-semibold text-indigo-700 bg-indigo-50/80 px-2.5 py-0.5 rounded-full border border-indigo-200/70 mb-1.5">
              <Compass className="w-3 h-3 text-indigo-600 shrink-0" />
              <span>Diagnostic Benchmark &bull; {domainName}</span>
            </div>
            <div className="flex items-center gap-2.5">
              <h1 className="text-lg font-bold text-slate-900">
                Question {currentIndex} of {totalQuestions}
              </h1>
              <span className="text-xs font-medium px-2 py-0.5 rounded-md bg-slate-100 text-slate-600 border border-slate-200/60">
                {progressPercent}%
              </span>
            </div>
          </div>

          {/* Timer Display */}
          <div
            className={`flex items-center gap-2 px-3.5 py-1.5 rounded-xl border font-mono font-bold text-sm shadow-2xs transition-colors ${
              isTimeCritical
                ? "bg-rose-50 text-rose-700 border-rose-200 animate-pulse"
                : "bg-slate-50 text-slate-700 border-slate-200"
            }`}
          >
            <Clock className={`w-4 h-4 ${isTimeCritical ? "text-rose-600" : "text-slate-500"}`} />
            <span>{formatTime(timeRemaining)}</span>
          </div>
        </div>

        {/* Progress Bar */}
        <div className="w-full bg-slate-100 rounded-full h-2 overflow-hidden">
          <div
            className="bg-indigo-600 h-2 rounded-full transition-all duration-300 ease-out"
            style={{ width: `${progressPercent}%` }}
          ></div>
        </div>
      </div>

      {/* Question Card */}
      {currentQuestion && (
        <div className="bg-white rounded-2xl border border-slate-200/80 shadow-xs p-6 sm:p-8 mb-6">
          {/* Metadata Badges */}
          <div className="flex items-center gap-2 mb-4">
            {getDifficultyBadge(currentQuestion.difficulty)}
            {getPatternBadge(currentQuestion.pattern)}
          </div>

          {/* Question Text */}
          <div className="text-slate-900 text-base sm:text-lg font-semibold leading-relaxed mb-6 whitespace-pre-wrap font-sans">
            {currentQuestion.question_text}
          </div>

          {/* Options List */}
          <div className="space-y-3 mb-8">
            {currentQuestion.options.map((opt, idx) => {
              const optionLetter = String.fromCharCode(65 + idx); // A, B, C, D
              const isSelected = selectedOption === opt;

              return (
                <button
                  key={idx}
                  type="button"
                  onClick={() => setSelectedOption(opt)}
                  className={`w-full p-4 rounded-xl border text-left transition-all flex items-start gap-3.5 group cursor-pointer ${
                    isSelected
                      ? "border-indigo-600 bg-indigo-50/40 shadow-xs ring-1 ring-indigo-600/30 text-indigo-950 font-medium"
                      : "border-slate-200 bg-white hover:border-slate-300 hover:bg-slate-50/70 text-slate-800"
                  }`}
                >
                  <span
                    className={`w-7 h-7 rounded-lg flex items-center justify-center text-xs font-bold shrink-0 transition-colors ${
                      isSelected
                        ? "bg-indigo-600 text-white shadow-2xs"
                        : "bg-slate-100 text-slate-600 group-hover:bg-slate-200"
                    }`}
                  >
                    {optionLetter}
                  </span>
                  <span className="flex-1 text-sm leading-relaxed pt-0.5">
                    {opt}
                  </span>
                  <div
                    className={`w-5 h-5 rounded-full border flex items-center justify-center shrink-0 mt-0.5 transition-all ${
                      isSelected
                        ? "border-indigo-600 bg-indigo-600 text-white shadow-2xs"
                        : "border-slate-300 bg-white group-hover:border-slate-400"
                    }`}
                  >
                    {isSelected && <CheckCircle2 className="w-3.5 h-3.5" />}
                  </div>
                </button>
              );
            })}
          </div>

          {/* Forward Action Footer */}
          <div className="pt-4 border-t border-slate-100 flex flex-col sm:flex-row items-center justify-between gap-3">
            <span className="text-xs text-slate-400">
              * Questions cannot be revised once submitted
            </span>

            <button
              type="button"
              onClick={handleSubmitAnswer}
              disabled={submitting}
              className={`w-full sm:w-auto px-6 py-2.5 rounded-xl font-semibold text-sm transition-all shadow-xs flex items-center justify-center gap-2 ${
                submitting
                  ? "bg-indigo-400 text-white cursor-not-allowed"
                  : selectedOption
                  ? "bg-indigo-600 hover:bg-indigo-700 text-white shadow-indigo-100/50"
                  : "bg-slate-100 hover:bg-slate-200 text-slate-700 border border-slate-200"
              }`}
            >
              {submitting ? (
                <>
                  <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                  <span>Saving...</span>
                </>
              ) : selectedOption ? (
                <>
                  <span>Submit & Next</span>
                  <ArrowRight className="w-4 h-4" />
                </>
              ) : (
                <>
                  <span>Skip Question</span>
                  <ArrowRight className="w-4 h-4 text-slate-400" />
                </>
              )}
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
