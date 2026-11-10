"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { curriculumApi } from "@/lib/api";
import {
  CurriculumDay,
  Concept,
  TodaysDrillResponse,
  TaskAttemptResponse,
  QuickCheckQuestion,
  QuickCheckQuestionGradedResult,
} from "@/types/curriculum";
import TopicPillarsModal from "@/components/curriculum/TopicPillarsModal";
import TaskCard from "@/components/curriculum/TaskCard";

export default function TodayDrillPage() {
  const router = useRouter();
  const [drillSummary, setDrillSummary] = useState<TodaysDrillResponse | null>(null);
  const [dayData, setDayData] = useState<CurriculumDay | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Active topic modal state (opens 4 pillars: Theory, Example, 3D Model, Real Problem)
  const [activeTopic, setActiveTopic] = useState<{
    concept: Concept;
    dayTitle: string;
    weekNum: number;
    dayNum: number;
  } | null>(null);

  // Section 2: Quick Check Quiz State (Test Drill)
  const [selectedAnswers, setSelectedAnswers] = useState<Record<number, number>>({});
  const [gradingResults, setGradingResults] = useState<Record<number, QuickCheckQuestionGradedResult>>({});
  const [gradingQId, setGradingQId] = useState<number | null>(null);

  // Section 4: Wrap-up Reflection state
  const [whatLearned, setWhatLearned] = useState("");
  const [whatConfused, setWhatConfused] = useState("");
  const [submittingReflection, setSubmittingReflection] = useState(false);
  const [reflectionSaved, setReflectionSaved] = useState(false);
  const [dayCompleted, setDayCompleted] = useState(false);

  const loadTodayDrill = async () => {
    try {
      setLoading(true);
      setError(null);

      // 1. Fetch Today's Drill Summary
      const summary: TodaysDrillResponse = await curriculumApi.getTodayDrill();
      setDrillSummary(summary);

      if (!summary.has_active_plan) {
        setLoading(false);
        return;
      }

      // 2. Fetch Day Detail for the target week & day
      const weekNum = summary.week_number || 1;
      const dayNum = summary.day_number || 1;
      const dayDetail: CurriculumDay = await curriculumApi.getDay(weekNum, dayNum);
      setDayData(dayDetail);
      if (dayDetail.user_status === "completed") {
        setDayCompleted(true);
      }
    } catch (err: any) {
      setError(err.message || "Failed to load today's drill.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadTodayDrill();
  }, []);

  const handleSelectQuizOption = (qId: number, optIdx: number) => {
    if (gradingResults[qId]) return; // already graded
    setSelectedAnswers((prev) => ({ ...prev, [qId]: optIdx }));
  };

  const handleGradeQuizQuestion = async (q: QuickCheckQuestion) => {
    const selectedIdx = selectedAnswers[q.id];
    if (selectedIdx === undefined) return;

    try {
      setGradingQId(q.id);
      const res: QuickCheckQuestionGradedResult = await curriculumApi.gradeQuickCheck(q.id, selectedIdx);
      setGradingResults((prev) => ({ ...prev, [q.id]: res }));
    } catch (err: any) {
      alert(err.message || "Failed to grade question.");
    } finally {
      setGradingQId(null);
    }
  };

  const handleAttemptSubmitted = (taskId: number, res: TaskAttemptResponse) => {
    if (!dayData) return;
    setDayData((prev) => {
      if (!prev) return prev;
      return {
        ...prev,
        tasks: prev.tasks.map((t) =>
          t.id === taskId
            ? {
                ...t,
                reference_solution: res.reference_solution,
                unlocked_hints: prev.tasks
                  .find((pt) => pt.id === taskId)
                  ?.unlocked_hints.filter((h) => h.hint_level <= res.unlocked_hint_level) || [],
              }
            : t
        ),
      };
    });
  };

  const handleCompleteDay = async () => {
    if (!dayData) return;
    if (whatLearned.trim().length < 5 || whatConfused.trim().length < 5) {
      setError("Please write at least a brief sentence for both reflection questions.");
      return;
    }

    try {
      setSubmittingReflection(true);
      setError(null);
      await curriculumApi.submitReflection(dayData.id, whatLearned, whatConfused);
      setReflectionSaved(true);
      setDayCompleted(true);
      setDayData((prev) => (prev ? { ...prev, user_status: "completed" } : prev));
    } catch (err: any) {
      setError(err.message || "Failed to submit reflection.");
    } finally {
      setSubmittingReflection(false);
    }
  };

  // Extract all quick check questions across today's concepts
  const allQuickChecks: { question: QuickCheckQuestion; topicTitle: string }[] = [];
  dayData?.concepts?.forEach((c) => {
    c.quick_checks?.forEach((q) => {
      allQuickChecks.push({ question: q, topicTitle: c.title });
    });
  });

  const totalQuizQuestions = allQuickChecks.length;
  const gradedCount = Object.keys(gradingResults).length;
  const correctCount = Object.values(gradingResults).filter((r) => r.is_correct).length;

  if (loading) {
    return (
      <div className="min-h-screen bg-slate-950 text-slate-100 flex items-center justify-center p-4">
        <div className="flex flex-col items-center gap-3">
          <div className="w-10 h-10 border-4 border-blue-500 border-t-transparent rounded-full animate-spin" />
          <span className="text-slate-400 text-sm font-medium">Loading Today&apos;s Drill...</span>
        </div>
      </div>
    );
  }

  if (!drillSummary?.has_active_plan) {
    return (
      <div className="min-h-screen bg-slate-950 text-slate-100 flex items-center justify-center p-6">
        <div className="bg-slate-900 border border-slate-800 rounded-3xl p-8 max-w-md text-center space-y-4 shadow-xl">
          <span className="text-4xl">🚀</span>
          <h2 className="text-2xl font-bold text-white">No Active Career Plan Found</h2>
          <p className="text-slate-400 text-sm leading-relaxed">
            Please complete your diagnostic onboarding to generate your personalized 6-month roadmap.
          </p>
          <div className="pt-2">
            <Link
              href="/dashboard"
              className="inline-block px-6 py-2.5 bg-blue-600 hover:bg-blue-500 font-semibold text-white text-sm rounded-xl transition"
            >
              Go to Dashboard
            </Link>
          </div>
        </div>
      </div>
    );
  }

  const weekNum = drillSummary.week_number || 1;
  const dayNum = drillSummary.day_number || 1;

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 pb-24">
      
      {/* Top Banner Navigation */}
      <div className="border-b border-slate-800/80 bg-slate-900/60 sticky top-0 z-30 backdrop-blur-md">
        <div className="max-w-5xl mx-auto px-4 sm:px-6 py-3.5 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <Link
              href="/dashboard"
              className="text-xs font-semibold text-slate-400 hover:text-white transition flex items-center gap-1"
            >
              <span>←</span>
              <span>Dashboard</span>
            </Link>
            <span className="text-slate-600">/</span>
            <Link
              href={drillSummary.plan_id ? `/plan/${drillSummary.plan_id}/syllabus` : "/curriculum"}
              className="text-xs font-semibold text-slate-400 hover:text-white transition"
            >
              Full 6-Month Syllabus
            </Link>
          </div>

          <div className="flex items-center gap-2">
            <span className="text-xs font-mono text-indigo-400 bg-indigo-950/60 border border-indigo-800/60 px-2.5 py-0.5 rounded-full">
              Week {weekNum} • Day {dayNum}
            </span>
          </div>
        </div>
      </div>

      <div className="max-w-5xl mx-auto px-4 sm:px-6 pt-6 space-y-8">
        
        {/* Main Header Card */}
        <div className="bg-slate-900 border border-slate-800 rounded-3xl p-6 sm:p-8 space-y-4 shadow-xl">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div className="flex items-center gap-2.5">
              <span className="text-xs font-extrabold uppercase tracking-wider px-3 py-1 rounded-full bg-blue-950 border border-blue-800/80 text-blue-300">
                Week {weekNum} • Day {dayNum} of 182
              </span>
              <span className="text-xs text-slate-400">
                ⏱️ {dayData?.estimated_minutes || 120} mins
              </span>
            </div>

            <div className="flex items-center gap-2">
              <span
                className={`text-xs font-bold uppercase tracking-wider px-3 py-1 rounded-full border ${
                  drillSummary.status === "on_track"
                    ? "bg-emerald-950/80 border-emerald-700 text-emerald-300"
                    : "bg-amber-950/80 border-amber-700 text-amber-300"
                }`}
              >
                {drillSummary.status === "on_track" ? "✓ On Track" : `⏳ ${drillSummary.days_behind} Days Behind`}
              </span>
              {dayCompleted && (
                <span className="text-xs font-bold uppercase tracking-wider px-3 py-1 rounded-full bg-emerald-900/60 border border-emerald-600 text-emerald-200">
                  Day Completed!
                </span>
              )}
            </div>
          </div>

          <div>
            <h1 className="text-2xl sm:text-3xl font-extrabold text-white tracking-tight">
              {dayData?.title || drillSummary.day_title}
            </h1>
            <p className="text-slate-300 text-sm sm:text-base mt-1.5 leading-relaxed">
              <span className="text-blue-400 font-semibold">Today&apos;s Core Goal:</span>{" "}
              {dayData?.goal || drillSummary.day_goal}
            </p>
          </div>
        </div>

        {/* ==================================================================== */}
        {/* 1. WHAT YOU HAVE LEARNED TODAY TOPICS                                */}
        {/* ==================================================================== */}
        <section className="space-y-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2.5 text-blue-400 font-bold uppercase text-xs tracking-wider">
              <span className="p-1 rounded-lg bg-blue-950 border border-blue-800 text-sm">📚</span>
              <span>1. What You Have Learned Today: Core Topics</span>
            </div>
            <span className="text-xs text-slate-400">
              {dayData?.concepts?.length || 0} Topics Scheduled
            </span>
          </div>

          <div className="grid gap-4 sm:grid-cols-3">
            {dayData?.concepts?.map((concept, idx) => {
              const visualBlock = concept.content_blocks?.find((b: any) => b.type === "visual") as any;
              const visId = visualBlock?.visualizer || (concept as any).visualizer || "variable_reference_memory";
              const isDone = concept.user_status === "completed";

              return (
                <div
                  key={concept.id}
                  className="bg-slate-900 border border-slate-800 rounded-2xl p-5 flex flex-col justify-between hover:border-slate-700 transition space-y-4 shadow-md"
                >
                  <div className="space-y-2">
                    <div className="flex items-center justify-between text-[11px]">
                      <span className="font-mono text-blue-400 font-bold uppercase">
                        Topic {idx + 1}
                      </span>
                      <div className="flex items-center gap-1.5">
                        <span className="text-slate-400">⏱️ {concept.estimated_minutes || 25}m</span>
                        {isDone && (
                          <span className="text-emerald-400 text-xs font-bold">✓ Done</span>
                        )}
                      </div>
                    </div>

                    <h3 className="text-base font-bold text-white line-clamp-2">
                      {concept.title}
                    </h3>

                    <div className="text-xs text-slate-400 leading-relaxed line-clamp-3">
                      {concept.content_blocks?.[0]?.type === "points"
                        ? (concept.content_blocks[0] as any).items?.[0]?.text
                        : "Master core invariants, theory principles, and executable code syntax."}
                    </div>
                  </div>

                  <div className="space-y-2.5 pt-2 border-t border-slate-800/80">
                    <div className="flex items-center justify-between text-[11px] font-mono text-blue-400">
                      <span>📖 Comprehensive Study:</span>
                      <span className="truncate max-w-[120px]">~25m Read</span>
                    </div>

                    <button
                      onClick={() =>
                        setActiveTopic({
                          concept,
                          dayTitle: dayData.title,
                          weekNum,
                          dayNum,
                        })
                      }
                      className="w-full py-2.5 px-3 rounded-xl text-xs font-bold bg-blue-600 hover:bg-blue-500 text-white transition flex items-center justify-center gap-1.5 shadow-md shadow-blue-600/30"
                    >
                      <span>Explore Theory, Code &amp; Drill</span>
                      <span>→</span>
                    </button>
                  </div>
                </div>
              );
            })}
          </div>
        </section>

        {/* ==================================================================== */}
        {/* 2. TEST DRILL (Server-Graded Quick Checks)                           */}
        {/* ==================================================================== */}
        <section className="bg-slate-900 border border-slate-800 rounded-3xl p-6 sm:p-8 space-y-6 shadow-xl">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-4 border-b border-slate-800">
            <div className="flex items-center gap-2.5 text-purple-400 font-bold uppercase text-xs tracking-wider">
              <span className="p-1 rounded-lg bg-purple-950 border border-purple-800 text-sm">📝</span>
              <span>2. Test Drill: Concept Verification Questions</span>
            </div>

            <div className="flex items-center gap-3">
              <span className="text-xs font-mono text-slate-400">
                Score: {correctCount} / {totalQuizQuestions} correct
              </span>
              {gradedCount === totalQuizQuestions && totalQuizQuestions > 0 && (
                <span className="text-xs font-bold px-2.5 py-0.5 rounded-full bg-emerald-950 border border-emerald-700 text-emerald-300">
                  {correctCount >= Math.min(2, totalQuizQuestions) ? "✓ Test Drill Passed" : "Needs Review"}
                </span>
              )}
            </div>
          </div>

          {allQuickChecks.length === 0 ? (
            <p className="text-slate-400 text-sm">
              All concepts for today verified. Proceed to the hands-on code test below.
            </p>
          ) : (
            <div className="space-y-6">
              {allQuickChecks.map(({ question: q, topicTitle }, idx) => {
                const graded = gradingResults[q.id];
                const selectedIdx = selectedAnswers[q.id];

                return (
                  <div
                    key={q.id}
                    className="p-5 rounded-2xl bg-slate-950/60 border border-slate-800 space-y-4 shadow-sm"
                  >
                    <div className="flex items-center justify-between text-xs text-slate-400">
                      <span className="font-bold uppercase tracking-wider text-purple-400">
                        Question {idx + 1} • {topicTitle}
                      </span>
                      {graded && (
                        <span
                          className={`font-bold text-xs px-2 py-0.5 rounded-full ${
                            graded.is_correct
                              ? "bg-emerald-950 border border-emerald-700 text-emerald-300"
                              : "bg-rose-950 border border-rose-800 text-rose-300"
                          }`}
                        >
                          {graded.is_correct ? "✓ Correct" : "✗ Incorrect"}
                        </span>
                      )}
                    </div>

                    <h4 className="text-sm sm:text-base font-semibold text-white leading-relaxed">
                      {q.question}
                    </h4>

                    {/* Options */}
                    <div className="space-y-2">
                      {q.options.map((opt, optIdx) => {
                        const isSelected = selectedIdx === optIdx;
                        let optStyle = "border-slate-800 bg-slate-900/60 text-slate-200 hover:border-slate-700";

                        if (graded) {
                          if (optIdx === graded.correct_option_index) {
                            optStyle = "border-emerald-600 bg-emerald-950/50 text-emerald-200 font-semibold";
                          } else if (isSelected && !graded.is_correct) {
                            optStyle = "border-rose-600 bg-rose-950/50 text-rose-200";
                          } else {
                            optStyle = "border-slate-800/40 opacity-50 text-slate-400";
                          }
                        } else if (isSelected) {
                          optStyle = "border-purple-500 bg-purple-950/50 text-purple-200 font-semibold ring-1 ring-purple-500";
                        }

                        return (
                          <button
                            key={optIdx}
                            disabled={Boolean(graded)}
                            onClick={() => handleSelectQuizOption(q.id, optIdx)}
                            className={`w-full p-3 rounded-xl border text-left text-xs sm:text-sm transition flex items-start gap-3 ${optStyle}`}
                          >
                            <span className="font-mono text-xs uppercase px-1.5 py-0.5 rounded bg-slate-800 text-slate-300 mt-0.5">
                              {String.fromCharCode(65 + optIdx)}
                            </span>
                            <span className="leading-relaxed">{opt}</span>
                          </button>
                        );
                      })}
                    </div>

                    {/* Submit / Grade button */}
                    {!graded && selectedIdx !== undefined && (
                      <div className="pt-1">
                        <button
                          disabled={gradingQId === q.id}
                          onClick={() => handleGradeQuizQuestion(q)}
                          className="px-4 py-2 rounded-xl bg-purple-600 hover:bg-purple-500 text-white font-bold text-xs transition shadow-md"
                        >
                          {gradingQId === q.id ? "Evaluating..." : "Check Answer"}
                        </button>
                      </div>
                    )}

                    {/* Explanation */}
                    {graded && graded.explanation && (
                      <div className="p-3.5 rounded-xl bg-slate-900 border border-slate-800 text-xs text-slate-300 space-y-1">
                        <span className="font-bold text-purple-400 block uppercase tracking-wider text-[10px]">
                          Explanation:
                        </span>
                        <p>{graded.explanation}</p>
                      </div>
                    )}
                  </div>
                );
              })}
            </div>
          )}
        </section>

        {/* ==================================================================== */}
        {/* 3. CODE TEST (Hands-on Practice & Sandboxed Auto-Grader)             */}
        {/* ==================================================================== */}
        <section className="space-y-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2.5 text-emerald-400 font-bold uppercase text-xs tracking-wider">
              <span className="p-1 rounded-lg bg-emerald-950 border border-emerald-800 text-sm">💻</span>
              <span>3. Code Test: Hands-on Programming Challenge</span>
            </div>
            <span className="text-xs text-slate-400">
              {dayData?.tasks?.length || 0} Challenge(s)
            </span>
          </div>

          <div className="space-y-6">
            {dayData?.tasks?.map((task) => (
              <TaskCard
                key={task.id}
                task={task}
                isUnlocked={true}
                onAttemptSubmitted={handleAttemptSubmitted}
              />
            ))}
          </div>
        </section>

        {/* ==================================================================== */}
        {/* 4. WRAP-UP (Daily Reflection & Complete Day)                         */}
        {/* ==================================================================== */}
        <section className="bg-slate-900 border border-slate-800 rounded-3xl p-6 sm:p-8 space-y-5 shadow-lg">
          <div className="flex items-center gap-2.5 text-indigo-400 font-bold uppercase text-xs tracking-wider">
            <span>📝</span>
            <span>Wrap-Up: Private Daily Reflection</span>
          </div>
          <p className="text-slate-400 text-xs sm:text-sm">
            Writing a 1-minute reflection cements memory retention. These answers remain private to you.
          </p>

          {error && (
            <div className="bg-rose-950/50 border border-rose-800 text-rose-300 text-xs p-3 rounded-lg">
              {error}
            </div>
          )}
          {reflectionSaved && (
            <div className="bg-emerald-950/50 border border-emerald-800 text-emerald-300 text-xs p-3 rounded-lg">
              ✓ Reflection recorded and Day {dayNum} marked completed!
            </div>
          )}

          <div className="space-y-4">
            <div className="space-y-1.5">
              <label className="text-xs font-semibold text-slate-300">
                1. What was the most important concept or pattern you learned today?
              </label>
              <textarea
                rows={3}
                value={whatLearned}
                onChange={(e) => setWhatLearned(e.target.value)}
                placeholder="E.g., In Python variables don't hold values directly; they point to references in memory."
                className="w-full bg-slate-950 border border-slate-800 rounded-xl p-3 text-xs sm:text-sm text-slate-200 placeholder-slate-600 focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500 transition"
              />
            </div>

            <div className="space-y-1.5">
              <label className="text-xs font-semibold text-slate-300">
                2. What confused you or caused a bug that you had to debug?
              </label>
              <textarea
                rows={3}
                value={whatConfused}
                onChange={(e) => setWhatConfused(e.target.value)}
                placeholder="E.g., Mutable default arguments retain state between function calls."
                className="w-full bg-slate-950 border border-slate-800 rounded-xl p-3 text-xs sm:text-sm text-slate-200 placeholder-slate-600 focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500 transition"
              />
            </div>
          </div>

          <div className="flex flex-wrap items-center justify-between gap-4 pt-2">
            <span className="text-xs text-slate-500">
              Completing this day advances your streak and unlocks the next day.
            </span>
            <button
              disabled={submittingReflection || dayCompleted}
              onClick={handleCompleteDay}
              className="px-6 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 text-white font-bold text-xs sm:text-sm transition shadow-md flex items-center gap-2"
            >
              <span>{dayCompleted ? "✓ Day Completed" : submittingReflection ? "Saving..." : "Complete Day & Advance"}</span>
              {!dayCompleted && <span>→</span>}
            </button>
          </div>
        </section>

      </div>

      {/* Active Topic Pillars Modal */}
      {activeTopic && (
        <TopicPillarsModal
          concept={activeTopic.concept}
          dayTitle={activeTopic.dayTitle}
          weekNum={activeTopic.weekNum}
          dayNum={activeTopic.dayNum}
          task={dayData?.tasks?.[0] || null}
          onClose={() => setActiveTopic(null)}
          onCompleted={() => {
            loadTodayDrill();
          }}
        />
      )}

    </div>
  );
}
