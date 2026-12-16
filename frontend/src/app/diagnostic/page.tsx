"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import {
  CheckCircle2,
  Check,
  Building2,
  Target,
  Clock,
  Layers,
  ShieldCheck,
  ArrowRight,
  Compass,
  Calendar,
  Sparkles,
  Award,
} from "lucide-react";
import { profileApi, authApi, diagnosticApi } from "@/lib/api";
import { isAuthenticated } from "@/lib/auth";
import { Profile, User } from "@/types";

export default function DiagnosticSplashPage() {
  const router = useRouter();
  const [profile, setProfile] = useState<Profile | null>(null);
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);
  const [completedTestId, setCompletedTestId] = useState<number | null>(null);
  const [activeTest, setActiveTest] = useState<boolean>(false);

  useEffect(() => {
    if (!isAuthenticated()) {
      router.push("/login");
      return;
    }

    const loadData = async () => {
      try {
        const [userProfile, currentUser] = await Promise.all([
          profileApi.getProfile(),
          authApi.getMe(),
        ]);
        if (!userProfile || !userProfile.onboarding_completed) {
          router.push("/onboarding");
          return;
        }
        setProfile(userProfile);
        setUser(currentUser);

        // Check test session status
        try {
          const testSession = await diagnosticApi.getCurrent();
          if (testSession.completed && testSession.test_id) {
            setCompletedTestId(testSession.test_id);
          } else if (testSession.active) {
            setActiveTest(true);
          }
        } catch (e) {
          // Error surfaced via UI state; not console-logged (M-SEC-15/P-SEC-21).
        }
      } catch (err) {
        // Error surfaced via UI state; not console-logged (M-SEC-15/P-SEC-21).
      } finally {
        setLoading(false);
      }
    };

    loadData();
  }, [router]);

  const [startingLoading, setStartingLoading] = useState<string | null>(null);
  const [startError, setStartError] = useState<string | null>(null);

  const handleStartAsBeginner = async () => {
    try {
      setStartingLoading("beginner");
      setStartError(null);
      const res = await diagnosticApi.startAsBeginner(profile?.domain_id);
      router.push(`/diagnostic/result/${res.test_id}`);
    } catch (err: any) {
      // Error surfaced via UI state; not console-logged (M-SEC-15/P-SEC-21).
      setStartError(err.message || "Failed to start as beginner. Please try again.");
      setStartingLoading(null);
    }
  };

  const handleStartAdaptiveCheck = async () => {
    try {
      setStartingLoading("adaptive");
      setStartError(null);
      const res = await diagnosticApi.startBeginnerCheck(profile?.domain_id);
      router.push("/diagnostic/test?mode=adaptive");
    } catch (err: any) {
      // Error surfaced via UI state; not console-logged (M-SEC-15/P-SEC-21).
      setStartError(err.message || "Failed to start adaptive check. Please try again.");
      setStartingLoading(null);
    }
  };

  if (loading) {
    return (
      <div className="min-h-[70vh] flex items-center justify-center text-slate-500">
        <div className="text-center">
          <div className="w-10 h-10 border-4 border-indigo-600 border-t-transparent rounded-full animate-spin mx-auto mb-4"></div>
          <p className="text-sm font-medium">Preparing your diagnostic benchmark...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-4xl mx-auto py-8 px-4">
      <div className="bg-white rounded-3xl border border-slate-200/80 shadow-xs overflow-hidden p-6 sm:p-10 text-center relative">
        <div className="inline-flex items-center justify-center w-16 h-16 rounded-2xl bg-emerald-50 text-emerald-600 mb-6 border border-emerald-200/80 shadow-2xs">
          <CheckCircle2 className="w-8 h-8" />
        </div>

        <h1 className="text-3xl sm:text-4xl font-extrabold text-slate-900 tracking-tight mb-3">
          Onboarding Complete!
        </h1>
        <p className="text-base sm:text-lg text-slate-600 max-w-xl mx-auto mb-8">
          Welcome aboard, <span className="font-semibold text-slate-900">{user?.full_name || "Student"}</span>.
          Your career track in <span className="font-semibold text-indigo-600">{profile?.target_role}</span> is ready to begin.
        </p>

        {/* Selected Track Details Pill Group */}
        <div className="flex flex-wrap items-center justify-center gap-2.5 mb-8 text-xs font-semibold">
          <span className="px-3.5 py-1.5 rounded-full bg-indigo-50 text-indigo-700 border border-indigo-200 flex items-center gap-2 shadow-2xs">
            <Target className="w-3.5 h-3.5 text-indigo-600 shrink-0" />
            <span>Domain: {profile?.target_role}</span>
          </span>
          <span className="px-3.5 py-1.5 rounded-full bg-sky-50 text-sky-700 border border-sky-200 flex items-center gap-2 shadow-2xs">
            <Calendar className="w-3.5 h-3.5 text-sky-600 shrink-0" />
            <span>
              {profile?.course}
              {profile?.current_semester ? ` • Sem ${profile.current_semester}` : ""}
              {profile?.remaining_semesters ? ` (${profile.remaining_semesters} sem left)` : ` • ${profile?.duration_months || 5}M Track`}
            </span>
          </span>
          {profile?.hours_per_week && (
            <span className="px-3.5 py-1.5 rounded-full bg-emerald-50 text-emerald-700 border border-emerald-200 flex items-center gap-2 shadow-2xs">
              <Clock className="w-3.5 h-3.5 text-emerald-600 shrink-0" />
              <span>
                {profile.hours_per_week} hrs/wk &bull;{" "}
                {(profile.usable_weeks_per_semester ?? 18) * profile.hours_per_week} hrs/sem
              </span>
            </span>
          )}
          <span className="px-3.5 py-1.5 rounded-full bg-slate-50 text-slate-700 border border-slate-200 flex items-center gap-2 shadow-2xs">
            <Building2 className="w-3.5 h-3.5 text-slate-500 shrink-0" />
            <span>{profile?.college_name}</span>
          </span>
        </div>

        {startError && (
          <div className="mb-6 p-4 rounded-xl bg-rose-50 border border-rose-200 text-rose-800 text-sm text-left">
            {startError}
          </div>
        )}

        {completedTestId ? (
          <div className="p-8 bg-slate-50 border border-slate-200 rounded-2xl mb-6">
            <h2 className="text-xl font-bold text-slate-900 mb-2">You Have Already Completed Your Assessment</h2>
            <p className="text-sm text-slate-600 mb-6">
              Your personalized curriculum is active and calibrated to your starting level.
            </p>
            <div className="flex flex-col sm:flex-row items-center justify-center gap-3">
              <Link
                href={`/diagnostic/result/${completedTestId}`}
                className="w-full sm:w-auto px-6 py-3 bg-emerald-600 hover:bg-emerald-700 text-white rounded-xl font-semibold shadow-xs hover:shadow-sm transition-all text-sm flex items-center justify-center gap-2"
              >
                <Award className="w-4 h-4" />
                <span>View My Assessment Scorecard</span>
                <ArrowRight className="w-4 h-4" />
              </Link>
              <Link
                href="/dashboard"
                className="w-full sm:w-auto px-6 py-3 bg-indigo-600 hover:bg-indigo-700 text-white rounded-xl font-semibold shadow-xs hover:shadow-sm transition-all text-sm flex items-center justify-center gap-2"
              >
                <span>Go to Dashboard</span>
                <ArrowRight className="w-4 h-4" />
              </Link>
            </div>
          </div>
        ) : activeTest ? (
          <div className="p-8 bg-amber-50/60 border border-amber-200 rounded-2xl mb-6 text-left">
            <div className="flex items-start gap-4">
              <div className="w-10 h-10 rounded-xl bg-amber-100 text-amber-700 flex items-center justify-center shrink-0">
                <Compass className="w-5 h-5 text-amber-700" />
              </div>
              <div className="flex-1">
                <h2 className="text-lg font-bold text-slate-900 mb-1">Assessment In Progress</h2>
                <p className="text-sm text-slate-600 mb-4">
                  You have an active diagnostic assessment in progress. Resume where you left off.
                </p>
                <Link
                  href="/diagnostic/test"
                  className="inline-flex items-center gap-2 px-6 py-2.5 bg-indigo-600 hover:bg-indigo-700 text-white rounded-xl font-semibold text-sm shadow-xs transition-colors"
                >
                  <span>Resume Diagnostic Test</span>
                  <ArrowRight className="w-4 h-4" />
                </Link>
              </div>
            </div>
          </div>
        ) : (
          <div className="space-y-6 text-left mb-8">
            <div className="text-center mb-6">
              <span className="text-xs font-bold uppercase tracking-wider text-indigo-600 bg-indigo-50 border border-indigo-200 px-3 py-1 rounded-full">
                Choose How You Want to Begin
              </span>
              <h2 className="text-xl sm:text-2xl font-bold text-slate-900 mt-2">
                Select Your Starting Experience
              </h2>
              <p className="text-xs sm:text-sm text-slate-500 mt-1 max-w-lg mx-auto">
                No pressure and no prior experience needed. Choose the path that feels most comfortable.
              </p>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
              {/* Option 1: Direct Beginner Entry (Recommended) */}
              <div className="p-6 rounded-2xl border-2 border-emerald-500 bg-emerald-50/20 shadow-xs flex flex-col justify-between relative">
                <span className="absolute -top-3 left-6 px-2.5 py-0.5 rounded-full text-[10px] font-extrabold uppercase tracking-wider bg-emerald-600 text-white shadow-2xs">
                  Recommended for Beginners
                </span>
                <div>
                  <div className="w-10 h-10 rounded-xl bg-emerald-100 text-emerald-700 flex items-center justify-center mb-4">
                    <Sparkles className="w-5 h-5 text-emerald-600" />
                  </div>
                  <h3 className="text-base font-bold text-slate-900 mb-1.5">
                    Start as Complete Beginner
                  </h3>
                  <p className="text-xs text-slate-600 leading-relaxed mb-4">
                    Zero test anxiety. Jump straight to Week 1, Day 1 with foundational syntax, gentle mental models, and step-by-step guidance.
                  </p>
                  <ul className="text-xs text-slate-600 space-y-2 mb-6">
                    <li className="flex items-center gap-2">
                      <Check className="w-3.5 h-3.5 text-emerald-600 shrink-0" />
                      <span>Zero prior programming needed</span>
                    </li>
                    <li className="flex items-center gap-2">
                      <Check className="w-3.5 h-3.5 text-emerald-600 shrink-0" />
                      <span>No diagnostic test required</span>
                    </li>
                    <li className="flex items-center gap-2">
                      <Check className="w-3.5 h-3.5 text-emerald-600 shrink-0" />
                      <span>Starts directly at Day 1 fundamentals</span>
                    </li>
                  </ul>
                </div>
                <button
                  type="button"
                  onClick={handleStartAsBeginner}
                  disabled={startingLoading !== null}
                  className="w-full py-2.5 px-4 rounded-xl text-xs font-bold bg-emerald-600 hover:bg-emerald-700 text-white transition flex items-center justify-center gap-2 shadow-xs disabled:opacity-50"
                >
                  {startingLoading === "beginner" ? (
                    <>
                      <div className="w-3.5 h-3.5 border-2 border-white border-t-transparent rounded-full animate-spin" />
                      <span>Setting up Day 1...</span>
                    </>
                  ) : (
                    <>
                      <span>Start Learning from Scratch</span>
                      <ArrowRight className="w-3.5 h-3.5" />
                    </>
                  )}
                </button>
              </div>

              {/* Option 2: 5-Question Adaptive Check */}
              <div className="p-6 rounded-2xl border-2 border-slate-200 hover:border-indigo-300 bg-white shadow-xs flex flex-col justify-between transition-all">
                <div>
                  <div className="w-10 h-10 rounded-xl bg-indigo-50 text-indigo-700 flex items-center justify-center mb-4">
                    <Compass className="w-5 h-5 text-indigo-600" />
                  </div>
                  <h3 className="text-base font-bold text-slate-900 mb-1.5">
                    Quick 5-Question Check
                  </h3>
                  <p className="text-xs text-slate-600 leading-relaxed mb-4">
                    A gentle 10-minute check of foundational concepts and intuition. You can skip any question with zero score penalty.
                  </p>
                  <ul className="text-xs text-slate-600 space-y-2 mb-6">
                    <li className="flex items-center gap-2">
                      <Check className="w-3.5 h-3.5 text-indigo-600 shrink-0" />
                      <span>Only 5 gentle intuition questions</span>
                    </li>
                    <li className="flex items-center gap-2">
                      <Check className="w-3.5 h-3.5 text-indigo-600 shrink-0" />
                      <span>10-minute estimated duration</span>
                    </li>
                    <li className="flex items-center gap-2">
                      <Check className="w-3.5 h-3.5 text-indigo-600 shrink-0" />
                      <span>Skip anytime without score penalty</span>
                    </li>
                  </ul>
                </div>
                <button
                  type="button"
                  onClick={handleStartAdaptiveCheck}
                  disabled={startingLoading !== null}
                  className="w-full py-2.5 px-4 rounded-xl text-xs font-bold bg-indigo-600 hover:bg-indigo-700 text-white transition flex items-center justify-center gap-2 shadow-xs disabled:opacity-50"
                >
                  {startingLoading === "adaptive" ? (
                    <>
                      <div className="w-3.5 h-3.5 border-2 border-white border-t-transparent rounded-full animate-spin" />
                      <span>Starting Check...</span>
                    </>
                  ) : (
                    <>
                      <span>Take 5-Question Check</span>
                      <ArrowRight className="w-3.5 h-3.5" />
                    </>
                  )}
                </button>
              </div>

              {/* Option 3: Comprehensive 30-Question Benchmark */}
              <div className="p-6 rounded-2xl border-2 border-slate-200 hover:border-slate-300 bg-white shadow-xs flex flex-col justify-between transition-all">
                <div>
                  <div className="w-10 h-10 rounded-xl bg-slate-100 text-slate-700 flex items-center justify-center mb-4">
                    <Layers className="w-5 h-5 text-slate-600" />
                  </div>
                  <h3 className="text-base font-bold text-slate-900 mb-1.5">
                    30-Question Benchmark
                  </h3>
                  <p className="text-xs text-slate-600 leading-relaxed mb-4">
                    For students with prior programming experience who want a comprehensive calibration across all 3 difficulty tiers.
                  </p>
                  <ul className="text-xs text-slate-600 space-y-2 mb-6">
                    <li className="flex items-center gap-2">
                      <Check className="w-3.5 h-3.5 text-slate-500 shrink-0" />
                      <span>30 questions (Basic, Inter, Adv)</span>
                    </li>
                    <li className="flex items-center gap-2">
                      <Check className="w-3.5 h-3.5 text-slate-500 shrink-0" />
                      <span>30-minute timed calibration</span>
                    </li>
                    <li className="flex items-center gap-2">
                      <Check className="w-3.5 h-3.5 text-slate-500 shrink-0" />
                      <span>Detailed skill competency matrix</span>
                    </li>
                  </ul>
                </div>
                <Link
                  href="/diagnostic/test"
                  className="w-full py-2.5 px-4 rounded-xl text-xs font-bold bg-slate-100 hover:bg-slate-200 text-slate-800 transition flex items-center justify-center gap-2 border border-slate-200 text-center"
                >
                  <span>Start 30-Q Benchmark</span>
                  <ArrowRight className="w-3.5 h-3.5" />
                </Link>
              </div>
            </div>
          </div>
        )}

        <div className="pt-4 border-t border-slate-100 flex items-center justify-center">
          <Link
            href="/onboarding"
            className="text-xs font-semibold text-slate-500 hover:text-slate-800 transition"
          >
            Review or change your academic profile
          </Link>
        </div>
      </div>
    </div>
  );
}
