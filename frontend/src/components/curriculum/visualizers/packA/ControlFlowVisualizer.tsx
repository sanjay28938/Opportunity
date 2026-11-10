"use client";

import { useState } from "react";

interface ControlFlowVisualizerProps {
  params?: Record<string, any>;
  activeStep?: number;
  reducedMotion?: boolean;
}

export default function ControlFlowVisualizer({
  params = {},
  activeStep = 0,
  reducedMotion = false,
}: ControlFlowVisualizerProps) {
  const [score, setScore] = useState<number>(85);

  const getBranch = () => {
    if (score >= 90) return { grade: "A", branch: "if score >= 90" };
    if (score >= 80) return { grade: "B", branch: "elif score >= 80" };
    if (score >= 70) return { grade: "C", branch: "elif score >= 70" };
    return { grade: "F", branch: "else" };
  };

  const current = getBranch();

  return (
    <div className="w-full bg-slate-950 text-slate-100 rounded-2xl p-5 border border-slate-800 space-y-5 select-none">
      {/* Top Banner */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 text-xs bg-slate-900/80 p-3 rounded-xl border border-slate-800">
        <div className="flex items-center gap-2">
          <span className="w-2 h-2 rounded-full bg-indigo-400" />
          <span className="font-mono text-indigo-400 font-bold">CONTROL FLOW:</span>
          <span className="text-slate-300">
            Active evaluation branch: <strong className="text-emerald-400 font-mono">{current.branch}</strong>
          </span>
        </div>
        <div className="font-mono text-xs text-slate-400">
          Result: <strong className="text-white bg-indigo-950 px-2 py-0.5 rounded border border-indigo-800">{current.grade}</strong>
        </div>
      </div>

      {/* Decision Tree / Flowchart Viewport */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 space-y-4">
        {/* Input Value Display */}
        <div className="flex items-center justify-center">
          <div className="bg-slate-950 border border-indigo-500/50 p-3 rounded-xl text-center shadow-md">
            <span className="text-[10px] uppercase font-bold text-slate-400">Decision Variable</span>
            <div className="text-xl font-mono font-black text-indigo-300">score = {score}</div>
          </div>
        </div>

        {/* Branches */}
        <div className="grid grid-cols-1 sm:grid-cols-4 gap-3 pt-2">
          {[
            { id: "A", condition: "score >= 90", label: "Grade A", target: "A" },
            { id: "B", condition: "score >= 80", label: "Grade B", target: "B" },
            { id: "C", condition: "score >= 70", label: "Grade C", target: "C" },
            { id: "F", condition: "else", label: "Grade F", target: "F" },
          ].map((branch) => {
            const isActive = current.grade === branch.target;

            return (
              <div
                key={branch.id}
                className={`p-3.5 rounded-xl border text-center transition-all ${
                  isActive
                    ? "bg-indigo-950 border-emerald-400 ring-2 ring-emerald-400/50 shadow-lg scale-102"
                    : "bg-slate-950 border-slate-800/80 opacity-50"
                }`}
              >
                <div className="text-[10px] font-mono text-slate-400 mb-1">{branch.condition}</div>
                <div
                  className={`text-xl font-black font-mono my-1 ${
                    isActive ? "text-emerald-400" : "text-slate-500"
                  }`}
                >
                  {branch.label}
                </div>
                {isActive && (
                  <span className="inline-block text-[10px] font-bold uppercase tracking-wider text-emerald-300 bg-emerald-500/20 px-2 py-0.5 rounded border border-emerald-500/30">
                    ✓ Condition Met
                  </span>
                )}
              </div>
            );
          })}
        </div>
      </div>

      {/* Interactive Controls Bar */}
      <div className="pt-2 border-t border-slate-800/80 flex items-center justify-between text-xs">
        <label className="flex items-center gap-3 text-xs text-slate-400 font-medium">
          <span>Test Input Score:</span>
          <input
            type="range"
            min={50}
            max={100}
            value={score}
            onChange={(e) => setScore(Number(e.target.value))}
            className="accent-indigo-500 cursor-pointer w-36"
          />
          <span className="font-mono text-white text-xs w-6">{score}</span>
        </label>
        <span className="text-[11px] text-slate-500">Drag slider to test branching transitions.</span>
      </div>
    </div>
  );
}
