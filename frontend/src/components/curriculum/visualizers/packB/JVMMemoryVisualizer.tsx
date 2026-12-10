"use client";

import { useState } from "react";
import { Flame, Trash2 } from "lucide-react";

interface MemoryObject {
  id: string;
  name: string;
  sizeMb: number;
  age: number;
  alive: boolean;
}

interface JVMMemoryVisualizerProps {
  params?: Record<string, any>;
  activeStep?: number;
  reducedMotion?: boolean;
  onParamChange?: (k: string, v: any) => void;
}

export default function JVMMemoryVisualizer({
  params = {},
  activeStep = 0,
  reducedMotion = false,
  onParamChange,
}: JVMMemoryVisualizerProps) {
  const edenCapacity = params.eden_capacity_mb || 100;
  const survivorCapacity = 30;
  const oldGenCapacity = 200;
  const metaspaceCapacity = 80;
  const tenureThreshold = params.tenure_threshold || 3;

  // Single Source of Truth: derive memory state directly from activeStep prop
  const effectiveStep = Math.min(Math.max(activeStep ?? 0, 0), 3);

  const stepConfigs = [
    {
      eden: [
        { id: "e1", name: "req_buf", sizeMb: 25, age: 0, alive: true },
        { id: "e2", name: "tmp_list", sizeMb: 30, age: 0, alive: false },
      ],
      s0: [{ id: "s1", name: "user_session", sizeMb: 15, age: 1, alive: true }],
      s1: [] as MemoryObject[],
      survivor: "S0" as "S0" | "S1",
      oldGen: [
        { id: "o1", name: "db_pool", sizeMb: 60, age: 4, alive: true },
        { id: "o2", name: "app_cache", sizeMb: 40, age: 5, alive: true },
      ],
      log: "Step 1: Young generation objects allocated in Eden space.",
    },
    {
      eden: [] as MemoryObject[],
      s0: [
        { id: "s1", name: "user_session", sizeMb: 15, age: 2, alive: true },
        { id: "e1", name: "req_buf", sizeMb: 25, age: 1, alive: true },
      ],
      s1: [] as MemoryObject[],
      survivor: "S0" as "S0" | "S1",
      oldGen: [
        { id: "o1", name: "db_pool", sizeMb: 60, age: 4, alive: true },
        { id: "o2", name: "app_cache", sizeMb: 40, age: 5, alive: true },
      ],
      log: "Step 2: Minor GC swept unreferenced objects from Eden; survivors moved to S0.",
    },
    {
      eden: [{ id: "e3", name: "new_payload", sizeMb: 20, age: 0, alive: true }],
      s0: [] as MemoryObject[],
      s1: [
        { id: "s1", name: "user_session", sizeMb: 15, age: 3, alive: true },
        { id: "e1", name: "req_buf", sizeMb: 25, age: 2, alive: true },
      ],
      survivor: "S1" as "S0" | "S1",
      oldGen: [
        { id: "o1", name: "db_pool", sizeMb: 60, age: 4, alive: true },
        { id: "o2", name: "app_cache", sizeMb: 40, age: 5, alive: true },
      ],
      log: "Step 3: Survivor alternation: surviving objects compacted into S1.",
    },
    {
      eden: [] as MemoryObject[],
      s0: [] as MemoryObject[],
      s1: [{ id: "e1", name: "req_buf", sizeMb: 25, age: 3, alive: true }],
      survivor: "S1" as "S0" | "S1",
      oldGen: [
        { id: "o1", name: "db_pool", sizeMb: 60, age: 4, alive: true },
        { id: "o2", name: "app_cache", sizeMb: 40, age: 5, alive: true },
        { id: "s1", name: "user_session", sizeMb: 15, age: 4, alive: true },
      ],
      log: "Step 4: Objects reaching tenure threshold promoted to Tenured Old Gen.",
    },
  ];

  const cfg = stepConfigs[effectiveStep];
  const edenObjects = cfg.eden;
  const s0Objects = cfg.s0;
  const s1Objects = cfg.s1;
  const activeSurvivor = cfg.survivor;
  const oldGenObjects = cfg.oldGen;
  const logMessage = cfg.log;

  const [metaspaceUsedMb] = useState(42);
  const [gcCount] = useState(effectiveStep);
  const [oomTriggered] = useState(false);

  // Compute used space
  const edenUsed = edenObjects.reduce((acc, o) => acc + o.sizeMb, 0);
  const s0Used = s0Objects.reduce((acc, o) => acc + o.sizeMb, 0);
  const s1Used = s1Objects.reduce((acc, o) => acc + o.sizeMb, 0);
  const oldGenUsed = oldGenObjects.reduce((acc, o) => acc + o.sizeMb, 0);

  // Actions
  const handleAllocate = (size: number = 25) => {
    onParamChange?.("activeStep", 2);
  };

  const handleMinorGC = () => {
    onParamChange?.("activeStep", 1);
  };

  const handleMajorGC = () => {
    onParamChange?.("activeStep", 3);
  };

  const handleReset = () => {
    onParamChange?.("activeStep", 0);
  };

  return (
    <div className="space-y-4 text-slate-800">
      {/* Controls Bar */}
      <div className="flex flex-wrap items-center justify-between gap-3 bg-white p-3 rounded-xl border border-slate-200">
        <div className="flex flex-wrap items-center gap-2">
          <button
            onClick={() => handleAllocate(25)}
            disabled={oomTriggered}
            className="px-3 py-1.5 bg-cyan-600 hover:bg-cyan-500 disabled:opacity-50 text-white text-xs font-semibold rounded-lg shadow transition"
          >
            + Allocate 25MB (Eden)
          </button>
          <button
            onClick={handleMinorGC}
            disabled={oomTriggered}
            className="px-3 py-1.5 bg-emerald-600 hover:bg-emerald-700 disabled:opacity-50 text-white text-xs font-semibold rounded-lg shadow transition inline-flex items-center gap-1.5"
          >
            <Trash2 className="w-3.5 h-3.5" />
            <span>Run Minor GC</span>
          </button>
          <button
            onClick={handleMajorGC}
            disabled={oomTriggered}
            className="px-3 py-1.5 bg-amber-600 hover:bg-amber-700 disabled:opacity-50 text-white text-xs font-semibold rounded-lg shadow transition inline-flex items-center gap-1.5"
          >
            <Flame className="w-3.5 h-3.5" />
            <span>Run Major / Full GC</span>
          </button>
        </div>

        <button
          onClick={handleReset}
          className="px-3 py-1.5 bg-slate-100 hover:bg-slate-200 text-slate-700 text-xs rounded-lg border border-slate-300 transition"
        >
          Reset JVM
        </button>
      </div>

      {oomTriggered && (
        <div className="p-3 bg-rose-50 border border-rose-600 rounded-xl text-xs text-rose-800 font-mono flex items-center gap-2">
          <span className="text-lg">💥</span>
          <span>CRITICAL: java.lang.OutOfMemoryError: Java heap space. Tenured generation exceeded max heap bound!</span>
        </div>
      )}

      {/* JVM Memory Sections Grid */}
      <div className="grid grid-cols-1 md:grid-cols-12 gap-4">
        {/* Young Generation (Eden + S0 + S1) - 6 cols */}
        <div className="md:col-span-6 space-y-3 bg-white border border-slate-200 rounded-xl p-3.5">
          <div className="flex items-center justify-between border-b border-slate-200 pb-2">
            <span className="text-xs font-bold text-cyan-700 uppercase tracking-wider">
              Young Generation (Young Gen)
            </span>
            <span className="text-[10px] text-slate-600 font-mono">Minor GC Realm</span>
          </div>

          {/* Eden Space */}
          <div className="space-y-1.5 bg-slate-50 p-3 rounded-lg border border-slate-200">
            <div className="flex justify-between text-xs">
              <span className="font-semibold text-slate-800">Eden Space</span>
              <span className="font-mono text-cyan-700 text-[11px]">
                {edenUsed} / {edenCapacity} MB ({Math.round((edenUsed / edenCapacity) * 100)}%)
              </span>
            </div>
            {/* Progress bar */}
            <div className="w-full h-2.5 bg-slate-100 rounded-full overflow-hidden">
              <div
                className={`h-full transition-all duration-300 ${
                  edenUsed / edenCapacity > 0.8 ? "bg-amber-500" : "bg-cyan-500"
                }`}
                style={{ width: `${Math.min(100, (edenUsed / edenCapacity) * 100)}%` }}
              />
            </div>
            {/* Eden Object pills */}
            <div className="flex flex-wrap gap-1.5 pt-1">
              {edenObjects.length === 0 ? (
                <span className="text-[10px] text-slate-500 italic">Eden empty (clean after GC)</span>
              ) : (
                edenObjects.map((obj) => (
                  <span
                    key={obj.id}
                    className={`text-[10px] font-mono px-2 py-0.5 rounded border ${
                      obj.alive
                        ? "bg-cyan-50 text-cyan-700 border-cyan-200"
                        : "bg-rose-50 text-rose-700 border-rose-200 line-through"
                    }`}
                  >
                    {obj.name} ({obj.sizeMb}M, age:{obj.age})
                  </span>
                ))
              )}
            </div>
          </div>

          {/* Survivor S0 and S1 */}
          <div className="grid grid-cols-2 gap-2 text-xs">
            <div
              className={`p-2.5 rounded-lg border transition ${
                activeSurvivor === "S0"
                  ? "border-emerald-600/70 bg-emerald-50 text-emerald-800"
                  : "border-slate-200 bg-slate-50 text-slate-500"
              }`}
            >
              <div className="flex justify-between font-bold text-[11px] mb-1">
                <span>Survivor 0 (From)</span>
                <span>{s0Used}/{survivorCapacity}MB</span>
              </div>
              <div className="flex flex-wrap gap-1">
                {s0Objects.length === 0 ? (
                  <span className="text-[10px] italic opacity-60">Empty</span>
                ) : (
                  s0Objects.map((o) => (
                    <span key={o.id} className="text-[9px] font-mono bg-emerald-100 px-1 rounded">
                      {o.name} (a:{o.age})
                    </span>
                  ))
                )}
              </div>
            </div>

            <div
              className={`p-2.5 rounded-lg border transition ${
                activeSurvivor === "S1"
                  ? "border-emerald-600/70 bg-emerald-50 text-emerald-800"
                  : "border-slate-200 bg-slate-50 text-slate-500"
              }`}
            >
              <div className="flex justify-between font-bold text-[11px] mb-1">
                <span>Survivor 1 (To)</span>
                <span>{s1Used}/{survivorCapacity}MB</span>
              </div>
              <div className="flex flex-wrap gap-1">
                {s1Objects.length === 0 ? (
                  <span className="text-[10px] italic opacity-60">Empty</span>
                ) : (
                  s1Objects.map((o) => (
                    <span key={o.id} className="text-[9px] font-mono bg-emerald-100 px-1 rounded">
                      {o.name} (a:{o.age})
                    </span>
                  ))
                )}
              </div>
            </div>
          </div>
        </div>

        {/* Old Generation & Metaspace - 6 cols */}
        <div className="md:col-span-6 space-y-3 bg-white border border-slate-200 rounded-xl p-3.5">
          <div className="flex items-center justify-between border-b border-slate-200 pb-2">
            <span className="text-xs font-bold text-amber-700 uppercase tracking-wider">
              Old Gen (Tenured) & Metaspace
            </span>
            <span className="text-[10px] text-slate-600 font-mono">Major GC Realm</span>
          </div>

          {/* Old Gen Space */}
          <div className="space-y-1.5 bg-slate-50 p-3 rounded-lg border border-slate-200">
            <div className="flex justify-between text-xs">
              <span className="font-semibold text-slate-800">Tenured Generation</span>
              <span className="font-mono text-amber-700 text-[11px]">
                {oldGenUsed} / {oldGenCapacity} MB ({Math.round((oldGenUsed / oldGenCapacity) * 100)}%)
              </span>
            </div>
            <div className="w-full h-2.5 bg-slate-100 rounded-full overflow-hidden">
              <div
                className={`h-full transition-all duration-300 ${
                  oldGenUsed / oldGenCapacity > 0.85 ? "bg-rose-500" : "bg-amber-500"
                }`}
                style={{ width: `${Math.min(100, (oldGenUsed / oldGenCapacity) * 100)}%` }}
              />
            </div>
            <div className="flex flex-wrap gap-1.5 pt-1">
              {oldGenObjects.map((obj) => (
                <span
                  key={obj.id}
                  className="text-[10px] font-mono px-2 py-0.5 rounded border bg-amber-50 text-amber-700 border-amber-200"
                >
                  {obj.name} ({obj.sizeMb}MB, age:{obj.age})
                </span>
              ))}
            </div>
          </div>

          {/* Metaspace (Non-Heap) */}
          <div className="space-y-1.5 bg-slate-50 p-3 rounded-lg border border-slate-200">
            <div className="flex justify-between text-xs">
              <span className="font-semibold text-slate-800">Metaspace (Native Class Metadata)</span>
              <span className="font-mono text-purple-700 text-[11px]">
                {metaspaceUsedMb} / {metaspaceCapacity} MB
              </span>
            </div>
            <div className="w-full h-2 bg-slate-100 rounded-full overflow-hidden">
              <div
                className="h-full bg-purple-500 transition-all duration-300"
                style={{ width: `${(metaspaceUsedMb / metaspaceCapacity) * 100}%` }}
              />
            </div>
            <div className="text-[10px] text-slate-600 font-mono">
              Stores Loaded Classes (java.lang.String, etc.), Method Bytecode &amp; Constant Pools.
            </div>
          </div>
        </div>
      </div>

      {/* Info / Log Footer */}
      <div className="p-2.5 bg-slate-50 border border-slate-200 rounded-lg text-xs font-mono text-slate-600 flex items-center gap-2">
        <span className="text-cyan-700">ℹ</span>
        <span>{logMessage}</span>
      </div>
    </div>
  );
}
