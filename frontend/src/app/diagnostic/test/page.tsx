"use client";
import { useEffect, useState, useRef, useCallback, Suspense } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import Link from "next/link";
import {
  Clock,
  ShieldAlert,
  AlertCircle,
  CheckCircle2,
  ArrowRight,
  X,
  Compass,
  Sparkles,
} from "lucide-react";
import { diagnosticApi } from "@/lib/api";
import { isAuthenticated } from "@/lib/auth";
import { QuestionPublic, DiagnosticStartResponse } from "@/types";
import { Card } from "@/components/ui/Card";
import { AlertBanner } from "@/components/ui/AlertBanner";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";

function DiagnosticTestContent() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const isAdaptiveModeParam = searchParams.get("mode") === "adaptive";

  // Test session state
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [submissionError, setSubmissionError] = useState<string | null>(null);
  const [testId, setTestId] = useState<number | null>(null);
  const [domainName, setDomainName] = useState<string>("");
  const [currentQuestion, setCurrentQuestion] = useState<QuestionPublic | null>(null);
  const [currentIndex, setCurrentIndex] = useState<number>(1);
  const [totalQuestions, setTotalQuestions] = useState<number>(30);
  const [selectedOption, setSelectedOption] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const [isAdaptive, setIsAdaptive] = useState(false);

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
        setIsAdaptive(Boolean(current.is_adaptive || isAdaptiveModeParam));
        questionStartTimeRef.current = Date.now();
        setLoading(false);
        return;
      }

      if (current.completed && current.test_id) {
        router.push(`/diagnostic/result/${current.test_id}`);
        return;
      }

      // Start new test
      if (isAdaptiveModeParam) {
        const adaptRes = await diagnosticApi.startBeginnerCheck();
        setTestId(adaptRes.test_id);
        setDomainName(adaptRes.domain_name);
        setCurrentQuestion(adaptRes.question);
        setCurrentIndex(adaptRes.current_question_index);
        setTotalQuestions(adaptRes.total_questions);
        setTimeLimitMinutes(adaptRes.time_limit_minutes);
        setTimeRemaining(adaptRes.time_remaining_seconds);
        setIsAdaptive(true);
        questionStartTimeRef.current = Date.now();
      } else {
        const startRes: DiagnosticStartResponse = await diagnosticApi.start();
        setTestId(startRes.test_id);
        setDomainName(startRes.domain_name);
        setCurrentQuestion(startRes.question);
        setCurrentIndex(startRes.current_question_index);
        setTotalQuestions(startRes.total_questions);
        setTimeLimitMinutes(startRes.time_limit_minutes);
        setTimeRemaining(startRes.time_remaining_seconds);
        setIsAdaptive(false);
        questionStartTimeRef.current = Date.now();
      }
    } catch (err: any) {
      // Error surfaced via UI state; not console-logged (M-SEC-15/P-SEC-21).
      const msg = err.message || "Failed to initialize test session.";
      setError(msg);
    } finally {
      setLoading(false);
    }
  }, [router, isAdaptiveModeParam]);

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
          // Error surfaced via UI state; not console-logged (M-SEC-15/P-SEC-21).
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
      if (isAdaptive) {
        await diagnosticApi.submitAdaptiveAnswer({
          test_id: testId,
          question_id: currentQuestion.id,
          selected_answer: null,
          is_skipped: true,
          time_spent_seconds: timeSpent,
        });
      } else {
        await diagnosticApi.submitAnswer(testId, {
          question_id: currentQuestion.id,
          selected_answer: selectedOption || "__SKIPPED__",
          time_spent_seconds: timeSpent,
        });
      }
      router.push(`/diagnostic/result/${testId}`);
    } catch (e) {
      router.push(`/diagnostic/result/${testId}`);
    }
  };

  // Submit answer or skip and move forward
  const handleAnswerOrSkip = async (skip: boolean) => {
    if (!testId || !currentQuestion || submitting) return;

    try {
      setSubmitting(true);
      setSubmissionError(null);
      const timeSpent = Math.round((Date.now() - questionStartTimeRef.current) / 1000);

      let res: any;
      if (isAdaptive) {
        res = await diagnosticApi.submitAdaptiveAnswer({
          test_id: testId,
          question_id: currentQuestion.id,
          selected_answer: skip ? null : selectedOption,
          is_skipped: skip,
          time_spent_seconds: timeSpent,
        });
      } else {
        res = await diagnosticApi.submitAnswer(testId, {
          question_id: currentQuestion.id,
          selected_answer: skip ? "__SKIPPED__" : selectedOption,
          time_spent_seconds: timeSpent,
        });
      }

      if (res.completed) {
        router.push(`/diagnostic/result/${testId}`);
        return;
      }

      // Next question
      if (res.question && res.next_question_index) {
        setCurrentQuestion(res.question);
        setCurrentIndex(res.next_question_index);
        setSelectedOption(null);
        setSubmissionError(null);
        setTimeRemaining(res.time_remaining_seconds);
        questionStartTimeRef.current = Date.now();
      }
    } catch (err: any) {
      // Error surfaced via UI state; not console-logged (M-SEC-15/P-SEC-21).
      setSubmissionError(err.message || "Failed to submit answer. Please try again.");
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
        return <Badge variant="brand" size="sm">Concept MCQ</Badge>;
      case "output_prediction":
        return <Badge variant="curriculum" size="sm">Output Prediction</Badge>;
      case "spot_the_error":
        return <Badge variant="danger" size="sm">Spot the Error</Badge>;
      case "complete_the_code":
        return <Badge variant="warning" size="sm">Complete Code</Badge>;
      default:
        return <Badge variant="neutral" size="sm">{pattern}</Badge>;
    }
  };

  const getDifficultyBadge = (difficulty: string) => {
    switch (difficulty.toLowerCase()) {
      case "basic":
        return <Badge variant="success" size="sm">Basic</Badge>;
      case "intermediate":
        return <Badge variant="curriculum" size="sm">Intermediate</Badge>;
      case "advanced":
        return <Badge variant="brand" size="sm">Advanced</Badge>;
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
        <Card padding="none" className="p-8 text-center border-rose-200/90 shadow-xs">
          <div className="w-12 h-12 bg-rose-50 border border-rose-200 text-rose-600 rounded-2xl flex items-center justify-center text-xl mx-auto mb-4 shadow-2xs">
            <AlertCircle className="w-6 h-6" />
          </div>
          <h2 className="text-xl font-bold text-slate-900 mb-2">Diagnostic Test Unavailable</h2>
          <p className="text-sm text-slate-600 mb-6 leading-relaxed">{error}</p>
          <div className="flex flex-col sm:flex-row items-center justify-center gap-3">
            <Link
              href="/dashboard"
              className="w-full sm:w-auto px-5 py-2.5 bg-indigo-600 text-white rounded-xl text-sm font-semibold hover:bg-indigo-700 transition-colors shadow-xs text-center"
            >
              Go to Dashboard
            </Link>
            <Link
              href="/onboarding"
              className="w-full sm:w-auto px-5 py-2.5 bg-slate-100 text-slate-700 rounded-xl text-sm font-semibold hover:bg-slate-200 transition-colors border border-slate-200 text-center"
            >
              Review Profile Track
            </Link>
          </div>
        </Card>
      </div>
    );
  }

  const progressPercent = Math.round((currentIndex / totalQuestions) * 100);
  const isTimeCritical = timeRemaining < 300; // < 5 mins

  return (
    <div className="max-w-3xl mx-auto py-6 px-4">
      {/* Anti-cheat tab warning toast */}
      {showTabWarning && (
        <AlertBanner
          variant="warning"
          className="mb-4"
          icon={<ShieldAlert className="w-4 h-4 text-amber-600 shrink-0 mt-0.5" />}
          onDismiss={() => setShowTabWarning(false)}
        >
          <span>
            <strong className="font-semibold text-amber-950">Integrity Notice:</strong> Window/tab switches are recorded ({tabSwitches} detected). Stay focused on this window.
          </span>
        </AlertBanner>
      )}

      {/* Submission error alert */}
      {submissionError && (
        <AlertBanner
          variant="error"
          className="mb-4"
          onDismiss={() => setSubmissionError(null)}
        >
          {submissionError}
        </AlertBanner>
      )}

      {/* Assessment Header Bar */}
      <Card padding="none" className="p-4 sm:p-5 mb-6 shadow-xs border-slate-200/80">
        <div className="flex flex-wrap items-center justify-between gap-4 mb-3">
          <div>
            <div className="inline-flex items-center gap-1.5 text-xs font-semibold text-indigo-700 bg-indigo-50/80 px-2.5 py-0.5 rounded-full border border-indigo-200/70 mb-1.5 shadow-2xs">
              {isAdaptive ? (
                <>
                  <Sparkles className="w-3 h-3 text-indigo-600 shrink-0" />
                  <span>Quick Adaptive Check &bull; {domainName}</span>
                </>
              ) : (
                <>
                  <Compass className="w-3 h-3 text-indigo-600 shrink-0" />
                  <span>Diagnostic Benchmark &bull; {domainName}</span>
                </>
              )}
            </div>
            <div className="flex items-center gap-2.5">
              <h1 className="text-lg font-bold text-slate-900">
                Question {currentIndex} of {totalQuestions}
              </h1>
              <Badge variant="neutral" size="sm">
                {progressPercent}%
              </Badge>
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
      </Card>

      {/* Adaptive Guidance Alert */}
      {isAdaptive && (
        <div className="mb-6 p-3.5 bg-indigo-50/80 border border-indigo-200/80 rounded-2xl text-xs text-indigo-950 flex items-center gap-2.5 shadow-2xs">
          <Sparkles className="w-4 h-4 text-indigo-600 shrink-0" />
          <span>
            <strong>Low-Stakes Intuition Check:</strong> 5 gentle concept questions. You can skip any question at any time with <strong>zero score penalty</strong>.
          </span>
        </div>
      )}

      {/* Question Card */}
      {currentQuestion && (
        <Card padding="none" className="p-6 sm:p-8 mb-6 shadow-xs border-slate-200/80">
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
                  onClick={() => {
                    setSelectedOption(opt);
                    if (submissionError) setSubmissionError(null);
                  }}
                  className={`w-full p-4 rounded-xl border text-left transition-all flex items-start gap-3.5 group cursor-pointer focus:outline-none focus:ring-2 focus:ring-indigo-500/25 ${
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

            <div className="flex items-center gap-2.5 w-full sm:w-auto">
              <Button
                type="button"
                onClick={() => handleAnswerOrSkip(true)}
                disabled={submitting}
                variant="secondary"
                className="w-full sm:w-auto text-xs"
              >
                Skip (No Penalty)
              </Button>

              <Button
                type="button"
                onClick={() => handleAnswerOrSkip(false)}
                disabled={submitting || !selectedOption}
                isLoading={submitting}
                variant="primary"
                rightIcon={<ArrowRight className="w-4 h-4" />}
                className="w-full sm:w-auto text-xs"
              >
                Submit &amp; Next
              </Button>
            </div>
          </div>
        </Card>
      )}
    </div>
  );
}

export default function DiagnosticTestRunnerPage() {
  return (
    <Suspense
      fallback={
        <div className="min-h-[70vh] flex items-center justify-center text-slate-500">
          <div className="text-center">
            <div className="w-12 h-12 border-4 border-indigo-600 border-t-transparent rounded-full animate-spin mx-auto mb-4"></div>
            <p className="text-sm font-semibold text-slate-700">Loading diagnostic session...</p>
          </div>
        </div>
      }
    >
      <DiagnosticTestContent />
    </Suspense>
  );
}
