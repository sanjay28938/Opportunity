"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { curriculumApi } from "@/lib/api";
import { enforceRoleAccess } from "@/lib/auth";
import {
  CurriculumDay,
  Concept,
  TodaysDrillResponse,
  StudentPathResponse,
  TaskAttemptResponse,
  QuickCheckQuestion,
  QuickCheckQuestionGradedResult,
} from "@/types/curriculum";
import TopicPillarsModal from "@/components/curriculum/TopicPillarsModal";
import TaskCard from "@/components/curriculum/TaskCard";
import {
  ArrowLeft,
  ArrowRight,
  BookOpen,
  CheckCircle2,
  Check,
  Clock,
  Code2,
  HelpCircle,
  MessageSquare,
  Sparkles,
  AlertCircle,
  Compass,
} from "lucide-react";

export default function TodayDrillPage() {
  const router = useRouter();
  const [drillSummary, setDrillSummary] = useState<TodaysDrillResponse | null>(null);
  const [studentPath, setStudentPath] = useState<StudentPathResponse | null>(null);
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
  const [quizGradeError, setQuizGradeError] = useState<{ qId: number; message: string } | null>(null);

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

      // 1. Fetch Today's Drill Summary + Academic Path
      const [summary, pathSummary]: [TodaysDrillResponse, StudentPathResponse | null] = await Promise.all([
        curriculumApi.getTodayDrill(),
        curriculumApi.getStudentPath().catch(() => null),
      ]);
      setDrillSummary(summary);
      setStudentPath(pathSummary);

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
    if (!enforceRoleAccess(router, ["student", "head_admin"])) return;
    loadTodayDrill();
  }, [router]);

  const handleSelectQuizOption = (qId: number, optIdx: number) => {
    if (gradingResults[qId]) return; // already graded
    setSelectedAnswers((prev) => ({ ...prev, [qId]: optIdx }));
    if (quizGradeError?.qId === qId) {
      setQuizGradeError(null);
    }
  };

  const handleGradeQuizQuestion = async (q: QuickCheckQuestion) => {
    const selectedIdx = selectedAnswers[q.id];
    if (selectedIdx === undefined) return;

    try {
      setGradingQId(q.id);
      setQuizGradeError(null);
      const res: QuickCheckQuestionGradedResult = await curriculumApi.gradeQuickCheck(q.id, selectedIdx);
      setGradingResults((prev) => ({ ...prev, [q.id]: res }));
    } catch (err: any) {
      setQuizGradeError({ qId: q.id, message: err.message || "Failed to grade question. Please try again." });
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
      <div className="min-h-screen bg-slate-50 text-slate-900 flex items-center justify-center p-4">
        <div className="flex flex-col items-center gap-3">
          <div className="w-10 h-10 border-4 border-indigo-600 border-t-transparent rounded-full animate-spin" />
          <span className="text-slate-600 text-sm font-medium">Loading Today&apos;s Drill...</span>
        </div>
      </div>
    );
  }

  if (!drillSummary?.has_active_plan) {
    return (
      <div className="min-h-screen bg-slate-50 text-slate-900 flex items-center justify-center p-6">
        <div className="bg-white border border-slate-200 rounded-3xl p-8 max-w-md text-center space-y-4 shadow-sm">
          <div className="w-14 h-14 mx-auto rounded-2xl bg-indigo-50 border border-indigo-100 flex items-center justify-center text-indigo-600">
            <Compass className="w-7 h-7" />
          </div>
          <h2 className="text-2xl font-bold text-slate-900">No Active Career Plan Found</h2>
          <p className="text-slate-600 text-sm leading-relaxed">
            Please complete your onboarding and diagnostic assessment to generate your personalized semester roadmap.
          </p>
          <div className="pt-2 flex flex-wrap items-center justify-center gap-2.5">
            <Link
              href="/dashboard"
              className="inline-flex items-center gap-2 px-5 py-2.5 bg-indigo-600 hover:bg-indigo-700 font-semibold text-white text-sm rounded-xl transition shadow-xs"
            >
              <span>Go to Dashboard</span>
              <ArrowRight className="w-4 h-4" />
            </Link>
            <Link
              href="/onboarding"
              className="inline-flex items-center gap-2 px-4 py-2.5 bg-white hover:bg-slate-50 border border-slate-200 font-semibold text-slate-700 text-sm rounded-xl transition"
            >
              <span>Complete Onboarding</span>
            </Link>
          </div>
        </div>
      </div>
    );
  }

  const weekNum = drillSummary.week_number || 1;
  const dayNum = drillSummary.day_number || 1;

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900 pb-24">
      
      {/* Top Banner Navigation */}
      <div className="border-b border-slate-200 bg-white/90 sticky top-16 z-30 backdrop-blur-md shadow-2xs">
        <div className="max-w-5xl mx-auto px-4 sm:px-6 py-3 flex flex-wrap items-center justify-between gap-2">
          <div className="flex items-center gap-2.5 text-xs font-semibold">
            <Link
              href="/dashboard"
              className="text-slate-500 hover:text-slate-900 transition flex items-center gap-1"
            >
              <ArrowLeft className="w-3.5 h-3.5" />
              <span>Dashboard</span>
            </Link>
            <span className="text-slate-300">/</span>
            <Link
              href="/curriculum"
              className="text-slate-500 hover:text-indigo-700 transition"
            >
              Semester Plan
            </Link>
            {drillSummary.plan_id && (
              <>
                <span className="text-slate-300">/</span>
                <Link
                  href={`/plan/${drillSummary.plan_id}/syllabus`}
                  className="text-slate-500 hover:text-indigo-700 transition"
                >
                  Full Syllabus
                </Link>
              </>
            )}
          </div>

          <div className="flex items-center gap-2">
            {studentPath && (
              <span className="hidden sm:inline-flex text-[11px] font-semibold text-slate-600 bg-slate-100 border border-slate-200 px-2.5 py-1 rounded-full">
                {studentPath.program_code} Sem {studentPath.current_semester || 1}/{studentPath.total_semesters || (studentPath.program_code === "MCA" ? 4 : 6)} &bull; {studentPath.weekly_study_hours || 10}h/wk
              </span>
            )}
            <Link
              href="/projects"
              className="text-xs font-semibold text-slate-700 hover:text-indigo-700 bg-white border border-slate-200 px-2.5 py-1 rounded-full transition"
            >
              Projects
            </Link>
            <span className="text-xs font-mono font-bold text-indigo-700 bg-indigo-50 border border-indigo-200 px-3 py-1 rounded-full">
              Week {weekNum} • Day {dayNum}
            </span>
          </div>
        </div>
      </div>

      <div className="max-w-5xl mx-auto px-4 sm:px-6 pt-6 space-y-8">
        
        {/* Week 1 Day 1 Beginner Welcome Banner */}
        {weekNum === 1 && dayNum === 1 && (
          <div className="bg-gradient-to-r from-emerald-50 via-teal-50 to-indigo-50 border border-emerald-200/90 rounded-2xl p-5 shadow-xs flex items-start gap-3.5">
            <div className="w-9 h-9 rounded-xl bg-emerald-100 text-emerald-700 flex items-center justify-center shrink-0 mt-0.5 shadow-2xs">
              <Sparkles className="w-5 h-5 text-emerald-600" />
            </div>
            <div>
              <h3 className="text-sm font-bold text-slate-900">
                Welcome to your first lesson! No prior coding experience required.
              </h3>
              <p className="text-xs text-slate-600 mt-1 leading-relaxed">
                Everything here begins from first principles with clear mental models, visual illustrations, and step-by-step guidance.
                Explore the core topics below at your own pace.
              </p>
            </div>
          </div>
        )}

        {/* Main Header Card */}
        <div className="bg-white border border-slate-200 rounded-3xl p-6 sm:p-8 space-y-4 shadow-xs">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div className="flex items-center gap-2.5">
              <span className="text-xs font-extrabold uppercase tracking-wider px-3 py-1 rounded-full bg-blue-50 border border-blue-200 text-blue-800">
                Week {weekNum} &bull; Day {dayNum}
                {studentPath ? ` • Set ${studentPath.current_set_number}/${studentPath.set_count}` : ""}
              </span>
              <span className="text-xs text-slate-600 font-medium inline-flex items-center gap-1">
                <Clock className="w-3.5 h-3.5 text-slate-400" />
                <span>{dayData?.estimated_minutes || 120} mins</span>
              </span>
            </div>

            <div className="flex items-center gap-2">
              <span
                className={`text-xs font-bold uppercase tracking-wider px-3 py-1 rounded-full border inline-flex items-center gap-1.5 ${
                  drillSummary.status === "on_track"
                    ? "bg-emerald-50 border-emerald-200 text-emerald-800"
                    : "bg-amber-50 border-amber-200 text-amber-800"
                }`}
              >
                {drillSummary.status === "on_track" ? (
                  <>
                    <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600" />
                    <span>On Track</span>
                  </>
                ) : (
                  <>
                    <AlertCircle className="w-3.5 h-3.5 text-amber-600" />
                    <span>{drillSummary.days_behind} Days Behind</span>
                  </>
                )}
              </span>
              {dayCompleted && (
                <span className="text-xs font-bold uppercase tracking-wider px-3 py-1 rounded-full bg-emerald-50 border border-emerald-300 text-emerald-800 inline-flex items-center gap-1">
                  <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600" />
                  <span>Day Completed!</span>
                </span>
              )}
            </div>
          </div>

          <div>
            <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight">
              {dayData?.title || drillSummary.day_title}
            </h1>
            <p className="text-slate-600 text-sm sm:text-base mt-1.5 leading-relaxed">
              <span className="text-indigo-600 font-semibold">Today&apos;s Core Goal:</span>{" "}
              {dayData?.goal || drillSummary.day_goal}
            </p>
          </div>
        </div>

        {/* ==================================================================== */}
        {/* 1. WHAT YOU HAVE LEARNED TODAY TOPICS                                */}
        {/* ==================================================================== */}
        <section className="space-y-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2.5 text-blue-700 font-bold uppercase text-xs tracking-wider">
              <span className="p-1.5 rounded-lg bg-blue-50 border border-blue-200 text-blue-600">
                <BookOpen className="w-4 h-4" />
              </span>
              <span>1. What You Have Learned Today: Core Topics</span>
            </div>
            <span className="text-xs text-slate-500 font-medium">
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
                  className="bg-white border border-slate-200 rounded-2xl p-5 flex flex-col justify-between hover:border-indigo-300 hover:shadow-xs transition space-y-4 shadow-2xs"
                >
                  <div className="space-y-2">
                    <div className="flex items-center justify-between text-[11px]">
                      <span className="font-mono text-indigo-700 font-bold uppercase bg-indigo-50 border border-indigo-100 px-2 py-0.5 rounded-md">
                        Topic {idx + 1}
                      </span>
                      <div className="flex items-center gap-1.5">
                        <span className="text-slate-500 font-medium inline-flex items-center gap-1">
                          <Clock className="w-3 h-3 text-slate-400" />
                          <span>{concept.estimated_minutes || 25}m</span>
                        </span>
                        {isDone && (
                          <span className="text-emerald-700 text-xs font-bold inline-flex items-center gap-0.5">
                            <Check className="w-3.5 h-3.5 text-emerald-600" />
                            <span>Done</span>
                          </span>
                        )}
                      </div>
                    </div>

                    <h3 className="text-base font-bold text-slate-900 line-clamp-2">
                      {concept.title}
                    </h3>

                    <div className="text-xs text-slate-600 leading-relaxed line-clamp-3">
                      {concept.content_blocks?.[0]?.type === "points"
                        ? (concept.content_blocks[0] as any).items?.[0]?.text
                        : "Master core invariants, theory principles, and executable code syntax."}
                    </div>
                  </div>

                  <div className="space-y-2.5 pt-3 border-t border-slate-100">
                    <div className="flex items-center justify-between text-[11px] font-medium text-slate-500">
                      <span className="inline-flex items-center gap-1">
                        <BookOpen className="w-3.5 h-3.5 text-indigo-500" />
                        <span>Deep-Dive Study:</span>
                      </span>
                      <span className="truncate max-w-[120px] font-mono text-slate-600">~25m Read</span>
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
                      className="w-full py-2.5 px-3 rounded-xl text-xs font-bold bg-indigo-600 hover:bg-indigo-700 text-white transition flex items-center justify-center gap-1.5 shadow-xs"
                    >
                      <span>Explore Theory, Code &amp; Drill</span>
                      <ArrowRight className="w-3.5 h-3.5" />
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
        <section className="bg-white border border-slate-200 rounded-3xl p-6 sm:p-8 space-y-6 shadow-xs">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-4 border-b border-slate-100">
            <div className="flex items-center gap-2.5 text-purple-700 font-bold uppercase text-xs tracking-wider">
              <span className="p-1.5 rounded-lg bg-purple-50 border border-purple-200 text-purple-600">
                <CheckCircle2 className="w-4 h-4" />
              </span>
              <span>2. Test Drill: Concept Verification Questions</span>
            </div>

            <div className="flex items-center gap-3">
              <span className="text-xs font-mono font-medium text-slate-600">
                Score: {correctCount} / {totalQuizQuestions} correct
              </span>
              {gradedCount === totalQuizQuestions && totalQuizQuestions > 0 && (
                <span className="text-xs font-bold px-2.5 py-0.5 rounded-full bg-emerald-50 border border-emerald-300 text-emerald-800 inline-flex items-center gap-1">
                  <Check className="w-3 h-3 text-emerald-600" />
                  <span>{correctCount >= Math.min(2, totalQuizQuestions) ? "Test Drill Passed" : "Needs Review"}</span>
                </span>
              )}
            </div>
          </div>

          {allQuickChecks.length === 0 ? (
            <p className="text-slate-500 text-sm">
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
                    className="p-5 rounded-2xl bg-slate-50/80 border border-slate-200 space-y-4"
                  >
                    <div className="flex items-center justify-between text-xs text-slate-500">
                      <span className="font-bold uppercase tracking-wider text-purple-700">
                        Question {idx + 1} • {topicTitle}
                      </span>
                      {graded && (
                        <span
                          className={`font-bold text-xs px-2.5 py-0.5 rounded-full border inline-flex items-center gap-1 ${
                            graded.is_correct
                              ? "bg-emerald-50 border-emerald-300 text-emerald-800"
                              : "bg-rose-50 border-rose-300 text-rose-800"
                          }`}
                        >
                          {graded.is_correct ? (
                            <>
                              <Check className="w-3 h-3 text-emerald-600" />
                              <span>Correct</span>
                            </>
                          ) : (
                            <>
                              <AlertCircle className="w-3 h-3 text-rose-600" />
                              <span>Incorrect</span>
                            </>
                          )}
                        </span>
                      )}
                    </div>

                    <h4 className="text-sm sm:text-base font-semibold text-slate-900 leading-relaxed">
                      {q.question}
                    </h4>

                    {/* Options */}
                    <div className="space-y-2">
                      {q.options.map((opt, optIdx) => {
                        const isSelected = selectedIdx === optIdx;
                        let optStyle = "border-slate-200 bg-white text-slate-800 hover:border-slate-300 hover:bg-slate-50/80";

                        if (graded) {
                          if (optIdx === graded.correct_option_index) {
                            optStyle = "border-emerald-300 bg-emerald-50 text-emerald-950 font-semibold shadow-2xs";
                          } else if (isSelected && !graded.is_correct) {
                            optStyle = "border-rose-300 bg-rose-50 text-rose-950";
                          } else {
                            optStyle = "border-slate-200/60 opacity-60 text-slate-500 bg-slate-50";
                          }
                        } else if (isSelected) {
                          optStyle = "border-purple-500 bg-purple-50 text-purple-950 font-semibold ring-1 ring-purple-400 shadow-2xs";
                        }

                        return (
                          <button
                            key={optIdx}
                            disabled={Boolean(graded)}
                            onClick={() => handleSelectQuizOption(q.id, optIdx)}
                            className={`w-full p-3 rounded-xl border text-left text-xs sm:text-sm transition flex items-start gap-3 ${optStyle}`}
                          >
                            <span className="font-mono text-xs uppercase px-1.5 py-0.5 rounded bg-slate-100 text-slate-700 border border-slate-200 mt-0.5">
                              {String.fromCharCode(65 + optIdx)}
                            </span>
                            <span className="leading-relaxed">{opt}</span>
                          </button>
                        );
                      })}
                    </div>

                    {/* In-app Quiz Grade Error Banner */}
                    {quizGradeError && quizGradeError.qId === q.id && (
                      <div className="p-3 bg-rose-50 border border-rose-200/80 rounded-xl text-xs text-rose-800 flex items-start gap-2">
                        <AlertCircle className="w-3.5 h-3.5 text-rose-600 shrink-0 mt-0.5" />
                        <span>{quizGradeError.message}</span>
                      </div>
                    )}

                    {/* Submit / Grade button */}
                    {!graded && selectedIdx !== undefined && (
                      <div className="pt-1">
                        <button
                          disabled={gradingQId === q.id}
                          onClick={() => handleGradeQuizQuestion(q)}
                          className="px-4 py-2 rounded-xl bg-purple-600 hover:bg-purple-700 text-white font-bold text-xs transition shadow-xs"
                        >
                          {gradingQId === q.id ? "Evaluating..." : "Check Answer"}
                        </button>
                      </div>
                    )}

                    {/* Explanation */}
                    {graded && graded.explanation && (
                      <div className="p-3.5 rounded-xl bg-purple-50/60 border border-purple-200 text-xs text-purple-950 space-y-1">
                        <span className="font-bold text-purple-800 block uppercase tracking-wider text-[10px]">
                          Explanation:
                        </span>
                        <p className="leading-relaxed">{graded.explanation}</p>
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
            <div className="flex items-center gap-2.5 text-emerald-700 font-bold uppercase text-xs tracking-wider">
              <span className="p-1.5 rounded-lg bg-emerald-50 border border-emerald-200 text-emerald-600">
                <Code2 className="w-4 h-4" />
              </span>
              <span>3. Code Test: Hands-on Programming Challenge</span>
            </div>
            <span className="text-xs text-slate-500 font-medium">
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
        <section className="bg-white border border-slate-200 rounded-3xl p-6 sm:p-8 space-y-5 shadow-xs">
          <div className="flex items-center gap-2.5 text-indigo-700 font-bold uppercase text-xs tracking-wider">
            <span className="p-1.5 rounded-lg bg-indigo-50 border border-indigo-200 text-indigo-600">
              <MessageSquare className="w-4 h-4" />
            </span>
            <span>Wrap-Up: Private Daily Reflection</span>
          </div>
          <p className="text-slate-600 text-xs sm:text-sm">
            Writing a 1-minute reflection cements memory retention. These answers remain private to you.
          </p>

          {error && (
            <div className="bg-rose-50 border border-rose-200 text-rose-800 text-xs p-3 rounded-xl flex items-center gap-2">
              <AlertCircle className="w-4 h-4 text-rose-600 shrink-0" />
              <span>{error}</span>
            </div>
          )}
          {reflectionSaved && (
            <div className="bg-emerald-50 border border-emerald-300 text-emerald-800 text-xs p-3 rounded-xl flex items-center gap-2">
              <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" />
              <span>Reflection recorded and Day {dayNum} marked completed!</span>
            </div>
          )}

          <div className="space-y-4">
            <div className="space-y-1.5">
              <label className="text-xs font-semibold text-slate-700">
                1. What was the most important concept or pattern you learned today?
              </label>
              <textarea
                rows={3}
                value={whatLearned}
                onChange={(e) => setWhatLearned(e.target.value)}
                placeholder="E.g., In Python variables don't hold values directly; they point to references in memory."
                className="w-full bg-white border border-slate-300 rounded-xl p-3 text-xs sm:text-sm text-slate-900 placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-500 transition"
              />
            </div>

            <div className="space-y-1.5">
              <label className="text-xs font-semibold text-slate-700">
                2. What confused you or caused a bug that you had to debug?
              </label>
              <textarea
                rows={3}
                value={whatConfused}
                onChange={(e) => setWhatConfused(e.target.value)}
                placeholder="E.g., Mutable default arguments retain state between function calls."
                className="w-full bg-white border border-slate-300 rounded-xl p-3 text-xs sm:text-sm text-slate-900 placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-500 transition"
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
              className="px-6 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-700 disabled:opacity-50 text-white font-bold text-xs sm:text-sm transition shadow-xs flex items-center gap-2"
            >
              <span>{dayCompleted ? "Day Completed" : submittingReflection ? "Saving..." : "Complete Day & Advance"}</span>
              {dayCompleted ? <Check className="w-4 h-4" /> : <ArrowRight className="w-4 h-4" />}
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
