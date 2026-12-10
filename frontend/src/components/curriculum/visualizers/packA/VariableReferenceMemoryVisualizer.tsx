"use client";

import { useState, useId, useEffect } from "react";
import { Link2, Pencil, RefreshCw, Trash2 } from "lucide-react";

interface HeapObject {
  id: string;
  address: string;
  type: string;
  value: string;
  refCount: number;
  isOrphan?: boolean;
}

interface StackVariable {
  name: string;
  type: string;
  refAddress: string;
}

interface VariableReferenceMemoryVisualizerProps {
  params?: Record<string, any>;
  activeStep?: number;
  reducedMotion?: boolean;
}

export default function VariableReferenceMemoryVisualizer({
  params = {},
  activeStep = 0,
  reducedMotion = false,
}: VariableReferenceMemoryVisualizerProps) {
  const gradientId = useId();

  // Initial State: stack variables and heap objects
  const [variables, setVariables] = useState<StackVariable[]>([
    { name: "scores", type: "list[int]", refAddress: "0x10A4" },
    { name: "user_name", type: "str", refAddress: "0x20F0" },
    { name: "alias_scores", type: "list[int]", refAddress: "0x10A4" }, // points to same heap object!
  ]);

  const [heapObjects, setHeapObjects] = useState<HeapObject[]>([
    { id: "h1", address: "0x10A4", type: "list", value: "[95, 88, 92]", refCount: 2 },
    { id: "h2", address: "0x20F0", type: "str", value: "'Alex'", refCount: 1 },
    { id: "h3", address: "0x33B8", type: "dict", value: "{'role': 'dev'}", refCount: 0, isOrphan: true },
  ]);

  const [gcRunning, setGcRunning] = useState(false);
  const [logMessage, setLogMessage] = useState("Ready. Inspect references linking Stack variables to Heap objects.");

  const showAddresses = params.show_addresses !== false;

  // Actions
  const handleDeclare = () => {
    const newAddr = `0x${Math.floor(0x4000 + Math.random() * 0x3000).toString(16).toUpperCase()}`;
    const newName = `data_${variables.length + 1}`;
    const newHeap: HeapObject = {
      id: `h_${Date.now()}`,
      address: newAddr,
      type: "list",
      value: "[10, 20]",
      refCount: 1,
    };
    const newVar: StackVariable = {
      name: newName,
      type: "list[int]",
      refAddress: newAddr,
    };
    setHeapObjects((prev) => [...prev, newHeap]);
    setVariables((prev) => [...prev, newVar]);
    setLogMessage(`Declared ${newName} referencing new Heap object at ${newAddr}.`);
  };

  const handleReassign = () => {
    if (variables.length === 0) return;
    const targetIdx = 0; // scores
    const oldAddr = variables[targetIdx].refAddress;
    const newAddr = `0x${Math.floor(0x7000 + Math.random() * 0x1000).toString(16).toUpperCase()}`;

    // Create new heap object
    const newHeap: HeapObject = {
      id: `h_${Date.now()}`,
      address: newAddr,
      type: "list",
      value: "[100, 100]",
      refCount: 1,
    };

    setHeapObjects((prev) =>
      prev
        .map((obj) => (obj.address === oldAddr ? { ...obj, refCount: Math.max(0, obj.refCount - 1), isOrphan: obj.refCount - 1 === 0 } : obj))
        .concat(newHeap)
    );

    setVariables((prev) =>
      prev.map((v, i) => (i === targetIdx ? { ...v, refAddress: newAddr } : v))
    );

    setLogMessage(`Reassigned '${variables[targetIdx].name}' from ${oldAddr} to new object at ${newAddr}.`);
  };

  const handleCopyReference = () => {
    if (variables.length === 0) return;
    const copyFrom = variables[0];
    const newName = `ref_copy_${variables.length + 1}`;
    const newVar: StackVariable = {
      name: newName,
      type: copyFrom.type,
      refAddress: copyFrom.refAddress,
    };

    setHeapObjects((prev) =>
      prev.map((obj) => (obj.address === copyFrom.refAddress ? { ...obj, refCount: obj.refCount + 1 } : obj))
    );
    setVariables((prev) => [...prev, newVar]);
    setLogMessage(`Copied reference: '${newName}' and '${copyFrom.name}' now point to identical address ${copyFrom.refAddress}.`);
  };

  const handleMutate = () => {
    // Mutate the list at 0x10A4 in place
    setHeapObjects((prev) =>
      prev.map((obj) => {
        if (obj.address === "0x10A4") {
          return { ...obj, value: "[95, 88, 92, 99]" };
        }
        return obj;
      })
    );
    setLogMessage("In-place mutation: Modified contents of 0x10A4 to include 99. Both references observe the update!");
  };

  const handleTriggerGC = () => {
    setGcRunning(true);
    setLogMessage("Garbage Collector sweep running: scanning references...");
    setTimeout(() => {
      setHeapObjects((prev) => prev.filter((obj) => !obj.isOrphan && obj.refCount > 0));
      setGcRunning(false);
      setLogMessage("Garbage Collection complete: deallocated unreachable objects and reclaimed memory.");
    }, reducedMotion ? 50 : 700);
  };

  // Synchronize with activeStep from VisualizerHost
  useEffect(() => {
    const stepNormalized = (activeStep || 0) % 4;
    if (stepNormalized === 0) {
      setVariables([
        { name: "scores", type: "list[int]", refAddress: "0x10A4" },
        { name: "user_name", type: "str", refAddress: "0x20F0" },
        { name: "alias_scores", type: "list[int]", refAddress: "0x10A4" },
      ]);
      setHeapObjects([
        { id: "h1", address: "0x10A4", type: "list", value: "[95, 88, 92]", refCount: 2 },
        { id: "h2", address: "0x20F0", type: "str", value: "'Alex'", refCount: 1 },
        { id: "h3", address: "0x33B8", type: "dict", value: "{'role': 'dev'}", refCount: 0, isOrphan: true },
      ]);
      setGcRunning(false);
      setLogMessage("Step 1/4: Local stack variables (scores, user_name) allocate pointers to heap addresses.");
    } else if (stepNormalized === 1) {
      handleDeclare();
    } else if (stepNormalized === 2) {
      handleCopyReference();
    } else if (stepNormalized === 3) {
      handleTriggerGC();
    }
  }, [activeStep]);

  return (
    <div className="w-full bg-slate-50 text-slate-900 rounded-2xl p-5 border border-slate-200 space-y-5 select-none">
      {/* Top Banner / Log */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 text-xs bg-white p-3 rounded-xl border border-slate-200">
        <div className="flex items-center gap-2">
          <span className="w-2 h-2 rounded-full bg-emerald-400 animate-ping" />
          <span className="font-mono text-emerald-700 font-bold">STATE:</span>
          <span className="text-slate-700">{logMessage}</span>
        </div>
        {gcRunning && (
          <span className="text-[10px] uppercase font-bold tracking-wider px-2 py-0.5 rounded bg-amber-100 text-amber-700 border border-amber-500/40">
            Sweeping Unreachable Memory...
          </span>
        )}
      </div>

      {/* Main Memory Diagram: STACK on left, HEAP on right */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6 relative">
        {/* STACK PANEL */}
        <div className="bg-white border border-slate-200 rounded-xl p-4 space-y-3">
          <div className="flex items-center justify-between border-b border-slate-200 pb-2">
            <div className="flex items-center gap-2">
              <span className="text-sm">📚</span>
              <h4 className="text-xs font-black uppercase tracking-wider text-indigo-700">
                Call Stack (Variables)
              </h4>
            </div>
            <span className="text-[10px] text-slate-500 font-mono">Fast Stack Memory</span>
          </div>

          <div className="space-y-2">
            {variables.map((v, idx) => (
              <div
                key={idx}
                className="p-3 bg-slate-50 border border-indigo-200 rounded-lg flex items-center justify-between text-xs hover:border-indigo-500 transition-colors"
              >
                <div>
                  <span className="font-mono font-bold text-slate-900 text-sm">{v.name}</span>
                  <span className="text-[10px] text-slate-600 ml-2">({v.type})</span>
                </div>
                <div className="flex items-center gap-2">
                  <span className="text-slate-600 text-[10px]">&rarr; ref</span>
                  <span className="font-mono text-xs px-2 py-0.5 rounded bg-indigo-50 text-indigo-700 border border-indigo-200">
                    {showAddresses ? v.refAddress : "Pointer"}
                  </span>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* HEAP PANEL */}
        <div className="bg-white border border-slate-200 rounded-xl p-4 space-y-3">
          <div className="flex items-center justify-between border-b border-slate-200 pb-2">
            <div className="flex items-center gap-2">
              <span className="text-sm">📦</span>
              <h4 className="text-xs font-black uppercase tracking-wider text-purple-700">
                Heap Space (Objects)
              </h4>
            </div>
            <span className="text-[10px] text-slate-500 font-mono">Dynamically Allocated</span>
          </div>

          <div className="space-y-2.5">
            {heapObjects.map((obj) => {
              const isOrphan = obj.refCount === 0 || obj.isOrphan;

              return (
                <div
                  key={obj.id}
                  className={`p-3 rounded-lg border text-xs transition-all ${
                    isOrphan
                      ? "bg-rose-50 border-rose-200 text-rose-700 opacity-60"
                      : "bg-slate-50 border-purple-200 text-purple-800"
                  }`}
                >
                  <div className="flex items-center justify-between mb-1">
                    <span className="font-mono text-[11px] font-bold text-slate-600">
                      {showAddresses ? `Address: ${obj.address}` : "Heap Object"}
                    </span>
                    <div className="flex items-center gap-2">
                      <span className="text-[10px] font-mono text-slate-600">
                        Type: <strong className="text-purple-700">{obj.type}</strong>
                      </span>
                      <span
                        className={`text-[10px] font-bold px-1.5 py-0.2 rounded ${
                          isOrphan ? "bg-rose-100 text-rose-800" : "bg-purple-100 text-purple-700"
                        }`}
                      >
                        Refs: {obj.refCount}
                      </span>
                    </div>
                  </div>

                  <div className="font-mono text-sm bg-white p-2 rounded border border-slate-200 text-emerald-700">
                    {obj.value}
                  </div>

                  {isOrphan && (
                    <div className="text-[10px] text-rose-700 font-semibold mt-1">
                      ⚠️ Unreachable: No variable references this object (Eligible for GC sweep).
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        </div>
      </div>

      {/* Interactive Controls Bar */}
      <div className="pt-2 border-t border-slate-200 flex flex-wrap items-center gap-2 text-xs">
        <span className="text-[11px] font-bold text-slate-600 uppercase tracking-wider mr-1">
          Simulate:
        </span>
        <button
          onClick={handleDeclare}
          className="px-3 py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white font-semibold transition"
        >
          + Declare Variable
        </button>
        <button
          onClick={handleCopyReference}
          className="px-3 py-1.5 rounded-lg bg-slate-100 hover:bg-slate-200 text-slate-800 font-semibold border border-slate-300 transition inline-flex items-center gap-1.5"
        >
          <Link2 className="w-3.5 h-3.5 text-indigo-600" />
          <span>Copy Reference (b = a)</span>
        </button>
        <button
          onClick={handleReassign}
          className="px-3 py-1.5 rounded-lg bg-slate-100 hover:bg-slate-200 text-slate-800 font-semibold border border-slate-300 transition inline-flex items-center gap-1.5"
        >
          <RefreshCw className="w-3.5 h-3.5 text-cyan-600" />
          <span>Reassign Reference</span>
        </button>
        <button
          onClick={handleMutate}
          className="px-3 py-1.5 rounded-lg bg-slate-100 hover:bg-slate-200 text-slate-800 font-semibold border border-slate-300 transition inline-flex items-center gap-1.5"
        >
          <Pencil className="w-3.5 h-3.5 text-amber-600" />
          <span>Mutate Object</span>
        </button>
        <button
          onClick={handleTriggerGC}
          disabled={gcRunning}
          className="px-3 py-1.5 rounded-lg bg-rose-50 hover:bg-rose-100 text-rose-800 font-semibold border border-rose-300 transition ml-auto disabled:opacity-50 inline-flex items-center gap-1.5"
        >
          <Trash2 className="w-3.5 h-3.5 text-rose-600" />
          <span>Sweep Garbage Collection</span>
        </button>
      </div>
    </div>
  );
}
