"use client";

import { useState, useEffect } from "react";

interface StackFrame {
  id: string;
  name: string;
  args: Record<string, any>;
  locals: Record<string, any>;
  returnTo: string;
  returnValue?: any;
}

interface ExecutionCallStackVisualizerProps {
  params?: Record<string, any>;
  activeStep?: number;
  reducedMotion?: boolean;
}

export default function ExecutionCallStackVisualizer({
  params = {},
  activeStep = 0,
  reducedMotion = false,
}: ExecutionCallStackVisualizerProps) {
  const maxDepth = params.max_depth || 6;

  // Call stack frames (grows bottom-to-top)
  const [frames, setFrames] = useState<StackFrame[]>([
    {
      id: "f_global",
      name: "<module> (Global Scope)",
      args: {},
      locals: { result: "pending" },
      returnTo: "OS / Runtime",
    },
    {
      id: "f_main",
      name: "calculate_total()",
      args: { tax_rate: 0.08 },
      locals: { subtotal: 100 },
      returnTo: "<module>: Line 12",
    },
    {
      id: "f_helper",
      name: "compute_tax()",
      args: { amount: 100, rate: 0.08 },
      locals: { tax: 8.0 },
      returnTo: "calculate_total: Line 5",
      returnValue: 8.0,
    },
  ]);

  const [recursionDepth, setRecursionDepth] = useState(3);
  const [isStackOverflow, setIsStackOverflow] = useState(false);
  const [logMessage, setLogMessage] = useState("Call stack: compute_tax() executing at the top of stack.");

  const handlePushFrame = () => {
    if (frames.length >= maxDepth) {
      setIsStackOverflow(true);
      setLogMessage("🚨 RecursionError / StackOverflowError: Maximum call stack size exceeded!");
      return;
    }
    setIsStackOverflow(false);
    const newDepth = frames.length;
    const newFrame: StackFrame = {
      id: `f_${Date.now()}`,
      name: `factorial(n=${maxDepth - newDepth})`,
      args: { n: maxDepth - newDepth },
      locals: { partial: 1 },
      returnTo: `${frames[frames.length - 1].name}: Line 3`,
    };
    setFrames((prev) => [...prev, newFrame]);
    setRecursionDepth(frames.length + 1);
    setLogMessage(`Pushed new activation frame '${newFrame.name}'. Stack depth is now ${frames.length + 1}.`);
  };

  const handlePopFrame = () => {
    if (frames.length <= 1) {
      setLogMessage("Global frame cannot be popped until program termination.");
      return;
    }
    setIsStackOverflow(false);
    const popped = frames[frames.length - 1];
    setFrames((prev) => prev.slice(0, prev.length - 1));
    setRecursionDepth(frames.length - 1);
    setLogMessage(`Popped frame '${popped.name}'. Return value transferred to caller.`);
  };

  // Synchronize with activeStep from VisualizerHost
  useEffect(() => {
    const stepNormalized = (activeStep || 0) % 4;
    if (stepNormalized === 0) {
      setFrames([
        {
          id: "f_global",
          name: "<module> (Global Scope)",
          args: {},
          locals: { result: "pending" },
          returnTo: "OS / Runtime",
        },
      ]);
      setRecursionDepth(1);
      setIsStackOverflow(false);
      setLogMessage("Step 1/4: Global module scope frame initialized at bottom of stack.");
    } else if (stepNormalized === 1) {
      setFrames([
        {
          id: "f_global",
          name: "<module> (Global Scope)",
          args: {},
          locals: { result: "pending" },
          returnTo: "OS / Runtime",
        },
        {
          id: "f_main",
          name: "calculate_total()",
          args: { tax_rate: 0.08 },
          locals: { subtotal: 100 },
          returnTo: "<module>: Line 12",
        },
      ]);
      setRecursionDepth(2);
      setIsStackOverflow(false);
      setLogMessage("Step 2/4: calculate_total() activation frame pushed onto the call stack.");
    } else if (stepNormalized === 2) {
      setFrames([
        {
          id: "f_global",
          name: "<module> (Global Scope)",
          args: {},
          locals: { result: "pending" },
          returnTo: "OS / Runtime",
        },
        {
          id: "f_main",
          name: "calculate_total()",
          args: { tax_rate: 0.08 },
          locals: { subtotal: 100 },
          returnTo: "<module>: Line 12",
        },
        {
          id: "f_helper",
          name: "compute_tax()",
          args: { amount: 100, rate: 0.08 },
          locals: { tax: 8.0 },
          returnTo: "calculate_total: Line 5",
          returnValue: 8.0,
        },
      ]);
      setRecursionDepth(3);
      setIsStackOverflow(false);
      setLogMessage("Step 3/4: Nested compute_tax() frame pushed to top of stack with isolated local variables.");
    } else if (stepNormalized === 3) {
      setFrames([
        {
          id: "f_global",
          name: "<module> (Global Scope)",
          args: {},
          locals: { result: 108.0 },
          returnTo: "OS / Runtime",
        },
      ]);
      setRecursionDepth(1);
      setIsStackOverflow(false);
      setLogMessage("Step 4/4: Top frames resolved and popped. Result (108.0) returned to global scope.");
    }
  }, [activeStep]);

  const handleRecursionChange = (targetDepth: number) => {
    setRecursionDepth(targetDepth);
    if (targetDepth > maxDepth) {
      setIsStackOverflow(true);
      setLogMessage("🚨 Stack Overflow! Exceeded maximum stack depth limit.");
      return;
    }
    setIsStackOverflow(false);
    const newFrames: StackFrame[] = [
      {
        id: "f_global",
        name: "<module> (Global Scope)",
        args: {},
        locals: { n: targetDepth },
        returnTo: "OS / Runtime",
      },
    ];
    for (let i = 1; i <= targetDepth; i++) {
      newFrames.push({
        id: `f_rec_${i}`,
        name: `fibonacci(n=${targetDepth - i + 1})`,
        args: { n: targetDepth - i + 1 },
        locals: { base: i <= 2 },
        returnTo: i === 1 ? "<module>: Line 4" : `fibonacci: Line 5`,
        returnValue: i <= 2 ? 1 : undefined,
      });
    }
    setFrames(newFrames);
    setLogMessage(`Simulated recursive call tree with depth ${targetDepth}.`);
  };

  const handleReset = () => {
    setIsStackOverflow(false);
    handleRecursionChange(2);
  };

  return (
    <div className="w-full bg-slate-950 text-slate-100 rounded-2xl p-5 border border-slate-800 space-y-5 select-none">
      {/* Top Banner & Status */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 text-xs bg-slate-900/80 p-3 rounded-xl border border-slate-800">
        <div className="flex items-center gap-2">
          <span className={`w-2 h-2 rounded-full ${isStackOverflow ? "bg-rose-500 animate-ping" : "bg-indigo-400"}`} />
          <span className="font-mono text-indigo-400 font-bold">CALL STACK:</span>
          <span className={isStackOverflow ? "text-rose-300 font-bold" : "text-slate-300"}>{logMessage}</span>
        </div>
        <div className="flex items-center gap-2">
          <span className="text-[10px] text-slate-400 font-mono">
            Stack Depth: <strong className={isStackOverflow ? "text-rose-400" : "text-white"}>{frames.length}</strong> / {maxDepth}
          </span>
        </div>
      </div>

      {/* Main Stack Viewport (grows from bottom up, latest frame on top) */}
      <div
        className={`bg-slate-900 border rounded-xl p-4 flex flex-col-reverse gap-3 min-h-[280px] transition-colors relative ${
          isStackOverflow ? "border-rose-600 bg-rose-950/20" : "border-slate-800"
        }`}
      >
        {isStackOverflow && (
          <div className="absolute inset-0 bg-rose-950/70 backdrop-blur-xs flex flex-col items-center justify-center p-6 text-center z-20 rounded-xl">
            <span className="text-4xl mb-2">💥</span>
            <h4 className="text-base font-black text-rose-200 uppercase tracking-wider">
              RecursionError: Stack Overflow
            </h4>
            <p className="text-xs text-rose-300 max-w-sm mt-1">
              Function calls without proper termination base cases consume all stack memory frames and crash the program runtime.
            </p>
            <button
              onClick={handleReset}
              className="mt-4 px-4 py-2 bg-rose-600 hover:bg-rose-500 text-white rounded-lg text-xs font-bold transition shadow-sm"
            >
              Reset Call Stack
            </button>
          </div>
        )}

        {frames.map((frame, idx) => {
          const isTop = idx === frames.length - 1;

          return (
            <div
              key={frame.id}
              className={`p-3.5 rounded-xl border transition-all text-xs ${
                isTop
                  ? "bg-indigo-950/80 border-indigo-500 shadow-lg ring-1 ring-indigo-500/50"
                  : "bg-slate-950/70 border-slate-800 opacity-80"
              }`}
            >
              <div className="flex items-center justify-between mb-1.5">
                <div className="flex items-center gap-2">
                  <span className="font-mono text-sm font-black text-white">{frame.name}</span>
                  {isTop && (
                    <span className="px-2 py-0.2 rounded text-[10px] font-bold uppercase tracking-wider bg-emerald-500/20 text-emerald-300 border border-emerald-500/30">
                      Active Frame (TOS)
                    </span>
                  )}
                </div>
                <span className="text-[10px] text-slate-400 font-mono">
                  Return to: {frame.returnTo}
                </span>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 text-[11px] font-mono mt-2 bg-slate-900/60 p-2 rounded-lg border border-slate-800/60">
                <div>
                  <span className="text-slate-500">Arguments: </span>
                  <span className="text-amber-300 font-semibold">
                    {Object.keys(frame.args).length > 0
                      ? JSON.stringify(frame.args).replace(/["{}]/g, "")
                      : "none"}
                  </span>
                </div>
                <div>
                  <span className="text-slate-500">Locals: </span>
                  <span className="text-emerald-300 font-semibold">
                    {Object.keys(frame.locals).length > 0
                      ? JSON.stringify(frame.locals).replace(/["{}]/g, "")
                      : "none"}
                  </span>
                </div>
              </div>

              {frame.returnValue !== undefined && (
                <div className="mt-1.5 text-[10px] font-mono text-purple-300">
                  <span>↳ Return Value: </span>
                  <strong className="text-white">{frame.returnValue}</strong>
                </div>
              )}
            </div>
          );
        })}
      </div>

      {/* Controls Bar */}
      <div className="pt-2 border-t border-slate-800/80 flex flex-wrap items-center justify-between gap-3 text-xs">
        <div className="flex items-center gap-2">
          <button
            onClick={handlePushFrame}
            className="px-3 py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white font-semibold transition"
          >
            + Call Function (Push Frame)
          </button>
          <button
            onClick={handlePopFrame}
            className="px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 font-semibold border border-slate-700 transition"
          >
            &uarr; Return (Pop Frame)
          </button>
        </div>

        <div className="flex items-center gap-3">
          <label className="text-xs text-slate-400 font-medium flex items-center gap-2">
            <span>Recursion Depth:</span>
            <input
              type="range"
              min={1}
              max={maxDepth + 1}
              value={recursionDepth}
              onChange={(e) => handleRecursionChange(Number(e.target.value))}
              className="accent-indigo-500 cursor-pointer w-24"
            />
            <span className="font-mono text-white text-xs w-4">{recursionDepth}</span>
          </label>
          <button
            onClick={handleReset}
            className="px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs font-semibold border border-slate-700 transition"
          >
            Reset
          </button>
        </div>
      </div>
    </div>
  );
}
