"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { Check, Lock, Clock, ArrowRight } from "lucide-react";
import { curriculumApi } from "@/lib/api";
import { enforceRoleAccess } from "@/lib/auth";
import { CurriculumWeek, CurriculumDay } from "@/types/curriculum";

export default function WeekDetailPage() {
  const router = useRouter();
  const params = useParams();
  const weekNum = Number(params?.weekNum || 1);

  const [week, setWeek] = useState<CurriculumWeek | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!enforceRoleAccess(router, ["student", "head_admin"])) {
      return;
    }

    const loadWeekDetail = async () => {
      try {
        setLoading(true);
        setError(null);
        const allWeeks = await curriculumApi.getWeeks();
        const found = allWeeks.find((w) => w.week_number === weekNum);
        if (!found) {
          setError(`Week ${weekNum} could not be found.`);
        } else {
          setWeek(found);
        }
      } catch (err: any) {
        if (err.status === 401) {
          router.push("/login");
          return;
        }
        setError(err.message || "Failed to load week details.");
      } finally {
        setLoading(false);
      }
    };

    loadWeekDetail();
  }, [weekNum, router]);

  const getDayStatusBadge = (status: string) => {
    switch (status) {
      case "completed":
        return (
          <span className="px-2.5 py-1 rounded-full text-xs font-bold bg-emerald-50 text-emerald-700 border border-emerald-200/80 flex items-center gap-1.5">
            <Check className="w-3.5 h-3.5 text-emerald-600" /> Completed
          </span>
        );
      case "in_progress":
        return (
          <span className="px-2.5 py-1 rounded-full text-xs font-bold bg-indigo-50 text-indigo-700 border border-indigo-200/80 flex items-center gap-1.5">
            <span className="w-1.5 h-1.5 rounded-full bg-indigo-600 animate-pulse" /> In Progress
          </span>
        );
      case "available":
        return (
          <span className="px-2.5 py-1 rounded-full text-xs font-bold bg-blue-50 text-blue-700 border border-blue-200/80">
            Available Now
          </span>
        );
      case "locked":
      default:
        return (
          <span className="px-2.5 py-1 rounded-full text-xs font-semibold bg-slate-100 text-slate-500 border border-slate-200 flex items-center gap-1.5">
            <Lock className="w-3 h-3 text-slate-400" /> Locked
          </span>
        );
    }
  };

  const days = week?.days || [];
  const completedCount = days.filter((d) => d.user_status === "completed").length;
  const progressPercent = days.length > 0 ? Math.round((completedCount / days.length) * 100) : 0;

  return (
    <div className="max-w-5xl mx-auto px-4 py-8 pb-20">
      {/* Navigation Breadcrumb */}
      <div className="flex items-center gap-2 text-xs text-slate-500 mb-4">
        <Link href="/dashboard" className="hover:text-indigo-600 transition">
          Dashboard
        </Link>
        <span>/</span>
        <Link href="/curriculum" className="hover:text-indigo-600 transition">
          Curriculum
        </Link>
        <span>/</span>
        <span className="text-slate-800 font-semibold">Week {weekNum}</span>
      </div>

      {/* Week Header */}
      {week && (
        <div className="bg-white rounded-2xl border border-slate-200/80 p-6 sm:p-8 shadow-xs mb-8 space-y-4">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div>
              <div className="flex items-center gap-2 mb-1.5">
                <span className="px-2.5 py-0.5 rounded-md text-xs font-bold uppercase tracking-wider bg-indigo-50 text-indigo-700">
                  Week {week.week_number}
                </span>
                <span className="text-xs font-medium text-slate-500">
                  7 Daily Drills
                </span>
              </div>
              <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight">
                {week.title}
              </h1>
            </div>

            <div className="text-left sm:text-right shrink-0">
              <span className="text-xs font-semibold text-slate-500">Weekly Progress</span>
              <div className="text-2xl font-black text-indigo-600">
                {completedCount} / {days.length} Days
              </div>
            </div>
          </div>

          <p className="text-sm text-slate-600 leading-relaxed border-t border-slate-100 pt-3">
            {week.goal}
          </p>

          <div className="w-full h-2 bg-slate-100 rounded-full overflow-hidden mt-2">
            <div
              className="h-full bg-indigo-600 rounded-full transition-all duration-500"
              style={{ width: `${progressPercent}%` }}
            />
          </div>
        </div>
      )}

      {/* Error state */}
      {error && (
        <div className="mb-6 p-4 bg-rose-50 border border-rose-200 rounded-xl text-rose-800 text-sm">
          {error}
        </div>
      )}

      {/* Loading state */}
      {loading ? (
        <div className="space-y-4">
          {[1, 2, 3, 4].map((i) => (
            <div
              key={i}
              className="bg-white rounded-2xl border border-slate-200/80 p-6 shadow-xs animate-pulse space-y-3"
            >
              <div className="h-5 bg-slate-200 rounded w-1/4" />
              <div className="h-6 bg-slate-200 rounded w-1/2" />
              <div className="h-4 bg-slate-100 rounded w-3/4" />
            </div>
          ))}
        </div>
      ) : (
        /* Days List */
        <div className="space-y-4">
          <h2 className="text-lg font-bold text-slate-900 px-1">Daily Drills</h2>

          {days.map((day) => {
            const isLocked = day.user_status === "locked";
            const isCompleted = day.user_status === "completed";
            const isInProgress = day.user_status === "in_progress";

            return (
              <div
                key={day.day_number}
                className={`bg-white rounded-2xl border transition-all p-5 sm:p-6 shadow-xs flex flex-col sm:flex-row sm:items-center justify-between gap-5 ${
                  isLocked
                    ? "border-slate-200 opacity-60 bg-slate-50/50"
                    : isCompleted
                    ? "border-emerald-200 ring-1 ring-emerald-100/80 hover:shadow-sm"
                    : "border-slate-200/80 hover:border-indigo-200 hover:shadow-sm"
                }`}
              >
                <div className="space-y-2 max-w-xl">
                  <div className="flex items-center gap-2.5 flex-wrap">
                    <span className="text-xs font-bold text-slate-700 bg-slate-100 px-2.5 py-0.5 rounded-md">
                      Day {day.day_number}
                    </span>
                    {getDayStatusBadge(day.user_status)}
                    <span className="text-xs text-slate-500 flex items-center gap-1.5">
                      <Clock className="w-3.5 h-3.5 text-slate-400" /> ~{day.estimated_minutes} mins
                    </span>
                  </div>

                  <div>
                    <h3 className="text-base font-bold text-slate-900">
                      {day.title}
                    </h3>
                    <p className="text-xs text-slate-600 mt-0.5 line-clamp-2">
                      {day.goal}
                    </p>
                  </div>

                  <div className="flex items-center gap-3 text-xs text-slate-500 pt-1">
                    <span>
                      <strong>{day.concepts?.length || 0}</strong> concepts
                    </span>
                    <span>&middot;</span>
                    <span>
                      <strong>{day.tasks?.length || 0}</strong> practice tasks
                    </span>
                    <span>&middot;</span>
                    <span>
                      <strong>{day.prepare_items?.length || 0}</strong> prep items
                    </span>
                  </div>
                </div>

                <div className="shrink-0 flex items-center">
                  {isLocked ? (
                    <button
                      disabled
                      className="w-full sm:w-auto px-5 py-2.5 bg-slate-100 text-slate-400 font-semibold text-xs rounded-xl cursor-not-allowed flex items-center justify-center gap-1.5 border border-slate-200"
                    >
                      <Lock className="w-3.5 h-3.5 text-slate-400" /> Locked
                    </button>
                  ) : (
                    <Link
                      href={`/curriculum/day/${weekNum}/${day.day_number}`}
                      className={`w-full sm:w-auto px-5 py-2.5 font-bold text-xs rounded-xl transition flex items-center justify-center gap-1.5 shadow-xs ${
                        isCompleted
                          ? "bg-emerald-50 text-emerald-800 hover:bg-emerald-100 border border-emerald-200"
                          : "bg-indigo-600 text-white hover:bg-indigo-700 shadow-xs"
                      }`}
                    >
                      <span>{isCompleted ? "Review Drill" : "Start Drill"}</span>
                      <ArrowRight className="w-3.5 h-3.5" />
                    </Link>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
