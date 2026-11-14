"use client";

import Link from "next/link";
import { PlanSummaryResponse } from "@/types";
import { Globe, Cpu, CheckCircle2, ArrowRight } from "lucide-react";

interface PlanCardProps {
  plan: PlanSummaryResponse;
}

export default function PlanCard({ plan }: PlanCardProps) {
  const percent =
    plan.total_steps > 0
      ? Math.round((plan.completed_steps / plan.total_steps) * 100)
      : 0;

  const isCompleted = percent === 100;

  const formattedDate = new Date(plan.created_at).toLocaleDateString("en-US", {
    month: "short",
    day: "numeric",
    year: "numeric",
  });

  return (
    <div className="bg-white rounded-2xl border border-slate-200/80 p-5 sm:p-6 shadow-xs hover:shadow-md hover:border-indigo-200/80 transition-all flex flex-col justify-between">
      <div>
        <div className="flex items-center justify-between mb-3">
          <div className="flex items-center gap-1.5 flex-wrap">
            <span
              className={`inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-xs font-semibold ${
                plan.target_role === "Web Developer"
                  ? "bg-indigo-50 text-indigo-700 border border-indigo-200"
                  : "bg-emerald-50 text-emerald-700 border border-emerald-200"
              }`}
            >
              {plan.target_role === "Web Developer" ? (
                <Globe className="w-3.5 h-3.5 text-indigo-600" />
              ) : (
                <Cpu className="w-3.5 h-3.5 text-emerald-600" />
              )}
              <span>{plan.target_role}</span>
            </span>
            <span className="inline-flex items-center px-2 py-0.5 rounded-full text-[11px] font-medium bg-purple-50 text-purple-700 border border-purple-200">
              {plan.duration_months || 5}M Track
            </span>
            <span
              className={`inline-flex items-center px-2 py-0.5 rounded-full text-[11px] font-medium ${
                plan.roadmap_pattern === "pattern_1"
                  ? "bg-emerald-50 text-emerald-800 border border-emerald-300"
                  : "bg-blue-50 text-blue-800 border border-blue-300"
              }`}
            >
              {plan.roadmap_pattern === "pattern_1" ? "Pattern 1 (≥50%)" : "Pattern 2 (<50%)"}
            </span>
            {plan.starting_level && (
              <span className="inline-flex items-center px-2 py-0.5 rounded-full text-[11px] font-medium bg-teal-50 text-teal-700 border border-teal-200">
                {plan.starting_level.replace("_", " ")}
              </span>
            )}
            <span
              className={`inline-flex items-center px-2 py-0.5 rounded-full text-[11px] font-medium ${
                plan.source === "template"
                  ? "bg-amber-50 text-amber-800 border border-amber-200"
                  : "bg-purple-50 text-purple-700 border border-purple-200"
              }`}
            >
              {plan.source === "template" ? "Standard Roadmap" : "AI Plan"}
            </span>
          </div>
          <span className="text-xs text-slate-500 font-medium">
            {formattedDate}
          </span>
        </div>


        <h3 className="font-semibold text-slate-900 text-base mb-1">
          {plan.target_role} Roadmap
        </h3>
        <p className="text-xs text-slate-500 mb-4">
          Personalized curriculum &middot; Prompt {plan.prompt_version}
        </p>

        {/* Progress bar */}
        <div className="mb-4">
          <div className="flex justify-between items-center text-xs font-medium text-slate-600 mb-1.5">
            <span>Progress</span>
            <span className="font-semibold text-slate-800">
              {plan.completed_steps} / {plan.total_steps} steps ({percent}%)
            </span>
          </div>
          <div className="w-full bg-slate-100 rounded-full h-2.5 overflow-hidden">
            <div
              className={`h-2.5 rounded-full transition-all duration-300 ${
                isCompleted ? "bg-emerald-500" : "bg-indigo-600"
              }`}
              style={{ width: `${percent}%` }}
            />
          </div>
        </div>
      </div>

      <div className="pt-2 border-t border-slate-100 flex items-center justify-between">
        <span className="text-xs text-slate-500 inline-flex items-center gap-1">
          {isCompleted ? (
            <>
              <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600 inline" />
              <span className="text-emerald-700 font-medium">Completed!</span>
            </>
          ) : (
            `${plan.total_steps - plan.completed_steps} steps remaining`
          )}
        </span>
        <Link
          href={`/plan/${plan.id}`}
          className="text-xs font-semibold text-indigo-600 hover:text-indigo-700 inline-flex items-center gap-1.5 py-1 px-2.5 rounded-lg hover:bg-indigo-50 transition-colors"
        >
          <span>View Plan</span>
          <ArrowRight className="w-3.5 h-3.5" />
        </Link>
      </div>
    </div>
  );
}
