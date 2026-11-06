"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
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
      <div className="bg-white rounded-3xl border border-slate-200/80 shadow-sm overflow-hidden p-8 sm:p-12 text-center relative">
        <div className="inline-flex items-center justify-center w-20 h-20 rounded-full bg-emerald-50 text-emerald-600 text-3xl mb-6 ring-8 ring-emerald-50/50">
          ✓
        </div>

        <h1 className="text-3xl sm:text-4xl font-extrabold text-slate-900 tracking-tight mb-3">
          Onboarding Complete!
        </h1>
        <p className="text-base sm:text-lg text-slate-600 max-w-xl mx-auto mb-8">
          Welcome aboard, <span className="font-semibold text-slate-900">{user?.full_name || "Student"}</span>.
          Your career track in <span className="font-semibold text-indigo-600">{profile?.target_role}</span> is ready to begin.
        </p>

        {/* Selected Track Details Pill Group */}
        <div className="flex flex-wrap items-center justify-center gap-3 mb-10 text-xs font-semibold">
          <span className="px-3.5 py-1.5 rounded-full bg-indigo-50 text-indigo-700 border border-indigo-100 flex items-center gap-1.5">
            <span className="w-2 h-2 rounded-full bg-indigo-600"></span>
            Domain: {profile?.target_role}
          </span>
          <span className="px-3.5 py-1.5 rounded-full bg-blue-50 text-blue-700 border border-blue-100 flex items-center gap-1.5">
            <span className="w-2 h-2 rounded-full bg-blue-600"></span>
            Duration: {profile?.duration_months || 5} Months Track
          </span>
          <span className="px-3.5 py-1.5 rounded-full bg-slate-100 text-slate-700 border border-slate-200 flex items-center gap-1.5">
            <span>🏛️</span>
            {profile?.college_name}
          </span>
        </div>

        {/* Diagnostic Assessment Card */}
        <div className="bg-gradient-to-br from-indigo-50/70 via-white to-slate-50 border border-indigo-100 rounded-2xl p-6 sm:p-8 text-left mb-8 shadow-inner">
          <div className="flex items-start gap-4">
            <div className="w-12 h-12 rounded-xl bg-indigo-600 text-white flex items-center justify-center text-xl shrink-0 shadow-md shadow-indigo-200">
              🎯
            </div>
            <div>
              <div className="inline-block px-2.5 py-0.5 rounded-md bg-indigo-100/80 text-indigo-800 text-[11px] font-bold tracking-wide uppercase mb-1">
                Phase 3 Assessment
              </div>
              <h2 className="text-xl font-bold text-slate-900 mb-2">
                Starting Diagnostic Benchmark (30 Questions)
              </h2>
              <p className="text-sm text-slate-600 leading-relaxed mb-4">
                Before generating your complete roadmap, establish your starting skill baseline.
                The 30-question diagnostic test tests conceptual depth, coding logic, and practical interview questions tailored to <strong className="text-slate-800">{profile?.target_role}</strong>.
              </p>
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 text-xs text-slate-600 bg-white/80 p-3 rounded-xl border border-indigo-50">
                <div className="flex items-center gap-2">
                  <span className="text-indigo-600 font-bold">⏱️</span>
                  <span>30 minutes (Timed)</span>
                </div>
                <div className="flex items-center gap-2">
                  <span className="text-emerald-600 font-bold">📊</span>
                  <span>10 Basic &bull; 10 Inter &bull; 10 Adv</span>
                </div>
                <div className="flex items-center gap-2">
                  <span className="text-amber-600 font-bold">🔒</span>
                  <span>Single Attempt Only</span>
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
                className="w-full sm:w-auto px-6 py-3.5 bg-emerald-600 hover:bg-emerald-700 text-white rounded-xl font-semibold shadow-md shadow-emerald-100 hover:shadow-lg transition-all text-sm flex items-center justify-center gap-2"
              >
                <span>View My Assessment Scorecard</span>
                <span>&rarr;</span>
              </Link>
              <Link
                href="/dashboard"
                className="w-full sm:w-auto px-6 py-3.5 bg-indigo-600 hover:bg-indigo-700 text-white rounded-xl font-semibold shadow-md shadow-indigo-100 hover:shadow-lg transition-all text-sm flex items-center justify-center gap-2"
              >
                <span>Go to Dashboard</span>
              </Link>
            </>
          ) : activeTest ? (
            <Link
              href="/diagnostic/test"
              className="w-full sm:w-auto px-6 py-3.5 bg-amber-600 hover:bg-amber-700 text-white rounded-xl font-semibold shadow-md shadow-amber-100 hover:shadow-lg transition-all text-sm flex items-center justify-center gap-2"
            >
              <span>Resume Diagnostic Test</span>
              <span>&rarr;</span>
            </Link>
          ) : (
            <Link
              href="/diagnostic/test"
              className="w-full sm:w-auto px-6 py-3.5 bg-indigo-600 hover:bg-indigo-700 text-white rounded-xl font-semibold shadow-md shadow-indigo-100 hover:shadow-lg transition-all text-sm flex items-center justify-center gap-2"
            >
              <span>Start Diagnostic Benchmark (30 Questions)</span>
              <span>&rarr;</span>
            </Link>
          )}

          <Link
            href="/onboarding"
            className="w-full sm:w-auto px-5 py-3.5 bg-slate-100 hover:bg-slate-200 text-slate-700 rounded-xl font-semibold transition-all text-sm"
          >
            Review Profile
          </Link>
        </div>
      </div>
    </div>
  );
}
