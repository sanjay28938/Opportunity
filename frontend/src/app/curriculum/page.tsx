"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { curriculumApi } from "@/lib/api";
import { isAuthenticated } from "@/lib/auth";
import { CurriculumWeek, CurriculumDay } from "@/types/curriculum";
import SpacedReviewQueueCard from "@/components/curriculum/SpacedReviewQueueCard";
import {
  Check,
  Lock,
  Zap,
  BookOpen,
  ArrowRight,
  ChevronRight,
  AlertCircle,
  Calendar,
} from "lucide-react";

export default function CurriculumRoadmapPage() {
  const router = useRouter();
  const [weeks, setWeeks] = useState<CurriculumWeek[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!isAuthenticated()) {
      router.push("/login");
      return;
    }

    const loadWeeks = async () => {
      try {
        setLoading(true);
        setError(null);
        const data = await curriculumApi.getWeeks();
        setWeeks(data);
      } catch (err: any) {
        if (err.status === 401) {
          router.push("/login");
          return;
        }
        setError(err.message || "Failed to load curriculum roadmap.");
      } finally {
        setLoading(false);
      }
    };

    loadWeeks();
  }, [router]);

  const getWeekStatus = (week: CurriculumWeek): "completed" | "in_progress" | "available" | "locked" => {
    if (!week.days || week.days.length === 0) return "locked";
    const completedCount = week.days.filter((d) => d.user_status === "completed").length;
    if (completedCount === week.days.length) return "completed";
    if (completedCount > 0 || week.days.some((d) => d.user_status === "in_progress")) return "in_progress";
    if (week.days.some((d) => d.user_status === "available")) return "available";
    return "locked";
  };

  const getStatusBadge = (status: "completed" | "in_progress" | "available" | "locked") => {
    switch (status) {
      case "completed":
        return (
          <span className="px-2.5 py-0.5 rounded-full text-xs font-bold bg-emerald-50 text-emerald-700 border border-emerald-200 flex items-center gap-1">
            <Check className="w-3 h-3 text-emerald-600" />
            <span>Completed</span>
          </span>
        );
      case "in_progress":
        return (
          <span className="px-2.5 py-0.5 rounded-full text-xs font-bold bg-indigo-50 text-indigo-700 border border-indigo-200 flex items-center gap-1.5">
            <span className="w-1.5 h-1.5 rounded-full bg-indigo-600 animate-pulse" />
            <span>In Progress</span>
          </span>
        );
      case "available":
        return (
          <span className="px-2.5 py-0.5 rounded-full text-xs font-bold bg-blue-50 text-blue-700 border border-blue-200">
            Available
          </span>
        );
      case "locked":
      default:
        return (
          <span className="px-2.5 py-0.5 rounded-full text-xs font-semibold bg-slate-100 text-slate-500 border border-slate-200 flex items-center gap-1">
            <Lock className="w-3 h-3 text-slate-400" />
            <span>Locked</span>
          </span>
        );
    }
  };

  const totalDays = weeks.reduce((acc, w) => acc + (w.days?.length || 0), 0);
  const completedDays = weeks.reduce(
    (acc, w) => acc + (w.days?.filter((d) => d.user_status === "completed").length || 0),
    0
  );
  const overallPercent = totalDays > 0 ? Math.round((completedDays / totalDays) * 100) : 0;

  return (
    <div className="max-w-6xl mx-auto px-4 py-8 pb-20">
      {/* Top Breadcrumb & Navigation */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 mb-8">
        <div>
          <div className="flex items-center gap-2 text-xs text-slate-500 mb-1">
            <Link href="/dashboard" className="hover:text-indigo-600 transition">
              Dashboard
            </Link>
            <span>/</span>
            <span className="text-slate-800 font-semibold">Curriculum</span>
          </div>
          <h1 className="text-3xl font-extrabold text-slate-900 tracking-tight">
            Curriculum Roadmap
          </h1>
          <p className="text-slate-600 text-sm mt-1">
            Structured week-by-week curriculum with daily drills, interactive visuals, and hands-on practice.
          </p>
        </div>

        <div className="flex items-center gap-3">
          <Link
            href="/today"
            className="px-4 py-2.5 bg-indigo-600 hover:bg-indigo-700 text-white font-bold text-xs rounded-xl transition shadow-xs flex items-center gap-2"
          >
            <Zap className="w-3.5 h-3.5" />
            <span>Today&apos;s Drill</span>
            <ArrowRight className="w-3.5 h-3.5" />
          </Link>
        </div>
      </div>

      {/* Progress Summary Card */}
      <div className="bg-white rounded-2xl border border-slate-200/80 p-6 shadow-xs mb-8 flex flex-col md:flex-row md:items-center justify-between gap-6">
        <div className="space-y-1">
          <span className="text-xs font-bold uppercase tracking-wider text-indigo-600">
            Curriculum Progress
          </span>
          <h2 className="text-xl font-bold text-slate-900">
            {completedDays} of {totalDays} Days Completed ({overallPercent}%)
          </h2>
          <p className="text-xs text-slate-500">
            Complete each day&apos;s drill sequentially to unlock subsequent practice drills.
          </p>
        </div>

        <div className="w-full md:w-64 space-y-2">
          <div className="flex justify-between text-xs font-semibold text-slate-700">
            <span>Overall Completion</span>
            <span>{overallPercent}%</span>
          </div>
          <div className="w-full h-2 bg-slate-100 rounded-full overflow-hidden">
            <div
              className="h-full bg-indigo-600 rounded-full transition-all duration-500"
              style={{ width: `${overallPercent}%` }}
            />
          </div>
        </div>
      </div>

      {/* Phase 2: Spaced Retention Queue */}
      <div className="mb-8">
        <SpacedReviewQueueCard />
      </div>

      {/* Error Banner */}
      {error && (
        <div className="mb-6 p-4 bg-rose-50 border border-rose-200 rounded-xl text-rose-800 text-sm flex items-center gap-2">
          <AlertCircle className="w-4 h-4 text-rose-600 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {/* Loading State */}
      {loading ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {[1, 2, 3].map((i) => (
            <div
              key={i}
              className="bg-white rounded-2xl border border-slate-200/80 p-6 shadow-xs animate-pulse space-y-4"
            >
              <div className="h-5 bg-slate-200 rounded w-1/3" />
              <div className="h-6 bg-slate-200 rounded w-3/4" />
              <div className="h-16 bg-slate-100 rounded" />
              <div className="h-10 bg-slate-200 rounded" />
            </div>
          ))}
        </div>
      ) : weeks.length === 0 ? (
        <div className="bg-white rounded-2xl border border-slate-200/80 p-12 text-center max-w-md mx-auto shadow-xs">
          <div className="w-12 h-12 rounded-2xl bg-indigo-50 border border-indigo-200 text-indigo-600 flex items-center justify-center mx-auto mb-3">
            <BookOpen className="w-6 h-6" />
          </div>
          <h3 className="text-lg font-bold text-slate-900">No Curriculum Found</h3>
          <p className="text-xs text-slate-500 mt-1">
            Please make sure you have an active domain assigned in your profile.
          </p>
          <Link
            href="/dashboard"
            className="mt-4 inline-block px-4 py-2 bg-indigo-600 hover:bg-indigo-700 text-white text-xs font-semibold rounded-lg transition"
          >
            Return to Dashboard
          </Link>
        </div>
      ) : (
        /* Week Cards Grid */
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {weeks.map((week) => {
            const status = getWeekStatus(week);
            const days = week.days || [];
            const completedCount = days.filter((d) => d.user_status === "completed").length;
            const isLocked = status === "locked";

            return (
              <div
                key={week.id || week.week_number}
                className={`bg-white rounded-2xl border transition-all flex flex-col justify-between overflow-hidden shadow-xs hover:shadow-sm ${
                  isLocked ? "border-slate-200/80 opacity-75" : "border-slate-200/80 hover:border-indigo-200"
                }`}
              >
                <div className="p-6 space-y-4">
                  {/* Card Header: Week number & Status */}
                  <div className="flex items-center justify-between gap-2">
                    <span className="text-xs font-bold uppercase tracking-wider text-indigo-600 bg-indigo-50 px-2.5 py-1 rounded-md">
                      Week {week.week_number}
                    </span>
                    {getStatusBadge(status)}
                  </div>

                  {/* Title & Goal */}
                  <div>
                    <h3 className="text-lg font-bold text-slate-900 group-hover:text-indigo-600 transition">
                      {week.title}
                    </h3>
                    <p className="text-xs text-slate-500 mt-1 line-clamp-2 leading-relaxed">
                      {week.goal}
                    </p>
                  </div>

                  {/* Days Mini Indicator */}
                  <div className="pt-2 border-t border-slate-100">
                    <div className="flex items-center justify-between text-xs text-slate-600 mb-2 font-medium">
                      <span>Days Progress</span>
                      <span>
                        {completedCount} / {days.length} Days
                      </span>
                    </div>

                    <div className="grid grid-cols-7 gap-1.5">
                      {days.map((day) => {
                        const dayStatus = day.user_status || "locked";
                        let bg = "bg-slate-100 text-slate-400";
                        if (dayStatus === "completed") {
                          bg = "bg-emerald-500 text-white font-bold";
                        } else if (dayStatus === "in_progress") {
                          bg = "bg-indigo-600 text-white font-bold animate-pulse";
                        } else if (dayStatus === "available") {
                          bg = "bg-indigo-50 text-indigo-700 font-semibold border border-indigo-200";
                        }

                        return (
                          <div
                            key={day.day_number}
                            title={`Day ${day.day_number}: ${day.title} (${dayStatus})`}
                            className={`h-7 rounded flex items-center justify-center text-[10px] transition-colors ${bg}`}
                          >
                            D{day.day_number}
                          </div>
                        );
                      })}
                    </div>
                  </div>
                </div>

                {/* Card Action Footer */}
                <div className="px-6 py-4 bg-slate-50 border-t border-slate-100">
                  <Link
                    href={`/curriculum/week/${week.week_number}`}
                    className={`w-full py-2.5 px-4 rounded-xl text-xs font-bold flex items-center justify-center gap-1.5 transition ${
                      isLocked
                        ? "bg-slate-200 text-slate-600 hover:bg-slate-300"
                        : "bg-indigo-600 text-white hover:bg-indigo-700 shadow-xs"
                    }`}
                  >
                    <span>View Week {week.week_number} Drills</span>
                    <ArrowRight className="w-3.5 h-3.5" />
                  </Link>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
