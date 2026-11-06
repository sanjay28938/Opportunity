"use client";

import { useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import Link from "next/link";
import { diagnosticApi } from "@/lib/api";
import { isAuthenticated } from "@/lib/auth";
import { DiagnosticResult, StartingLevel } from "@/types";

export default function DiagnosticResultPage() {
  const params = useParams();
  const router = useRouter();
  const testId = Number(params?.id);

  const [result, setResult] = useState<DiagnosticResult | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!isAuthenticated()) {
      router.push("/login");
      return;
    }

    if (!testId || isNaN(testId)) {
      setError("Invalid diagnostic assessment identifier.");
      setLoading(false);
      return;
    }

    const loadResult = async () => {
      try {
        setLoading(true);
        const data = await diagnosticApi.getResult(testId);
        setResult(data);
      } catch (err: any) {
        console.error("Failed to load test result:", err);
        setError(err.message || "Failed to retrieve assessment scorecard.");
      } finally {
        setLoading(false);
      }
    };

    loadResult();
  }, [testId, router]);

  const getStartingLevelBadge = (level: StartingLevel) => {
    switch (level) {
      case "beginner":
        return {
          title: "Beginner Track",
          desc: "Focused on core syntax, fundamentals, and building problem-solving intuition.",
          badgeClass: "bg-emerald-50 text-emerald-800 border-emerald-200 ring-emerald-100",
          dotClass: "bg-emerald-500",
        };
      case "beginner_plus":
        return {
          title: "Beginner+ Track",
          desc: "Solid grasp of basics; ready for intermediate patterns, data structures, and APIs.",
          badgeClass: "bg-sky-50 text-sky-800 border-sky-200 ring-sky-100",
          dotClass: "bg-sky-500",
        };
      case "intermediate":
        return {
          title: "Intermediate Track",
          desc: "Strong domain competency; focusing on full lifecycle projects and system design.",
          badgeClass: "bg-indigo-50 text-indigo-800 border-indigo-200 ring-indigo-100",
          dotClass: "bg-indigo-500",
        };
      case "advanced":
        return {
          title: "Advanced Track",
          desc: "Top tier domain readiness; fast-tracking into interview-ready production projects.",
          badgeClass: "bg-purple-50 text-purple-800 border-purple-200 ring-purple-100",
          dotClass: "bg-purple-500",
        };
      default:
        return {
          title: "Standard Track",
          desc: "Domain calibrated.",
          badgeClass: "bg-slate-50 text-slate-800 border-slate-200 ring-slate-100",
          dotClass: "bg-slate-500",
        };
    }
  };

  if (loading) {
    return (
      <div className="min-h-[70vh] flex items-center justify-center text-slate-500">
        <div className="text-center">
          <div className="w-12 h-12 border-4 border-indigo-600 border-t-transparent rounded-full animate-spin mx-auto mb-4"></div>
          <p className="text-sm font-semibold text-slate-700">Analyzing assessment performance...</p>
          <p className="text-xs text-slate-400 mt-1">Calibrating starting tier and skill breakdown</p>
        </div>
      </div>
    );
  }

  if (error || !result) {
    return (
      <div className="max-w-xl mx-auto py-12 px-4">
        <div className="bg-white rounded-2xl border border-rose-200 p-8 shadow-sm text-center">
          <div className="w-12 h-12 bg-rose-50 text-rose-600 rounded-full flex items-center justify-center text-2xl mx-auto mb-4">
            ⚠️
          </div>
          <h2 className="text-lg font-bold text-slate-900 mb-2">Could Not Load Assessment Scorecard</h2>
          <p className="text-sm text-slate-600 mb-6">{error || "No result found."}</p>
          <Link
            href="/dashboard"
            className="px-5 py-2.5 bg-indigo-600 text-white rounded-xl text-sm font-semibold hover:bg-indigo-700"
          >
            Return to Dashboard
          </Link>
        </div>
      </div>
    );
  }

  const levelInfo = getStartingLevelBadge(result.starting_level);

  return (
    <div className="max-w-4xl mx-auto py-8 px-4">
      {/* Top Banner Card */}
      <div className="bg-white rounded-3xl border border-slate-200/80 shadow-sm p-6 sm:p-10 mb-8 relative overflow-hidden">
        <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-6 pb-6 border-b border-slate-100">
          <div>
            <div className="text-xs font-bold text-indigo-600 tracking-wider uppercase mb-1">
              Diagnostic Assessment Complete &bull; {result.domain_name}
            </div>
            <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight">
              Domain Readiness Scorecard
            </h1>
            <p className="text-xs text-slate-500 mt-1">
              Assessment Attempt ID #{result.test_id}
            </p>
          </div>

          {/* Primary Score Ring */}
          <div className="flex items-center gap-4 bg-slate-50 px-5 py-3.5 rounded-2xl border border-slate-200">
            <div className="text-right">
              <div className="text-xs font-semibold text-slate-500 uppercase tracking-wider">
                Overall Score
              </div>
              <div className="text-2xl font-black text-slate-900">
                {result.score} <span className="text-sm font-semibold text-slate-400">/ {result.total_questions}</span>
              </div>
            </div>
            <div className="w-12 h-12 rounded-xl bg-indigo-600 text-white flex items-center justify-center font-bold text-base shadow-sm">
              {Math.round(result.percentage)}%
            </div>
          </div>
        </div>

        {/* Assigned Starting Level Section */}
        <div className="mt-8">
          <div className="text-xs font-bold text-slate-400 uppercase tracking-wider mb-2">
            Calibrated Starting Level
          </div>
          <div className={`p-5 rounded-2xl border ring-4 transition-all ${levelInfo.badgeClass}`}>
            <div className="flex items-center gap-2.5 mb-1.5">
              <span className={`w-3 h-3 rounded-full ${levelInfo.dotClass}`}></span>
              <h2 className="text-xl font-bold text-slate-900">{levelInfo.title}</h2>
            </div>
            <p className="text-sm text-slate-600 leading-relaxed mb-3">
              {levelInfo.desc}
            </p>

            {/* Conflict Note if self-rating differed from starting test */}
            {result.conflict_note && (
              <div className="mt-3 p-3 bg-white/80 rounded-xl border border-indigo-100 text-xs text-indigo-900 flex items-start gap-2">
                <span>💡</span>
                <span>{result.conflict_note}</span>
              </div>
            )}
          </div>
        </div>

        {/* Difficulty Breakdown Tier Cards */}
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 mt-6">
          <div className="bg-slate-50 p-4 rounded-2xl border border-slate-200/80">
            <div className="flex items-center justify-between mb-1.5">
              <span className="text-xs font-bold text-slate-600 uppercase">Basic Tier</span>
              <span className="text-xs font-bold text-emerald-600">{result.score_basic * 10}%</span>
            </div>
            <div className="text-xl font-black text-slate-900 mb-2">
              {result.score_basic} <span className="text-xs font-semibold text-slate-400">/ 10</span>
            </div>
            <div className="w-full bg-slate-200 rounded-full h-1.5">
              <div
                className="bg-emerald-500 h-1.5 rounded-full"
                style={{ width: `${result.score_basic * 10}%` }}
              ></div>
            </div>
          </div>

          <div className="bg-slate-50 p-4 rounded-2xl border border-slate-200/80">
            <div className="flex items-center justify-between mb-1.5">
              <span className="text-xs font-bold text-slate-600 uppercase">Intermediate Tier</span>
              <span className="text-xs font-bold text-sky-600">{result.score_intermediate * 10}%</span>
            </div>
            <div className="text-xl font-black text-slate-900 mb-2">
              {result.score_intermediate} <span className="text-xs font-semibold text-slate-400">/ 10</span>
            </div>
            <div className="w-full bg-slate-200 rounded-full h-1.5">
              <div
                className="bg-sky-500 h-1.5 rounded-full"
                style={{ width: `${result.score_intermediate * 10}%` }}
              ></div>
            </div>
          </div>

          <div className="bg-slate-50 p-4 rounded-2xl border border-slate-200/80">
            <div className="flex items-center justify-between mb-1.5">
              <span className="text-xs font-bold text-slate-600 uppercase">Advanced Tier</span>
              <span className="text-xs font-bold text-violet-600">{result.score_advanced * 10}%</span>
            </div>
            <div className="text-xl font-black text-slate-900 mb-2">
              {result.score_advanced} <span className="text-xs font-semibold text-slate-400">/ 10</span>
            </div>
            <div className="w-full bg-slate-200 rounded-full h-1.5">
              <div
                className="bg-violet-500 h-1.5 rounded-full"
                style={{ width: `${result.score_advanced * 10}%` }}
              ></div>
            </div>
          </div>
        </div>

        {/* Anti-cheat Indicator & Advisory Note */}
        <div className="mt-8 pt-6 border-t border-slate-100 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 text-xs text-slate-500">
          <div className="flex items-center gap-2">
            <span>🛡️</span>
            <span>Tab switches recorded: <strong className="text-slate-700">{result.tab_switch_count}</strong></span>
          </div>
          <div className="text-slate-400 italic">
            {result.advisory_note}
          </div>
        </div>
      </div>

      {/* Skill Strengths & Weak Areas Grid (Only skills with >= 3 questions) */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-8">
        {/* Strengths Card */}
        <div className="bg-white rounded-2xl border border-emerald-100 p-6 shadow-sm">
          <div className="flex items-center gap-2 mb-4">
            <div className="w-8 h-8 rounded-lg bg-emerald-50 text-emerald-600 flex items-center justify-center font-bold text-sm">
              💪
            </div>
            <div>
              <h3 className="font-bold text-slate-900 text-sm">Demonstrated Strengths</h3>
              <p className="text-xs text-slate-500">&ge; 75% accuracy (evaluated with &ge; 3 questions)</p>
            </div>
          </div>

          {result.strengths.length > 0 ? (
            <div className="flex flex-wrap gap-2">
              {result.strengths.map((s, idx) => (
                <span
                  key={idx}
                  className="px-3 py-1.5 rounded-xl bg-emerald-50 text-emerald-700 border border-emerald-200 text-xs font-semibold"
                >
                  ✓ {s}
                </span>
              ))}
            </div>
          ) : (
            <p className="text-xs text-slate-400 italic">
              Foundational topics require structured reinforcement in your upcoming roadmap.
            </p>
          )}
        </div>

        {/* Weak Areas Card */}
        <div className="bg-white rounded-2xl border border-rose-100 p-6 shadow-sm">
          <div className="flex items-center gap-2 mb-4">
            <div className="w-8 h-8 rounded-lg bg-rose-50 text-rose-600 flex items-center justify-center font-bold text-sm">
              🎯
            </div>
            <div>
              <h3 className="font-bold text-slate-900 text-sm">Key Focus Areas</h3>
              <p className="text-xs text-slate-500">&lt; 50% accuracy (prioritized in learning roadmap)</p>
            </div>
          </div>

          {result.weak_areas.length > 0 ? (
            <div className="flex flex-wrap gap-2">
              {result.weak_areas.map((w, idx) => (
                <span
                  key={idx}
                  className="px-3 py-1.5 rounded-xl bg-rose-50 text-rose-700 border border-rose-200 text-xs font-semibold"
                >
                  ! {w}
                </span>
              ))}
            </div>
          ) : (
            <p className="text-xs text-slate-400 italic">
              No critical weak areas detected among evaluated domain skills!
            </p>
          )}
        </div>
      </div>

      {/* Primary CTA */}
      <div className="bg-indigo-600 rounded-3xl p-8 sm:p-10 text-white text-center shadow-lg shadow-indigo-100">
        <h2 className="text-2xl font-black mb-2">Ready to Build Your Career Roadmap?</h2>
        <p className="text-sm text-indigo-100 max-w-xl mx-auto mb-6">
          Your diagnostic benchmark has been saved. Your tailored curriculum will adapt to your starting level:{" "}
          <strong className="text-white capitalize">{result.starting_level.replace("_", " ")}</strong>.
        </p>
        <Link
          href="/dashboard"
          className="inline-flex items-center gap-2 px-8 py-4 bg-white text-indigo-700 hover:bg-slate-50 rounded-2xl font-bold text-sm shadow-md transition-all hover:scale-105"
        >
          <span>Go to My Dashboard</span>
          <span>&rarr;</span>
        </Link>
      </div>
    </div>
  );
}
