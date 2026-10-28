"use client";

import { useState } from "react";
import { PlanStepResponse, RoadmapStep } from "@/types";

interface StepItemProps {
  step: PlanStepResponse;
  roadmapStep?: RoadmapStep;
  keyTopics?: string[];
  practiceTasks?: string[];
  verificationCheck?: string | null;
  onToggle: (stepId: number) => void;
  disabled?: boolean;
}

export default function StepItem({
  step,
  roadmapStep,
  keyTopics,
  practiceTasks,
  verificationCheck,
  onToggle,
  disabled = false,
}: StepItemProps) {
  const [isExpanded, setIsExpanded] = useState(false);
  const [copiedTaskIdx, setCopiedTaskIdx] = useState<number | null>(null);

  const topics = keyTopics ?? roadmapStep?.key_topics ?? step.key_topics ?? [];
  const tasks = practiceTasks ?? roadmapStep?.practice_tasks ?? step.practice_tasks ?? [];
  const verification =
    verificationCheck ?? roadmapStep?.verification_check ?? step.verification_check;
  const hasDetails = topics.length > 0 || tasks.length > 0 || !!verification;

  const handleCopyTask = (taskText: string, idx: number, e: React.MouseEvent) => {
    e.stopPropagation();
    navigator.clipboard.writeText(taskText);
    setCopiedTaskIdx(idx);
    setTimeout(() => setCopiedTaskIdx(null), 2000);
  };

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
        <div className="flex-1 min-w-0">
          <div
            onClick={() => onToggle(step.id)}
            className="cursor-pointer select-none"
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
          </div>

          {/* Expandable Syllabus & Practice Problems Trigger */}
          {hasDetails && (
            <div className="mt-3 pt-2.5 border-t border-slate-100 flex flex-wrap items-center justify-between gap-2">
              <button
                type="button"
                onClick={() => setIsExpanded(!isExpanded)}
                className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold transition-all border ${
                  isExpanded
                    ? "bg-indigo-50 border-indigo-300 text-indigo-800 shadow-sm"
                    : "bg-slate-50 hover:bg-indigo-50/50 border-slate-200 text-slate-700 hover:text-indigo-700"
                }`}
              >
                <span>{isExpanded ? "📖 Collapse Study Guide" : "📚 View Syllabus & Practice Challenges"}</span>
                <span className="text-[10px] bg-indigo-100 text-indigo-700 px-1.5 py-0.5 rounded-full font-bold">
                  {topics.length > 0 ? `${topics.length} topics` : ""}
                  {topics.length > 0 && tasks.length > 0 ? " • " : ""}
                  {tasks.length > 0 ? `${tasks.length} challenges` : ""}
                </span>
                <svg
                  className={`w-3.5 h-3.5 transition-transform duration-200 ${
                    isExpanded ? "rotate-180" : ""
                  }`}
                  fill="none"
                  stroke="currentColor"
                  viewBox="0 0 24 24"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M19 9l-7 7-7-7"
                  />
                </svg>
              </button>
            </div>
          )}

          {/* Expanded Content Accordion */}
          {hasDetails && isExpanded && (
            <div className="mt-3.5 space-y-4 pt-3 pb-1 px-3.5 bg-slate-50/70 border border-indigo-100/80 rounded-xl animate-in fade-in duration-200">
              {/* 1. Topics / Syllabus to Prepare */}
              {topics.length > 0 && (
                <div>
                  <div className="flex items-center gap-2 mb-2">
                    <span className="text-sm">📌</span>
                    <h4 className="text-xs font-bold text-slate-900 uppercase tracking-wider">
                      Syllabus & Core Concepts to Prepare
                    </h4>
                  </div>
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
                    {topics.map((topic, idx) => (
                      <div
                        key={idx}
                        className="flex items-start gap-2 p-2.5 rounded-lg bg-white border border-slate-200/80 text-xs text-slate-700 shadow-2xs hover:border-indigo-200 transition"
                      >
                        <span className="text-indigo-600 font-bold mt-0.5">•</span>
                        <span className="leading-snug">{topic}</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* 2. Practice Problems & Challenges */}
              {tasks.length > 0 && (
                <div>
                  <div className="flex items-center justify-between gap-2 mb-2">
                    <div className="flex items-center gap-2">
                      <span className="text-sm">💻</span>
                      <h4 className="text-xs font-bold text-slate-900 uppercase tracking-wider">
                        Practice Problems & Hands-on Exercises
                      </h4>
                    </div>
                    <span className="text-[10px] text-slate-500 font-medium">
                      Solve in your local IDE or playground
                    </span>
                  </div>

                  <div className="space-y-2.5">
                    {tasks.map((task, idx) => (
                      <div
                        key={idx}
                        className="p-3 bg-white rounded-lg border border-slate-200 shadow-2xs hover:border-indigo-300 transition"
                      >
                        <div className="flex items-center justify-between gap-2 mb-1.5">
                          <span className="text-[11px] font-bold uppercase tracking-wider text-indigo-700 bg-indigo-50 px-2 py-0.5 rounded border border-indigo-100">
                            Problem {idx + 1}
                          </span>
                          <button
                            type="button"
                            onClick={(e) => handleCopyTask(task, idx, e)}
                            className="text-[11px] font-medium text-slate-600 hover:text-indigo-600 flex items-center gap-1 transition px-2 py-0.5 rounded hover:bg-slate-50"
                          >
                            {copiedTaskIdx === idx ? (
                              <span className="text-emerald-600 font-semibold flex items-center gap-1">
                                <span>✓</span> Copied to Clipboard!
                              </span>
                            ) : (
                              <span className="flex items-center gap-1 text-slate-500 hover:text-slate-800">
                                <svg
                                  className="w-3.5 h-3.5"
                                  fill="none"
                                  stroke="currentColor"
                                  viewBox="0 0 24 24"
                                >
                                  <path
                                    strokeLinecap="round"
                                    strokeLinejoin="round"
                                    strokeWidth={2}
                                    d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z"
                                  />
                                </svg>
                                Copy Problem
                              </span>
                            )}
                          </button>
                        </div>
                        <p className="text-xs text-slate-800 font-medium leading-relaxed bg-slate-50/80 p-2.5 rounded-md border border-slate-100">
                          {task}
                        </p>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* 3. Verification Criteria */}
              {verification && (
                <div className="p-3 bg-emerald-50/80 border border-emerald-200/80 rounded-lg flex items-start gap-2.5 text-xs text-emerald-950">
                  <span className="text-base leading-none mt-0.5">🎯</span>
                  <div className="flex-1">
                    <strong className="block font-bold text-emerald-950 mb-0.5 text-xs">
                      Checkpoint Verification Criteria:
                    </strong>
                    <span className="text-slate-700 leading-relaxed">{verification}</span>
                  </div>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
