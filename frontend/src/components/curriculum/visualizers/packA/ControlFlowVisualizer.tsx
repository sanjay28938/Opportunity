"use client";

import { useState } from "react";

interface ControlFlowVisualizerProps {
  params?: Record<string, any>;
  activeStep?: number;
  reducedMotion?: boolean;
  onParamChange?: (k: string, v: any) => void;
}

export default function ControlFlowVisualizer({
  params = {},
  activeStep = 0,
  reducedMotion = false,
  onParamChange,
}: ControlFlowVisualizerProps) {
  // Single Source of Truth: derive score and branch directly from activeStep prop
  const STEP_SCORES = [95, 85, 75, 55];
  const effectiveStep = Math.min(Math.max(activeStep ?? 0, 0), STEP_SCORES.length - 1);
  const score = STEP_SCORES[effectiveStep];

  const getBranch = () => {
    if (score >= 90) return { grade: "A", branch: "if score >= 90" };
    if (score >= 80) return { grade: "B", branch: "elif score >= 80" };
    if (score >= 70) return { grade: "C", branch: "elif score >= 70" };
    return { grade: "F", branch: "else" };
  };

  const current = getBranch();

  return (
    <div className="w-full bg-slate-50 text-slate-900 rounded-2xl p-5 border border-slate-200 space-y-5 select-none">
      {/* Top Banner */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 text-xs bg-white p-3 rounded-xl border border-slate-200">
        <div className="flex items-center gap-2">
          <span className="w-2 h-2 rounded-full bg-indigo-400" />
          <span className="font-mono text-indigo-700 font-bold">CONTROL FLOW:</span>
          <span className="text-slate-700">
            Active evaluation branch: <strong className="text-emerald-700 font-mono">{current.branch}</strong>
          </span>
        </div>
        <div className="font-mono text-xs text-slate-600">
          Result: <strong className="text-slate-900 bg-indigo-50 px-2 py-0.5 rounded border border-indigo-200">{current.grade}</strong>
        </div>
      </div>

      {/* Decision Tree / Flowchart Viewport */}
      <div className="bg-white border border-slate-200 rounded-xl p-5 space-y-4">
        {/* Input Value Display */}
        <div className="flex items-center justify-center">
          <div className="bg-slate-50 border border-indigo-500/50 p-3 rounded-xl text-center shadow-md">
            <span className="text-[10px] uppercase font-bold text-slate-600">Decision Variable</span>
            <div className="text-xl font-mono font-black text-indigo-700">score = {score}</div>
          </div>
        </div>

        {/* Branches */}
        <div className="grid grid-cols-1 sm:grid-cols-4 gap-3 pt-2">
          {[
            { id: "A", condition: "score >= 90", label: "Grade A", target: "A" },
            { id: "B", condition: "score >= 80", label: "Grade B", target: "B" },
            { id: "C", condition: "score >= 70", label: "Grade C", target: "C" },
            { id: "F", condition: "else", label: "Grade F", target: "F" },
          ].map((branch, bIdx) => {
            const isActive = current.grade === branch.target;

            return (
              <div
                key={branch.id}
                onClick={() => onParamChange?.("activeStep", bIdx)}
                className={`p-3.5 rounded-xl border text-center transition-all cursor-pointer ${
                  isActive
                    ? "bg-indigo-50 border-emerald-400 ring-2 ring-emerald-400/50 shadow-lg scale-102"
                    : "bg-slate-50 border-slate-200 opacity-50 hover:opacity-80"
                }`}
              >
                <div className="text-[10px] font-mono text-slate-600 mb-1">{branch.condition}</div>
                <div
                  className={`text-xl font-black font-mono my-1 ${
                    isActive ? "text-emerald-700" : "text-slate-500"
                  }`}
                >
                  {branch.label}
                </div>
                {isActive && (
                  <span className="inline-block text-[10px] font-bold uppercase tracking-wider text-emerald-700 bg-emerald-100 px-2 py-0.5 rounded border border-emerald-500/30">
                    ✓ Condition Met
                  </span>
                )}
              </div>
            );
          })}
        </div>
      </div>

      {/* Interactive Controls Bar */}
      <div className="pt-2 border-t border-slate-200 flex items-center justify-between text-xs">
        <label className="flex items-center gap-3 text-xs text-slate-600 font-medium">
          <span>Test Input Score:</span>
          <input
            type="range"
            min={50}
            max={100}
            value={score}
            onChange={(e) => {
              const val = Number(e.target.value);
              const targetStep = val >= 90 ? 0 : val >= 80 ? 1 : val >= 70 ? 2 : 3;
              onParamChange?.("activeStep", targetStep);
            }}
            className="accent-indigo-500 cursor-pointer w-36"
          />
          <span className="font-mono text-slate-900 text-xs w-6">{score}</span>
        </label>
        <span className="text-[11px] text-slate-500">Drag slider to test branching transitions.</span>
      </div>
    </div>
  );
}
