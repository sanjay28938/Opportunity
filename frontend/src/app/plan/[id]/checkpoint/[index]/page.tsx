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
  CheckpointLockStatusResponse,
} from "@/types";
import {
  Lock,
  Clock,
  FileText,
  CheckCircle2,
  AlertCircle,
  Calendar,
  ShieldCheck,
  RefreshCw,
  Trophy,
  Target,
  ArrowRight,
  ArrowLeft,
  Check,
  X,
  Send,
  Briefcase,
} from "lucide-react";

export default function CheckpointExamPage() {
  const router = useRouter();
  const params = useParams();
  const planId = Number(params?.id);
  const checkpointIndex = Number(params?.index);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const [showSubmitConfirm, setShowSubmitConfirm] = useState(false);

  // Lock status state (zero-leakage gating)
  const [lockStatus, setLockStatus] = useState<CheckpointLockStatusResponse | null>(null);
  const [countdown, setCountdown] = useState<{
    days: number;
    hours: number;
    minutes: number;
    seconds: number;
    isPast: boolean;
  } | null>(null);

  // Exam state
  const [exam, setExam] = useState<CheckpointExamResponse | null>(null);
  const [currentQIndex, setCurrentQIndex] = useState(0);
  const [answers, setAnswers] = useState<Record<string, string>>({});
  const [result, setResult] = useState<CheckpointResultResponse | null>(null);

  // Timer state
  const [timeRemaining, setTimeRemaining] = useState<number>(15 * 60);
  const timerRef = useRef<NodeJS.Timeout | null>(null);
  const countdownIntervalRef = useRef<NodeJS.Timeout | null>(null);

  // Supervised mode state
  const [sessionCode, setSessionCode] = useState<string>("");
  const [enteredCode, setEnteredCode] = useState<string>("");
  const [supervisedRequired, setSupervisedRequired] = useState<boolean>(false);
  const [supervisedError, setSupervisedError] = useState<string | null>(null);
  const [validatingCode, setValidatingCode] = useState<boolean>(false);

  // Compute countdown from scheduled_date
  const updateCountdown = useCallback((targetIso?: string | null) => {
    if (!targetIso) {
      setCountdown(null);
      return;
    }
    const diff = new Date(targetIso).getTime() - Date.now();
    if (diff <= 0) {
      setCountdown({ days: 0, hours: 0, minutes: 0, seconds: 0, isPast: true });
      return;
    }
    const seconds = Math.floor((diff / 1000) % 60);
    const minutes = Math.floor((diff / (1000 * 60)) % 60);
    const hours = Math.floor((diff / (1000 * 60 * 60)) % 24);
    const days = Math.floor(diff / (1000 * 60 * 60 * 24));
    setCountdown({ days, hours, minutes, seconds, isPast: false });
  }, []);

  // Check Lock Status & Load Exam
  const checkStatusAndLoad = useCallback(async (codeToUse?: string) => {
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

      // 1. First check lock status from server
      const status = await checkpointApi.getStatus(planId, checkpointIndex);
      setLockStatus(status);

      if (!status.can_start) {
        // Zero-leakage: questions are NOT requested while locked
        setExam(null);
        updateCountdown(status.scheduled_date);
        setLoading(false);
        return;
      }

      // 2. Can start: check if supervised session code is needed
      const activeCode = codeToUse !== undefined ? codeToUse : sessionCode;
      if (status.mode === "supervised" && !activeCode) {
        setSupervisedRequired(true);
        setLoading(false);
        return;
      }

      // 3. Load actual exam questions & duration configured by Head Admin
      const examData = await checkpointApi.getExam(planId, checkpointIndex, activeCode || undefined);
      setExam(examData);
      setTimeRemaining(examData.time_limit_minutes * 60);
      setSupervisedRequired(false);
      setSupervisedError(null);
      setAnswers({});
      setCurrentQIndex(0);
      if (activeCode) {
        setSessionCode(activeCode);
      }
    } catch (err: any) {
      if (err.status === 401) {
        router.push("/login");
        return;
      }

      const msg = err.message || "";
      if (err.status === 403) {
        // Locked on server side
        if (lockStatus) {
          setLockStatus({ ...lockStatus, can_start: false, reason_locked: msg });
        }
        setError(msg);
      } else if (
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
  }, [planId, checkpointIndex, router, sessionCode, updateCountdown, lockStatus]);

  useEffect(() => {
    checkStatusAndLoad();
  }, [planId, checkpointIndex]); // eslint-disable-line react-hooks/exhaustive-deps

  // Countdown clock interval when locked
  useEffect(() => {
    if (lockStatus && !lockStatus.can_start && lockStatus.scheduled_date) {
      updateCountdown(lockStatus.scheduled_date);
      countdownIntervalRef.current = setInterval(() => {
        updateCountdown(lockStatus.scheduled_date);
      }, 1000);

      return () => {
        if (countdownIntervalRef.current) clearInterval(countdownIntervalRef.current);
      };
    }
  }, [lockStatus, updateCountdown]);

  // Exam timer countdown during active test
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

  // Execute final submission to API
  const executeSubmit = useCallback(async () => {
    if (!exam || submitting) return;
    setShowSubmitConfirm(false);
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
  }, [exam, submitting, answers, planId, checkpointIndex, sessionCode]);

  // Submit exam with in-app confirmation dialog for unanswered questions
  const handleSubmit = () => {
    if (!exam || submitting) return;

    const answeredCount = Object.keys(answers).length;
    const totalCount = exam.questions.length;

    if (answeredCount < totalCount) {
      setShowSubmitConfirm(true);
      return;
    }

    executeSubmit();
  };

  // Auto-submit when exam timer reaches 0
  useEffect(() => {
    if (exam && !result && !loading && !submitting && timeRemaining === 0) {
      executeSubmit();
    }
  }, [timeRemaining, exam, result, loading, submitting, executeSubmit]);

  const handleUnlockWithCode = async (code: string) => {
    setValidatingCode(true);
    setSupervisedError(null);
    try {
      await checkStatusAndLoad(code);
    } finally {
      setValidatingCode(false);
    }
  };

  const formatTimer = (seconds: number) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins.toString().padStart(2, "0")}:${secs.toString().padStart(2, "0")}`;
  };

  // 1. Loading state
  if (loading) {
    return (
      <div className="max-w-3xl mx-auto py-24 text-center">
        <div className="w-12 h-12 border-4 border-indigo-200 border-t-indigo-600 rounded-full animate-spin mx-auto mb-4" />
        <h2 className="text-lg font-bold text-slate-800">Verifying Milestone Exam Access...</h2>
        <p className="text-sm text-slate-500 mt-1">
          Validating college schedule window and Head Admin governance for Milestone #{checkpointIndex}...
        </p>
      </div>
    );
  }

  // 2. LOCKED SCREEN: Strict question secrecy before scheduled date & time
  if (lockStatus && !lockStatus.can_start) {
    return (
      <div className="max-w-2xl mx-auto my-12 px-4 space-y-6">
        {/* Top Back link */}
        <div>
          <Link
            href={`/plan/${planId}`}
            className="text-xs font-semibold text-slate-500 hover:text-indigo-600 transition inline-flex items-center gap-1.5"
          >
            <ArrowLeft className="w-3.5 h-3.5" />
            <span>Return to Learning Plan</span>
          </Link>
        </div>

        {/* Lock Card */}
        <div className="bg-white rounded-3xl border border-slate-200/80 shadow-sm overflow-hidden">
          {/* Header Banner */}
          <div className="bg-white border-b border-slate-200/80 p-8 text-center relative">
            <div className="w-14 h-14 rounded-2xl bg-indigo-50 border border-indigo-200 text-indigo-600 flex items-center justify-center mx-auto mb-3 shadow-xs">
              <Lock className="w-6 h-6" />
            </div>

            <span className="inline-block px-3 py-1 rounded-full text-[11px] font-mono font-bold uppercase tracking-wider bg-indigo-50 text-indigo-700 border border-indigo-200 mb-2">
              Sealed Milestone Exam • Zero Question Leakage
            </span>

            <h1 className="text-2xl font-black text-slate-900 tracking-tight">
              Milestone Checkpoint #{checkpointIndex} Locked
            </h1>
            <p className="text-xs text-slate-500 mt-1 max-w-md mx-auto">
              {lockStatus.phase_name}
            </p>
          </div>

          <div className="p-6 sm:p-8 space-y-6">
            {/* Governance Reason Status */}
            {!lockStatus.is_approved ? (
              <div className="p-4 rounded-2xl bg-amber-50 border border-amber-200 text-amber-900 text-xs space-y-1">
                <span className="font-bold flex items-center gap-1.5">
                  <Clock className="w-4 h-4 text-amber-700 shrink-0" />
                  <span>Awaiting Head Admin Approval</span>
                </span>
                <p className="text-amber-800">
                  Your college administrator has requested approval for this milestone. Scheduling and student access will unlock once the Head Admin approves this assessment.
                </p>
              </div>
            ) : !lockStatus.is_scheduled ? (
              <div className="p-4 rounded-2xl bg-blue-50 border border-blue-200 text-blue-900 text-xs space-y-1">
                <span className="font-bold flex items-center gap-1.5">
                  <Calendar className="w-4 h-4 text-blue-700 shrink-0" />
                  <span>Exam Date Not Yet Scheduled</span>
                </span>
                <p className="text-blue-800">
                  Head Admin has approved this milestone. Your college administrator is currently scheduling the exact lab examination date and time window.
                </p>
              </div>
            ) : (
              /* Scheduled Countdown */
              <div className="text-center space-y-3">
                <span className="text-xs font-bold uppercase tracking-wider text-slate-400">
                  Scheduled Start Countdown
                </span>

                {countdown && !countdown.isPast ? (
                  <div className="grid grid-cols-4 gap-2 sm:gap-3 max-w-sm mx-auto">
                    {[
                      { label: "Days", val: countdown.days },
                      { label: "Hours", val: countdown.hours },
                      { label: "Minutes", val: countdown.minutes },
                      { label: "Seconds", val: countdown.seconds },
                    ].map((box) => (
                      <div
                        key={box.label}
                        className="bg-slate-50 border border-slate-200 rounded-2xl p-3 text-center"
                      >
                        <span className="block text-2xl font-black font-mono text-slate-900">
                          {box.val.toString().padStart(2, "0")}
                        </span>
                        <span className="text-[10px] font-bold uppercase text-slate-400">
                          {box.label}
                        </span>
                      </div>
                    ))}
                  </div>
                ) : (
                  <div className="p-4 bg-emerald-50 border border-emerald-200 text-emerald-800 text-xs font-semibold rounded-2xl">
                    Scheduled start time has arrived! Click &quot;Check Access Now&quot; below to launch.
                  </div>
                )}
              </div>
            )}

            {/* Exam Specifications Configured by Head Admin */}
            <div className="grid grid-cols-2 sm:grid-cols-3 gap-3 pt-2">
              <div className="bg-slate-50 p-3.5 rounded-xl border border-slate-100">
                <span className="block text-[10px] font-bold uppercase tracking-wider text-slate-400 inline-flex items-center gap-1 mb-1">
                  <Clock className="w-3 h-3 text-slate-400 inline" />
                  <span>Exam Duration</span>
                </span>
                <span className="text-sm font-bold text-slate-800 font-mono">
                  {lockStatus.time_limit_minutes} Minutes
                </span>
              </div>

              <div className="bg-slate-50 p-3.5 rounded-xl border border-slate-100">
                <span className="block text-[10px] font-bold uppercase tracking-wider text-slate-400 inline-flex items-center gap-1 mb-1">
                  <FileText className="w-3 h-3 text-slate-400 inline" />
                  <span>Total Questions</span>
                </span>
                <span className="text-sm font-bold text-slate-800 font-mono">
                  {lockStatus.total_questions} Questions
                </span>
              </div>

              <div className="col-span-2 sm:col-span-1 bg-slate-50 p-3.5 rounded-xl border border-slate-100">
                <span className="block text-[10px] font-bold uppercase tracking-wider text-slate-400 inline-flex items-center gap-1 mb-1">
                  <ShieldCheck className="w-3 h-3 text-slate-400 inline" />
                  <span>Evaluation Mode</span>
                </span>
                <span className="text-xs font-bold text-slate-800 truncate block">
                  {lockStatus.mode === "supervised" ? "Supervised Lab" : "Open Window"}
                </span>
              </div>
            </div>

            {lockStatus.scheduled_date && (
              <div className="text-xs text-slate-500 bg-slate-50 p-3 rounded-xl border border-slate-100 flex items-center justify-between">
                <span>Scheduled Session Time:</span>
                <span className="font-mono font-bold text-slate-800">
                  {new Date(lockStatus.scheduled_date).toLocaleString(undefined, {
                    month: "short",
                    day: "numeric",
                    year: "numeric",
                    hour: "2-digit",
                    minute: "2-digit",
                  })}
                </span>
              </div>
            )}

            {/* Secrecy Note */}
            <div className="p-4 rounded-2xl bg-slate-50 border border-slate-200 text-xs text-slate-600 space-y-1">
              <span className="font-bold text-slate-800 flex items-center gap-1.5">
                <ShieldCheck className="w-4 h-4 text-slate-700 shrink-0" />
                <span>Academic Integrity &amp; Question Secrecy Guarantee</span>
              </span>
              <p>
                Milestone questions are sealed and encrypted in accordance with university examination guidelines. Questions and multiple-choice options cannot be viewed until the scheduled date and time session opens.
              </p>
            </div>

            {/* Buttons */}
            <div className="flex items-center justify-between gap-3 pt-2">
              <Link
                href={`/plan/${planId}`}
                className="px-4 py-2.5 rounded-xl border border-slate-200 text-slate-700 text-xs font-bold hover:bg-slate-50 transition inline-flex items-center gap-1.5"
              >
                <ArrowLeft className="w-3.5 h-3.5" />
                <span>Back to Plan</span>
              </Link>

              <button
                onClick={() => checkStatusAndLoad()}
                className="px-5 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-700 text-white text-xs font-bold transition shadow-sm flex items-center gap-1.5"
              >
                <RefreshCw className="w-3.5 h-3.5" />
                <span>Check Access Now</span>
              </button>
            </div>
          </div>
        </div>
      </div>
    );
  }

  // 3. Supervised Mode Lab Code Entry
  if (supervisedRequired && !exam) {
    return (
      <div className="max-w-md mx-auto my-16 bg-white p-8 rounded-3xl border border-slate-200 shadow-xl text-center">
        <div className="w-14 h-14 bg-amber-50 text-amber-600 rounded-2xl flex items-center justify-center mx-auto mb-4 border border-amber-200 shadow-xs">
          <Lock className="w-6 h-6" />
        </div>
        <h2 className="text-xl font-bold text-slate-900 mb-2">Supervised Lab Session Active</h2>
        <p className="text-xs text-slate-600 mb-6 leading-relaxed">
          This milestone checkpoint is scheduled in <span className="font-semibold text-slate-900">Supervised Mode</span>. Please ask your College Lab Administrator or Proctor for today&apos;s 6-digit session passcode to begin.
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
              className="flex-1 px-4 py-2.5 rounded-xl border border-slate-300 text-slate-700 text-xs font-semibold hover:bg-slate-50 transition text-center"
            >
              Cancel
            </Link>
            <button
              type="submit"
              disabled={validatingCode || !enteredCode.trim()}
              className="flex-1 px-4 py-2.5 rounded-xl bg-indigo-600 text-white text-xs font-semibold hover:bg-indigo-700 transition disabled:opacity-50"
            >
              {validatingCode ? "Verifying..." : "Unlock Assessment"}
            </button>
          </div>
        </form>
      </div>
    );
  }

  // 4. Error state
  if (error && !exam) {
    return (
      <div className="max-w-xl mx-auto my-12 bg-white p-8 rounded-3xl border border-slate-200 text-center shadow-sm">
        <div className="w-12 h-12 bg-rose-50 text-rose-600 rounded-full flex items-center justify-center mx-auto mb-4">
          <AlertCircle className="w-6 h-6" />
        </div>
        <h2 className="text-xl font-bold text-slate-900 mb-2">Assessment Unavailable</h2>
        <p className="text-xs text-slate-600 mb-6">{error}</p>
        <Link
          href={`/plan/${planId}`}
          className="px-5 py-2.5 rounded-xl bg-indigo-600 text-white font-medium hover:bg-indigo-700 transition-colors inline-flex items-center gap-1.5 text-xs"
        >
          <ArrowLeft className="w-3.5 h-3.5" />
          <span>Back to Learning Plan</span>
        </Link>
      </div>
    );
  }

  if (!exam) return null;

  const currentQuestion: CheckpointQuestion | undefined = exam.questions[currentQIndex];
  const isSelected = (optText: string) => (currentQuestion ? answers[currentQuestion.id] === optText : false);
  const answeredCount = Object.keys(answers).length;

  return (
    <div className="max-w-4xl mx-auto pb-20 px-4 sm:px-6">
      {/* Top Breadcrumb & Milestone Tag */}
      <div className="mb-6 flex items-center justify-between">
        <Link
          href={`/plan/${planId}`}
          className="text-xs font-medium text-slate-500 hover:text-indigo-600 transition inline-flex items-center gap-1.5"
        >
          <ArrowLeft className="w-3.5 h-3.5" />
          <span>Back to Plan</span>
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
            className={`p-6 sm:p-8 rounded-3xl border ${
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
                  {result.passed ? (
                    <span className="inline-flex items-center gap-1.5">
                      <CheckCircle2 className="w-3.5 h-3.5 text-emerald-700" />
                      <span>Milestone Benchmark Passed</span>
                    </span>
                  ) : (
                    <span className="inline-flex items-center gap-1.5">
                      <AlertCircle className="w-3.5 h-3.5 text-amber-700" />
                      <span>Benchmark Not Reached</span>
                    </span>
                  )}
                </span>
                <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight">
                  {result.phase_name}
                </h1>
                <p className="text-xs text-slate-600 mt-1 max-w-xl">
                  {result.passed
                    ? "Congratulations! You verified solid mastery of this phase's core curriculum concepts."
                    : "You scored below the passing mastery threshold. Review the weak concepts below and retake the checkpoint when ready."}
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
                <div className="w-12 h-12 rounded-xl bg-emerald-100 text-emerald-700 flex items-center justify-center shadow-xs shrink-0">
                  <Trophy className="w-6 h-6 text-emerald-600" />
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
            <div className="bg-white rounded-3xl border border-slate-200 p-6 sm:p-8 shadow-sm">
              <h2 className="text-lg font-bold text-slate-900 flex items-center gap-2 mb-2">
                <Target className="w-5 h-5 text-indigo-600" />
                <span>Targeted Concept Review List</span>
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
                        <Check className="w-3.5 h-3.5 text-indigo-600 shrink-0 mt-0.5" />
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
              onClick={() => checkStatusAndLoad()}
              className="px-5 py-2.5 rounded-xl border border-slate-300 bg-white hover:bg-slate-50 text-slate-800 font-semibold text-xs transition shadow-sm inline-flex items-center gap-1.5"
            >
              <RefreshCw className="w-3.5 h-3.5" />
              <span>Retake Checkpoint Exam</span>
            </button>

            <div className="flex items-center gap-3">
              <Link
                href={`/plan/${planId}/portfolio`}
                className="px-5 py-2.5 rounded-xl border border-indigo-300 bg-indigo-50 hover:bg-indigo-100 text-indigo-700 font-semibold text-xs transition inline-flex items-center gap-1.5"
              >
                <Briefcase className="w-3.5 h-3.5" />
                <span>View Portfolio &amp; Resume</span>
              </Link>
              <Link
                href={`/plan/${planId}`}
                className="px-5 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-700 text-white font-semibold text-xs transition shadow-sm inline-flex items-center gap-1.5"
              >
                <ArrowLeft className="w-3.5 h-3.5" />
                <span>Return to Roadmap</span>
              </Link>
            </div>
          </div>
        </div>
      ) : (
        /* ACTIVE EXAM RUNNER */
        <div className="space-y-6">
          {/* Header Card with Timer */}
          <div className="bg-white rounded-3xl border border-slate-200 p-6 shadow-sm flex flex-col sm:flex-row sm:items-center justify-between gap-4">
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
            <div className="shrink-0 flex items-center gap-3 bg-slate-50 px-4 py-2.5 rounded-2xl border border-slate-200">
              <Clock className="w-5 h-5 text-indigo-600 shrink-0" />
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
          <div className="bg-white rounded-2xl border border-slate-200 p-4 shadow-sm flex items-center justify-between gap-2 overflow-x-auto">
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
            <div className="bg-white rounded-3xl border border-slate-200 p-6 sm:p-8 shadow-sm space-y-6">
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
                      className={`w-full text-left p-4 rounded-2xl border transition-all flex items-center gap-3.5 ${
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
                      <span className="text-xs sm:text-sm leading-relaxed flex-1">{option}</span>
                      {selected && (
                        <Check className="w-4 h-4 text-indigo-600 stroke-[3] shrink-0" />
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
                  className="px-4 py-2 rounded-xl border border-slate-200 text-xs font-semibold text-slate-700 hover:bg-slate-50 disabled:opacity-40 disabled:cursor-not-allowed transition inline-flex items-center gap-1.5"
                >
                  <ArrowLeft className="w-3.5 h-3.5" />
                  <span>Previous Question</span>
                </button>

                {currentQIndex < exam.total_questions - 1 ? (
                  <button
                    type="button"
                    onClick={() =>
                      setCurrentQIndex((prev) =>
                        Math.min(exam.total_questions - 1, prev + 1)
                      )
                    }
                    className="px-5 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-700 text-white text-xs font-semibold transition shadow-sm inline-flex items-center gap-1.5"
                  >
                    <span>Next Question</span>
                    <ArrowRight className="w-3.5 h-3.5" />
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
                        <Send className="w-3.5 h-3.5" />
                        <span>Submit Milestone Exam</span>
                      </>
                    )}
                  </button>
                )}
              </div>
            </div>
          )}

          {/* Quick Submit bar on bottom if user wants to submit early */}
          <div className="flex items-center justify-between p-4 bg-slate-50 rounded-2xl border border-slate-200 text-xs text-slate-500">
            <span>
              Configured duration: <strong>{exam.time_limit_minutes} mins</strong> • All questions evaluate against verified milestone keys.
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

      {/* Submit Confirmation Dialog Modal */}
      {showSubmitConfirm && exam && (
        <div
          role="dialog"
          aria-modal="true"
          aria-labelledby="confirm-submit-title"
          className="fixed inset-0 bg-slate-900/40 backdrop-blur-xs z-50 flex items-center justify-center p-4 animate-in fade-in duration-200"
        >
          <div className="bg-white rounded-2xl border border-slate-200/80 shadow-xl max-w-md w-full p-6 space-y-4">
            <div className="flex items-start gap-3">
              <div className="w-10 h-10 rounded-xl bg-amber-50 border border-amber-200 text-amber-600 flex items-center justify-center shrink-0">
                <AlertCircle className="w-5 h-5" />
              </div>
              <div className="min-w-0">
                <h3 id="confirm-submit-title" className="text-base font-bold text-slate-900">
                  Unanswered Questions Remaining
                </h3>
                <p className="text-xs text-slate-600 mt-1 leading-relaxed">
                  You have answered <span className="font-semibold text-slate-900">{answeredCount}</span> of <span className="font-semibold text-slate-900">{exam.total_questions}</span> questions. Any unanswered questions will be marked incorrect upon submission.
                </p>
              </div>
            </div>

            <div className="p-3 bg-amber-50/60 rounded-xl border border-amber-200/70 text-xs text-amber-900">
              Are you sure you want to finalize and submit your assessment now?
            </div>

            <div className="flex items-center justify-end gap-2.5 pt-2 border-t border-slate-100">
              <button
                type="button"
                onClick={() => setShowSubmitConfirm(false)}
                className="px-4 py-2 rounded-xl border border-slate-200 hover:bg-slate-50 text-slate-700 text-xs font-semibold transition"
              >
                Review Questions
              </button>
              <button
                type="button"
                disabled={submitting}
                onClick={() => executeSubmit()}
                className="px-4 py-2 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-bold transition shadow-xs flex items-center gap-1.5"
              >
                {submitting ? (
                  <>
                    <div className="w-3 h-3 border-2 border-white border-t-transparent rounded-full animate-spin" />
                    <span>Submitting...</span>
                  </>
                ) : (
                  <>
                    <Send className="w-3.5 h-3.5" />
                    <span>Submit Assessment</span>
                  </>
                )}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
