"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import {
  CheckCircle2,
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
          console.warn("Could not check diagnostic test status:", e);
        }
      } catch (err) {
        console.error("Failed to load profile for diagnostic splash", err);
      } finally {
        setLoading(false);
      }
    };

    loadData();
  }, [router]);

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
    <div className="max-w-3xl mx-auto py-8 px-4">
      <div className="bg-white rounded-3xl border border-slate-200/80 shadow-xs overflow-hidden p-8 sm:p-12 text-center relative">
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
        <div className="flex flex-wrap items-center justify-center gap-2.5 mb-10 text-xs font-semibold">
          <span className="px-3.5 py-1.5 rounded-full bg-indigo-50 text-indigo-700 border border-indigo-200 flex items-center gap-2 shadow-2xs">
            <Target className="w-3.5 h-3.5 text-indigo-600 shrink-0" />
            <span>Domain: {profile?.target_role}</span>
          </span>
          <span className="px-3.5 py-1.5 rounded-full bg-sky-50 text-sky-700 border border-sky-200 flex items-center gap-2 shadow-2xs">
            <Calendar className="w-3.5 h-3.5 text-sky-600 shrink-0" />
            <span>Duration: {profile?.duration_months || 5} Months Track</span>
          </span>
          <span className="px-3.5 py-1.5 rounded-full bg-slate-50 text-slate-700 border border-slate-200 flex items-center gap-2 shadow-2xs">
            <Building2 className="w-3.5 h-3.5 text-slate-500 shrink-0" />
            <span>{profile?.college_name}</span>
          </span>
        </div>

        {/* Diagnostic Assessment Card */}
        <div className="bg-white border border-slate-200 rounded-2xl p-6 sm:p-8 text-left mb-8 shadow-xs">
          <div className="flex items-start gap-4">
            <div className="w-11 h-11 rounded-xl bg-indigo-50 border border-indigo-100 text-indigo-600 flex items-center justify-center shrink-0">
              <Compass className="w-5 h-5 text-indigo-600" />
            </div>
            <div className="flex-1">
              <div className="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-md bg-indigo-50 text-indigo-700 border border-indigo-200 text-[11px] font-bold tracking-wide uppercase mb-1.5">
                <Sparkles className="w-3 h-3 text-indigo-600" />
                <span>Diagnostic Assessment</span>
              </div>
              <h2 className="text-xl font-bold text-slate-900 mb-2">
                Starting Skill Benchmark (30 Questions)
              </h2>
              <p className="text-sm text-slate-600 leading-relaxed mb-5">
                Before generating your personalized roadmap, establish your starting baseline.
                The 30-question diagnostic evaluates conceptual depth, coding logic, and practical interview questions tailored to <strong className="text-slate-900">{profile?.target_role}</strong>.
              </p>

              {/* 3 Structured Attribute Cards */}
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                <div className="flex items-start gap-3 p-3 rounded-xl bg-slate-50/80 border border-slate-200/80">
                  <div className="w-7 h-7 rounded-lg bg-indigo-100/70 text-indigo-700 flex items-center justify-center shrink-0 mt-0.5">
                    <Clock className="w-3.5 h-3.5 text-indigo-700" />
                  </div>
                  <div>
                    <div className="text-xs font-bold text-slate-900">30 Minutes</div>
                    <div className="text-[11px] text-slate-500">Timed calibration</div>
                  </div>
                </div>

                <div className="flex items-start gap-3 p-3 rounded-xl bg-slate-50/80 border border-slate-200/80">
                  <div className="w-7 h-7 rounded-lg bg-emerald-100/70 text-emerald-700 flex items-center justify-center shrink-0 mt-0.5">
                    <Layers className="w-3.5 h-3.5 text-emerald-700" />
                  </div>
                  <div>
                    <div className="text-xs font-bold text-slate-900">3 Tiers</div>
                    <div className="text-[11px] text-slate-500">10 Basic &bull; 10 Inter &bull; 10 Adv</div>
                  </div>
                </div>

                <div className="flex items-start gap-3 p-3 rounded-xl bg-slate-50/80 border border-slate-200/80">
                  <div className="w-7 h-7 rounded-lg bg-amber-100/70 text-amber-700 flex items-center justify-center shrink-0 mt-0.5">
                    <ShieldCheck className="w-3.5 h-3.5 text-amber-700" />
                  </div>
                  <div>
                    <div className="text-xs font-bold text-slate-900">Single Attempt</div>
                    <div className="text-[11px] text-slate-500">Integrity calibrated</div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Action Buttons */}
        <div className="flex flex-col sm:flex-row items-center justify-center gap-3">
          {completedTestId ? (
            <>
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
            </>
          ) : activeTest ? (
            <Link
              href="/diagnostic/test"
              className="w-full sm:w-auto px-6 py-3 bg-indigo-600 hover:bg-indigo-700 text-white rounded-xl font-semibold shadow-xs hover:shadow-sm transition-all text-sm flex items-center justify-center gap-2"
            >
              <span>Resume Diagnostic Test</span>
              <ArrowRight className="w-4 h-4" />
            </Link>
          ) : (
            <Link
              href="/diagnostic/test"
              className="w-full sm:w-auto px-6 py-3 bg-indigo-600 hover:bg-indigo-700 text-white rounded-xl font-semibold shadow-xs hover:shadow-sm transition-all text-sm flex items-center justify-center gap-2"
            >
              <span>Start Diagnostic Benchmark (30 Questions)</span>
              <ArrowRight className="w-4 h-4" />
            </Link>
          )}

          <Link
            href="/onboarding"
            className="w-full sm:w-auto px-5 py-3 bg-slate-100 hover:bg-slate-200 text-slate-700 rounded-xl font-semibold transition-all text-sm border border-slate-200"
          >
            Review Profile
          </Link>
        </div>
      </div>
    </div>
  );
}
