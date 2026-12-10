"use client";

import { useState } from "react";

interface LoopExecutionFlowVisualizerProps {
  params?: Record<string, any>;
  activeStep?: number;
  reducedMotion?: boolean;
  onParamChange?: (k: string, v: any) => void;
}

export default function LoopExecutionFlowVisualizer({
  params = {},
  activeStep = 0,
  reducedMotion = false,
  onParamChange,
}: LoopExecutionFlowVisualizerProps) {
  const totalIterations = params.iterations || 4;
  const loopCode = params.code || `for i in range(${totalIterations}): total += values[i]`;
  const counterName = params.counterName || "Loop Counter (i)";
  const boundName = params.boundName || "Target Bound (N)";
  const conditionLabel = params.conditionText || "Condition (i < N)";
  const accumulatorLabel = params.accumulatorName || "Accumulator (total)";
  const values: number[] = Array.isArray(params.values) ? params.values : [10, 25, 15, 30, 20, 45, 50, 35];
  const maxPhases = totalIterations * 3;
  const rawStep = Math.min(Math.max(activeStep ?? 0, 0), maxPhases);

  let currentIteration = Math.min(Math.floor(rawStep / 3), totalIterations);
  let currentPhase: "init" | "check" | "body" | "step" | "terminated" = "check";
  let accumulator = 0;

  if (rawStep >= maxPhases) {
    currentPhase = "terminated";
    currentIteration = totalIterations;
    accumulator = values.slice(0, totalIterations).reduce((a: number, b: number) => a + b, 0);
  } else {
    const phaseMod = rawStep % 3;
    if (phaseMod === 0) currentPhase = "check";
    else if (phaseMod === 1) currentPhase = "body";
    else currentPhase = "step";

    const completedIterations = Math.floor(rawStep / 3);
    const sumCompleted = values.slice(0, completedIterations).reduce((a: number, b: number) => a + b, 0);
    accumulator = sumCompleted + (phaseMod >= 1 ? values[completedIterations % values.length] : 0);
  }

  const handleNextPhase = () => {
    if (rawStep < maxPhases) {
      onParamChange?.("activeStep", rawStep + 1);
    }
  };

  const handleReset = (newTotal = totalIterations) => {
    onParamChange?.("activeStep", 0);
  };

  const isConditionTrue = currentIteration < totalIterations;

  return (
    <div className="w-full bg-slate-50 text-slate-900 rounded-2xl p-5 border border-slate-200 space-y-5 select-none">
      {/* Top Banner */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 text-xs bg-white p-3 rounded-xl border border-slate-200">
        <div className="flex items-center gap-2">
          <span className="w-2 h-2 rounded-full bg-emerald-400" />
          <span className="font-mono text-emerald-700 font-bold">LOOP FLOW:</span>
          <span className="text-slate-700 font-mono">
            {loopCode}
          </span>
        </div>
        <div className="text-[10px] text-slate-600 font-mono">
          Phase: <strong className="text-slate-900 uppercase">{currentPhase}</strong>
        </div>
      </div>

      {/* Main Flow Visualizer */}
      <div className="bg-white border border-slate-200 rounded-xl p-5 space-y-6">
        {/* Memory Register Badges */}
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-center">
          <div className="bg-slate-50 p-3 rounded-xl border border-slate-200">
            <span className="text-[10px] uppercase font-bold text-slate-500">{counterName}</span>
            <div className="text-2xl font-black text-indigo-700 font-mono mt-1">
              {currentIteration}
            </div>
          </div>
          <div className="bg-slate-50 p-3 rounded-xl border border-slate-200">
            <span className="text-[10px] uppercase font-bold text-slate-500">{boundName}</span>
            <div className="text-2xl font-black text-slate-700 font-mono mt-1">
              {totalIterations}
            </div>
          </div>
          <div className="bg-slate-50 p-3 rounded-xl border border-slate-200">
            <span className="text-[10px] uppercase font-bold text-slate-500">{conditionLabel}</span>
            <div
              className={`text-2xl font-black font-mono mt-1 ${
                isConditionTrue ? "text-emerald-700" : "text-rose-700"
              }`}
            >
              {isConditionTrue ? "True" : "False"}
            </div>
          </div>
          <div className="bg-slate-50 p-3 rounded-xl border border-slate-200">
            <span className="text-[10px] uppercase font-bold text-slate-500">{accumulatorLabel}</span>
            <div className="text-2xl font-black text-amber-700 font-mono mt-1">
              {accumulator}
            </div>
          </div>
        </div>

        {/* 4-Stage Pipeline Lifecycle */}
        <div className="grid grid-cols-1 sm:grid-cols-4 gap-3">
          {[
            {
              id: "check",
              title: "1. Condition Check",
              code: `${currentIteration} < ${totalIterations}`,
              desc: isConditionTrue ? "Evaluates True (Enter body)" : "Evaluates False (Exit loop)",
            },
            {
              id: "body",
              title: "2. Body Execution",
              code: `total += ${values[currentIteration % values.length] || 0}`,
              desc: "Add current item to accumulator",
            },
            {
              id: "step",
              title: "3. Counter Increment",
              code: `i = ${currentIteration} + 1`,
              desc: "Advance iteration index pointer",
            },
            {
              id: "terminated",
              title: "4. Termination",
              code: "break / exit",
              desc: currentPhase === "terminated" ? "Loop terminated cleanly" : "Awaiting loop end",
            },
          ].map((stage) => {
            const isActive = currentPhase === stage.id;

            return (
              <div
                key={stage.id}
                className={`p-3.5 rounded-xl border transition-all text-xs ${
                  isActive
                    ? "bg-indigo-50 border-indigo-500 shadow-md ring-1 ring-indigo-500/50"
                    : "bg-slate-50 border-slate-200 opacity-60"
                }`}
              >
                <div className="flex items-center justify-between mb-1">
                  <h5 className="font-bold text-slate-900 text-[11px]">{stage.title}</h5>
                  {isActive && (
                    <span className="w-1.5 h-1.5 rounded-full bg-indigo-400 animate-ping" />
                  )}
                </div>
                <div className="font-mono text-xs text-amber-700 bg-white p-1.5 rounded my-1.5">
                  {stage.code}
                </div>
                <p className="text-[10px] text-slate-600 leading-tight">{stage.desc}</p>
              </div>
            );
          })}
        </div>
      </div>

      {/* Controls Bar */}
      <div className="pt-2 border-t border-slate-200 flex flex-wrap items-center justify-between gap-3 text-xs">
        <div className="flex items-center gap-2">
          <button
            onClick={handleNextPhase}
            disabled={currentPhase === "terminated"}
            className="px-4 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white font-bold transition disabled:opacity-50"
          >
            Step Loop Stage &rarr;
          </button>
          <button
            onClick={() => handleReset(totalIterations)}
            className="px-3 py-2 rounded-lg bg-slate-100 hover:bg-slate-200 text-slate-700 font-semibold border border-slate-300 transition"
          >
            Reset Loop
          </button>
        </div>

        <div className="flex items-center gap-3">
          <label className="text-xs text-slate-600 font-medium flex items-center gap-2">
            <span>Iterations (N):</span>
            <input
              type="range"
              min={1}
              max={8}
              value={totalIterations}
              onChange={(e) => handleReset(Number(e.target.value))}
              className="accent-indigo-500 cursor-pointer w-24"
            />
            <span className="font-mono text-slate-900 text-xs w-3">{totalIterations}</span>
          </label>
        </div>
      </div>
    </div>
  );
}
