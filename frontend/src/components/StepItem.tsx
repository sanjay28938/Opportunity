"use client";

import { PlanStepResponse } from "@/types";

interface StepItemProps {
  step: PlanStepResponse;
  onToggle: (stepId: number) => void;
  disabled?: boolean;
}

export default function StepItem({ step, onToggle, disabled = false }: StepItemProps) {
  const getTypeBadgeClass = (type: string) => {
    switch (type.toLowerCase()) {
      case "learn":
        return "bg-blue-50 text-blue-700 border-blue-200";
      case "practice":
        return "bg-amber-50 text-amber-700 border-amber-200";
      case "project":
        return "bg-purple-50 text-purple-700 border-purple-200";
      default:
        return "bg-slate-100 text-slate-700 border-slate-200";
    }
  };

  return (
    <div
      className={`p-4 rounded-xl border transition-all duration-200 ${
        step.is_done
          ? "bg-slate-50/80 border-slate-200 text-slate-500"
          : "bg-white border-slate-200 hover:border-slate-300 shadow-sm"
      }`}
    >
      <div className="flex items-start gap-3.5">
        {/* Interactive Checkbox */}
        <div className="pt-0.5 flex-shrink-0">
          <input
            id={`step-${step.id}`}
            type="checkbox"
            checked={step.is_done}
            disabled={disabled}
            onChange={() => onToggle(step.id)}
            className="w-5 h-5 rounded border-slate-300 text-indigo-600 focus:ring-indigo-500 focus:ring-offset-0 transition cursor-pointer disabled:cursor-not-allowed disabled:opacity-50"
          />
        </div>

        {/* Step Body */}
        <label
          htmlFor={`step-${step.id}`}
          className="flex-1 cursor-pointer select-none"
        >
          <div className="flex flex-wrap items-center gap-2 mb-1">
            <span
              className={`text-sm font-semibold transition-colors ${
                step.is_done ? "line-through text-slate-400" : "text-slate-900"
              }`}
            >
              {step.title}
            </span>

            <span
              className={`text-[11px] font-semibold uppercase tracking-wider px-2 py-0.5 rounded-md border ${getTypeBadgeClass(
                step.step_type
              )}`}
            >
              {step.step_type}
            </span>

            <span className="text-xs text-slate-500 font-medium bg-slate-100 px-2 py-0.5 rounded-md">
              ~{step.estimated_hours}h
            </span>
          </div>

          <p
            className={`text-xs leading-relaxed ${
              step.is_done ? "text-slate-400" : "text-slate-600"
            }`}
          >
            {step.description}
          </p>

          {step.completed_at && step.is_done && (
            <span className="inline-block mt-2 text-[10px] text-emerald-600 font-medium">
              ✓ Completed on{" "}
              {new Date(step.completed_at).toLocaleDateString("en-US", {
                month: "short",
                day: "numeric",
              })}
            </span>
          )}
        </label>
      </div>
    </div>
  );
}
