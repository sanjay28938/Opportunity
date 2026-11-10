"use client";

import { useState, useEffect } from "react";

interface ReactFiberTreeVisualizerProps {
  params?: Record<string, any>;
  activeStep?: number;
  reducedMotion?: boolean;
  onParamChange?: (k: string, v: any) => void;
}

export default function ReactFiberTreeVisualizer({
  params = {},
  activeStep = 0,
  reducedMotion = false,
}: ReactFiberTreeVisualizerProps) {
  const [count, setCount] = useState<number>(4);
  const [activeNode, setActiveNode] = useState<string>("counter");
  const [is3D, setIs3D] = useState<boolean>(true);
  const [isDiffing, setIsDiffing] = useState<boolean>(false);

  // Synchronize with activeStep from VisualizerHost
  useEffect(() => {
    const stepNormalized = (activeStep || 0) % 4;
    if (stepNormalized === 0) {
      setActiveNode("root");
      setIsDiffing(false);
    } else if (stepNormalized === 1) {
      setActiveNode("counter");
      setIsDiffing(false);
    } else if (stepNormalized === 2) {
      setActiveNode("counter");
      setIsDiffing(true);
    } else if (stepNormalized === 3) {
      setActiveNode("badge");
      setIsDiffing(false);
    }
  }, [activeStep]);

  const handleTriggerMutation = () => {
    setIsDiffing(true);
    setCount((prev) => prev + 1);
    setTimeout(() => setIsDiffing(false), 900);
  };

  return (
    <div className="space-y-4 text-slate-200 select-none">
      {/* Top Presets / Controls */}
      <div className="flex flex-wrap items-center justify-between gap-3 bg-slate-900/90 p-3 rounded-xl border border-slate-800">
        <div className="flex items-center gap-2">
          <span className="text-xs text-indigo-400 font-bold uppercase tracking-wider">
            ⚛️ React Fiber Tree &amp; Virtual DOM
          </span>
          <span className="text-[10px] bg-indigo-500/20 text-indigo-300 px-2 py-0.5 rounded-full border border-indigo-500/30">
            Reconciliation Engine
          </span>
        </div>

        <div className="flex items-center gap-2">
          <button
            onClick={handleTriggerMutation}
            className="px-3 py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-bold transition flex items-center gap-1.5 shadow-md shadow-indigo-600/30 active:scale-95"
          >
            <span>⚡ Mutate State</span>
            <span className="bg-indigo-800 px-1.5 py-0.2 rounded text-[10px] font-mono">
              count = {count}
            </span>
          </button>
          <button
            onClick={() => setIs3D(!is3D)}
            className={`px-3 py-1.5 rounded-lg text-xs font-semibold border transition ${
              is3D
                ? "bg-amber-500/20 border-amber-500/40 text-amber-300"
                : "bg-slate-800 border-slate-700 text-slate-400 hover:text-white"
            }`}
          >
            {is3D ? "📐 3D Isometric" : "📄 2D Flat"}
          </button>
        </div>
      </div>

      {/* Main 3D Fiber Tree Canvas */}
      <div
        className={`bg-slate-950 p-6 rounded-2xl border border-slate-800 min-h-[380px] flex flex-col items-center justify-center relative overflow-hidden transition-all duration-500 ${
          is3D ? "perspective-[1000px]" : ""
        }`}
      >
        {/* Ambient Grid Background */}
        <div className="absolute inset-0 bg-[radial-gradient(#1e293b_1px,transparent_1px)] [background-size:16px_16px] opacity-40 pointer-events-none" />

        {/* Tree Container */}
        <div
          className={`flex flex-col items-center gap-6 w-full max-w-2xl transition-transform duration-500 ${
            is3D ? "rotate-x-[18deg] rotate-z-[-2deg] scale-[0.98]" : ""
          }`}
        >
          {/* LEVEL 0: ROOT FIBER */}
          <div
            onClick={() => setActiveNode("root")}
            className={`cursor-pointer px-5 py-2.5 rounded-xl border transition-all duration-300 flex items-center gap-2.5 shadow-lg ${
              activeNode === "root"
                ? "bg-indigo-950/90 border-indigo-500 text-white shadow-indigo-500/20 ring-2 ring-indigo-500/30 scale-105"
                : "bg-slate-900 border-slate-800 text-slate-300 hover:border-slate-700"
            }`}
          >
            <span className="w-2.5 h-2.5 rounded-full bg-indigo-500 animate-pulse" />
            <span className="font-mono text-xs font-bold">&lt;App /&gt;</span>
            <span className="text-[10px] text-slate-400 font-mono">FiberRoot</span>
          </div>

          {/* Connectors L0 -> L1 */}
          <div className="w-48 h-4 border-t-2 border-l-2 border-r-2 border-slate-800 -my-3" />

          {/* LEVEL 1: BRANCH NODES */}
          <div className="grid grid-cols-2 gap-12 w-full max-w-md">
            {/* Branch A: Static Navbar */}
            <div
              onClick={() => setActiveNode("navbar")}
              className={`cursor-pointer p-3 rounded-xl border transition-all flex flex-col items-center gap-1 shadow-md ${
                activeNode === "navbar"
                  ? "bg-slate-900 border-cyan-500 text-white shadow-cyan-500/20 ring-2 ring-cyan-500/30"
                  : "bg-slate-900/80 border-slate-800 text-slate-400 hover:border-slate-700"
              }`}
            >
              <div className="flex items-center gap-1.5 font-mono text-xs font-bold text-slate-200">
                <span>&lt;Navbar /&gt;</span>
              </div>
              <span className="text-[9px] text-emerald-400 font-mono">✓ Static (Bypassed)</span>
            </div>

            {/* Branch B: Reactive Dashboard */}
            <div
              onClick={() => setActiveNode("dashboard")}
              className={`cursor-pointer p-3 rounded-xl border transition-all flex flex-col items-center gap-1 shadow-md ${
                activeNode === "dashboard"
                  ? "bg-slate-900 border-indigo-500 text-white shadow-indigo-500/20 ring-2 ring-indigo-500/30"
                  : "bg-slate-900/80 border-slate-800 text-slate-300 hover:border-slate-700"
              }`}
            >
              <div className="flex items-center gap-1.5 font-mono text-xs font-bold text-white">
                <span className="w-2 h-2 rounded-full bg-cyan-400" />
                <span>&lt;Dashboard /&gt;</span>
              </div>
              <span className="text-[9px] text-slate-400 font-mono">Subtree Active</span>
            </div>
          </div>

          {/* Connectors L1 -> L2 */}
          <div className="w-32 h-4 border-t-2 border-r-2 border-slate-800 -my-3 ml-44" />

          {/* LEVEL 2: LEAF COMPONENT WITH STATE */}
          <div className="flex items-center justify-center gap-4">
            {/* The Counter Card Node */}
            <div
              onClick={() => setActiveNode("counter")}
              className={`cursor-pointer p-4 rounded-2xl border transition-all duration-300 flex flex-col items-center gap-2 shadow-xl ${
                isDiffing
                  ? "bg-amber-950/90 border-amber-400 text-white ring-4 ring-amber-500/40 scale-110 shadow-amber-500/30 animate-pulse"
                  : activeNode === "counter"
                  ? "bg-slate-900 border-indigo-400 text-white ring-2 ring-indigo-400/40"
                  : "bg-slate-900/90 border-slate-800 text-slate-300 hover:border-slate-700"
              }`}
            >
              <div className="flex items-center gap-2">
                <span className="w-2.5 h-2.5 rounded-full bg-amber-400" />
                <span className="font-mono text-xs font-extrabold text-amber-200">
                  &lt;CounterWidget /&gt;
                </span>
              </div>

              {/* Hook State Badge */}
              <div className="bg-slate-950 px-3 py-1 rounded-lg border border-slate-800 flex items-center gap-2 text-xs font-mono">
                <span className="text-slate-400">useState:</span>
                <span className="text-amber-300 font-bold">count = {count}</span>
              </div>

              {isDiffing && (
                <div className="text-[10px] bg-amber-500 text-slate-950 font-black px-2 py-0.5 rounded-full uppercase tracking-wider animate-bounce">
                  ⚡ Virtual DOM Diff Active
                </div>
              )}
            </div>

            {/* Child Node: Real DOM Target */}
            <div
              onClick={() => setActiveNode("badge")}
              className={`cursor-pointer p-3 rounded-xl border transition-all flex flex-col items-center gap-1 shadow-md ${
                activeNode === "badge"
                  ? "bg-slate-900 border-emerald-500 text-white ring-2 ring-emerald-500/30"
                  : "bg-slate-900/60 border-slate-800 text-slate-400"
              }`}
            >
              <span className="font-mono text-[11px] font-bold text-emerald-300">&lt;span&gt;{count}&lt;/span&gt;</span>
              <span className="text-[9px] text-slate-400 font-mono">Real DOM Target</span>
            </div>
          </div>
        </div>
      </div>

      {/* Bottom Fiber Details & Reconciliation Card */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-3 bg-slate-900/80 p-4 rounded-xl border border-slate-800 text-xs">
        <div className="space-y-1">
          <span className="text-slate-400 font-bold uppercase text-[10px] tracking-wider block">
            1. Fiber Tag &amp; Type
          </span>
          <p className="font-mono text-cyan-300">
            {activeNode === "root"
              ? "HostRoot (Tag 3) · &lt;App /&gt;"
              : activeNode === "counter"
              ? "FunctionComponent (Tag 0) · CounterWidget"
              : activeNode === "badge"
              ? "HostComponent (Tag 5) · &lt;span&gt;"
              : "FunctionComponent · &lt;Navbar /&gt;"}
          </p>
        </div>

        <div className="space-y-1">
          <span className="text-slate-400 font-bold uppercase text-[10px] tracking-wider block">
            2. Memoized State / Props
          </span>
          <p className="font-mono text-amber-300">
            {activeNode === "counter"
              ? `memoizedState: { count: ${count} }`
              : activeNode === "badge"
              ? `children: "${count}"`
              : "memoizedProps: { authenticated: true }"}
          </p>
        </div>

        <div className="space-y-1">
          <span className="text-slate-400 font-bold uppercase text-[10px] tracking-wider block">
            3. Reconciliation Invariant
          </span>
          <p className="text-slate-300 text-[11px] leading-relaxed">
            {isDiffing
              ? "Diffing detected state mutation in CounterWidget. Unchanged siblings (Navbar) are memoized and completely bypassed!"
              : "Fiber node is clean. React Fiber waits for the next user event or dispatched action."}
          </p>
        </div>
      </div>
    </div>
  );
}
