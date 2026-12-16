"use client";

import { useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import Link from "next/link";
import {
  Award,
  Target,
  TrendingUp,
  AlertCircle,
  CheckCircle2,
  Shield,
  ShieldCheck,
  Lightbulb,
  Layers,
  ArrowRight,
  Compass,
  Sparkles,
} from "lucide-react";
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
        // Error surfaced via UI state; not console-logged (M-SEC-15/P-SEC-21).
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
          badgeClass: "bg-emerald-50/60 text-emerald-900 border-emerald-200/90",
          dotClass: "bg-emerald-500",
        };
      case "beginner_plus":
        return {
          title: "Beginner+ Track",
          desc: "Solid grasp of basics; ready for intermediate patterns, data structures, and APIs.",
          badgeClass: "bg-sky-50/60 text-sky-900 border-sky-200/90",
          dotClass: "bg-sky-500",
        };
      case "intermediate":
        return {
          title: "Intermediate Track",
          desc: "Strong domain competency; focusing on full lifecycle projects and system design.",
          badgeClass: "bg-indigo-50/60 text-indigo-900 border-indigo-200/90",
          dotClass: "bg-indigo-500",
        };
      case "advanced":
        return {
          title: "Advanced Track",
          desc: "Top tier domain readiness; fast-tracking into interview-ready production projects.",
          badgeClass: "bg-violet-50/60 text-violet-900 border-violet-200/90",
          dotClass: "bg-violet-500",
        };
      default:
        return {
          title: "Standard Track",
          desc: "Domain calibrated baseline.",
          badgeClass: "bg-slate-50 text-slate-800 border-slate-200",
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
        <div className="bg-white rounded-2xl border border-rose-200 p-8 shadow-xs text-center">
          <div className="w-12 h-12 bg-rose-50 border border-rose-200 text-rose-600 rounded-2xl flex items-center justify-center text-xl mx-auto mb-4">
            <AlertCircle className="w-6 h-6" />
          </div>
          <h2 className="text-lg font-bold text-slate-900 mb-2">Could Not Load Assessment Scorecard</h2>
          <p className="text-sm text-slate-600 mb-6">{error || "No result found."}</p>
          <Link
            href="/dashboard"
            className="px-5 py-2.5 bg-indigo-600 text-white rounded-xl text-sm font-semibold hover:bg-indigo-700 transition-colors shadow-xs"
          >
            Return to Dashboard
          </Link>
        </div>
      </div>
    );
  }

  const isNotAssessed = result.evaluation_mode === "not_assessed";
  const isInconclusive = result.evaluation_mode === "inconclusive";
  const isScored = !isNotAssessed && !isInconclusive;

  const levelInfo = getStartingLevelBadge(result.starting_level);

  return (
    <div className="max-w-4xl mx-auto py-8 px-4">
      {/* Top Banner Card */}
      <div className="bg-white rounded-3xl border border-slate-200/80 shadow-xs p-6 sm:p-10 mb-8 relative overflow-hidden">
        <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-6 pb-6 border-b border-slate-100">
          <div>
            <div className="inline-flex items-center gap-1.5 text-xs font-semibold text-indigo-700 bg-indigo-50/80 px-2.5 py-0.5 rounded-full border border-indigo-200/70 mb-1.5">
              {isNotAssessed ? (
                <>
                  <Sparkles className="w-3 h-3 text-emerald-600 shrink-0" />
                  <span className="text-emerald-800 font-bold">Direct Beginner Entry &bull; {result.domain_name}</span>
                </>
              ) : isInconclusive ? (
                <>
                  <Compass className="w-3 h-3 text-sky-600 shrink-0" />
                  <span className="text-sky-800 font-bold">Assessment Inconclusive &bull; {result.domain_name}</span>
                </>
              ) : (
                <>
                  <Compass className="w-3 h-3 text-indigo-600 shrink-0" />
                  <span>Diagnostic Assessment Complete &bull; {result.domain_name}</span>
                </>
              )}
            </div>
            <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight">
              {isNotAssessed ? "Day 1 Readiness Orientation" : "Domain Readiness Scorecard"}
            </h1>
            <p className="text-xs text-slate-500 mt-1">
              Attempt ID #{result.test_id} &bull; {result.domain_name} Track
            </p>
          </div>

          {/* Primary Score or Direct Entry Badge */}
          {isNotAssessed ? (
            <div className="flex items-center gap-3 bg-emerald-50 px-5 py-3.5 rounded-2xl border border-emerald-200 shadow-2xs">
              <div className="w-10 h-10 rounded-xl bg-emerald-100 text-emerald-700 flex items-center justify-center shrink-0">
                <Sparkles className="w-5 h-5 text-emerald-600" />
              </div>
              <div>
                <div className="text-[10px] font-bold text-emerald-800 uppercase tracking-wider">
                  Starting Mode
                </div>
                <div className="text-sm font-extrabold text-emerald-950">
                  Direct Beginner Entry
                </div>
                <div className="text-[11px] text-emerald-700">Unassessed &bull; Ready for Day 1</div>
              </div>
            </div>
          ) : isInconclusive ? (
            <div className="flex items-center gap-3 bg-sky-50 px-5 py-3.5 rounded-2xl border border-sky-200 shadow-2xs">
              <div className="w-10 h-10 rounded-xl bg-sky-100 text-sky-700 flex items-center justify-center shrink-0">
                <Compass className="w-5 h-5 text-sky-600" />
              </div>
              <div>
                <div className="text-[10px] font-bold text-sky-800 uppercase tracking-wider">
                  Diagnostic Status
                </div>
                <div className="text-sm font-extrabold text-sky-950">
                  Fundamentals Track
                </div>
                <div className="text-[11px] text-sky-700">Skipped without penalty</div>
              </div>
            </div>
          ) : (
            <div className="flex items-center gap-4 bg-slate-50/80 px-5 py-3.5 rounded-2xl border border-slate-200/80 shadow-2xs">
              <div className="text-right">
                <div className="text-xs font-semibold text-slate-500 uppercase tracking-wider">
                  Overall Score
                </div>
                <div className="text-2xl font-black text-slate-900 tracking-tight">
                  {result.score} <span className="text-sm font-semibold text-slate-400">/ {result.total_questions}</span>
                </div>
              </div>
              <div className="relative w-14 h-14 flex items-center justify-center shrink-0">
                <svg className="w-14 h-14 -rotate-90" viewBox="0 0 36 36">
                  <path
                    className="text-slate-200"
                    strokeWidth="3.5"
                    stroke="currentColor"
                    fill="none"
                    d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831"
                  />
                  <path
                    className="text-indigo-600 transition-all duration-1000 ease-out"
                    strokeDasharray={`${Math.round(result.percentage || 0)}, 100`}
                    strokeWidth="3.5"
                    strokeLinecap="round"
                    stroke="currentColor"
                    fill="none"
                    d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831"
                  />
                </svg>
                <span className="absolute text-xs font-black text-slate-900">{Math.round(result.percentage || 0)}%</span>
              </div>
            </div>
          )}
        </div>

        {/* Assigned Starting Level Section */}
        <div className="mt-8">
          <div className="text-xs font-bold text-slate-400 uppercase tracking-wider mb-2">
            Calibrated Starting Level
          </div>
          <div className={`p-5 rounded-2xl border transition-all ${levelInfo.badgeClass}`}>
            <div className="flex items-center gap-2.5 mb-1.5">
              <span className={`w-3 h-3 rounded-full ${levelInfo.dotClass}`}></span>
              <h2 className="text-xl font-bold text-slate-900">
                {isNotAssessed ? "Beginner Track (Direct Entry)" : isInconclusive ? "Beginner Track (Fundamentals Calibrated)" : levelInfo.title}
              </h2>
            </div>
            <p className="text-sm text-slate-600 leading-relaxed mb-3">
              {isNotAssessed
                ? `Welcome to Day 1! You selected direct beginner entry. Your curriculum begins with the foundational syntax and core primitives of ${result.domain_name}, assuming zero prior coding background.`
                : isInconclusive
                ? `All assessment questions were skipped with zero penalty to your score. Your learning path begins with core fundamentals to ensure complete conceptual confidence.`
                : levelInfo.desc}
            </p>

            {/* Conflict Note if self-rating differed from starting test */}
            {result.conflict_note && (
              <div className="mt-3 p-3 bg-white/90 rounded-xl border border-slate-200 text-xs text-slate-700 flex items-start gap-2 shadow-2xs">
                <Lightbulb className="w-4 h-4 text-amber-600 shrink-0 mt-0.5" />
                <span>{result.conflict_note}</span>
              </div>
            )}
          </div>
        </div>

        {/* Difficulty Breakdown Tier Cards or Orientation Card */}
        {isScored && result.total_questions >= 10 ? (
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 mt-6">
            <div className="bg-slate-50/80 p-4 rounded-2xl border border-slate-200/80 shadow-2xs">
              <div className="flex items-center justify-between mb-1.5">
                <span className="text-xs font-bold text-slate-600 uppercase">Basic Tier</span>
                <span className="text-xs font-bold text-emerald-600">{result.score_basic * 10}%</span>
              </div>
              <div className="text-xl font-black text-slate-900 mb-2">
                {result.score_basic} <span className="text-xs font-semibold text-slate-400">/ 10</span>
              </div>
              <div className="w-full bg-slate-200 rounded-full h-2 overflow-hidden">
                <div
                  className="bg-emerald-500 h-2 rounded-full transition-all duration-500"
                  style={{ width: `${result.score_basic * 10}%` }}
                ></div>
              </div>
            </div>

            <div className="bg-slate-50/80 p-4 rounded-2xl border border-slate-200/80 shadow-2xs">
              <div className="flex items-center justify-between mb-1.5">
                <span className="text-xs font-bold text-slate-600 uppercase">Intermediate Tier</span>
                <span className="text-xs font-bold text-sky-600">{result.score_intermediate * 10}%</span>
              </div>
              <div className="text-xl font-black text-slate-900 mb-2">
                {result.score_intermediate} <span className="text-xs font-semibold text-slate-400">/ 10</span>
              </div>
              <div className="w-full bg-slate-200 rounded-full h-2 overflow-hidden">
                <div
                  className="bg-sky-500 h-2 rounded-full transition-all duration-500"
                  style={{ width: `${result.score_intermediate * 10}%` }}
                ></div>
              </div>
            </div>

            <div className="bg-slate-50/80 p-4 rounded-2xl border border-slate-200/80 shadow-2xs">
              <div className="flex items-center justify-between mb-1.5">
                <span className="text-xs font-bold text-slate-600 uppercase">Advanced Tier</span>
                <span className="text-xs font-bold text-violet-600">{result.score_advanced * 10}%</span>
              </div>
              <div className="text-xl font-black text-slate-900 mb-2">
                {result.score_advanced} <span className="text-xs font-semibold text-slate-400">/ 10</span>
              </div>
              <div className="w-full bg-slate-200 rounded-full h-2 overflow-hidden">
                <div
                  className="bg-violet-500 h-2 rounded-full transition-all duration-500"
                  style={{ width: `${result.score_advanced * 10}%` }}
                ></div>
              </div>
            </div>
          </div>
        ) : (
          <div className="mt-6 p-5 rounded-2xl bg-indigo-50/50 border border-indigo-100 flex items-start gap-3">
            <Sparkles className="w-5 h-5 text-indigo-600 shrink-0 mt-0.5" />
            <div>
              <div className="font-bold text-slate-900 text-sm mb-1">
                Foundational Learning Path Activated
              </div>
              <p className="text-xs text-slate-600 leading-relaxed">
                Your roadmap introduces core syntax, variables, and logic from first principles. Each topic features step-by-step theory, interactive visual mental models, code drills, and concept verification checks.
              </p>
            </div>
          </div>
        )}

        {/* Anti-cheat Indicator & Advisory Note */}
        {result.tab_switch_count > 0 && (
          <div className="mt-8 pt-6 border-t border-slate-100 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 text-xs text-slate-500">
            <div className="flex items-center gap-2">
              <ShieldCheck className="w-4 h-4 text-slate-500 shrink-0" />
              <span>Tab switches recorded: <strong className="text-slate-800">{result.tab_switch_count}</strong></span>
            </div>
            {result.advisory_note && (
              <div className="text-slate-500 italic">
                {result.advisory_note}
              </div>
            )}
          </div>
        )}
      </div>

      {/* Skill Competency Matrix Section (Real Backend Data) */}
      <div className="bg-white rounded-2xl border border-slate-200/80 p-6 sm:p-8 shadow-xs mb-8">
        <div className="flex items-center gap-3 mb-1">
          <div className="w-9 h-9 rounded-xl bg-indigo-50 border border-indigo-100 text-indigo-600 flex items-center justify-center shrink-0">
            <Layers className="w-4 h-4 text-indigo-600" />
          </div>
          <div>
            <h3 className="font-bold text-slate-900 text-base">Skill Competency Overview</h3>
            <p className="text-xs text-slate-500">Domain skills and mastery tracking</p>
          </div>
        </div>

        {isScored && result.skill_scores && result.skill_scores.length > 0 ? (
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3.5 mt-5">
            {result.skill_scores.map((skill, idx) => {
              const badge =
                skill.label === "strong"
                  ? { text: "Strong", bg: "bg-emerald-50 text-emerald-700 border-emerald-200", icon: CheckCircle2 }
                  : skill.label === "weak"
                  ? { text: "Focus Area", bg: "bg-rose-50 text-rose-700 border-rose-200", icon: AlertCircle }
                  : skill.label === "mixed"
                  ? { text: "Mixed", bg: "bg-amber-50 text-amber-700 border-amber-200", icon: Layers }
                  : { text: "Calibrated", bg: "bg-slate-50 text-slate-600 border-slate-200", icon: Compass };

              const BadgeIcon = badge.icon;

              return (
                <div key={idx} className="bg-slate-50/70 rounded-xl p-4 border border-slate-200/80 flex flex-col justify-between">
                  <div className="flex items-start justify-between gap-2 mb-2">
                    <div>
                      <h4 className="text-sm font-bold text-slate-900">{skill.skill_name}</h4>
                      <span className="text-xs text-slate-500">
                        {skill.correct_count} of {skill.total_questions} correct ({Math.round(skill.percentage)}%)
                      </span>
                    </div>
                    <span className={`inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-[11px] font-semibold border ${badge.bg}`}>
                      <BadgeIcon className="w-3 h-3" />
                      <span>{badge.text}</span>
                    </span>
                  </div>
                  <div className="mt-2">
                    <div className="w-full bg-slate-200/80 rounded-full h-1.5 overflow-hidden">
                      <div
                        className={`h-1.5 rounded-full transition-all duration-300 ${
                          skill.percentage >= 75 ? "bg-emerald-500" : skill.percentage >= 50 ? "bg-amber-500" : "bg-rose-500"
                        }`}
                        style={{ width: `${Math.min(100, Math.max(0, skill.percentage))}%` }}
                      ></div>
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        ) : (
          <div className="mt-5 p-8 text-center bg-slate-50/60 rounded-xl border border-slate-200 text-slate-500">
            <Layers className="w-8 h-8 text-slate-400 mx-auto mb-2" />
            <p className="font-semibold text-slate-700 text-sm">
              {isNotAssessed ? "Direct Beginner Track Active" : "Foundational Track Active"}
            </p>
            <p className="text-xs text-slate-400 mt-1 max-w-md mx-auto">
              {isNotAssessed
                ? "Individual skill tests were bypassed. All domain competencies will be introduced systematically from zero as you complete daily lessons."
                : "All domain competencies will be covered step-by-step starting from foundational lessons."}
            </p>
          </div>
        )}
      </div>

      {/* Skill Strengths & Weak Areas Grid (Only for scored tests with >= 3 questions) */}
      {isScored && (result.strengths.length > 0 || result.weak_areas.length > 0) && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-8">
          {/* Strengths Card */}
          <div className="bg-white rounded-2xl border border-emerald-100 p-6 shadow-xs">
            <div className="flex items-center gap-2 mb-4">
              <div className="w-8 h-8 rounded-lg bg-emerald-50 text-emerald-600 flex items-center justify-center font-bold text-sm border border-emerald-200/70">
                <TrendingUp className="w-4 h-4 text-emerald-600" />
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
                    className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-emerald-50 text-emerald-700 border border-emerald-200 text-xs font-semibold"
                  >
                    <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600" />
                    <span>{s}</span>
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
          <div className="bg-white rounded-2xl border border-rose-100 p-6 shadow-xs">
            <div className="flex items-center gap-2 mb-4">
              <div className="w-8 h-8 rounded-lg bg-rose-50 text-rose-600 flex items-center justify-center font-bold text-sm border border-rose-200/70">
                <AlertCircle className="w-4 h-4 text-rose-600" />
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
                    className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-rose-50 text-rose-700 border border-rose-200 text-xs font-semibold"
                  >
                    <AlertCircle className="w-3.5 h-3.5 text-rose-600" />
                    <span>{w}</span>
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
      )}

      {/* Primary CTA */}
      <div className="bg-white rounded-3xl p-8 sm:p-10 border border-slate-200 shadow-xs text-center">
        <div className="w-12 h-12 rounded-2xl bg-indigo-50 border border-indigo-100 text-indigo-600 flex items-center justify-center mx-auto mb-4 shadow-2xs">
          <Sparkles className="w-6 h-6 text-indigo-600" />
        </div>
        <h2 className="text-2xl font-extrabold text-slate-900 tracking-tight mb-2">
          {isNotAssessed ? "Ready to Begin Week 1, Day 1?" : "Ready to Build Your Career Roadmap?"}
        </h2>
        <p className="text-sm text-slate-600 max-w-xl mx-auto mb-6">
          {isNotAssessed
            ? `Your track in ${result.domain_name} is set to Beginner. Start with your first daily drill!`
            : `Your diagnostic state has been saved. Your tailored curriculum is calibrated to your starting level: `}
          {!isNotAssessed && (
            <strong className="text-indigo-600 capitalize font-bold">{result.starting_level.replace("_", " ")}</strong>
          )}
        </p>
        <div className="flex flex-col sm:flex-row items-center justify-center gap-3">
          <Link
            href="/today"
            className="w-full sm:w-auto inline-flex items-center justify-center gap-2 px-8 py-3.5 bg-emerald-600 hover:bg-emerald-700 text-white rounded-xl font-bold text-sm shadow-xs transition-colors"
          >
            <span>Start Today&apos;s Lesson (Day 1)</span>
            <ArrowRight className="w-4 h-4" />
          </Link>
          <Link
            href="/dashboard"
            className="w-full sm:w-auto inline-flex items-center justify-center gap-2 px-8 py-3.5 bg-indigo-600 hover:bg-indigo-700 text-white rounded-xl font-bold text-sm shadow-xs transition-colors"
          >
            <span>Go to My Dashboard</span>
            <ArrowRight className="w-4 h-4" />
          </Link>
        </div>
      </div>
    </div>
  );
}
