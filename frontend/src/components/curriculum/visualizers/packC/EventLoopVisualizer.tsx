

"use client";

import React from "react";
import { ChevronLeft, ChevronRight } from "lucide-react";

interface StepState {
  stepNum: number;
  callStack: string[];
  webApis: string[];
  microtasks: string[];
  macrotasks: string[];
  consoleOut: string[];
  explanation: string;
}

interface EventLoopVisualizerProps {
  params?: Record<string, any>;
  activeStep?: number;
  reducedMotion?: boolean;
  onParamChange?: (k: string, v: any) => void;
}

export default function EventLoopVisualizer({
  params = {},
  activeStep = 0,
  reducedMotion = false,
  onParamChange,
}: EventLoopVisualizerProps) {
  // The classic JS snippet:
  // 1: console.log("A");
  // 2: setTimeout(() => console.log("B"), 0);
  // 3: Promise.resolve().then(() => console.log("C"));
  // 4: console.log("D");
  const executionSteps: StepState[] = [
    {
      stepNum: 0,
      callStack: ["global()"],
      webApis: [],
      microtasks: [],
      macrotasks: [],
      consoleOut: [],
      explanation: "Initial state: global script starts executing on Call Stack.",
    },
    {
      stepNum: 1,
      callStack: ["global()", 'console.log("A")'],
      webApis: [],
      microtasks: [],
      macrotasks: [],
      consoleOut: [],
      explanation: "Line 1: console.log('A') pushed to Call Stack.",
    },
    {
      stepNum: 2,
      callStack: ["global()"],
      webApis: [],
      microtasks: [],
      macrotasks: [],
      consoleOut: ["A"],
      explanation: "Line 1 executes: 'A' printed to console, frame popped.",
    },
    {
      stepNum: 3,
      callStack: ["global()", "setTimeout(cbB, 0)"],
      webApis: [],
      microtasks: [],
      macrotasks: [],
      consoleOut: ["A"],
      explanation: "Line 2: setTimeout() called. Dispatches timer to Web APIs.",
    },
    {
      stepNum: 4,
      callStack: ["global()"],
      webApis: ["Timer (cbB, 0ms)"],
      microtasks: [],
      macrotasks: [],
      consoleOut: ["A"],
      explanation: "Timer registered in Web APIs. Call Stack moves immediately to next synchronous line.",
    },
    {
      stepNum: 5,
      callStack: ["global()", "Promise.resolve().then(cbC)"],
      webApis: ["Timer (cbB, 0ms)"],
      microtasks: [],
      macrotasks: [],
      consoleOut: ["A"],
      explanation: "Line 3: Promise resolves immediately, enqueuing cbC into Microtask Queue.",
    },
    {
      stepNum: 6,
      callStack: ["global()"],
      webApis: ["Timer (cbB, 0ms)"],
      microtasks: ["cbC // 'C'"],
      macrotasks: [],
      consoleOut: ["A"],
      explanation: "Microtask Queue receives cbC callback. Web API timer completes -> moves cbB to Macrotask Queue.",
    },
    {
      stepNum: 7,
      callStack: ["global()", 'console.log("D")'],
      webApis: [],
      microtasks: ["cbC // 'C'"],
      macrotasks: ["cbB // 'B'"],
      consoleOut: ["A"],
      explanation: "Line 4: console.log('D') pushed onto Call Stack.",
    },
    {
      stepNum: 8,
      callStack: ["global()"],
      webApis: [],
      microtasks: ["cbC // 'C'"],
      macrotasks: ["cbB // 'B'"],
      consoleOut: ["A", "D"],
      explanation: "Line 4 executes: 'D' printed to console. Synchronous script finishes! global() frame pops.",
    },
    {
      stepNum: 9,
      callStack: [],
      webApis: [],
      microtasks: ["cbC // 'C'"],
      macrotasks: ["cbB // 'B'"],
      consoleOut: ["A", "D"],
      explanation: "EVENT LOOP CHECK: Call Stack is empty! Rule: Drain ALL microtasks before any macrotask.",
    },
    {
      stepNum: 10,
      callStack: ["cbC()", 'console.log("C")'],
      webApis: [],
      microtasks: [],
      macrotasks: ["cbB // 'B'"],
      consoleOut: ["A", "D"],
      explanation: "Microtask cbC popped from queue and executed on Call Stack.",
    },
    {
      stepNum: 11,
      callStack: [],
      webApis: [],
      microtasks: [],
      macrotasks: ["cbB // 'B'"],
      consoleOut: ["A", "D", "C"],
      explanation: "'C' printed to console. Microtask Queue is completely empty now.",
    },
    {
      stepNum: 12,
      callStack: ["cbB()", 'console.log("B")'],
      webApis: [],
      microtasks: [],
      macrotasks: [],
      consoleOut: ["A", "D", "C"],
      explanation: "EVENT LOOP TICK: Macrotask cbB dequeued and pushed onto Call Stack.",
    },
    {
      stepNum: 13,
      callStack: [],
      webApis: [],
      microtasks: [],
      macrotasks: [],
      consoleOut: ["A", "D", "C", "B"],
      explanation: "COMPLETE! 'B' printed. Final execution output order: A, D, C, B.",
    },
  ];

  const currentStepIndex = Math.min(Math.max(activeStep ?? 0, 0), executionSteps.length - 1);
  const current = executionSteps[currentStepIndex];

  return (
    <div className="space-y-4 text-slate-800">
      {/* Top Playback Bar */}
      <div className="flex flex-wrap items-center justify-between gap-3 bg-white p-3 rounded-xl border border-slate-200">
        <div className="flex items-center gap-2">
          <button
            disabled={currentStepIndex === 0}
            onClick={() => onParamChange?.("activeStep", Math.max(0, currentStepIndex - 1))}
            className="px-2.5 py-1 bg-slate-100 hover:bg-slate-200 disabled:opacity-40 text-xs font-semibold text-slate-700 rounded border border-slate-300 inline-flex items-center gap-1"
          >
            <ChevronLeft className="w-3.5 h-3.5" />
            <span>Back</span>
          </button>
          <span className="text-xs font-mono text-cyan-700">
            Step {current.stepNum} / {executionSteps.length - 1}
          </span>
          <button
            disabled={currentStepIndex >= executionSteps.length - 1}
            onClick={() => onParamChange?.("activeStep", Math.min(executionSteps.length - 1, currentStepIndex + 1))}
            className="px-2.5 py-1 bg-cyan-600 hover:bg-cyan-500 disabled:opacity-40 text-white text-xs font-semibold rounded shadow inline-flex items-center gap-1"
          >
            <span>Step</span>
            <ChevronRight className="w-3.5 h-3.5" />
          </button>
        </div>

        <button
          onClick={() => onParamChange?.("activeStep", 0)}
          className="px-2.5 py-1 bg-slate-100 hover:bg-slate-200 text-slate-700 text-xs rounded-lg border border-slate-300"
        >
          Reset Trace
        </button>
      </div>

      {/* 4-Quadrant Runtime Architecture */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {/* Quadrant 1: Call Stack (LIFO) */}
        <div className="bg-white border border-slate-200 rounded-xl p-3.5 space-y-2">
          <div className="flex items-center justify-between border-b border-slate-200 pb-1.5">
            <span className="text-xs font-bold text-cyan-700 uppercase tracking-wider">
              Call Stack (LIFO)
            </span>
            <span className="text-[10px] text-slate-600 font-mono">Top executes first</span>
          </div>
          <div className="min-h-[90px] flex flex-col-reverse justify-start gap-1.5 bg-slate-50 p-2.5 rounded-lg border border-slate-200">
            {current.callStack.length === 0 ? (
              <span className="text-xs font-mono text-slate-600 italic">Call Stack Empty (Idle)</span>
            ) : (
              current.callStack.map((frame, idx) => (
                <div
                  key={idx}
                  className={`px-2 py-1 rounded text-xs font-mono border ${
                    idx === current.callStack.length - 1
                      ? "border-cyan-500 bg-cyan-50 text-slate-900 font-bold"
                      : "border-slate-300 bg-white text-slate-600"
                  }`}
                >
                  {frame}
                </div>
              ))
            )}
          </div>
        </div>

        {/* Quadrant 2: Web APIs */}
        <div className="bg-white border border-slate-200 rounded-xl p-3.5 space-y-2">
          <div className="flex items-center justify-between border-b border-slate-200 pb-1.5">
            <span className="text-xs font-bold text-purple-700 uppercase tracking-wider">
              Web APIs / C++ Threads
            </span>
            <span className="text-[10px] text-slate-600 font-mono">Timers &amp; Network</span>
          </div>
          <div className="min-h-[90px] flex flex-col gap-1.5 bg-slate-50 p-2.5 rounded-lg border border-slate-200">
            {current.webApis.length === 0 ? (
              <span className="text-xs font-mono text-slate-600 italic">No pending async jobs</span>
            ) : (
              current.webApis.map((job, idx) => (
                <div key={idx} className="px-2 py-1 rounded text-xs font-mono border border-purple-200 bg-purple-50 text-purple-800">
                  {job}
                </div>
              ))
            )}
          </div>
        </div>

        {/* Quadrant 3: Microtask Queue (High Priority) */}
        <div className="bg-white border border-slate-200 rounded-xl p-3.5 space-y-2">
          <div className="flex items-center justify-between border-b border-slate-200 pb-1.5">
            <span className="text-xs font-bold text-emerald-700 uppercase tracking-wider">
              Microtask Queue (Promises)
            </span>
            <span className="text-[10px] text-emerald-700 font-mono font-bold">Priority: HIGH (Drains 1st)</span>
          </div>
          <div className="min-h-[60px] flex items-center gap-1.5 bg-slate-50 p-2.5 rounded-lg border border-slate-200 overflow-x-auto">
            {current.microtasks.length === 0 ? (
              <span className="text-xs font-mono text-slate-600 italic">Queue Empty</span>
            ) : (
              current.microtasks.map((task, idx) => (
                <div key={idx} className="px-2.5 py-1 rounded text-xs font-mono border border-emerald-600 bg-emerald-50 text-emerald-800">
                  {task}
                </div>
              ))
            )}
          </div>
        </div>

        {/* Quadrant 4: Macrotask / Task Queue */}
        <div className="bg-white border border-slate-200 rounded-xl p-3.5 space-y-2">
          <div className="flex items-center justify-between border-b border-slate-200 pb-1.5">
            <span className="text-xs font-bold text-amber-700 uppercase tracking-wider">
              Macrotask Queue (Timers / I/O)
            </span>
            <span className="text-[10px] text-slate-600 font-mono">Runs after microtasks</span>
          </div>
          <div className="min-h-[60px] flex items-center gap-1.5 bg-slate-50 p-2.5 rounded-lg border border-slate-200 overflow-x-auto">
            {current.macrotasks.length === 0 ? (
              <span className="text-xs font-mono text-slate-600 italic">Queue Empty</span>
            ) : (
              current.macrotasks.map((task, idx) => (
                <div key={idx} className="px-2.5 py-1 rounded text-xs font-mono border border-amber-600 bg-amber-50 text-amber-800">
                  {task}
                </div>
              ))
            )}
          </div>
        </div>
      </div>

      {/* Terminal Console Output */}
      <div className="bg-slate-50 border border-slate-200 rounded-xl p-3 font-mono text-xs space-y-1">
        <div className="text-slate-500 uppercase tracking-wider text-[10px] font-bold">Terminal Output:</div>
        <div className="text-emerald-700 flex items-center gap-2">
          <span>&gt;</span>
          <span>{current.consoleOut.join(" ") || "<Waiting for output...>"}</span>
        </div>
      </div>

      {/* Info / Log Footer */}
      <div className="p-2.5 bg-slate-50 border border-slate-200 rounded-lg text-xs font-mono text-slate-600 flex items-center gap-2">
        <span className="text-cyan-700">ℹ</span>
        <span>{current.explanation}</span>
      </div>
    </div>
  );
}
