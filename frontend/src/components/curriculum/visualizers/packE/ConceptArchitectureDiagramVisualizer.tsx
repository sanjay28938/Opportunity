"use client";

import { useState, useEffect } from "react";

interface ConceptArchitectureDiagramVisualizerProps {
  params?: Record<string, any>;
  activeStep?: number;
  reducedMotion?: boolean;
  onParamChange?: (k: string, v: any) => void;
}

export default function ConceptArchitectureDiagramVisualizer({
  params = {},
  activeStep = 0,
  reducedMotion = false,
}: ConceptArchitectureDiagramVisualizerProps) {
  const [activeStage, setActiveStage] = useState<number>(0);

  useEffect(() => {
    setActiveStage((activeStep || 0) % 4);
  }, [activeStep]);

  const conceptTitle = params.conceptTitle || params.lessonLabel || "System Architecture & Execution Flow";
  const language = params.language || "General Architecture";

  const stages = [
    {
      title: "1. Inputs & Contract Preconditions",
      desc: "Environmental parameters, authorization contexts, and type invariants are validated before execution begins.",
      icon: "⚙️",
      tag: "Precondition Check"
    },
    {
      title: "2. State Transformation Pipeline",
      desc: "Memory buffers are updated, computational algorithms run, and core business rules execute.",
      icon: "🔄",
      tag: "Execution Engine"
    },
    {
      title: "3. Defensive Invariant Assertion",
      desc: "Post-conditions, transaction consistency boundaries, and error traps verify that no state corruption occurred.",
      icon: "🛡️",
      tag: "Invariant Verification"
    },
    {
      title: "4. Output & Resource Deallocation",
      desc: "Deterministic results are returned, telemetry is logged, and acquired resource handles are safely reclaimed.",
      icon: "✅",
      tag: "Safe Completion"
    },
  ];

  return (
    <div className="space-y-4 text-slate-800 select-none">
      {/* Top Banner */}
      <div className="flex flex-wrap items-center justify-between gap-3 bg-white p-3 rounded-xl border border-slate-200">
        <div className="flex items-center gap-2">
          <span className="text-xs text-sky-700 font-bold uppercase tracking-wider">
            🗺️ Architectural Diagram &amp; State Machine Flowchart
          </span>
          <span className="text-[10px] bg-sky-100 text-sky-700 px-2 py-0.5 rounded-full border border-sky-500/30 font-mono">
            {language}
          </span>
        </div>

        <div className="flex items-center gap-3 font-mono text-xs">
          <span className="text-slate-600">
            Stage: <strong className="text-sky-700">{activeStage + 1} of 4</strong>
          </span>
        </div>
      </div>

      {/* 4-Stage Flowchart Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-4 gap-3 bg-white p-4 rounded-xl border border-slate-200">
        {stages.map((st, idx) => {
          const isActive = idx === activeStage;
          const isDone = idx < activeStage;

          return (
            <div
              key={idx}
              onClick={() => setActiveStage(idx)}
              className={`p-4 rounded-xl border transition-all text-center flex flex-col justify-between cursor-pointer ${
                isActive
                  ? "bg-sky-50 border-sky-400 shadow-md ring-1 ring-sky-400"
                  : isDone
                  ? "bg-emerald-50 border-emerald-600/40"
                  : "bg-slate-100 border-slate-200 opacity-60 hover:opacity-100 text-slate-600"
              }`}
            >
              <div>
                <div className="text-2xl mb-1.5">{st.icon}</div>
                <h5 className={`text-xs font-bold ${isActive ? "text-sky-800" : isDone ? "text-emerald-700" : "text-slate-700"}`}>
                  {st.title}
                </h5>
                <p className="text-[11px] text-slate-600 mt-1.5 leading-snug">
                  {st.desc}
                </p>
              </div>

              <div className="mt-3">
                <span
                  className={`text-[9px] px-2 py-0.5 rounded-full uppercase font-mono font-bold ${
                    isActive
                      ? "bg-sky-400 text-slate-950"
                      : isDone
                      ? "bg-emerald-100 text-emerald-700 border border-emerald-500/30"
                      : "bg-slate-100 text-slate-500"
                  }`}
                >
                  {st.tag}
                </span>
              </div>
            </div>
          );
        })}
      </div>

      {/* Target Concept Subtitle */}
      <div className="bg-white p-3 rounded-xl border border-slate-200 flex items-center justify-between text-xs font-mono">
        <span className="text-slate-600">Model: <strong className="text-sky-700">{conceptTitle}</strong></span>
        <span className="text-slate-600">Guarantees: <strong className="text-emerald-700">Zero Unhandled State Transitions</strong></span>
      </div>
    </div>
  );
}
