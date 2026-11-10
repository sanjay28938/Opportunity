"use client";

import { useState } from "react";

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
}: JVMMemoryVisualizerProps) {
  const edenCapacity = params.eden_capacity_mb || 100;
  const survivorCapacity = 30;
  const oldGenCapacity = 200;
  const metaspaceCapacity = 80;
  const tenureThreshold = params.tenure_threshold || 3;

  const [edenObjects, setEdenObjects] = useState<MemoryObject[]>([
    { id: "e1", name: "req_buf", sizeMb: 25, age: 0, alive: true },
    { id: "e2", name: "tmp_list", sizeMb: 30, age: 0, alive: false }, // dead
  ]);

  const [s0Objects, setS0Objects] = useState<MemoryObject[]>([
    { id: "s1", name: "user_session", sizeMb: 15, age: 1, alive: true },
  ]);

  const [s1Objects, setS1Objects] = useState<MemoryObject[]>([]);
  const [activeSurvivor, setActiveSurvivor] = useState<"S0" | "S1">("S0");

  const [oldGenObjects, setOldGenObjects] = useState<MemoryObject[]>([
    { id: "o1", name: "db_pool", sizeMb: 60, age: 4, alive: true },
    { id: "o2", name: "app_cache", sizeMb: 40, age: 5, alive: true },
  ]);

  const [metaspaceUsedMb, setMetaspaceUsedMb] = useState(42);
  const [gcCount, setGcCount] = useState(0);
  const [oomTriggered, setOomTriggered] = useState(false);
  const [logMessage, setLogMessage] = useState(
    "JVM Memory Model initialized. Allocate objects in Eden or trigger Minor/Major GC sweeps."
  );

  // Compute used space
  const edenUsed = edenObjects.reduce((acc, o) => acc + o.sizeMb, 0);
  const s0Used = s0Objects.reduce((acc, o) => acc + o.sizeMb, 0);
  const s1Used = s1Objects.reduce((acc, o) => acc + o.sizeMb, 0);
  const oldGenUsed = oldGenObjects.reduce((acc, o) => acc + o.sizeMb, 0);

  // Actions
  const handleAllocate = (size: number = 25) => {
    if (oomTriggered) return;
    if (edenUsed + size > edenCapacity) {
      setLogMessage(`Eden space full (${edenUsed + size}MB > ${edenCapacity}MB)! Trigger Minor GC.`);
      return;
    }
    const isLive = Math.random() > 0.4;
    const newObj: MemoryObject = {
      id: `obj_${Date.now()}`,
      name: `data_${edenObjects.length + 1}`,
      sizeMb: size,
      age: 0,
      alive: isLive,
    };
    setEdenObjects((prev) => [...prev, newObj]);
    setLogMessage(`Allocated ${size}MB object '${newObj.name}' (${isLive ? "live reference" : "unreferenced/garbage"}) in Eden.`);
  };

  const handleMinorGC = () => {
    if (oomTriggered) return;
    setGcCount((c) => c + 1);

    // 1. Gather all living objects from Eden
    const livingEden = edenObjects.filter((o) => o.alive).map((o) => ({ ...o, age: o.age + 1 }));
    // 2. Gather living objects from current active survivor space
    const currentSurvivor = activeSurvivor === "S0" ? s0Objects : s1Objects;
    const livingSurvivor = currentSurvivor.filter((o) => o.alive).map((o) => ({ ...o, age: o.age + 1 }));

    // 3. Separate into promoted (age >= tenureThreshold) and remaining survivors
    const allSurvivors = [...livingEden, ...livingSurvivor];
    const promoted: MemoryObject[] = [];
    const remainingSurvivors: MemoryObject[] = [];

    for (const obj of allSurvivors) {
      if (obj.age >= tenureThreshold) {
        promoted.push(obj);
      } else {
        remainingSurvivors.push(obj);
      }
    }

    // Check Old Gen overflow
    const promotedTotal = promoted.reduce((a, b) => a + b.sizeMb, 0);
    if (oldGenUsed + promotedTotal > oldGenCapacity) {
      setOomTriggered(true);
      setLogMessage("java.lang.OutOfMemoryError: Java heap space! Old Generation overflowed.");
      return;
    }

    // Swap survivor spaces: if S0 was active, destination is S1
    if (activeSurvivor === "S0") {
      setS1Objects(remainingSurvivors);
      setS0Objects([]);
      setActiveSurvivor("S1");
    } else {
      setS0Objects(remainingSurvivors);
      setS1Objects([]);
      setActiveSurvivor("S0");
    }

    // Clear Eden
    setEdenObjects([]);
    // Append promoted to Old Gen
    setOldGenObjects((prev) => [...prev, ...promoted]);

    setLogMessage(
      `Minor GC # ${gcCount + 1}: Swept dead Eden objects. ${remainingSurvivors.length} survivors moved to ${activeSurvivor === "S0" ? "S1" : "S0"}. ${promoted.length} promoted to Old Gen.`
    );
  };

  const handleMajorGC = () => {
    if (oomTriggered) return;
    const survivingOld = oldGenObjects.filter((o) => o.alive);
    setOldGenObjects(survivingOld);
    setLogMessage("Major / Full GC complete: Old Generation compacted, unreferenced tenured objects collected.");
  };

  const handleReset = () => {
    setEdenObjects([
      { id: "e1", name: "req_buf", sizeMb: 25, age: 0, alive: true },
      { id: "e2", name: "tmp_list", sizeMb: 30, age: 0, alive: false },
    ]);
    setS0Objects([{ id: "s1", name: "user_session", sizeMb: 15, age: 1, alive: true }]);
    setS1Objects([]);
    setActiveSurvivor("S0");
    setOldGenObjects([
      { id: "o1", name: "db_pool", sizeMb: 60, age: 4, alive: true },
      { id: "o2", name: "app_cache", sizeMb: 40, age: 5, alive: true },
    ]);
    setMetaspaceUsedMb(42);
    setGcCount(0);
    setOomTriggered(false);
    setLogMessage("JVM memory reset to initial baseline.");
  };

  return (
    <div className="space-y-4 text-slate-200">
      {/* Controls Bar */}
      <div className="flex flex-wrap items-center justify-between gap-3 bg-slate-900/80 p-3 rounded-xl border border-slate-800">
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
            className="px-3 py-1.5 bg-emerald-600 hover:bg-emerald-500 disabled:opacity-50 text-white text-xs font-semibold rounded-lg shadow transition"
          >
            🧹 Run Minor GC
          </button>
          <button
            onClick={handleMajorGC}
            disabled={oomTriggered}
            className="px-3 py-1.5 bg-amber-600 hover:bg-amber-500 disabled:opacity-50 text-white text-xs font-semibold rounded-lg shadow transition"
          >
            🔥 Run Major / Full GC
          </button>
        </div>

        <button
          onClick={handleReset}
          className="px-3 py-1.5 bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs rounded-lg border border-slate-700 transition"
        >
          Reset JVM
        </button>
      </div>

      {oomTriggered && (
        <div className="p-3 bg-rose-950/60 border border-rose-600 rounded-xl text-xs text-rose-200 font-mono flex items-center gap-2">
          <span className="text-lg">💥</span>
          <span>CRITICAL: java.lang.OutOfMemoryError: Java heap space. Tenured generation exceeded max heap bound!</span>
        </div>
      )}

      {/* JVM Memory Sections Grid */}
      <div className="grid grid-cols-1 md:grid-cols-12 gap-4">
        {/* Young Generation (Eden + S0 + S1) - 6 cols */}
        <div className="md:col-span-6 space-y-3 bg-slate-900 border border-slate-800 rounded-xl p-3.5">
          <div className="flex items-center justify-between border-b border-slate-800 pb-2">
            <span className="text-xs font-bold text-cyan-400 uppercase tracking-wider">
              Young Generation (Young Gen)
            </span>
            <span className="text-[10px] text-slate-400 font-mono">Minor GC Realm</span>
          </div>

          {/* Eden Space */}
          <div className="space-y-1.5 bg-slate-950/70 p-3 rounded-lg border border-slate-800">
            <div className="flex justify-between text-xs">
              <span className="font-semibold text-slate-200">Eden Space</span>
              <span className="font-mono text-cyan-300 text-[11px]">
                {edenUsed} / {edenCapacity} MB ({Math.round((edenUsed / edenCapacity) * 100)}%)
              </span>
            </div>
            {/* Progress bar */}
            <div className="w-full h-2.5 bg-slate-800 rounded-full overflow-hidden">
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
                        ? "bg-cyan-950/80 text-cyan-300 border-cyan-800"
                        : "bg-rose-950/60 text-rose-300 border-rose-900 line-through"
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
                  ? "border-emerald-600/70 bg-emerald-950/20 text-emerald-200"
                  : "border-slate-800 bg-slate-950/40 text-slate-500"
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
                    <span key={o.id} className="text-[9px] font-mono bg-emerald-900/60 px-1 rounded">
                      {o.name} (a:{o.age})
                    </span>
                  ))
                )}
              </div>
            </div>

            <div
              className={`p-2.5 rounded-lg border transition ${
                activeSurvivor === "S1"
                  ? "border-emerald-600/70 bg-emerald-950/20 text-emerald-200"
                  : "border-slate-800 bg-slate-950/40 text-slate-500"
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
                    <span key={o.id} className="text-[9px] font-mono bg-emerald-900/60 px-1 rounded">
                      {o.name} (a:{o.age})
                    </span>
                  ))
                )}
              </div>
            </div>
          </div>
        </div>

        {/* Old Generation & Metaspace - 6 cols */}
        <div className="md:col-span-6 space-y-3 bg-slate-900 border border-slate-800 rounded-xl p-3.5">
          <div className="flex items-center justify-between border-b border-slate-800 pb-2">
            <span className="text-xs font-bold text-amber-400 uppercase tracking-wider">
              Old Gen (Tenured) & Metaspace
            </span>
            <span className="text-[10px] text-slate-400 font-mono">Major GC Realm</span>
          </div>

          {/* Old Gen Space */}
          <div className="space-y-1.5 bg-slate-950/70 p-3 rounded-lg border border-slate-800">
            <div className="flex justify-between text-xs">
              <span className="font-semibold text-slate-200">Tenured Generation</span>
              <span className="font-mono text-amber-300 text-[11px]">
                {oldGenUsed} / {oldGenCapacity} MB ({Math.round((oldGenUsed / oldGenCapacity) * 100)}%)
              </span>
            </div>
            <div className="w-full h-2.5 bg-slate-800 rounded-full overflow-hidden">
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
                  className="text-[10px] font-mono px-2 py-0.5 rounded border bg-amber-950/60 text-amber-300 border-amber-800"
                >
                  {obj.name} ({obj.sizeMb}MB, age:{obj.age})
                </span>
              ))}
            </div>
          </div>

          {/* Metaspace (Non-Heap) */}
          <div className="space-y-1.5 bg-slate-950/70 p-3 rounded-lg border border-slate-800">
            <div className="flex justify-between text-xs">
              <span className="font-semibold text-slate-200">Metaspace (Native Class Metadata)</span>
              <span className="font-mono text-purple-300 text-[11px]">
                {metaspaceUsedMb} / {metaspaceCapacity} MB
              </span>
            </div>
            <div className="w-full h-2 bg-slate-800 rounded-full overflow-hidden">
              <div
                className="h-full bg-purple-500 transition-all duration-300"
                style={{ width: `${(metaspaceUsedMb / metaspaceCapacity) * 100}%` }}
              />
            </div>
            <div className="text-[10px] text-slate-400 font-mono">
              Stores Loaded Classes (java.lang.String, etc.), Method Bytecode &amp; Constant Pools.
            </div>
          </div>
        </div>
      </div>

      {/* Info / Log Footer */}
      <div className="p-2.5 bg-slate-950 border border-slate-800 rounded-lg text-xs font-mono text-slate-400 flex items-center gap-2">
        <span className="text-cyan-400">ℹ</span>
        <span>{logMessage}</span>
      </div>
    </div>
  );
}
