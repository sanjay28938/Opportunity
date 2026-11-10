"use client";

import { useState } from "react";

interface ArrayMemoryLayoutVisualizerProps {
  params?: Record<string, any>;
  activeStep?: number;
  reducedMotion?: boolean;
}

export default function ArrayMemoryLayoutVisualizer({
  params = {},
  activeStep = 0,
  reducedMotion = false,
}: ArrayMemoryLayoutVisualizerProps) {
  const elementSize = params.element_size_bytes || 4;
  const initialBase = params.base_address || "0x1000";

  const [baseAddress, setBaseAddress] = useState(initialBase);
  const [capacity, setCapacity] = useState(4);
  const [items, setItems] = useState<number[]>([42, 87, 19, 56]);
  const [selectedIndex, setSelectedIndex] = useState<number>(1);
  const [logMessage, setLogMessage] = useState("Array elements are stored sequentially in contiguous memory addresses.");
  const [reallocated, setReallocated] = useState(false);

  // Address arithmetic: Base + Index * Size
  const calculateAddress = (idx: number, baseStr = baseAddress) => {
    const baseInt = parseInt(baseStr, 16);
    const offset = idx * elementSize;
    return `0x${(baseInt + offset).toString(16).toUpperCase()}`;
  };

  const handleAppend = () => {
    const nextVal = Math.floor(10 + Math.random() * 89);
    if (items.length >= capacity) {
      // Dynamic growth doubling!
      const newCap = capacity * 2;
      const newBase = `0x${(parseInt(baseAddress, 16) + 0x1000).toString(16).toUpperCase()}`;
      setCapacity(newCap);
      setBaseAddress(newBase);
      setItems((prev) => [...prev, nextVal]);
      setSelectedIndex(items.length);
      setReallocated(true);
      setLogMessage(
        `⚡ Dynamic Array Reallocation! Capacity exceeded (${capacity}). Reallocated contiguous block of size ${newCap} at ${newBase}.`
      );
    } else {
      setItems((prev) => [...prev, nextVal]);
      setSelectedIndex(items.length);
      setReallocated(false);
      setLogMessage(`Appended ${nextVal} at index ${items.length} (Address ${calculateAddress(items.length)}).`);
    }
  };

  const handlePop = () => {
    if (items.length === 0) return;
    const popped = items[items.length - 1];
    setItems((prev) => prev.slice(0, prev.length - 1));
    setSelectedIndex((prev) => Math.min(prev, Math.max(0, items.length - 2)));
    setLogMessage(`Popped item ${popped} from end of array.`);
  };

  const handleReset = () => {
    setBaseAddress(initialBase);
    setCapacity(4);
    setItems([42, 87, 19, 56]);
    setSelectedIndex(1);
    setReallocated(false);
    setLogMessage("Reset array memory model to initial state.");
  };

  const selectedAddr = calculateAddress(selectedIndex);

  return (
    <div className="w-full bg-slate-950 text-slate-100 rounded-2xl p-5 border border-slate-800 space-y-5 select-none">
      {/* Top Banner */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 text-xs bg-slate-900/80 p-3 rounded-xl border border-slate-800">
        <div className="flex items-center gap-2">
          <span className="w-2 h-2 rounded-full bg-indigo-400" />
          <span className="font-mono text-indigo-400 font-bold">MEMORY ARITHMETIC:</span>
          <span className="text-slate-300 font-mono">
            Address(i) = Base + (i &times; {elementSize} bytes)
          </span>
        </div>
        <div className="flex items-center gap-2 text-[10px] font-mono text-slate-400">
          <span>Length: <strong className="text-white">{items.length}</strong></span>
          <span>&middot;</span>
          <span>Capacity: <strong className="text-amber-300">{capacity}</strong></span>
        </div>
      </div>

      {/* Selected Index Formula Callout */}
      <div className="bg-indigo-950/40 border border-indigo-800/60 rounded-xl p-3 flex flex-col sm:flex-row sm:items-center justify-between gap-2 text-xs">
        <div>
          <span className="text-slate-400">Inspecting Index [{selectedIndex}]: </span>
          <span className="font-mono text-indigo-300 font-bold">
            {baseAddress} + ({selectedIndex} &times; {elementSize}) ={" "}
            <span className="text-emerald-400 underline underline-offset-2">{selectedAddr}</span>
          </span>
        </div>
        <span className="text-[11px] text-slate-400">
          Value: <strong className="text-white font-mono">{items[selectedIndex] ?? "empty"}</strong>
        </span>
      </div>

      {/* Main Memory Slots Visualization */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 space-y-3">
        <div className="flex items-center justify-between text-xs text-slate-400 pb-1 border-b border-slate-800">
          <span className="font-mono">Base Address: {baseAddress}</span>
          {reallocated && (
            <span className="text-[10px] uppercase font-bold text-amber-300 bg-amber-500/20 px-2 py-0.5 rounded border border-amber-500/30">
              Contiguous Reallocation Active
            </span>
          )}
        </div>

        {/* Memory Grid */}
        <div className="grid grid-cols-2 sm:grid-cols-4 md:grid-cols-8 gap-2.5 pt-2">
          {Array.from({ length: capacity }).map((_, idx) => {
            const hasItem = idx < items.length;
            const isSelected = idx === selectedIndex;
            const addr = calculateAddress(idx);

            return (
              <div
                key={idx}
                onClick={() => hasItem && setSelectedIndex(idx)}
                className={`p-3 rounded-xl border text-center transition-all cursor-pointer ${
                  isSelected
                    ? "bg-indigo-600 text-white border-indigo-400 shadow-lg ring-2 ring-indigo-400/50 scale-105"
                    : hasItem
                    ? "bg-slate-950 hover:bg-slate-800/80 border-slate-700 text-slate-200"
                    : "bg-slate-950/40 border-dashed border-slate-800 text-slate-600"
                }`}
              >
                <div className="text-[10px] font-mono text-slate-400 mb-1">
                  i = {idx}
                </div>
                <div className="text-base font-black font-mono my-0.5">
                  {hasItem ? items[idx] : "—"}
                </div>
                <div className="text-[9px] font-mono opacity-70 mt-1 truncate">
                  {addr}
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* Controls Bar */}
      <div className="pt-2 border-t border-slate-800/80 flex flex-wrap items-center justify-between gap-3 text-xs">
        <div className="flex items-center gap-2">
          <button
            onClick={handleAppend}
            className="px-3.5 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white font-bold transition shadow-sm"
          >
            + Append Element
          </button>
          <button
            onClick={handlePop}
            disabled={items.length === 0}
            className="px-3 py-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 font-semibold border border-slate-700 transition disabled:opacity-50"
          >
            &minus; Pop Element
          </button>
          <button
            onClick={handleReset}
            className="px-3 py-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-400 font-semibold border border-slate-700 transition"
          >
            Reset
          </button>
        </div>

        <div className="text-[11px] text-slate-400">
          {logMessage}
        </div>
      </div>
    </div>
  );
}
