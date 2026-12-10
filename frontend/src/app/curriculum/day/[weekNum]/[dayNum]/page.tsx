"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import {
  Check,
  Lock,
  Clock,
  AlertCircle,
  AlertTriangle,
  Brain,
  Zap,
  Microscope,
  ArrowRight,
  CheckCircle2,
} from "lucide-react";
import { curriculumApi } from "@/lib/api";
import { enforceRoleAccess } from "@/lib/auth";
import { CurriculumDay, Concept, TodaysDrillResponse } from "@/types/curriculum";
import ConceptReader from "@/components/curriculum/ConceptReader";
import TaskCard from "@/components/curriculum/TaskCard";
import UnderstandingPulse from "@/components/curriculum/UnderstandingPulse";

export default function CurriculumDayRunnerPage() {
  const router = useRouter();
  const params = useParams();
  const weekNum = Number(params?.weekNum || 1);
  const dayNum = Number(params?.dayNum || 1);

  const [drillSummary, setDrillSummary] = useState<TodaysDrillResponse | null>(null);
  const [dayData, setDayData] = useState<CurriculumDay | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [completeError, setCompleteError] = useState<string | null>(null);

  // Active reading concept modal state
  const [activeConcept, setActiveConcept] = useState<Concept | null>(null);

  // Prepare checklist state
  const [checkedPrepareItems, setCheckedPrepareItems] = useState<Record<number, boolean>>({});

  // Reflection wrap-up state
  const [whatLearned, setWhatLearned] = useState("");
  const [whatConfused, setWhatConfused] = useState("");
  const [submittingReflection, setSubmittingReflection] = useState(false);
  const [reflectionSaved, setReflectionSaved] = useState(false);
  const [dayCompleted, setDayCompleted] = useState(false);

  const loadDay = async () => {
    try {
      setLoading(true);
      setError(null);

      const [summary, dayDetail] = await Promise.all([
        curriculumApi.getTodayDrill().catch(() => null),
        curriculumApi.getDay(weekNum, dayNum),
      ]);

      setDrillSummary(summary);
      setDayData(dayDetail);
      if (dayDetail.user_status === "completed") {
        setDayCompleted(true);
      }
    } catch (err: any) {
      setError(err.message || "Failed to load curriculum day.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (!enforceRoleAccess(router, ["student", "head_admin"])) return;
    loadDay();
  }, [weekNum, dayNum, router]);

  const handleConceptFinished = () => {
    setActiveConcept(null);
    loadDay();
  };

  const handleTogglePrepareItem = (idx: number) => {
    setCheckedPrepareItems((prev) => ({
      ...prev,
      [idx]: !prev[idx],
    }));
  };

  const areAllConceptsCompleted = () => {
    if (!dayData || !dayData.concepts || dayData.concepts.length === 0) return true;
    return dayData.concepts.every(
      (c) => c.user_status === "completed" || c.user_status === "needs_revision"
    );
  };

  const handleCompleteDay = async () => {
    if (!dayData) return;
    try {
      setSubmittingReflection(true);
      setCompleteError(null);
      if (whatLearned.trim() || whatConfused.trim()) {
        await curriculumApi.submitReflection(
          dayData.id,
          whatLearned.trim() || "Completed all daily tasks and concepts.",
          whatConfused.trim()
        );
        setReflectionSaved(true);
      }
      setDayCompleted(true);
      await loadDay();
    } catch (err: any) {
      setCompleteError(err.message || "Could not complete day. Please try again.");
    } finally {
      setSubmittingReflection(false);
    }
  };

  if (loading) {
    return (
      <div className="max-w-4xl mx-auto px-4 py-16 text-center">
        <div className="w-10 h-10 border-3 border-indigo-200 border-t-indigo-600 rounded-full animate-spin mx-auto mb-4" />
        <p className="text-sm font-semibold text-slate-600">Loading daily drill...</p>
      </div>
    );
  }

  if (error || !dayData) {
    return (
      <div className="max-w-2xl mx-auto px-4 py-16 text-center">
        <div className="p-6 bg-rose-50 border border-rose-200/80 rounded-2xl text-rose-800">
          <h2 className="text-base font-bold mb-2">Error Loading Drill</h2>
          <p className="text-sm mb-4">{error || "Day data not found."}</p>
          <div className="flex items-center justify-center gap-3">
            <Link
              href={`/curriculum/week/${weekNum}`}
              className="px-4 py-2 bg-rose-600 text-white rounded-lg text-xs font-semibold hover:bg-rose-700 transition"
            >
              Back to Week {weekNum}
            </Link>
            <Link
              href="/dashboard"
              className="px-4 py-2 bg-slate-100 text-slate-700 rounded-lg text-xs font-semibold hover:bg-slate-200 transition"
            >
              Dashboard
            </Link>
          </div>
        </div>
      </div>
    );
  }

  if (dayData.user_status === "locked") {
    return (
      <div className="max-w-2xl mx-auto px-4 py-16 text-center">
        <div className="bg-white rounded-2xl border border-slate-200/80 p-8 shadow-xs">
          <div className="w-12 h-12 rounded-2xl bg-slate-100 border border-slate-200 flex items-center justify-center mx-auto mb-3 text-slate-500">
            <Lock className="w-6 h-6" />
          </div>
          <h2 className="text-xl font-bold text-slate-900 mb-2">This Day is Locked</h2>
          <p className="text-sm text-slate-600 mb-6 max-w-md mx-auto">
            You must complete the previous days in order before unlocking Week {weekNum}, Day {dayNum}.
          </p>
          <div className="flex items-center justify-center gap-3">
            <Link
              href={`/curriculum/week/${weekNum}`}
              className="px-4 py-2.5 bg-indigo-600 text-white rounded-xl text-xs font-bold shadow-xs hover:bg-indigo-700 transition"
            >
              View Week {weekNum} Drills
            </Link>
            <Link
              href="/today"
              className="px-4 py-2.5 bg-slate-100 text-slate-700 hover:bg-slate-200 rounded-xl text-xs font-semibold transition"
            >
              Go to Today&apos;s Drill
            </Link>
          </div>
        </div>
      </div>
    );
  }

  const concepts = dayData.concepts || [];
  const tasks = dayData.tasks || [];
  const prepareItems = dayData.prepare_items || [];
  const recapQuestions = dayData.recap_questions || [];
  const completedConceptsCount = concepts.filter(
    (c) => c.user_status === "completed" || c.user_status === "needs_revision"
  ).length;
  const practiceUnlocked = areAllConceptsCompleted();

  return (
    <div className="max-w-4xl mx-auto px-4 py-8 pb-24 space-y-8">
      {/* Top Breadcrumb */}
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-2 text-xs text-slate-500">
          <Link href="/dashboard" className="hover:text-indigo-600 transition">
            Dashboard
          </Link>
          <span>/</span>
          <Link href="/curriculum" className="hover:text-indigo-600 transition">
            Curriculum
          </Link>
          <span>/</span>
          <Link href={`/curriculum/week/${weekNum}`} className="hover:text-indigo-600 transition">
            Week {weekNum}
          </Link>
          <span>/</span>
          <span className="text-slate-800 font-semibold">Day {dayNum}</span>
        </div>

        <div className="flex items-center gap-2 text-xs font-semibold">
          <Link
            href="/today"
            className="px-2.5 py-1 rounded-lg bg-indigo-50 text-indigo-700 border border-indigo-200 hover:bg-indigo-100 transition"
          >
            Today&apos;s Drill
          </Link>
          <Link
            href="/projects"
            className="px-2.5 py-1 rounded-lg bg-white text-slate-700 border border-slate-200 hover:bg-slate-50 transition"
          >
            Projects
          </Link>
        </div>
      </div>

      {/* Header & Pacing Card */}
      <div className="bg-white rounded-2xl border border-slate-200/80 p-6 sm:p-7 shadow-xs space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div className="space-y-1">
            <div className="flex items-center gap-2.5 flex-wrap">
              <span className="px-2.5 py-0.5 rounded-md text-xs font-bold uppercase tracking-wider bg-indigo-50 text-indigo-700">
                Week {weekNum} · Day {dayNum}
              </span>
              {drillSummary?.status === "on_track" ? (
                <span className="px-2.5 py-0.5 rounded-full text-xs font-bold bg-emerald-50 text-emerald-700 border border-emerald-200/80 flex items-center gap-1.5">
                  <span className="w-1.5 h-1.5 rounded-full bg-emerald-600" /> On Track
                </span>
              ) : drillSummary?.days_behind ? (
                <span className="px-2.5 py-0.5 rounded-full text-xs font-bold bg-amber-50 text-amber-700 border border-amber-200/80 flex items-center gap-1.5">
                  <AlertTriangle className="w-3.5 h-3.5 text-amber-600" /> {drillSummary.days_behind} Days Behind
                </span>
              ) : null}
              <span className="text-xs text-slate-500 flex items-center gap-1.5">
                <Clock className="w-3.5 h-3.5 text-slate-400" /> ~{dayData.estimated_minutes} mins
              </span>
            </div>
            <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight">
              {dayData.title}
            </h1>
          </div>

          {dayCompleted && (
            <div className="px-3 py-1.5 bg-emerald-50 text-emerald-800 border border-emerald-200 rounded-xl text-xs font-bold shrink-0 flex items-center gap-1.5 self-start sm:self-auto">
              <Check className="w-3.5 h-3.5 text-emerald-600" /> Day Complete
            </div>
          )}
        </div>

        <p className="text-sm text-slate-600 leading-relaxed border-t border-slate-100 pt-3">
          <strong>Daily Goal:</strong> {dayData.goal}
        </p>
      </div>

      {/* SECTION 1: PREPARE */}
      <div className="bg-white rounded-2xl border border-slate-200/80 p-6 shadow-xs space-y-5">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2.5">
            <span className="w-7 h-7 rounded-lg bg-indigo-50 text-indigo-600 flex items-center justify-center font-black text-xs">
              1
            </span>
            <h2 className="text-base font-bold text-slate-900 uppercase tracking-wide">
              Prepare: Environment &amp; Setup
            </h2>
          </div>
          <span className="text-xs text-slate-500 font-medium">
            {Object.values(checkedPrepareItems).filter(Boolean).length}/{prepareItems.length} Checked
          </span>
        </div>

        {prepareItems.length > 0 ? (
          <div className="space-y-2.5">
            {prepareItems.map((item, idx) => (
              <label
                key={idx}
                className="flex items-start gap-3 p-3 rounded-xl border border-slate-100 hover:bg-slate-50/80 cursor-pointer transition select-none"
              >
                <input
                  type="checkbox"
                  checked={Boolean(checkedPrepareItems[idx])}
                  onChange={() => handleTogglePrepareItem(idx)}
                  className="mt-0.5 rounded text-indigo-600 focus:ring-indigo-500 h-4 w-4"
                />
                <span
                  className={`text-xs leading-relaxed ${
                    checkedPrepareItems[idx]
                      ? "line-through text-slate-400"
                      : "text-slate-700 font-medium"
                  }`}
                >
                  {item}
                </span>
              </label>
            ))}
          </div>
        ) : (
          <p className="text-xs text-slate-500 italic">No setup required for today.</p>
        )}

        {/* Previous Day Recap (if Day > 1) */}
        {dayNum > 1 && recapQuestions.length > 0 && (
          <div className="p-4 bg-slate-50 rounded-xl border border-slate-200/80 space-y-3 mt-4">
            <h3 className="text-xs font-bold text-slate-800 uppercase tracking-wider flex items-center gap-1.5">
              <Brain className="w-3.5 h-3.5 text-indigo-600" /> Day {dayNum - 1} Recap Warm-Up
            </h3>
            <div className="space-y-2">
              {recapQuestions.map((q: any, idx: number) => (
                <div key={idx} className="text-xs text-slate-700 bg-white p-3 rounded-lg border border-slate-200">
                  <p className="font-semibold text-slate-800 mb-1">Q: {q.question}</p>
                  <p className="text-slate-500 text-[11px] font-mono bg-slate-50 p-2 rounded">
                    Key takeaway: {q.answer || q.takeaway || "Review core concept"}
                  </p>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>

      {/* SECTION 2: LEARN */}
      <div className="bg-white rounded-2xl border border-slate-200/80 p-6 shadow-xs space-y-5">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2.5">
            <span className="w-7 h-7 rounded-lg bg-indigo-50 text-indigo-600 flex items-center justify-center font-black text-xs">
              2
            </span>
            <div>
              <h2 className="text-base font-bold text-slate-900 uppercase tracking-wide">
                Learn: Core Concepts
              </h2>
              <p className="text-xs text-slate-500">
                Interactive theory, visualizer walkthroughs, worked programs, and server-graded quick checks.
              </p>
            </div>
          </div>
          <span className="text-xs font-bold text-indigo-600 bg-indigo-50 px-2.5 py-1 rounded-full shrink-0">
            {completedConceptsCount}/{concepts.length} Done
          </span>
        </div>

        <div className="grid grid-cols-1 gap-3.5">
          {concepts.map((concept, idx) => {
            const isDone = concept.user_status === "completed";
            const needsRev = concept.user_status === "needs_revision";

            return (
              <div
                key={concept.id}
                onClick={() => setActiveConcept(concept)}
                className={`p-4 rounded-xl border transition-all cursor-pointer flex items-center justify-between gap-4 ${
                  isDone
                    ? "border-emerald-200 bg-emerald-50/40 hover:bg-emerald-50"
                    : needsRev
                    ? "border-amber-200 bg-amber-50/40 hover:bg-amber-50"
                    : "border-slate-200 hover:border-indigo-300 hover:bg-indigo-50/20"
                }`}
              >
                <div className="space-y-1.5">
                  <div className="flex items-center gap-2 flex-wrap">
                    <span className="text-[11px] font-bold text-slate-500">
                      Concept #{idx + 1}
                    </span>
                    {concept.is_core && (
                      <span className="px-1.5 py-0.2 rounded text-[10px] font-black uppercase tracking-wider bg-indigo-100 text-indigo-800">
                        Core
                      </span>
                    )}
                    <span className="px-1.5 py-0.2 rounded text-[10px] font-bold bg-slate-100 text-slate-600 flex items-center gap-1">
                      <Zap className="w-3 h-3 text-slate-500" /> Short Lesson
                    </span>
                    <span className="px-1.5 py-0.2 rounded text-[10px] font-bold bg-indigo-50 text-indigo-600 flex items-center gap-1">
                      <Microscope className="w-3 h-3 text-indigo-600" /> Go Deeper
                    </span>
                    <span className="text-[10px] font-semibold text-slate-400">
                      ~{concept.estimated_minutes}m
                    </span>
                  </div>
                  <h3 className="text-sm font-bold text-slate-900">{concept.title}</h3>
                </div>

                <div className="flex items-center gap-2.5 shrink-0">
                  {isDone ? (
                    (concept.quick_checks?.length || 0) > 0 ? (
                      <span className="px-2.5 py-1 rounded-full text-xs font-bold bg-emerald-50 text-emerald-700 border border-emerald-200/80 flex items-center gap-1.5">
                        <Check className="w-3.5 h-3.5 text-emerald-600" /> Passed
                      </span>
                    ) : (
                      <span className="px-2.5 py-1 rounded-full text-xs font-bold bg-sky-50 text-sky-700 border border-sky-200/80 flex items-center gap-1.5">
                        <Check className="w-3.5 h-3.5 text-sky-600" /> Reviewed
                      </span>
                    )
                  ) : needsRev ? (
                    <span className="px-2.5 py-1 rounded-full text-xs font-bold bg-amber-50 text-amber-700 border border-amber-200/80 flex items-center gap-1.5">
                      <AlertTriangle className="w-3.5 h-3.5 text-amber-600" /> Review
                    </span>
                  ) : (
                    <span className="px-3 py-1 bg-indigo-600 hover:bg-indigo-700 text-white rounded-lg text-xs font-bold transition flex items-center gap-1 shadow-xs">
                      <span>Study</span>
                      <ArrowRight className="w-3.5 h-3.5" />
                    </span>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* SECTION 3: PRACTICE */}
      <div className="bg-white rounded-2xl border border-slate-200/80 p-6 shadow-xs space-y-5">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2.5">
            <span className="w-7 h-7 rounded-lg bg-indigo-50 text-indigo-600 flex items-center justify-center font-black text-xs">
              3
            </span>
            <div>
              <h2 className="text-base font-bold text-slate-900 uppercase tracking-wide">
                Practice: Hands-on Tasks
              </h2>
              <p className="text-xs text-slate-500">
                Write code, test against criteria, and unlock progressive hints.
              </p>
            </div>
          </div>
          {!practiceUnlocked && (
            <span className="text-xs font-bold text-amber-700 bg-amber-50 px-2.5 py-1 rounded-full flex items-center gap-1.5 border border-amber-200">
              <Lock className="w-3.5 h-3.5 text-amber-600" /> Complete Learn First
            </span>
          )}
        </div>

        {!practiceUnlocked ? (
          <div className="p-8 text-center bg-slate-50 rounded-xl border border-dashed border-slate-300">
            <div className="w-10 h-10 rounded-xl bg-slate-100 border border-slate-200 flex items-center justify-center mx-auto mb-2 text-slate-500">
              <Lock className="w-5 h-5" />
            </div>
            <h3 className="text-sm font-bold text-slate-800">Practice Tasks are Gated</h3>
            <p className="text-xs text-slate-500 max-w-sm mx-auto mt-1">
              Please review and complete all {concepts.length} concepts above to unlock your hands-on practice tasks.
            </p>
          </div>
        ) : (
          <div className="space-y-6">
            {tasks.map((task, idx) => (
              <TaskCard key={task.id} task={task} isUnlocked={true} taskNumber={idx + 1} />
            ))}
          </div>
        )}
      </div>

      {/* SECTION 4: WRAP-UP */}
      <div className="bg-white rounded-2xl border border-slate-200/80 p-6 shadow-xs space-y-5">
        <div className="flex items-center gap-2.5">
          <span className="w-7 h-7 rounded-lg bg-indigo-50 text-indigo-600 flex items-center justify-center font-black text-xs">
            4
          </span>
          <div>
            <h2 className="text-base font-bold text-slate-900 uppercase tracking-wide">
              Wrap-Up: Reflection &amp; Advance
            </h2>
            <p className="text-xs text-slate-500">
              Private student reflection (invisible to recruiters and peers).
            </p>
          </div>
        </div>

        <div className="space-y-4">
          {completeError && (
            <div className="p-3.5 bg-rose-50 border border-rose-200/80 rounded-xl text-xs text-rose-800 flex items-start gap-2">
              <AlertCircle className="w-4 h-4 text-rose-600 shrink-0 mt-0.5" />
              <span>{completeError}</span>
            </div>
          )}

          <div>
            <label className="block text-xs font-bold text-slate-700 mb-1">
              What I learned today:
            </label>
            <textarea
              value={whatLearned}
              onChange={(e) => setWhatLearned(e.target.value)}
              placeholder="e.g. Learned how variables, string slicing, and f-strings work..."
              className="w-full text-xs p-3 rounded-xl border border-slate-200 focus:outline-hidden focus:ring-2 focus:ring-indigo-500 text-slate-800"
              rows={3}
            />
          </div>

          <div>
            <label className="block text-xs font-bold text-slate-700 mb-1">
              What confused me or needs more practice:
            </label>
            <textarea
              value={whatConfused}
              onChange={(e) => setWhatConfused(e.target.value)}
              placeholder="e.g. Negative indices in slicing was tricky at first..."
              className="w-full text-xs p-3 rounded-xl border border-slate-200 focus:outline-hidden focus:ring-2 focus:ring-indigo-500 text-slate-800"
              rows={2}
            />
          </div>

          {reflectionSaved && (
            <div className="p-3 bg-emerald-50 text-emerald-800 text-xs font-semibold rounded-lg flex items-center gap-1.5 border border-emerald-200/80">
              <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" /> Reflection recorded privately.
            </div>
          )}

          {/* 1-Click Understanding Pulse on Day's Core Concepts */}
          {dayData.concepts && dayData.concepts.length > 0 && (
            <div className="pt-2 border-t border-slate-100">
              <UnderstandingPulse
                conceptId={dayData.concepts[0].id}
                conceptTitle={dayData.concepts[0].title}
                inline={true}
              />
            </div>
          )}

          <div className="flex flex-col sm:flex-row items-center justify-between gap-4 pt-2 border-t border-slate-100">
            <span className="text-xs text-slate-500">
              Completing this drill unlocks Day {dayNum + 1}.
            </span>
            <button
              onClick={handleCompleteDay}
              disabled={submittingReflection}
              className="w-full sm:w-auto px-6 py-3 bg-indigo-600 hover:bg-indigo-700 text-white rounded-xl font-bold text-xs shadow-xs transition disabled:opacity-50 flex items-center justify-center gap-2"
            >
              {submittingReflection ? (
                <>
                  <span className="w-3.5 h-3.5 border-2 border-white border-t-transparent rounded-full animate-spin" />
                  <span>Advancing...</span>
                </>
              ) : (
                <>
                  <Check className="w-4 h-4" />
                  <span>Complete Day {dayNum} Drill</span>
                  <ArrowRight className="w-4 h-4 ml-1" />
                </>
              )}
            </button>
          </div>
        </div>
      </div>

      {/* Quick links after completing day */}
      <div className="flex flex-wrap items-center justify-between gap-3 pt-2">
        <Link
          href={`/curriculum/week/${weekNum}`}
          className="text-xs font-semibold text-slate-600 hover:text-indigo-600 transition"
        >
          &larr; Back to Week {weekNum} Overview
        </Link>
        <div className="flex items-center gap-2.5">
          <Link
            href="/curriculum"
            className="px-3.5 py-2 rounded-xl bg-white border border-slate-200 text-xs font-semibold text-slate-700 hover:bg-slate-50 transition"
          >
            Spaced Revision &amp; Semester Plan
          </Link>
          <Link
            href="/projects"
            className="px-3.5 py-2 rounded-xl bg-indigo-50 border border-indigo-200 text-xs font-semibold text-indigo-700 hover:bg-indigo-100 transition"
          >
            Apply Skills in Projects &rarr;
          </Link>
        </div>
      </div>

      {/* Concept Reader Modal */}
      {activeConcept && (
        <ConceptReader
          concept={activeConcept}
          onClose={() => setActiveConcept(null)}
          onCompleted={() => handleConceptFinished()}
        />
      )}
    </div>
  );
}
