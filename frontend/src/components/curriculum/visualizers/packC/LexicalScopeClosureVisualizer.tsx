"use client";

import { useState } from "react";
import { Sparkles, ArrowRight, Play, RotateCcw, Box, Layers, Cpu } from "lucide-react";

interface LexicalScopeClosureVisualizerProps {
  params?: Record<string, any>;
  activeStep?: number;
  reducedMotion?: boolean;
  onParamChange?: (k: string, v: any) => void;
}

export default function LexicalScopeClosureVisualizer({
  params = {},
  activeStep = 0,
  reducedMotion = false,
}: LexicalScopeClosureVisualizerProps) {
  const [mode, setMode] = useState<"standard" | "backpack" | "v8_internals">(
    params.mode === "backpack_analogy"
      ? "backpack"
      : params.mode === "v8_bytecode_inspector"
      ? "v8_internals"
      : "standard"
  );

  const [counterVal, setCounterVal] = useState<number>(0);
  const [stepIndex, setStepIndex] = useState<number>(activeStep || 0);
  const [historyLog, setHistoryLog] = useState<string[]>([
    "Global execution context initialized. 'makeCounter' defined.",
  ]);

  const stepsInfo = [
    {
      title: "Step 1: Outer Function Call (Frame Pushed)",
      detail: "const myCounter = makeCounter() is invoked. A new stack frame is pushed for makeCounter(). An Environment Record is created on the heap with 'count = 0'.",
      stackActive: true,
      heapActive: true,
    },
    {
      title: "Step 2: Outer Function Returns (Frame Popped, Scope Retained)",
      detail: "makeCounter() finishes. Its execution frame is POPPED off the call stack! However, 'myCounter' holds a reference to the inner function, which retains a pointer to the Heap Context.",
      stackActive: false,
      heapActive: true,
    },
    {
      title: "Step 3: Closure Invoked (State Mutated on Heap)",
      detail: "myCounter() is called. Stack pushes increment() frame. It reaches across the lexical environment pointer to read and update 'count' on the Heap in O(1) time.",
      stackActive: true,
      heapActive: true,
    },
  ];

  const handleNextStep = () => {
    setStepIndex((prev) => {
      const next = (prev + 1) % stepsInfo.length;
      if (next === 2) {
        setCounterVal((c) => c + 1);
        setHistoryLog((h) => [...h, `myCounter() called -> count incremented to ${counterVal + 1}`]);
      }
      return next;
    });
  };

  const handleReset = () => {
    setStepIndex(0);
    setCounterVal(0);
    setHistoryLog(["Global execution context initialized. 'makeCounter' defined."]);
  };

  const safeStepIndex = Math.min(Math.max(stepIndex ?? 0, 0), stepsInfo.length - 1);
  const currentStep = stepsInfo[safeStepIndex];

  return (
    <div className="space-y-4 text-slate-800">
      {/* Mode Switcher Bar */}
      <div className="flex flex-wrap items-center justify-between gap-3 bg-white p-3 rounded-xl border border-slate-200">
        <div className="flex items-center gap-2">
          <span className="text-xs text-slate-600 font-semibold uppercase tracking-wider">Visual Mode:</span>
          <button
            onClick={() => setMode("backpack")}
            className={`px-3 py-1 text-xs rounded-lg font-medium transition flex items-center gap-1.5 ${
              mode === "backpack"
                ? "bg-amber-600 text-white font-bold shadow"
                : "bg-slate-100 text-slate-600 hover:text-slate-900"
            }`}
          >
            <Box className="w-3.5 h-3.5" /> Beginner (Backpack)
          </button>
          <button
            onClick={() => setMode("standard")}
            className={`px-3 py-1 text-xs rounded-lg font-medium transition flex items-center gap-1.5 ${
              mode === "standard"
                ? "bg-cyan-600 text-white font-bold shadow"
                : "bg-slate-100 text-slate-600 hover:text-slate-900"
            }`}
          >
            <Layers className="w-3.5 h-3.5" /> Intermediate (Heap & Stack)
          </button>
          <button
            onClick={() => setMode("v8_internals")}
            className={`px-3 py-1 text-xs rounded-lg font-medium transition flex items-center gap-1.5 ${
              mode === "v8_internals"
                ? "bg-purple-600 text-white font-bold shadow"
                : "bg-slate-100 text-slate-600 hover:text-slate-900"
            }`}
          >
            <Cpu className="w-3.5 h-3.5" /> Master (V8 Bytecode)
          </button>
        </div>

        {/* Step Trigger */}
        <div className="flex items-center gap-2">
          <button
            onClick={handleNextStep}
            className="px-3 py-1 bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-bold rounded-lg transition flex items-center gap-1 shadow"
          >
            <Play className="w-3 h-3" /> Step Forward
          </button>
          <button
            onClick={handleReset}
            className="p-1.5 bg-slate-100 hover:bg-slate-200 text-slate-700 text-xs rounded-lg transition"
            title="Reset simulation"
          >
            <RotateCcw className="w-3.5 h-3.5" />
          </button>
        </div>
      </div>

      {/* Main Interactive Simulation Display */}
      <div className="bg-slate-50 border border-slate-200 rounded-xl p-5 min-h-[300px]">
        {mode === "backpack" ? (
          /* BEGINNER BACKPACK VIEW */
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6 items-center">
            <div className="space-y-3">
              <div className="inline-flex items-center gap-1.5 px-2.5 py-1 bg-amber-50 border border-amber-500/30 rounded-full text-amber-700 text-xs font-semibold">
                <Sparkles className="w-3.5 h-3.5" /> The Backpack Analogy
              </div>
              <h4 className="text-base font-bold text-slate-900">How Inner Functions Remember</h4>
              <p className="text-xs text-slate-700 leading-relaxed">
                When <code className="text-amber-700 font-mono">makeCounter()</code> finished, its house closed down.
                However, it packed a backpack containing <code className="text-amber-700 font-mono">count = {counterVal}</code> and
                handed it to <code className="text-amber-700 font-mono">myCounter</code>!
              </p>
              <div className="p-3 bg-white border border-slate-200 rounded-lg text-xs font-mono space-y-1">
                <div className="text-slate-600">// Current Value inside backpack:</div>
                <div className="text-emerald-700 font-bold text-sm">myCounter.backpack.count = {counterVal}</div>
              </div>
            </div>

            <div className="flex flex-col items-center justify-center p-6 bg-white border border-amber-500/30 rounded-xl text-center space-y-3">
              <div className={`w-28 h-28 rounded-2xl bg-amber-100 border-2 border-amber-500 flex flex-col items-center justify-center shadow-lg transition-transform ${reducedMotion ? '' : 'hover:scale-105'}`}>
                <span className="text-2xl">🎒</span>
                <span className="text-[11px] font-bold text-amber-700 uppercase tracking-wider mt-1">Closure Bag</span>
                <span className="text-xs font-mono font-bold text-slate-900 bg-amber-50 px-2 py-0.5 rounded mt-1">
                  count: {counterVal}
                </span>
              </div>
              <button
                onClick={() => setCounterVal((c) => c + 1)}
                className="px-4 py-1.5 bg-amber-600 hover:bg-amber-500 text-white text-xs font-bold rounded-lg shadow transition"
              >
                Reach into Backpack & Increment
              </button>
            </div>
          </div>
        ) : mode === "v8_internals" ? (
          /* MASTER V8 BYTECODE VIEW */
          <div className="space-y-4">
            <div className="flex items-center justify-between border-b border-slate-200 pb-2">
              <span className="text-xs font-bold text-purple-700 font-mono flex items-center gap-1.5">
                <Cpu className="w-4 h-4" /> V8 Ignition Bytecode Disassembly & Context Allocation
              </span>
              <span className="text-[11px] font-mono text-slate-600">Arch: x86_64 / TaggedPtr</span>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs font-mono">
              <div className="bg-white p-3 rounded-lg border border-slate-200 space-y-1">
                <div className="text-slate-600 mb-1">// Outer: makeCounter()</div>
                <div className="text-slate-700">0x00: <span className="text-purple-700 font-bold">CreateFunctionContext</span> [slots=1]</div>
                <div className="text-slate-700">0x02: <span className="text-cyan-700">PushContext</span> r0</div>
                <div className="text-slate-700">0x04: <span className="text-amber-700">LdaSmi</span> [0]</div>
                <div className="text-slate-700">0x06: <span className="text-purple-700 font-bold">StaContextSlot</span> [slot=0], [depth=0]</div>
                <div className="text-slate-700">0x0a: <span className="text-emerald-700">CreateClosure</span> [index=1]</div>
                <div className="text-slate-700">0x0c: Return</div>
              </div>

              <div className="bg-white p-3 rounded-lg border border-slate-200 space-y-1">
                <div className="text-slate-600 mb-1">// Inner Closure: increment()</div>
                <div className="text-slate-700">0x00: <span className="text-purple-700 font-bold">LdaContextSlot</span> [slot=0], [depth=1]</div>
                <div className="text-slate-700">0x02: <span className="text-cyan-700">Inc</span></div>
                <div className="text-slate-700">0x04: <span className="text-purple-700 font-bold">StaContextSlot</span> [slot=0], [depth=1]</div>
                <div className="text-slate-700">0x06: Star r0</div>
                <div className="text-slate-700">0x08: Return</div>
                <div className="mt-2 text-emerald-700 font-bold">Current Context Value: {counterVal}</div>
              </div>
            </div>
          </div>
        ) : (
          /* STANDARD HEAP & STACK VIEW */
          <div className="space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              {/* Call Stack Region */}
              <div className="bg-white border border-slate-200 rounded-xl p-4 flex flex-col justify-between">
                <div>
                  <div className="text-xs font-bold text-cyan-700 font-mono mb-2 uppercase tracking-wider flex items-center justify-between">
                    <span>Call Stack (LIFO)</span>
                    <span className="text-[10px] text-slate-500">Transient Memory</span>
                  </div>
                  <div className="space-y-2">
                    {stepIndex === 0 && (
                      <div className="p-2.5 bg-cyan-50 border border-cyan-500 rounded text-xs font-mono text-cyan-800 animate-pulse">
                        <div className="font-bold">frame: makeCounter()</div>
                        <div className="text-[11px] text-cyan-700">local env allocated</div>
                      </div>
                    )}
                    {stepIndex === 1 && (
                      <div className="p-2.5 bg-slate-100 border border-dashed border-slate-300 rounded text-xs font-mono text-slate-500 italic">
                        [makeCounter frame popped]
                      </div>
                    )}
                    {stepIndex === 2 && (
                      <div className="p-2.5 bg-emerald-50 border border-emerald-500 rounded text-xs font-mono text-emerald-800 animate-pulse">
                        <div className="font-bold">frame: increment()</div>
                        <div className="text-[11px] text-emerald-700">executing closure call</div>
                      </div>
                    )}
                    <div className="p-2.5 bg-slate-100 border border-slate-300 rounded text-xs font-mono text-slate-700">
                      <div>frame: global()</div>
                      <div className="text-[11px] text-slate-600">myCounter: fn [closure]</div>
                    </div>
                  </div>
                </div>
              </div>

              {/* Managed Heap Region */}
              <div className="bg-white border border-slate-200 rounded-xl p-4 flex flex-col justify-between">
                <div>
                  <div className="text-xs font-bold text-amber-700 font-mono mb-2 uppercase tracking-wider flex items-center justify-between">
                    <span>Managed Heap</span>
                    <span className="text-[10px] text-emerald-700">Persistent Enclosing Scope</span>
                  </div>
                  <div className="p-3 bg-amber-50 border-2 border-amber-500 rounded-lg space-y-2">
                    <div className="flex items-center justify-between text-xs font-mono">
                      <span className="font-bold text-amber-700">EnvironmentRecord @0x4A10</span>
                      <span className="text-[10px] bg-amber-100 text-amber-800 px-1.5 py-0.5 rounded">Retained</span>
                    </div>
                    <div className="p-2 bg-white rounded font-mono text-xs text-slate-800 flex items-center justify-between">
                      <span className="text-slate-600">count:</span>
                      <span className="text-emerald-700 font-bold text-sm">{counterVal}</span>
                    </div>
                    <div className="text-[11px] text-slate-600">
                      Pointer from: <code className="text-cyan-700">myCounter.[[Environment]]</code>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Explanation Banner */}
      <div className="p-3 bg-white border border-slate-200 rounded-xl text-xs space-y-1">
        <div className="font-bold text-cyan-700 font-mono">{currentStep.title}</div>
        <p className="text-slate-700 text-[11px] leading-relaxed">{currentStep.detail}</p>
      </div>
    </div>
  );
}
