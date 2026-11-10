"use client";

import { useState, useEffect } from "react";

interface DatabaseBTreeVisualizerProps {
  params?: Record<string, any>;
  activeStep?: number;
  reducedMotion?: boolean;
  onParamChange?: (k: string, v: any) => void;
}

export default function DatabaseBTreeVisualizer({
  params = {},
  activeStep = 0,
  reducedMotion = false,
}: DatabaseBTreeVisualizerProps) {
  const [targetId, setTargetId] = useState<number>(340);
  const [activeLevel, setActiveLevel] = useState<number>(0);
  const [isSearching, setIsSearching] = useState<boolean>(false);

  useEffect(() => {
    const stepNormalized = (activeStep || 0) % 4;
    setActiveLevel(stepNormalized);
  }, [activeStep]);

  const handleSearch = (id: number) => {
    setTargetId(id);
    setIsSearching(true);
    setTimeout(() => setIsSearching(false), 800);
  };

  return (
    <div className="space-y-4 text-slate-200 select-none">
      {/* Top Presets */}
      <div className="flex flex-wrap items-center justify-between gap-3 bg-slate-900/90 p-3 rounded-xl border border-slate-800">
        <div className="flex items-center gap-2">
          <span className="text-xs text-indigo-400 font-bold uppercase tracking-wider">
            🌲 PostgreSQL B-Tree Index &amp; Query Planner
          </span>
          <span className="text-[10px] bg-indigo-500/20 text-indigo-300 px-2 py-0.5 rounded-full border border-indigo-500/30 font-mono">
            O(log N) Index Scan
          </span>
        </div>

        <div className="flex items-center gap-2">
          <span className="text-xs text-slate-400 font-mono">Search Key:</span>
          {[85, 340, 780].map((k) => (
            <button
              key={k}
              onClick={() => handleSearch(k)}
              className={`px-2.5 py-1 rounded text-xs font-mono font-bold transition ${
                targetId === k
                  ? "bg-indigo-600 text-white"
                  : "bg-slate-800 text-slate-300 hover:text-white"
              }`}
            >
              id = {k}
            </button>
          ))}
        </div>
      </div>

      {/* 3D Tiered B-Tree Visual Canvas */}
      <div className="bg-slate-950 p-6 rounded-2xl border border-slate-800 min-h-[370px] flex flex-col justify-center items-center gap-6 relative overflow-hidden">
        {/* LEVEL 0: ROOT PAGE */}
        <div className="flex flex-col items-center">
          <div
            onClick={() => setActiveLevel(0)}
            className={`cursor-pointer px-6 py-2.5 rounded-xl border transition-all duration-300 flex items-center gap-4 shadow-xl ${
              activeLevel === 0
                ? "bg-indigo-950 border-indigo-500 text-white ring-4 ring-indigo-500/30 scale-105"
                : "bg-slate-900 border-slate-800 text-slate-300 hover:border-slate-700"
            }`}
          >
            <span className="font-mono text-xs font-extrabold text-cyan-300">Level 0: Root Page</span>
            <div className="flex items-center gap-1 font-mono text-xs bg-slate-950 px-2 py-0.5 rounded border border-slate-800">
              <span className="text-slate-400">&lt;200</span>
              <span className="text-amber-400">| [200, 600] |</span>
              <span className="text-slate-400">&gt;600</span>
            </div>
          </div>
        </div>

        {/* Tree Connectors L0 -> L1 */}
        <div className="w-96 h-4 border-t-2 border-l-2 border-r-2 border-slate-800 -my-3" />

        {/* LEVEL 1: BRANCH PAGES */}
        <div className="grid grid-cols-3 gap-6 w-full max-w-xl">
          <div
            onClick={() => setActiveLevel(1)}
            className={`cursor-pointer p-3 rounded-xl border transition-all flex flex-col items-center gap-1 shadow-md ${
              activeLevel === 1 && targetId < 200
                ? "bg-indigo-950 border-indigo-400 text-white ring-2 ring-indigo-400/40"
                : "bg-slate-900/70 border-slate-800 text-slate-400"
            }`}
          >
            <span className="font-mono text-[10px] text-slate-400">Branch Block #102</span>
            <span className="font-mono text-xs font-bold text-slate-200">Keys: [1 .. 199]</span>
          </div>

          <div
            onClick={() => setActiveLevel(1)}
            className={`cursor-pointer p-3 rounded-xl border transition-all flex flex-col items-center gap-1 shadow-md ${
              activeLevel === 1 && targetId >= 200 && targetId <= 600
                ? "bg-indigo-950 border-cyan-400 text-white ring-4 ring-cyan-500/30 scale-105"
                : "bg-slate-900/70 border-slate-800 text-slate-400"
            }`}
          >
            <span className="font-mono text-[10px] text-cyan-300 font-bold">Branch Block #103 (Matched)</span>
            <span className="font-mono text-xs font-bold text-white">Keys: [200 .. 599]</span>
          </div>

          <div
            onClick={() => setActiveLevel(1)}
            className={`cursor-pointer p-3 rounded-xl border transition-all flex flex-col items-center gap-1 shadow-md ${
              activeLevel === 1 && targetId > 600
                ? "bg-indigo-950 border-indigo-400 text-white ring-2 ring-indigo-400/40"
                : "bg-slate-900/70 border-slate-800 text-slate-400"
            }`}
          >
            <span className="font-mono text-[10px] text-slate-400">Branch Block #104</span>
            <span className="font-mono text-xs font-bold text-slate-200">Keys: [600 .. 1000]</span>
          </div>
        </div>

        {/* Tree Connectors L1 -> L2 */}
        <div className="w-48 h-4 border-t-2 border-slate-800 -my-3" />

        {/* LEVEL 2: LEAF PAGE & HEAP TUPLE POINTER */}
        <div className="flex flex-wrap items-center justify-center gap-4">
          <div
            onClick={() => setActiveLevel(2)}
            className={`cursor-pointer p-3.5 rounded-xl border transition-all flex items-center gap-3 shadow-lg ${
              activeLevel === 2
                ? "bg-indigo-950 border-amber-400 text-white ring-4 ring-amber-500/30 scale-105"
                : "bg-slate-900 border-slate-800 text-slate-300"
            }`}
          >
            <span className="w-2 h-2 rounded-full bg-amber-400 animate-ping" />
            <div className="font-mono text-xs">
              <span className="text-slate-400">Leaf Page #420: </span>
              <span className="text-amber-300 font-bold">Pointer tid=(Block 42, Offset 8)</span>
            </div>
          </div>

          <div
            onClick={() => setActiveLevel(3)}
            className={`cursor-pointer p-3.5 rounded-xl border transition-all flex items-center gap-3 shadow-lg ${
              activeLevel === 3
                ? "bg-slate-900 border-emerald-400 text-white ring-4 ring-emerald-500/30 scale-105"
                : "bg-slate-900/60 border-slate-800 text-slate-400"
            }`}
          >
            <span className="text-emerald-400 font-bold">✓ Heap Tuple Fetched:</span>
            <span className="font-mono text-xs text-white">id={targetId}, name="Nancy", status="Active"</span>
          </div>
        </div>
      </div>

      {/* Query Performance Comparison Card */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4 bg-slate-900/80 p-4 rounded-xl border border-slate-800 text-xs">
        <div className="space-y-1 bg-emerald-950/30 p-3 rounded-lg border border-emerald-500/30">
          <div className="flex items-center justify-between">
            <span className="font-bold text-emerald-300">⚡ B-Tree Index Scan (Active)</span>
            <span className="font-mono text-[10px] bg-emerald-500/20 text-emerald-200 px-2 py-0.5 rounded">0.038ms</span>
          </div>
          <p className="text-slate-300 text-[11px] leading-relaxed">
            Query Planner traverses Root → Branch → Leaf in exactly 3 disk page reads. Cost: O(log N).
          </p>
        </div>

        <div className="space-y-1 bg-rose-950/20 p-3 rounded-lg border border-rose-500/20">
          <div className="flex items-center justify-between">
            <span className="font-bold text-rose-300">🐢 Full Table Scan (Without Index)</span>
            <span className="font-mono text-[10px] bg-rose-500/20 text-rose-200 px-2 py-0.5 rounded">480.0ms</span>
          </div>
          <p className="text-slate-400 text-[11px] leading-relaxed">
            Engine must sequentially load all 2,000,000 table tuples into shared buffers. Cost: O(N).
          </p>
        </div>
      </div>
    </div>
  );
}
