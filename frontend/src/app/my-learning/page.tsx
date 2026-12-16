"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import { useRouter } from "next/navigation";
import { curriculumApi } from "@/lib/api";
import { enforceRoleAccess, getUser } from "@/lib/auth";
import {
  Concept,
  CurriculumDay,
  CurriculumWeek,
  QuickCheckQuestionGradedResult,
  StudentPathResponse,
  TodaysDrillResponse,
} from "@/types/curriculum";
import ConceptReader from "@/components/curriculum/ConceptReader";
import DayLearningWorkspace, { WorkspaceSelection } from "@/components/curriculum/DayLearningWorkspace";
import TaskCard from "@/components/curriculum/TaskCard";
import UnderstandingPulse from "@/components/curriculum/UnderstandingPulse";
import SpacedReviewQueueCard from "@/components/curriculum/SpacedReviewQueueCard";
import {
  AlertCircle,
  ArrowLeft,
  ArrowRight,
  BookOpen,
  CalendarDays,
  Check,
  CheckCircle2,
  ChevronDown,
  ChevronRight,
  Clock,
  GraduationCap,
  Layers,
  Lock,
  Play,
  Printer,
  RefreshCw,
  Sparkles,
  Target,
  Zap,
} from "lucide-react";

type View = "overview" | "today" | "week" | "day" | "syllabus";

const MONTH_PHASES = [
  { label: "Month 1", from: 1, to: 4 },
  { label: "Month 2", from: 5, to: 8 },
  { label: "Month 3", from: 9, to: 12 },
  { label: "Month 4", from: 13, to: 16 },
  { label: "Month 5", from: 17, to: 21 },
  { label: "Month 6", from: 22, to: 26 },
];

const VIEWS: { id: View; label: string; icon: typeof BookOpen }[] = [
  { id: "overview", label: "Overview", icon: Layers },
  { id: "today", label: "Today", icon: Zap },
  { id: "week", label: "Weekly Plan", icon: CalendarDays },
  { id: "syllabus", label: "Full Syllabus", icon: BookOpen },
];

function readQuery(): { view: View; week: number; day: number; plan?: number } {
  if (typeof window === "undefined") return { view: "overview", week: 1, day: 1 };
  const p = new URLSearchParams(window.location.search);
  const raw = p.get("view") as View | null;
  const view: View = raw && VIEWS.some(v => v.id === raw) ? raw : raw === "day" ? "day" : "overview";
  return {
    view,
    week: Math.min(26, Math.max(1, Number(p.get("week")) || 1)),
    day: Math.min(7, Math.max(1, Number(p.get("day")) || 1)),
    plan: Number(p.get("plan")) || undefined,
  };
}

function statusOf(day: CurriculumDay | undefined): "completed" | "in_progress" | "available" | "locked" {
  return day?.user_status || "locked";
}

function StatusBadge({ status }: { status: string }) {
  const labels: Record<string, string> = {
    completed: "Completed", in_progress: "In progress", available: "Available", locked: "Locked",
  };
  const style = status === "completed"
    ? "bg-emerald-50 text-emerald-700 border-emerald-200"
    : status === "in_progress"
      ? "bg-blue-50 text-blue-700 border-blue-200"
      : status === "available"
        ? "bg-violet-50 text-violet-700 border-violet-200"
        : "bg-slate-50 text-slate-500 border-slate-200";
  return (
    <span className={`inline-flex items-center gap-1 rounded-full border px-2.5 py-0.5 text-xs font-medium ${style}`}>
      {status === "locked" ? <Lock className="h-3 w-3" /> : status === "completed" ? <Check className="h-3 w-3" /> : null}
      {labels[status] || status}
    </span>
  );
}

export default function MyLearningPage() {
  const router = useRouter();
  const [view, setView] = useState<View>("overview");
  const [weekNum, setWeekNum] = useState(1);
  const [dayNum, setDayNum] = useState(1);
  const [planId, setPlanId] = useState<number | undefined>();
  const [weeks, setWeeks] = useState<CurriculumWeek[]>([]);
  const [path, setPath] = useState<StudentPathResponse | null>(null);
  const [today, setToday] = useState<TodaysDrillResponse | null>(null);
  const [dayData, setDayData] = useState<CurriculumDay | null>(null);
  const [activeConcept, setActiveConcept] = useState<Concept | null>(null);
  const [workspaceOpen, setWorkspaceOpen] = useState(false);
  const [workspaceInitialSelection, setWorkspaceInitialSelection] = useState<WorkspaceSelection | undefined>(undefined);
  const [phaseFrom, setPhaseFrom] = useState(1);
  const [phaseTo, setPhaseTo] = useState(4);
  const [learned, setLearned] = useState("");
  const [confused, setConfused] = useState("");
  const [reflectionDone, setReflectionDone] = useState(false);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);
  const [quizState, setQuizState] = useState<Record<number, QuickCheckQuestionGradedResult>>({});

  const syncUrl = useCallback((v: View, w: number, d: number, p?: number) => {
    const params = new URLSearchParams();
    if (v !== "overview") params.set("view", v);
    if (v === "week" || v === "day") params.set("week", String(w));
    if (v === "day") params.set("day", String(d));
    if (p) params.set("plan", String(p));
    const qs = params.toString();
    if (typeof window !== "undefined") {
      window.history.replaceState({}, "", `/my-learning${qs ? `?${qs}` : ""}`);
    }
  }, []);

  const loadWeeks = useCallback(async (domainId?: number) => {
    const data = await curriculumApi.getWeeks(domainId);
    setWeeks(data || []);
    return data || [];
  }, []);

  const loadDay = useCallback(async (w: number, d: number) => {
    const data = await curriculumApi.getDay(w, d);
    setDayData(data);
    setLearned("");
    setConfused("");
    setReflectionDone(data?.user_status === "completed");
    return data;
  }, []);

  const reload = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const currentUser = getUser();
      const shouldFetchStudentPath = currentUser?.role === "student";
      const [pathData, todayData] = await Promise.all([
        shouldFetchStudentPath ? curriculumApi.getStudentPath().catch(() => null) : Promise.resolve(null),
        curriculumApi.getTodayDrill().catch(() => null),
      ]);
      setPath(pathData);
      setToday(todayData);
      await loadWeeks(pathData?.domain_id);
      if (view === "today" && todayData?.week_number && todayData?.day_number) {
        setWeekNum(todayData.week_number);
        setDayNum(todayData.day_number);
        await loadDay(todayData.week_number, todayData.day_number);
      }
    } catch (err: any) {
      setError(err?.message || "Unable to load your learning plan.");
    } finally {
      setLoading(false);
    }
  }, [loadDay, loadWeeks, view]);

  useEffect(() => {
    if (!enforceRoleAccess(router, ["student", "head_admin"])) return;
    const q = readQuery();
    setView(q.view);
    setWeekNum(q.week);
    setDayNum(q.day);
    setPlanId(q.plan);
    if (q.view === "day") loadDay(q.week, q.day).catch(() => undefined);
  }, [router, loadDay]);

  useEffect(() => {
    if (!enforceRoleAccess(router, ["student", "head_admin"])) return;
    reload().catch(() => undefined);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [router]);

  useEffect(() => {
    if (view === "day" && weekNum && dayNum) loadDay(weekNum, dayNum).catch(() => undefined);
    if (view === "today" && today?.week_number && today?.day_number) {
      setWeekNum(today.week_number);
      setDayNum(today.day_number);
      loadDay(today.week_number, today.day_number).catch(() => undefined);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [view, weekNum, dayNum]);

  const completedDays = useMemo(
    () => weeks.reduce((n, w) => n + w.days.filter(d => d.user_status === "completed").length, 0),
    [weeks]
  );
  const totalDays = useMemo(() => weeks.reduce((n, w) => n + w.days.length, 0), [weeks]);
  const percent = totalDays ? Math.round((completedDays / totalDays) * 100) : 0;
  const selectedWeek = weeks.find(w => w.week_number === weekNum);
  const currentWeek = today?.week_number || weeks.find(w => w.days.some(d => d.user_status === "in_progress" || d.user_status === "available"))?.week_number || 1;
  const monthLabel = MONTH_PHASES.find(m => currentWeek >= m.from && currentWeek <= m.to)?.label || "Month 1";
  const concepts = dayData?.concepts || [];
  const tasks = dayData?.tasks || [];
  const allConceptsReady = concepts.length > 0 && concepts.every(c => c.user_status === "completed" || c.user_status === "needs_revision");
  const conceptTitleById = useMemo(() => {
    const map = new Map<string, string>();
    for (const w of weeks) {
      for (const d of w.days) {
        for (const c of d.concepts) {
          map.set(c.id, c.title);
        }
      }
    }
    return map;
  }, [weeks]);

  const selectSyllabusWeek = (targetWeek: number) => {
    const clamped = Math.min(Math.max(1, targetWeek), weeks.length || 26);
    const phase = MONTH_PHASES.find(m => clamped >= m.from && clamped <= m.to);
    if (phase) {
      setPhaseFrom(phase.from);
      setPhaseTo(phase.to);
    }
    setWeekNum(clamped);
  };

  const go = (v: View, w = weekNum, d = dayNum) => {
    setWorkspaceOpen(false);
    setView(v);
    setWeekNum(w);
    setDayNum(d);
    syncUrl(v, w, d, planId);
  };

  const startLearning = (initial?: WorkspaceSelection) => {
    setWorkspaceInitialSelection(initial);
    setWorkspaceOpen(true);
  };

  const openConcept = (concept: Concept) => {
    if ((view === "day" || view === "today") && dayData) {
      startLearning({ type: "concept", conceptId: concept.id });
      return;
    }
    setActiveConcept(concept);
  };

  const onConceptCompleted = async (_id: string, _status: string) => {
    if (!workspaceOpen) {
      setActiveConcept(null);
    }
    setNotice("Concept progress saved.");
    await loadDay(weekNum, dayNum);
  };

  const gradeQuiz = async (questionId: number, selected: number) => {
    try {
      const res = await curriculumApi.gradeQuickCheck(questionId, selected);
      setQuizState(prev => ({ ...prev, [questionId]: res }));
    } catch (err: any) {
      setNotice(err?.message || "Could not grade the answer.");
    }
  };

  const submitReflection = async () => {
    if (!dayData) return;
    if (learned.trim().length < 5 || confused.trim().length < 5) {
      setNotice("Write at least 5 characters in both reflection fields.");
      return;
    }
    setBusy(true);
    try {
      await curriculumApi.submitReflection(dayData.id, learned.trim(), confused.trim());
      setReflectionDone(true);
      setNotice("Reflection saved. Day marked complete.");
      await loadDay(weekNum, dayNum);
      await loadWeeks(path?.domain_id);
    } catch (err: any) {
      setNotice(err?.message || "Unable to save reflection.");
    } finally {
      setBusy(false);
    }
  };

  if (loading && !weeks.length) {
    return (
      <div className="space-y-6 min-w-0">
        <div className="rounded-2xl border border-slate-200/80 bg-white p-8 text-slate-600 shadow-2xs">
          Loading your learning journey...
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6 min-w-0">
      <header className="rounded-2xl border border-slate-200/80 bg-white p-5 sm:p-6 shadow-2xs">
        <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-4">
          <div className="min-w-0">
            <p className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wide text-indigo-600">
              <GraduationCap className="h-4 w-4 shrink-0" /> My Learning
            </p>
            <h1 className="mt-1 text-2xl font-bold text-slate-900 tracking-tight">Your complete semester journey</h1>
            <p className="mt-1 text-sm text-slate-600">
              {(path?.program_code || "Program")} · {path?.domain_name || "Selected domain"} · {monthLabel}, Week {currentWeek} of 26
            </p>
          </div>
          <div className="flex flex-col sm:items-end gap-2.5 shrink-0">
            <div className="min-w-52 rounded-xl border border-slate-200/80 bg-slate-50/80 p-3.5">
              <div className="flex items-center justify-between text-xs text-slate-600">
                <span>Semester progress</span><span className="font-semibold text-slate-900">{percent}%</span>
              </div>
              <div className="mt-2 h-2 overflow-hidden rounded-full bg-slate-200">
                <div className="h-full rounded-full bg-indigo-600" style={{ width: `${percent}%` }} />
              </div>
              <p className="mt-2 text-xs text-slate-500">{completedDays} of {totalDays} days completed</p>
            </div>
            <button
              type="button"
              onClick={() => reload().catch(() => undefined)}
              className="inline-flex items-center justify-center gap-1.5 rounded-xl border border-slate-200 bg-white px-3 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500"
            >
              <RefreshCw className="h-3.5 w-3.5 text-slate-500" /> Refresh data
            </button>
          </div>
        </div>
        <nav className="mt-4 pt-4 border-t border-slate-100 flex flex-wrap gap-2" aria-label="Learning sections">
          {VIEWS.map(v => {
            const Icon = v.icon;
            const active = view === v.id || (v.id === "today" && view === "day");
            return (
              <button
                key={v.id}
                type="button"
                onClick={() => go(v.id)}
                aria-current={active ? "page" : undefined}
                className={`inline-flex items-center gap-2 rounded-xl border px-3.5 py-2 text-sm font-medium transition focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 ${
                  active ? "border-indigo-200 bg-indigo-50 text-indigo-700" : "border-slate-200 bg-white text-slate-600 hover:bg-slate-50 hover:text-slate-900"
                }`}
              >
                <Icon className="h-4 w-4 shrink-0" />{v.label}
              </button>
            );
          })}
        </nav>
      </header>

      {notice && (
        <div className="flex items-center justify-between rounded-lg border border-blue-200 bg-blue-50 px-4 py-3 text-sm text-blue-800">
          <span>{notice}</span>
          <button type="button" onClick={() => setNotice(null)} aria-label="Dismiss" className="text-blue-600">×</button>
        </div>
      )}
      {error && (
        <div className="flex items-center gap-2 rounded-lg border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-800">
          <AlertCircle className="h-4 w-4" />{error}
        </div>
      )}

      {view === "overview" && (
        <section className="space-y-5">
          <div className="grid gap-4 md:grid-cols-3">
            <div className="rounded-xl border border-slate-200 bg-white p-4">
              <Target className="h-5 w-5 text-violet-600" />
              <p className="mt-2 text-sm font-semibold text-slate-900">Weekly target</p>
              <p className="text-sm text-slate-600">{path?.weekly_study_hours ?? 6} study hours · {path?.usable_weeks_per_semester || 26} study weeks</p>
            </div>
            <div className="rounded-xl border border-slate-200 bg-white p-4">
              <Clock className="h-5 w-5 text-violet-600" />
              <p className="mt-2 text-sm font-semibold text-slate-900">Today</p>
              <p className="text-sm text-slate-600">{today?.day_title || "No active plan"} · {today?.estimated_minutes || 150} min</p>
            </div>
            <div className="rounded-xl border border-slate-200 bg-white p-4">
              <Sparkles className="h-5 w-5 text-violet-600" />
              <p className="mt-2 text-sm font-semibold text-slate-900">Mastery</p>
              <p className="text-sm text-slate-600">{today?.completed_concepts_count || 0} of {today?.concepts_count || 0} concepts complete today</p>
            </div>
          </div>
          <div className="rounded-xl border border-slate-200 bg-white p-5">
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-semibold text-slate-900">Today&apos;s learning</h2>
              <button type="button" onClick={() => go("today")} className="inline-flex items-center gap-1 text-sm font-medium text-violet-700 focus:outline-none focus:ring-2 focus:ring-violet-400">
                Continue <ArrowRight className="h-4 w-4" />
              </button>
            </div>
            <p className="mt-1 text-sm text-slate-600">{today?.day_goal || "Start your semester plan to see today's lesson."}</p>
          </div>
          <SpacedReviewQueueCard />
        </section>
      )}

      {view === "today" && (
        <section className="space-y-5">
          <div className="rounded-xl border border-slate-200 bg-white p-5">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <p className="text-xs font-semibold uppercase tracking-wide text-violet-600">Week {today?.week_number || 1} · Day {today?.day_number || 1}</p>
                <h2 className="mt-1 text-xl font-semibold text-slate-900">{today?.day_title || "Today's drill"}</h2>
                <p className="mt-1 text-sm text-slate-600">{today?.day_goal}</p>
              </div>
              <StatusBadge status={today?.day_status || "locked"} />
            </div>
            <div className="mt-3 flex flex-wrap items-center justify-between gap-3">
              <div className="flex flex-wrap items-center gap-3 text-sm text-slate-500">
                {today && (
                  <span>
                    {today.status === "on_track" ? "You are on track." : `${today.days_behind} days behind.`} · {today.completed_concepts_count}/{today.concepts_count} concepts · {today.completed_tasks_count}/{today.tasks_count} tasks
                  </span>
                )}
                {dayData && (
                  <span className="inline-flex items-center gap-1 text-xs text-slate-500">
                    <Clock className="h-3.5 w-3.5" /> {dayData.estimated_minutes} min
                  </span>
                )}
              </div>
              {dayData && (
                <button
                  type="button"
                  onClick={() => startLearning()}
                  className="inline-flex items-center gap-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-700 px-3.5 py-1.5 text-xs font-semibold text-white shadow-xs transition focus:outline-none focus:ring-2 focus:ring-indigo-400 cursor-pointer"
                >
                  <Play className="h-3.5 w-3.5 fill-current" /> Start Learning
                </button>
              )}
            </div>
          </div>

          {dayData && (
            <>
              <div className="rounded-xl border border-slate-200 bg-white p-5">
                <h3 className="text-base font-semibold text-slate-900">Learn · {concepts.length} concepts</h3>
                <div className="mt-3 grid gap-2 md:grid-cols-2">
                  {concepts.map(c => (
                    <button key={c.id} type="button" onClick={() => openConcept(c)}
                      className="flex items-center justify-between rounded-lg border border-slate-200 bg-white px-3 py-2 text-left text-sm hover:bg-slate-50 focus:outline-none focus:ring-2 focus:ring-violet-400">
                      <span className="text-slate-800">{c.title}</span>
                      <StatusBadge status={c.user_status || "not_started"} />
                    </button>
                  ))}
                </div>
              </div>

              <div className="rounded-xl border border-slate-200 bg-white p-5">
                <h3 className="text-base font-semibold text-slate-900">Quick checks</h3>
                <div className="mt-3 space-y-4">
                  {concepts.flatMap(c => c.quick_checks.map(q => (
                    <div key={q.id} className="rounded-lg border border-slate-200 p-3">
                      <p className="text-sm font-medium text-slate-800">{q.question}</p>
                      <div className="mt-2 flex flex-wrap gap-2">
                        {q.options.map((opt, idx) => (
                          <button key={idx} type="button" onClick={() => gradeQuiz(q.id, idx)}
                            className="rounded-lg border border-slate-200 px-3 py-1.5 text-sm text-slate-700 hover:bg-violet-50 focus:outline-none focus:ring-2 focus:ring-violet-400">
                            {opt}
                          </button>
                        ))}
                      </div>
                      {quizState[q.id] && (
                        <p className={`mt-2 text-sm ${quizState[q.id].is_correct ? "text-emerald-700" : "text-rose-700"}`}>
                          {quizState[q.id].is_correct ? "Correct" : "Review this concept"} — {quizState[q.id].explanation}
                        </p>
                      )}
                    </div>
                  )))}
                </div>
              </div>

              <div className="rounded-xl border border-slate-200 bg-white p-5">
                <h3 className="text-base font-semibold text-slate-900">Practice · {tasks.length} tasks</h3>
                <div className="mt-3 space-y-3">
                  {tasks.map((t, i) => <TaskCard key={t.id} task={t} isUnlocked taskNumber={i + 1} domainId={path?.domain_id} />)}
                </div>
              </div>

              <div className="rounded-xl border border-slate-200 bg-white p-5">
                <h3 className="text-base font-semibold text-slate-900">Reflection</h3>
                <div className="mt-3 grid gap-3 md:grid-cols-2">
                  <textarea value={learned} onChange={e => setLearned(e.target.value)} rows={3} placeholder="What did you learn?"
                    className="w-full rounded-lg border border-slate-300 p-2 text-sm focus:outline-none focus:ring-2 focus:ring-violet-400" />
                  <textarea value={confused} onChange={e => setConfused(e.target.value)} rows={3} placeholder="What is still confusing?"
                    className="w-full rounded-lg border border-slate-300 p-2 text-sm focus:outline-none focus:ring-2 focus:ring-violet-400" />
                </div>
                <button type="button" onClick={submitReflection} disabled={busy || reflectionDone}
                  className="mt-3 inline-flex items-center gap-2 rounded-lg bg-violet-600 px-4 py-2 text-sm font-medium text-white disabled:opacity-50 focus:outline-none focus:ring-2 focus:ring-violet-400">
                  <CheckCircle2 className="h-4 w-4" />{reflectionDone ? "Day completed" : "Complete today's drill"}
                </button>
              </div>
            </>
          )}
        </section>
      )}

      {view === "week" && (
        <section className="space-y-6">
          <div className="rounded-2xl border border-slate-200/80 bg-white p-5 sm:p-6 shadow-2xs">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
              <div>
                <h2 className="text-lg sm:text-xl font-bold text-slate-900 tracking-tight">Weekly learning plan</h2>
                <p className="text-sm text-slate-600 mt-0.5">Select any week to inspect all seven scheduled days and jump into available lessons.</p>
              </div>
              <span className="inline-flex items-center self-start sm:self-auto rounded-full border border-slate-200 bg-slate-50 px-3 py-1 text-xs font-semibold text-slate-700 shrink-0">
                Week {weekNum} of {weeks.length || 26}
              </span>
            </div>
            <div className="mt-4 grid grid-cols-4 sm:grid-cols-7 lg:grid-cols-[repeat(13,minmax(0,1fr))] gap-2">
              {weeks.map(w => {
                const done = w.days.filter(d => d.user_status === "completed").length;
                const state = done === w.days.length && done > 0 ? "completed" : done > 0 ? "in_progress" : w.days.some(d => d.user_status === "available") ? "available" : "locked";
                const isSelected = weekNum === w.week_number;
                return (
                  <button
                    key={w.id}
                    type="button"
                    onClick={() => go("week", w.week_number, 1)}
                    aria-current={isSelected ? "true" : undefined}
                    className={`rounded-xl border px-2.5 py-2 text-center transition focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 ${
                      isSelected
                        ? "border-indigo-300 bg-indigo-50 text-indigo-700 shadow-2xs"
                        : state === "completed"
                          ? "border-emerald-200 bg-emerald-50/50 text-emerald-800 hover:bg-emerald-50"
                          : state === "available" || state === "in_progress"
                            ? "border-slate-200 bg-white text-slate-800 hover:border-indigo-200 hover:bg-slate-50"
                            : "border-slate-200/80 bg-slate-50/60 text-slate-500 hover:bg-slate-100/70"
                    }`}
                  >
                    <span className="block text-xs font-bold">W{w.week_number}</span>
                    <span className="block text-[11px] font-medium opacity-80">{done}/{w.days.length || 7}</span>
                    <span className="sr-only">{state}</span>
                  </button>
                );
              })}
            </div>
          </div>

          {selectedWeek && (
            <div className="rounded-2xl border border-slate-200/80 bg-white p-5 sm:p-6 shadow-2xs">
              <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-4 pb-5 border-b border-slate-100">
                <div className="min-w-0">
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="inline-flex items-center rounded-full border border-indigo-200 bg-indigo-50 px-2.5 py-0.5 text-xs font-semibold uppercase tracking-wide text-indigo-700">
                      Week {selectedWeek.week_number}
                    </span>
                    <span className="text-xs font-medium text-slate-500">
                      {selectedWeek.days.filter(d => d.user_status === "completed").length} of {selectedWeek.days.length} days completed
                    </span>
                  </div>
                  <h3 className="mt-2 text-lg sm:text-xl font-bold text-slate-900 tracking-tight">{selectedWeek.title}</h3>
                  <p className="mt-1 text-sm text-slate-600 leading-relaxed">{selectedWeek.goal}</p>
                </div>
                <div className="flex items-center gap-2 shrink-0">
                  <button
                    type="button"
                    disabled={weekNum <= 1}
                    onClick={() => go("week", weekNum - 1, 1)}
                    aria-label="Previous week"
                    className="inline-flex items-center gap-1.5 rounded-xl border border-slate-200 bg-white px-3 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-50 disabled:opacity-40 disabled:pointer-events-none focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500"
                  >
                    <ArrowLeft className="h-3.5 w-3.5" />
                    <span>Prev</span>
                  </button>
                  <button
                    type="button"
                    disabled={weekNum >= (weeks.length || 26)}
                    onClick={() => go("week", weekNum + 1, 1)}
                    aria-label="Next week"
                    className="inline-flex items-center gap-1.5 rounded-xl border border-slate-200 bg-white px-3 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-50 disabled:opacity-40 disabled:pointer-events-none focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500"
                  >
                    <span>Next</span>
                    <ArrowRight className="h-3.5 w-3.5" />
                  </button>
                </div>
              </div>

              <div className="mt-5 grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4 items-stretch">
                {selectedWeek.days.map((d, idx) => {
                  const totalDaysInWeek = selectedWeek.days.length;
                  const isSpanTablet = totalDaysInWeek % 2 === 1 && idx === totalDaysInWeek - 1;
                  const isSpanDesktop = totalDaysInWeek % 3 === 1 && idx === totalDaysInWeek - 1;
                  const spanClasses = `${isSpanTablet ? "md:col-span-2" : ""} ${isSpanDesktop ? "lg:col-span-3" : ""}`.trim();
                  const isLocked = d.user_status === "locked";
                  const isCompleted = d.user_status === "completed";

                  return (
                    <article
                      key={d.id}
                      className={`${spanClasses} h-full flex flex-col justify-between gap-4 rounded-2xl border p-5 transition ${
                        isLocked
                          ? "border-slate-200/80 bg-slate-50/75"
                          : isCompleted
                            ? "border-emerald-200/90 bg-emerald-50/20 shadow-2xs"
                            : "border-indigo-200/75 bg-white shadow-2xs hover:border-indigo-300"
                      }`}
                    >
                      <div className={isSpanDesktop ? "flex flex-col lg:flex-row lg:items-start lg:justify-between gap-4" : "space-y-2.5"}>
                        <div className="min-w-0 flex-1 space-y-2">
                          <div className="flex flex-wrap items-center justify-between gap-2">
                            <span
                              className={`inline-flex items-center gap-1.5 rounded-lg px-2.5 py-1 text-xs font-bold ${
                                isLocked
                                  ? "bg-slate-200/70 text-slate-600"
                                  : isCompleted
                                    ? "bg-emerald-100/80 text-emerald-800"
                                    : "bg-indigo-50 text-indigo-700"
                              }`}
                            >
                              Day {d.day_number}
                              {isSpanDesktop && <span className="font-medium opacity-80">· Weekly Consolidation</span>}
                            </span>
                            <StatusBadge status={d.user_status} />
                          </div>
                          <h4 className={`text-base font-bold leading-snug ${isLocked ? "text-slate-700" : "text-slate-900"}`}>
                            {d.title}
                          </h4>
                          <p className={`text-sm leading-relaxed ${isLocked ? "text-slate-500" : "text-slate-600"}`}>
                            {d.goal}
                          </p>
                        </div>
                      </div>

                      <div className="pt-3 border-t border-slate-200/70 flex flex-wrap items-center justify-between gap-3">
                        <div className="flex flex-wrap items-center gap-2 text-xs text-slate-500">
                          <span className="inline-flex items-center gap-1 rounded-md bg-slate-100/80 px-2 py-0.5 font-medium text-slate-600">
                            {d.concepts.length} concepts
                          </span>
                          <span className="inline-flex items-center gap-1 rounded-md bg-slate-100/80 px-2 py-0.5 font-medium text-slate-600">
                            {d.tasks.length} tasks
                          </span>
                          <span className="inline-flex items-center gap-1 text-slate-500">
                            <Clock className="h-3.5 w-3.5" />
                            {d.estimated_minutes} min
                          </span>
                        </div>
                        {!isLocked ? (
                          <button
                            type="button"
                            onClick={() => go("day", weekNum, d.day_number)}
                            className="inline-flex items-center gap-1.5 rounded-xl border border-indigo-200 bg-indigo-50 px-3 py-1.5 text-xs font-semibold text-indigo-700 hover:bg-indigo-100 transition focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500"
                          >
                            <span>Open Day</span>
                            <ChevronRight className="h-3.5 w-3.5" />
                          </button>
                        ) : (
                          <span className="inline-flex items-center gap-1.5 text-xs font-medium text-slate-500">
                            <Lock className="h-3.5 w-3.5" />
                            <span>Complete previous day to unlock</span>
                          </span>
                        )}
                      </div>
                    </article>
                  );
                })}
              </div>
            </div>
          )}
        </section>
      )}

      {view === "day" && (
        <section className="space-y-5">
          {!dayData ? (
            <div className="rounded-xl border border-slate-200 bg-white p-8 text-center text-slate-600">
              This day is locked or unavailable. <button type="button" onClick={() => go("week")} className="text-violet-700 underline">Back to weekly plan</button>
            </div>
          ) : (
            <>
              <div className="flex items-center justify-between">
                <button type="button" onClick={() => go("week")} className="inline-flex items-center gap-1 text-sm text-slate-600 focus:outline-none focus:ring-2 focus:ring-violet-400"><ArrowLeft className="h-4 w-4" /> Weekly plan</button>
                <div className="flex gap-2">
                  <button type="button" disabled={dayNum <= 1} onClick={() => go("day", weekNum, dayNum - 1)} className="rounded-lg border border-slate-200 p-2 disabled:opacity-40" aria-label="Previous day"><ArrowLeft className="h-4 w-4" /></button>
                  <button type="button" disabled={dayNum >= 7} onClick={() => go("day", weekNum, dayNum + 1)} className="rounded-lg border border-slate-200 p-2 disabled:opacity-40" aria-label="Next day"><ArrowRight className="h-4 w-4" /></button>
                </div>
              </div>
              <div className="rounded-xl border border-slate-200 bg-white p-5">
                <div className="flex items-start justify-between gap-3">
                  <div>
                    <p className="text-xs font-semibold uppercase tracking-wide text-violet-600">Week {weekNum} · Day {dayNum}</p>
                    <h2 className="mt-1 text-xl font-semibold text-slate-900">{dayData.title}</h2>
                    <p className="mt-1 text-sm text-slate-600">{dayData.goal}</p>
                    <div className="mt-3 flex flex-wrap items-center gap-3">
                      <p className="flex items-center gap-1 text-xs text-slate-500">
                        <Clock className="h-3.5 w-3.5" /> {dayData.estimated_minutes} min
                      </p>
                      <button
                        type="button"
                        onClick={() => startLearning()}
                        className="inline-flex items-center gap-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-700 px-3.5 py-1.5 text-xs font-semibold text-white shadow-xs transition focus:outline-none focus:ring-2 focus:ring-indigo-400 cursor-pointer"
                      >
                        <Play className="h-3.5 w-3.5 fill-current" /> Start Learning
                      </button>
                    </div>
                  </div>
                  <StatusBadge status={dayData.user_status} />
                </div>
                {dayData.prepare_items.length > 0 && (
                  <div className="mt-4 rounded-lg bg-slate-50 p-3">
                    <p className="text-sm font-semibold text-slate-800">Prepare</p>
                    <ul className="mt-1 list-disc pl-5 text-sm text-slate-600">{dayData.prepare_items.map((p, i) => <li key={i}>{p}</li>)}</ul>
                  </div>
                )}
              </div>

              <div className="rounded-xl border border-slate-200 bg-white p-5">
                <h3 className="text-base font-semibold text-slate-900">Learn · {concepts.length} concepts</h3>
                <div className="mt-3 space-y-2">
                  {concepts.map(c => (
                    <button key={c.id} type="button" onClick={() => openConcept(c)}
                      className="flex w-full items-center justify-between rounded-lg border border-slate-200 px-3 py-2 text-left text-sm hover:bg-slate-50 focus:outline-none focus:ring-2 focus:ring-violet-400">
                      <span className="text-slate-800">{c.title}</span>
                      <StatusBadge status={c.user_status || "not_started"} />
                    </button>
                  ))}
                </div>
              </div>

              <div className="rounded-xl border border-slate-200 bg-white p-5">
                <h3 className="text-base font-semibold text-slate-900">Practice · {tasks.length} tasks</h3>
                {!allConceptsReady && (
                  <p className="mt-2 flex items-center gap-2 rounded-lg bg-amber-50 p-2 text-sm text-amber-800"><Lock className="h-4 w-4" /> Complete or review every concept to unlock practice.</p>
                )}
                <div className="mt-3 space-y-3">
                  {tasks.map((t, i) => <TaskCard key={t.id} task={t} isUnlocked={allConceptsReady} taskNumber={i + 1} domainId={path?.domain_id} />)}
                </div>
              </div>

              <div className="rounded-xl border border-slate-200 bg-white p-5">
                <h3 className="text-base font-semibold text-slate-900">Reflection & mastery</h3>
                <div className="mt-3 grid gap-3 md:grid-cols-2">
                  <textarea value={learned} onChange={e => setLearned(e.target.value)} rows={3} placeholder="What did you learn?" className="w-full rounded-lg border border-slate-300 p-2 text-sm focus:outline-none focus:ring-2 focus:ring-violet-400" />
                  <textarea value={confused} onChange={e => setConfused(e.target.value)} rows={3} placeholder="What is still confusing?" className="w-full rounded-lg border border-slate-300 p-2 text-sm focus:outline-none focus:ring-2 focus:ring-violet-400" />
                </div>
                <div className="mt-3 flex flex-wrap items-center gap-3">
                  <button type="button" onClick={submitReflection} disabled={busy || reflectionDone}
                    className="inline-flex items-center gap-2 rounded-lg bg-violet-600 px-4 py-2 text-sm font-medium text-white disabled:opacity-50 focus:outline-none focus:ring-2 focus:ring-violet-400">
                    <CheckCircle2 className="h-4 w-4" />{reflectionDone ? "Day completed" : "Complete day"}
                  </button>
                  {concepts[0] && <UnderstandingPulse conceptId={concepts[0].id} conceptTitle={concepts[0].title} inline />}
                </div>
              </div>
            </>
          )}
        </section>
      )}

      {view === "syllabus" && (
        <section className="space-y-6">
          <div className="rounded-2xl border border-slate-200/80 bg-white p-5 sm:p-6 shadow-2xs">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
              <div>
                <h2 className="text-lg sm:text-xl font-bold text-slate-900 tracking-tight">Full semester syllabus</h2>
                <p className="text-sm text-slate-600 mt-0.5">
                  {weeks.length} weeks · {totalDays} days · {path?.domain_name || "Selected domain"}
                </p>
              </div>
              <button
                type="button"
                onClick={() => window.print()}
                className="inline-flex items-center self-start sm:self-auto gap-2 rounded-xl border border-slate-200 bg-white px-3.5 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-50 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500"
              >
                <Printer className="h-4 w-4 text-slate-500" />
                <span>Print Syllabus</span>
              </button>
            </div>
            <div className="mt-4 pt-4 border-t border-slate-100 flex flex-wrap gap-2">
              {MONTH_PHASES.map(m => {
                const isActivePhase = phaseFrom === m.from;
                return (
                  <button
                    key={m.label}
                    type="button"
                    onClick={() => {
                      setPhaseFrom(m.from);
                      setPhaseTo(m.to);
                      setWeekNum(m.from);
                    }}
                    aria-current={isActivePhase ? "true" : undefined}
                    className={`rounded-xl border px-3.5 py-1.5 text-xs font-semibold transition focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 ${
                      isActivePhase
                        ? "border-indigo-300 bg-indigo-50 text-indigo-700 shadow-2xs"
                        : "border-slate-200 bg-white text-slate-600 hover:bg-slate-50 hover:text-slate-900"
                    }`}
                  >
                    {m.label} (W{m.from}–{m.to})
                  </button>
                );
              })}
            </div>
          </div>

          <div className="rounded-2xl border border-slate-200/80 bg-white p-5 sm:p-6 shadow-2xs">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div className="flex flex-wrap gap-2">
                {weeks.filter(w => w.week_number >= phaseFrom && w.week_number <= phaseTo).map(w => {
                  const done = w.days.filter(d => d.user_status === "completed").length;
                  const isActiveWeek = weekNum === w.week_number;
                  return (
                    <button
                      key={w.id}
                      type="button"
                      onClick={() => setWeekNum(w.week_number)}
                      aria-current={isActiveWeek ? "true" : undefined}
                      className={`inline-flex items-center gap-1.5 rounded-xl border px-3 py-1.5 text-xs font-semibold transition focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 ${
                        isActiveWeek
                          ? "border-indigo-300 bg-indigo-50 text-indigo-700 shadow-2xs"
                          : "border-slate-200 bg-white text-slate-600 hover:bg-slate-50 hover:text-slate-900"
                      }`}
                    >
                      <span>Week {w.week_number}</span>
                      <span className="text-[11px] font-normal opacity-75">{done}/{w.days.length}</span>
                    </button>
                  );
                })}
              </div>
              <div className="flex items-center gap-2">
                <button
                  type="button"
                  disabled={weekNum <= 1}
                  onClick={() => selectSyllabusWeek(weekNum - 1)}
                  aria-label="Previous syllabus week"
                  className="inline-flex items-center gap-1 rounded-xl border border-slate-200 bg-white px-2.5 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-50 disabled:opacity-40 disabled:pointer-events-none focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500"
                >
                  <ArrowLeft className="h-3.5 w-3.5" />
                  <span>Prev</span>
                </button>
                <button
                  type="button"
                  disabled={weekNum >= (weeks.length || 26)}
                  onClick={() => selectSyllabusWeek(weekNum + 1)}
                  aria-label="Next syllabus week"
                  className="inline-flex items-center gap-1 rounded-xl border border-slate-200 bg-white px-2.5 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-50 disabled:opacity-40 disabled:pointer-events-none focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500"
                >
                  <span>Next</span>
                  <ArrowRight className="h-3.5 w-3.5" />
                </button>
              </div>
            </div>

            {selectedWeek && (
              <div className="mt-5 pt-5 border-t border-slate-100">
                <div className="flex flex-wrap items-center gap-2">
                  <span className="inline-flex items-center rounded-full border border-indigo-200 bg-indigo-50 px-2.5 py-0.5 text-xs font-semibold uppercase tracking-wide text-indigo-700">
                    Week {selectedWeek.week_number}
                  </span>
                  <span className="text-xs font-medium text-slate-500">
                    {selectedWeek.days.filter(d => d.user_status === "completed").length} of {selectedWeek.days.length} days completed
                  </span>
                </div>
                <h3 className="mt-2 text-lg sm:text-xl font-bold text-slate-900 tracking-tight">{selectedWeek.title}</h3>
                <p className="mt-1 text-sm text-slate-600 leading-relaxed">{selectedWeek.goal}</p>

                <div className="mt-5 grid grid-cols-1 md:grid-cols-2 gap-4 items-stretch">
                  {selectedWeek.days.map((d, idx) => {
                    const isUnpairedLast = selectedWeek.days.length % 2 === 1 && idx === selectedWeek.days.length - 1;
                    const isLocked = d.user_status === "locked";
                    const isCompleted = d.user_status === "completed";
                    const prereqEntries = d.concepts.flatMap(c =>
                      c.prerequisites.map(pid => ({
                        conceptTitle: c.title,
                        prereqId: pid,
                        prereqTitle: conceptTitleById.get(pid),
                      }))
                    );

                    return (
                      <article
                        key={d.id}
                        className={`${isUnpairedLast ? "md:col-span-2" : ""} h-full flex flex-col justify-between gap-4 rounded-2xl border p-5 transition ${
                          isLocked
                            ? "border-slate-200/80 bg-slate-50/75"
                            : isCompleted
                              ? "border-emerald-200/90 bg-emerald-50/20 shadow-2xs"
                              : "border-indigo-200/75 bg-white shadow-2xs"
                        }`}
                      >
                        <div className="space-y-3">
                          <div className="flex flex-wrap items-center justify-between gap-2">
                            <div className="flex flex-wrap items-center gap-2">
                              <span
                                className={`inline-flex items-center rounded-lg px-2.5 py-1 text-xs font-bold ${
                                  isLocked
                                    ? "bg-slate-200/70 text-slate-600"
                                    : isCompleted
                                      ? "bg-emerald-100/80 text-emerald-800"
                                      : "bg-indigo-50 text-indigo-700"
                                }`}
                              >
                                Day {d.day_number}
                              </span>
                              <span className="text-xs font-medium text-slate-500">
                                {d.concepts.length} concepts · {d.estimated_minutes} min
                              </span>
                            </div>
                            <StatusBadge status={d.user_status} />
                          </div>

                          <div>
                            <h4 className={`text-base font-bold leading-snug ${isLocked ? "text-slate-700" : "text-slate-900"}`}>
                              {d.title}
                            </h4>
                            <p className={`mt-1 text-sm leading-relaxed ${isLocked ? "text-slate-500" : "text-slate-600"}`}>
                              {d.goal}
                            </p>
                          </div>

                          <div className="pt-1">
                            <p className="text-[11px] font-semibold uppercase tracking-wider text-slate-500 mb-2">
                              Concepts ({d.concepts.length})
                            </p>
                            <ul className={`grid gap-2 ${isUnpairedLast ? "md:grid-cols-2" : "grid-cols-1"}`}>
                              {d.concepts.map((c, cIdx) => (
                                <li key={c.id} className="min-w-0">
                                  <button
                                    type="button"
                                    onClick={() => {
                                      setWeekNum(selectedWeek.week_number);
                                      setDayNum(d.day_number);
                                      setActiveConcept(c);
                                    }}
                                    className="w-full flex items-center justify-between gap-2.5 rounded-xl border border-slate-200/80 bg-white hover:border-indigo-300 hover:bg-indigo-50/40 px-3 py-2 text-left text-sm transition focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500"
                                  >
                                    <span className="flex items-start gap-2 min-w-0">
                                      <span className="mt-0.5 inline-flex h-5 w-5 shrink-0 items-center justify-center rounded-md bg-slate-100 text-[11px] font-semibold text-slate-600">
                                        {cIdx + 1}
                                      </span>
                                      <span className="text-sm font-medium text-slate-800 leading-snug">{c.title}</span>
                                    </span>
                                    <BookOpen className="h-3.5 w-3.5 text-slate-400 shrink-0" />
                                  </button>
                                </li>
                              ))}
                            </ul>

                            {prereqEntries.length > 0 && (
                              <details className="mt-3 group rounded-xl border border-slate-200/70 bg-slate-50/80 px-3 py-2 text-xs text-slate-600">
                                <summary className="flex items-center justify-between gap-2 cursor-pointer select-none font-medium text-slate-600 hover:text-slate-900 rounded-md focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500">
                                  <span>Prerequisites ({prereqEntries.length})</span>
                                  <ChevronDown className="h-3.5 w-3.5 text-slate-400 transition-transform group-open:rotate-180 shrink-0" />
                                </summary>
                                <ul className="mt-2 pt-2 border-t border-slate-200/70 space-y-1.5">
                                  {prereqEntries.map((item, pIdx) => (
                                    <li key={`${item.prereqId}-${pIdx}`} className="flex flex-wrap items-baseline justify-between gap-2">
                                      <span className="text-slate-700">
                                        {item.prereqTitle ? item.prereqTitle : "Prerequisite module"}
                                      </span>
                                      <code className="font-mono text-[11px] text-slate-500">{item.prereqId}</code>
                                    </li>
                                  ))}
                                </ul>
                              </details>
                            )}
                          </div>
                        </div>

                        <div className="pt-3 border-t border-slate-200/70 flex flex-wrap items-center justify-between gap-3">
                          <span className="text-xs font-medium text-slate-500">
                            {d.tasks.length} practice {d.tasks.length === 1 ? "task" : "tasks"}
                          </span>
                          {!isLocked ? (
                            <button
                              type="button"
                              onClick={() => go("day", selectedWeek.week_number, d.day_number)}
                              className="inline-flex items-center gap-1.5 rounded-xl border border-indigo-200 bg-indigo-50 px-3 py-1.5 text-xs font-semibold text-indigo-700 hover:bg-indigo-100 transition focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500"
                            >
                              <span>Open Day</span>
                              <ChevronRight className="h-3.5 w-3.5" />
                            </button>
                          ) : (
                            <span className="inline-flex items-center gap-1.5 text-xs font-medium text-slate-500">
                              <Lock className="h-3.5 w-3.5" />
                              <span>Complete previous day to unlock</span>
                            </span>
                          )}
                        </div>
                      </article>
                    );
                  })}
                </div>
              </div>
            )}
          </div>

          <div className="rounded-2xl border border-slate-200/80 bg-white p-5 sm:p-6 shadow-2xs print:block min-w-0">
            <h3 className="text-base font-bold text-slate-900">Complete 26-week matrix</h3>
            <div className="mt-3 overflow-x-auto">
              <table className="w-full text-left text-sm">
                <thead>
                  <tr className="border-b border-slate-200 text-xs uppercase text-slate-500">
                    <th className="py-2.5 pr-4">Week</th>
                    <th className="py-2.5 pr-4">Module</th>
                    <th className="py-2.5 pr-4">Core Topics</th>
                    <th className="py-2.5">Status</th>
                  </tr>
                </thead>
                <tbody>
                  {weeks.map(w => (
                    <tr key={w.id} className="border-b border-slate-100 hover:bg-slate-50/70">
                      <td className="py-2.5 pr-4 font-medium text-slate-800 whitespace-nowrap">
                        <button
                          type="button"
                          onClick={() => selectSyllabusWeek(w.week_number)}
                          className="text-indigo-700 hover:underline font-semibold focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 rounded"
                        >
                          W{w.week_number}
                        </button>
                      </td>
                      <td className="py-2.5 pr-4 font-medium text-slate-800">{w.title}</td>
                      <td className="py-2.5 pr-4 text-slate-600">{w.days.flatMap(d => d.concepts.map(c => c.title)).slice(0, 6).join(" · ")}</td>
                      <td className="py-2.5 whitespace-nowrap">
                        <StatusBadge status={w.days.every(d => d.user_status === "completed") ? "completed" : w.days.some(d => d.user_status === "available" || d.user_status === "in_progress") ? "available" : "locked"} />
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </section>
      )}

      {workspaceOpen && dayData && (
        <DayLearningWorkspace
          dayData={dayData}
          weekNum={weekNum}
          dayNum={dayNum}
          domainId={path?.domain_id}
          initialSelection={workspaceInitialSelection}
          onExit={() => setWorkspaceOpen(false)}
          onConceptCompleted={onConceptCompleted}
          learned={learned}
          confused={confused}
          onLearnedChange={setLearned}
          onConfusedChange={setConfused}
          onSubmitReflection={submitReflection}
          reflectionBusy={busy}
          reflectionDone={reflectionDone}
        />
      )}

      {activeConcept && !workspaceOpen && (
        <ConceptReader
          concept={activeConcept}
          onClose={() => setActiveConcept(null)}
          onCompleted={onConceptCompleted}
        />
      )}
    </div>
  );
}
