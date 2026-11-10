"use client";

import { useState } from "react";

interface LoopExecutionFlowVisualizerProps {
  params?: Record<string, any>;
  activeStep?: number;
  reducedMotion?: boolean;
}

export default function LoopExecutionFlowVisualizer({
  params = {},
  activeStep = 0,
  reducedMotion = false,
}: LoopExecutionFlowVisualizerProps) {
  const [totalIterations, setTotalIterations] = useState(params.iterations || 4);
  const [currentIteration, setCurrentIteration] = useState(0);
  const [currentPhase, setCurrentPhase] = useState<"init" | "check" | "body" | "step" | "terminated">("check");
  const [accumulator, setAccumulator] = useState(0);

  const values = [10, 25, 15, 30, 20, 45, 50, 35];

  const handleNextPhase = () => {
    if (currentPhase === "terminated") return;

    if (currentPhase === "init") {
      setCurrentPhase("check");
    } else if (currentPhase === "check") {
      if (currentIteration < totalIterations) {
        setCurrentPhase("body");
      } else {
        setCurrentPhase("terminated");
      }
    } else if (currentPhase === "body") {
      setAccumulator((prev) => prev + values[currentIteration % values.length]);
      setCurrentPhase("step");
    } else if (currentPhase === "step") {
      const nextIt = currentIteration + 1;
      setCurrentIteration(nextIt);
      if (nextIt < totalIterations) {
        setCurrentPhase("check");
      } else {
        setCurrentPhase("check"); // check will evaluate to false next
      }
    }
  };

  const handleReset = (newTotal = totalIterations) => {
    setTotalIterations(newTotal);
    setCurrentIteration(0);
    setCurrentPhase("check");
    setAccumulator(0);
  };

  const isConditionTrue = currentIteration < totalIterations;

  return (
    <div className="w-full bg-slate-950 text-slate-100 rounded-2xl p-5 border border-slate-800 space-y-5 select-none">
      {/* Top Banner */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 text-xs bg-slate-900/80 p-3 rounded-xl border border-slate-800">
        <div className="flex items-center gap-2">
          <span className="w-2 h-2 rounded-full bg-emerald-400" />
          <span className="font-mono text-emerald-400 font-bold">LOOP FLOW:</span>
          <span className="text-slate-300 font-mono">
            for i in range({totalIterations}): total += values[i]
          </span>
        </div>
        <div className="text-[10px] text-slate-400 font-mono">
          Phase: <strong className="text-white uppercase">{currentPhase}</strong>
        </div>
      </div>

      {/* Main Flow Visualizer */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 space-y-6">
        {/* Memory Register Badges */}
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-center">
          <div className="bg-slate-950 p-3 rounded-xl border border-slate-800">
            <span className="text-[10px] uppercase font-bold text-slate-500">Loop Counter (i)</span>
            <div className="text-2xl font-black text-indigo-400 font-mono mt-1">
              {currentIteration}
            </div>
          </div>
          <div className="bg-slate-950 p-3 rounded-xl border border-slate-800">
            <span className="text-[10px] uppercase font-bold text-slate-500">Target Bound (N)</span>
            <div className="text-2xl font-black text-slate-300 font-mono mt-1">
              {totalIterations}
            </div>
          </div>
          <div className="bg-slate-950 p-3 rounded-xl border border-slate-800">
            <span className="text-[10px] uppercase font-bold text-slate-500">Condition (i &lt; N)</span>
            <div
              className={`text-2xl font-black font-mono mt-1 ${
                isConditionTrue ? "text-emerald-400" : "text-rose-400"
              }`}
            >
              {isConditionTrue ? "True" : "False"}
            </div>
          </div>
          <div className="bg-slate-950 p-3 rounded-xl border border-slate-800">
            <span className="text-[10px] uppercase font-bold text-slate-500">Accumulator (total)</span>
            <div className="text-2xl font-black text-amber-300 font-mono mt-1">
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
                    ? "bg-indigo-950/70 border-indigo-500 shadow-md ring-1 ring-indigo-500/50"
                    : "bg-slate-950 border-slate-800/80 opacity-60"
                }`}
              >
                <div className="flex items-center justify-between mb-1">
                  <h5 className="font-bold text-white text-[11px]">{stage.title}</h5>
                  {isActive && (
                    <span className="w-1.5 h-1.5 rounded-full bg-indigo-400 animate-ping" />
                  )}
                </div>
                <div className="font-mono text-xs text-amber-300 bg-slate-900 p-1.5 rounded my-1.5">
                  {stage.code}
                </div>
                <p className="text-[10px] text-slate-400 leading-tight">{stage.desc}</p>
              </div>
            );
          })}
        </div>
      </div>

      {/* Controls Bar */}
      <div className="pt-2 border-t border-slate-800/80 flex flex-wrap items-center justify-between gap-3 text-xs">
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
            className="px-3 py-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 font-semibold border border-slate-700 transition"
          >
            Reset Loop
          </button>
        </div>

        <div className="flex items-center gap-3">
          <label className="text-xs text-slate-400 font-medium flex items-center gap-2">
            <span>Iterations (N):</span>
            <input
              type="range"
              min={1}
              max={8}
              value={totalIterations}
              onChange={(e) => handleReset(Number(e.target.value))}
              className="accent-indigo-500 cursor-pointer w-24"
            />
            <span className="font-mono text-white text-xs w-3">{totalIterations}</span>
          </label>
        </div>
      </div>
    </div>
  );
}
