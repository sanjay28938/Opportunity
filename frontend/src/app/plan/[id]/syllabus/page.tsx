"use client";

import { useEffect, useState, useCallback, useMemo } from "react";
import { useParams, useRouter } from "next/navigation";
import Link from "next/link";
import { planApi, curriculumApi } from "@/lib/api";
import { isAuthenticated } from "@/lib/auth";
import { PlanResponse } from "@/types";
import { CurriculumWeek, CurriculumDay, Concept, DayTask, StudentPathResponse } from "@/types/curriculum";
import TopicPillarsModal from "@/components/curriculum/TopicPillarsModal";
import {
  Zap,
  Printer,
  Box,
  Calendar,
  Lock,
  CheckCircle2,
  BookOpen,
  Code2,
  Terminal,
  Clock,
  ArrowRight,
  ArrowLeft,
} from "lucide-react";

// 6 Month Milestone Phases
const MONTH_PHASES = [
  { month: 1, label: "Month 1: Logic & Core Fundamentals", weeks: [1, 2, 3, 4], badge: "Basic", color: "from-blue-600 to-cyan-600" },
  { month: 2, label: "Month 2: Data Structures & OOP", weeks: [5, 6, 7, 8], badge: "Basic → Intermediate", color: "from-indigo-600 to-blue-600" },
  { month: 3, label: "Month 3: Relational Databases & SQL", weeks: [9, 10, 11, 12], badge: "Intermediate", color: "from-violet-600 to-indigo-600" },
  { month: 4, label: "Month 4: Web APIs & Backend Systems", weeks: [13, 14, 15, 16], badge: "Intermediate → Advanced", color: "from-purple-600 to-pink-600" },
  { month: 5, label: "Month 5: Frontend Integration & DOM", weeks: [17, 18, 19, 20], badge: "Advanced", color: "from-fuchsia-600 to-purple-600" },
  { month: 6, label: "Month 6: Enterprise Architecture & DevOps", weeks: [21, 22, 23, 24, 25, 26], badge: "Pro / Production", color: "from-amber-600 to-rose-600" },
];

export default function DomainSyllabusPage() {
  const router = useRouter();
  const params = useParams();
  const planId = Number(params?.id);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [plan, setPlan] = useState<PlanResponse | null>(null);
  const [studentPath, setStudentPath] = useState<StudentPathResponse | null>(null);
  const [weeks, setWeeks] = useState<CurriculumWeek[]>([]);
  const [selectedWeekNum, setSelectedWeekNum] = useState<number>(1);

  // Active topic modal state (opens 4 pillars: Theory, Example, 3D Form Example, Real Problem)
  const [selectedTopic, setSelectedTopic] = useState<{
    concept: Concept;
    dayTitle: string;
    weekNum: number;
    dayNum: number;
    task?: DayTask | null;
  } | null>(null);

  const loadData = useCallback(async () => {
    if (!isAuthenticated()) {
      router.push("/login");
      return;
    }

    try {
      setLoading(true);
      setError(null);

      const [planData, pathData] = await Promise.all([
        !isNaN(planId) ? planApi.getPlan(planId).catch(() => null) : Promise.resolve(null),
        curriculumApi.getStudentPath().catch(() => null),
      ]);
      setStudentPath(pathData);

      let targetDomainId: number | undefined = undefined;
      if (planData?.target_role) {
        const r = planData.target_role.toLowerCase();
        if (r.includes("web") || r.includes("full stack") || r.includes("frontend")) {
          targetDomainId = 3;
        } else if (r.includes("java")) {
          targetDomainId = 1;
        } else if (r.includes("data") || r.includes("analyst")) {
          targetDomainId = 4;
        } else {
          targetDomainId = 2;
        }
      }

      let weeksData = await curriculumApi.getWeeks(targetDomainId).catch(() => []);
      if (!weeksData || weeksData.length === 0) {
        weeksData = await curriculumApi.getWeeks().catch(() => []);
      }

      setPlan(planData);
      setWeeks(weeksData);

      // Auto-select week that has in_progress or first available
      if (weeksData.length > 0) {
        const activeWeek = weeksData.find((w: CurriculumWeek) =>
          w.days?.some((d: CurriculumDay) => d.user_status === "in_progress" || d.user_status === "available")
        );
        if (activeWeek) {
          setSelectedWeekNum(activeWeek.week_number);
        } else {
          setSelectedWeekNum(1);
        }
      }
    } catch (err: any) {
      if (err.status === 401) {
        router.push("/login");
        return;
      }
      setError(err.message || "Failed to load syllabus.");
    } finally {
      setLoading(false);
    }
  }, [planId, router]);

  useEffect(() => {
    loadData();
  }, [loadData]);

  // Currently selected week data
  const currentWeek = useMemo(() => {
    return weeks.find((w: CurriculumWeek) => w.week_number === selectedWeekNum) || weeks[0];
  }, [weeks, selectedWeekNum]);

  // Overall progress statistics across 26 weeks
  const stats = useMemo(() => {
    const totalWeeks = weeks.length || 26;
    const totalDays = weeks.reduce((acc: number, w: CurriculumWeek) => acc + (w.days?.length || 0), 0);
    const completedDays = weeks.reduce(
      (acc: number, w: CurriculumWeek) => acc + (w.days?.filter((d: CurriculumDay) => d.user_status === "completed").length || 0),
      0
    );
    const totalConcepts = weeks.reduce(
      (acc: number, w: CurriculumWeek) => acc + (w.days?.reduce((cAcc: number, d: CurriculumDay) => cAcc + (d.concepts?.length || 0), 0) || 0),
      0
    );
    const percent = totalDays > 0 ? Math.round((completedDays / totalDays) * 100) : 0;
    return { totalWeeks, totalDays, completedDays, totalConcepts, percent };
  }, [weeks]);

  const handlePrint = () => {
    window.print();
  };

  if (loading) {
    return (
      <div className="max-w-5xl mx-auto py-24 px-4 text-center">
        <div className="w-12 h-12 border-4 border-indigo-600 border-t-transparent rounded-full animate-spin mx-auto mb-4" />
        <h2 className="text-xl font-bold text-slate-900">Loading Comprehensive Day-by-Day Syllabus...</h2>
        <p className="text-sm text-slate-500 mt-2">
          Organizing weeks, daily drills, core topics, and interactive visualizers...
        </p>
      </div>
    );
  }

  return (
    <div className="max-w-6xl mx-auto pb-24 px-4 sm:px-6 space-y-8 text-slate-900">
      
      {/* Top Header Breadcrumb & Actions */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pt-4 print:hidden">
        <div className="flex items-center gap-2 text-xs sm:text-sm font-semibold text-slate-500">
          <Link href="/dashboard" className="hover:text-indigo-600 transition">
            Dashboard
          </Link>
          <span>/</span>
          <Link href="/curriculum" className="hover:text-indigo-600 transition">
            Semester Plan
          </Link>
          <span>/</span>
          {plan && (
            <>
              <Link href={`/plan/${plan.id}`} className="hover:text-indigo-600 transition">
                Career Roadmap
              </Link>
              <span>/</span>
            </>
          )}
          <span className="text-slate-900 font-bold">Full Syllabus</span>
        </div>

        <div className="flex items-center gap-3">
          <Link
            href="/today"
            className="px-4 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-700 text-white text-xs font-bold transition flex items-center gap-1.5 shadow-xs"
          >
            <Zap className="w-3.5 h-3.5" />
            <span>Start Today&apos;s Drill</span>
          </Link>

          <button
            onClick={handlePrint}
            className="px-4 py-2 rounded-xl bg-white hover:bg-slate-50 text-slate-700 text-xs font-bold transition flex items-center gap-1.5 border border-slate-200/80 shadow-xs"
          >
            <Printer className="w-3.5 h-3.5 text-slate-500" />
            <span>Print / PDF</span>
          </button>
        </div>
      </div>

      {/* Main Syllabus Hero Card */}
      <div className="bg-white border border-slate-200/80 rounded-3xl p-6 sm:p-8 shadow-xs relative overflow-hidden">
        <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-6">
          <div className="space-y-3 max-w-2xl">
            <div className="flex flex-wrap items-center gap-2.5">
              <span className="px-3 py-1 rounded-full text-xs font-extrabold uppercase tracking-wider bg-indigo-50 border border-indigo-200 text-indigo-700">
                {studentPath
                  ? `${studentPath.program_code} Sem ${studentPath.current_semester || 1}/${studentPath.total_semesters || (studentPath.program_code === "MCA" ? 4 : 6)} Syllabus`
                  : "Semester Mastery Syllabus"}
              </span>
              <span className="px-3 py-1 rounded-full text-xs font-semibold bg-emerald-50 border border-emerald-200 text-emerald-700">
                Basic → Pro Progression
              </span>
              <span className="text-xs text-slate-500 font-mono">
                {plan?.target_role || "Full Stack Developer"}
              </span>
            </div>

            <h1 className="text-2xl sm:text-4xl font-extrabold text-slate-900 tracking-tight">
              Day-by-Day Comprehensive Learning &amp; Practice Engine
            </h1>

            <p className="text-slate-600 text-sm sm:text-base leading-relaxed">
              Every single day features <strong className="text-slate-900">3 to 4 core topics</strong>. Clicking any topic opens its{" "}
              <strong className="text-indigo-600">Theory Deep-Dive</strong>,{" "}
              <strong className="text-indigo-600">Production Code</strong>, and{" "}
              <strong className="text-emerald-700">Hands-on Coding Challenge</strong> with live sandboxed CodeRunner &amp; Auto-Grader.
            </p>
          </div>

          {/* Quick Metrics Badge */}
          <div className="bg-slate-50 border border-slate-200/80 rounded-2xl p-5 min-w-[240px] space-y-3 shadow-xs">
            <div className="flex items-center justify-between text-xs text-slate-500 font-bold uppercase tracking-wider">
              <span>Overall Progress</span>
              <span className="text-indigo-600 font-mono text-sm">{stats.percent}%</span>
            </div>
            <div className="w-full bg-slate-200 rounded-full h-2.5 overflow-hidden">
              <div
                className="bg-indigo-600 h-2.5 rounded-full transition-all duration-500"
                style={{ width: `${stats.percent}%` }}
              />
            </div>
            <div className="grid grid-cols-3 gap-2 pt-1 text-center font-mono">
              <div className="bg-white p-2 rounded-xl border border-slate-200/80 shadow-xs">
                <span className="text-lg font-bold text-slate-900 block">{stats.totalWeeks}</span>
                <span className="text-[10px] text-slate-500 uppercase">Weeks</span>
              </div>
              <div className="bg-white p-2 rounded-xl border border-slate-200/80 shadow-xs">
                <span className="text-lg font-bold text-slate-900 block">{stats.totalDays}</span>
                <span className="text-[10px] text-slate-500 uppercase">Days</span>
              </div>
              <div className="bg-white p-2 rounded-xl border border-slate-200/80 shadow-xs">
                <span className="text-lg font-bold text-emerald-700 block">{stats.totalConcepts}</span>
                <span className="text-[10px] text-slate-500 uppercase">Topics</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Phase & Week Navigation Tabs */}
      <div className="space-y-4">
        <div className="flex items-center justify-between">
          <h3 className="text-xs font-bold uppercase tracking-wider text-slate-500">
            Select Phase &amp; Week (1 to {weeks.length || 26}):
          </h3>
          <span className="text-xs text-slate-500">
            Currently viewing: Week {selectedWeekNum} of {weeks.length || 26}
          </span>
        </div>

        {/* Month Cards Strip */}
        <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-3">
          {MONTH_PHASES.map((phase) => {
            const isPhaseActive = phase.weeks.includes(selectedWeekNum);
            return (
              <button
                key={phase.month}
                onClick={() => setSelectedWeekNum(phase.weeks[0])}
                className={`p-3.5 rounded-2xl border text-left transition-all ${
                  isPhaseActive
                    ? "bg-indigo-50/60 border-indigo-500 shadow-xs ring-1 ring-indigo-500"
                    : "bg-white border-slate-200/80 hover:border-slate-300 hover:bg-slate-50 shadow-xs"
                }`}
              >
                <div className="flex items-center justify-between gap-1 mb-1">
                  <span className="text-xs font-extrabold text-slate-900">Month {phase.month}</span>
                  <span className="text-[10px] font-semibold text-slate-600 bg-slate-100 border border-slate-200 px-1.5 py-0.5 rounded">
                    W{phase.weeks[0]}–{phase.weeks[phase.weeks.length - 1]}
                  </span>
                </div>
                <div className="text-[11px] text-indigo-700 font-medium truncate">
                  {phase.badge}
                </div>
              </button>
            );
          })}
        </div>

        {/* 26-Week Quick Selector Pills */}
        <div className="bg-white border border-slate-200/80 rounded-2xl p-3 flex items-center gap-1.5 overflow-x-auto shadow-xs">
          {Array.from({ length: 26 }, (_, i) => i + 1).map((wNum) => {
            const isSelected = wNum === selectedWeekNum;
            const weekData = weeks.find((w) => w.week_number === wNum);
            const isWeekDone =
              weekData?.days &&
              weekData.days.length > 0 &&
              weekData.days.every((d) => d.user_status === "completed");

            return (
              <button
                key={wNum}
                onClick={() => setSelectedWeekNum(wNum)}
                className={`px-3 py-1.5 rounded-xl text-xs font-bold transition flex items-center gap-1.5 whitespace-nowrap ${
                  isSelected
                    ? "bg-indigo-600 text-white shadow-xs border border-indigo-600"
                    : isWeekDone
                    ? "bg-emerald-50 border border-emerald-200 text-emerald-800 hover:bg-emerald-100"
                    : "bg-slate-50 border border-slate-200/80 text-slate-600 hover:text-slate-900 hover:bg-slate-100"
                }`}
              >
                <span>Week {wNum}</span>
                {isWeekDone && <CheckCircle2 className="w-3 h-3 text-emerald-600" />}
              </button>
            );
          })}
        </div>
      </div>

      {/* Selected Week Header */}
      {currentWeek && (
        <div className="bg-white border border-slate-200/80 rounded-3xl p-6 sm:p-8 space-y-4 shadow-xs">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div className="flex items-center gap-2.5">
              <span className="text-xs font-extrabold uppercase tracking-wider px-3 py-1 rounded-full bg-indigo-50 border border-indigo-200 text-indigo-700">
                Week {currentWeek.week_number} of 26
              </span>
              <span className="text-xs text-slate-500 font-medium">
                7 Days • {currentWeek.days?.reduce((acc: number, d: CurriculumDay) => acc + (d.concepts?.length || 0), 0) || 21} Topics
              </span>
            </div>

            <div className="flex items-center gap-2">
              <span className="text-xs font-bold uppercase tracking-wider px-3 py-1 rounded-full bg-amber-50 border border-amber-200 text-amber-800 flex items-center gap-1.5">
                <Box className="w-3.5 h-3.5 text-amber-600" />
                <span>3D Architecture:</span>
                <span className="font-mono text-amber-900 font-semibold">
                  {(currentWeek.days?.[0]?.concepts?.[0]?.content_blocks?.find((b: any) => b.type === "visual") as any)?.visualizer ||
                    "Dedicated 3D Model"}
                </span>
              </span>
            </div>
          </div>

          <div>
            <h2 className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight">
              {currentWeek.title}
            </h2>
            <p className="text-slate-600 text-sm sm:text-base mt-1.5 leading-relaxed">
              <strong className="text-indigo-600">Weekly Goal:</strong> {currentWeek.goal}
            </p>
          </div>
        </div>
      )}

      {/* Days 1 to 7 Cards Grid */}
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-slate-500">
            <Calendar className="w-4 h-4 text-slate-500" />
            <span>Week {selectedWeekNum}: Daily Schedule (Days 1 to 7)</span>
          </div>
          <span className="text-xs text-slate-500">
            Click any topic to launch the 3-Pillar Textbook &amp; Sandbox
          </span>
        </div>

        <div className="grid gap-6">
          {currentWeek?.days?.map((day: CurriculumDay) => {
            const isCompleted = day.user_status === "completed";
            const isInProgress = day.user_status === "in_progress";
            const isAvailable = day.user_status === "available";

            return (
              <div
                key={day.id || day.day_number}
                className={`bg-white border rounded-3xl p-6 transition-all duration-200 shadow-xs ${
                  isCompleted
                    ? "border-emerald-200/80 bg-emerald-50/10"
                    : isInProgress
                    ? "border-indigo-500 shadow-xs ring-1 ring-indigo-500/20"
                    : "border-slate-200/80 hover:border-slate-300"
                }`}
              >
                {/* Day Header */}
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-4 border-b border-slate-100">
                  <div className="space-y-1">
                    <div className="flex items-center gap-2">
                      <span className="text-xs font-bold uppercase tracking-wider px-2.5 py-0.5 rounded-full bg-slate-100 border border-slate-200 text-slate-700 font-mono">
                        Day {day.day_number}
                      </span>
                      <span className="text-xs text-slate-500 inline-flex items-center gap-1">
                        <Clock className="w-3 h-3 text-slate-400" />
                        <span>{day.estimated_minutes || 120} mins</span>
                      </span>
                      {isCompleted ? (
                        <span className="text-xs font-bold px-2.5 py-0.5 rounded-full bg-emerald-50 border border-emerald-200 text-emerald-700 flex items-center gap-1">
                          <CheckCircle2 className="w-3 h-3" />
                          <span>Completed</span>
                        </span>
                      ) : isInProgress ? (
                        <span className="text-xs font-bold px-2.5 py-0.5 rounded-full bg-indigo-50 border border-indigo-200 text-indigo-700 flex items-center gap-1.5">
                          <span className="w-1.5 h-1.5 rounded-full bg-indigo-600 animate-pulse" />
                          <span>In Progress</span>
                        </span>
                      ) : isAvailable ? (
                        <span className="text-xs font-bold px-2.5 py-0.5 rounded-full bg-blue-50 border border-blue-200 text-blue-700">
                          Available
                        </span>
                      ) : (
                        <span className="text-xs font-semibold px-2.5 py-0.5 rounded-full bg-slate-100 border border-slate-200 text-slate-500 flex items-center gap-1">
                          <Lock className="w-3 h-3 text-slate-400" />
                          <span>Locked</span>
                        </span>
                      )}
                    </div>
                    <h3 className="text-lg sm:text-xl font-bold text-slate-900">{day.title}</h3>
                    <p className="text-slate-600 text-xs sm:text-sm">{day.goal}</p>
                  </div>

                  {/* Day Action */}
                  <div className="pt-2 sm:pt-0">
                    <Link
                      href={`/curriculum/day/${selectedWeekNum}/${day.day_number}`}
                      className="px-4 py-2 rounded-xl text-xs font-bold bg-white hover:bg-slate-50 text-slate-700 transition flex items-center gap-1.5 border border-slate-200/80 whitespace-nowrap shadow-xs"
                    >
                      <span>Open Full Day Runner</span>
                      <ArrowRight className="w-3.5 h-3.5" />
                    </Link>
                  </div>
                </div>

                {/* 3 to 4 Topics for this Day */}
                <div className="pt-4 space-y-3">
                  <span className="text-xs font-bold uppercase tracking-wider text-slate-500 block">
                    Today&apos;s 3–4 Topics (Click to view Theory Deep-Dive, Code &amp; Hands-on Challenge):
                  </span>

                  <div className="grid gap-3 sm:grid-cols-3">
                    {day.concepts?.map((concept: Concept, cIdx: number) => {
                      const isTopicDone = concept.user_status === "completed";

                      return (
                        <button
                          key={concept.id || cIdx}
                          onClick={() =>
                            setSelectedTopic({
                              concept,
                              dayTitle: day.title,
                              weekNum: selectedWeekNum,
                              dayNum: day.day_number,
                              task: day.tasks?.[0] || null,
                            })
                          }
                          className="p-4 rounded-2xl bg-slate-50/80 border border-slate-200/80 hover:border-indigo-300 hover:bg-indigo-50/40 text-left transition group space-y-2.5 shadow-xs"
                        >
                          <div className="flex items-center justify-between text-[11px]">
                            <span className="font-mono text-indigo-700 font-bold uppercase">
                              Topic {cIdx + 1}
                            </span>
                            <div className="flex items-center gap-1.5">
                              <span className="text-slate-500 inline-flex items-center gap-1">
                                <Clock className="w-3 h-3 text-slate-400" />
                                <span>{concept.estimated_minutes || 25}m</span>
                              </span>
                              {isTopicDone && (
                                <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600" />
                              )}
                            </div>
                          </div>

                          <h4 className="text-sm font-bold text-slate-900 group-hover:text-indigo-700 transition line-clamp-2">
                            {concept.title}
                          </h4>

                          <div className="flex items-center justify-between pt-1 text-[11px] border-t border-slate-200/60">
                            <span className="text-indigo-700 font-medium truncate max-w-[140px] flex items-center gap-1">
                              <BookOpen className="w-3.5 h-3.5 text-indigo-600" />
                              <span>Deep Theory</span>
                            </span>
                            <span className="text-indigo-600 group-hover:translate-x-0.5 transition font-bold inline-flex items-center gap-1">
                              <span>Study</span>
                              <ArrowRight className="w-3 h-3" />
                            </span>
                          </div>
                        </button>
                      );
                    })}
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* Complete Curriculum Overview Matrix */}
      <div className="bg-white border border-slate-200/80 rounded-3xl p-6 sm:p-8 space-y-4 shadow-xs">
        <h3 className="text-lg font-bold text-slate-900">Complete Curriculum Roadmap (Weeks 1 to {weeks.length || 26})</h3>
        <p className="text-slate-600 text-xs sm:text-sm">
          A structured bird&apos;s-eye view of your domain syllabus from foundational syntax to cloud architecture:
        </p>
        <div className="grid gap-2 sm:grid-cols-2 lg:grid-cols-3 pt-2">
          {weeks.map((w) => {
            const isCurrent = w.week_number === selectedWeekNum;
            return (
              <button
                key={w.week_number}
                onClick={() => setSelectedWeekNum(w.week_number)}
                className={`p-3 rounded-xl border text-left text-xs transition flex items-center justify-between ${
                  isCurrent
                    ? "bg-indigo-50 border-indigo-300 text-indigo-950 font-bold shadow-xs"
                    : "bg-slate-50 border-slate-200/80 text-slate-700 hover:border-slate-300 hover:bg-slate-100/70"
                }`}
              >
                <div className="truncate mr-2">
                  <span className="font-mono text-indigo-700 mr-2 font-bold">W{w.week_number}:</span>
                  <span>{w.title}</span>
                </div>
                <span className="text-[10px] text-slate-500 font-mono whitespace-nowrap">7 Days</span>
              </button>
            );
          })}
        </div>
      </div>

      {/* 4 Pillars Modal (Theory, Example, 3D Model, Real Problem) */}
      {selectedTopic && (
        <TopicPillarsModal
          concept={selectedTopic.concept}
          dayTitle={selectedTopic.dayTitle}
          weekNum={selectedTopic.weekNum}
          dayNum={selectedTopic.dayNum}
          task={selectedTopic.task}
          onClose={() => setSelectedTopic(null)}
          onCompleted={(conceptId) => {
            loadData();
          }}
        />
      )}

    </div>
  );
}
