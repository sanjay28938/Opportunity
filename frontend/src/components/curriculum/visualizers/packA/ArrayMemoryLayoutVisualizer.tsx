"use client";

import { useState } from "react";

interface ArrayMemoryLayoutVisualizerProps {
  params?: Record<string, any>;
  activeStep?: number;
  reducedMotion?: boolean;
  onParamChange?: (k: string, v: any) => void;
}

export default function ArrayMemoryLayoutVisualizer({
  params = {},
  activeStep = 0,
  reducedMotion = false,
  onParamChange,
}: ArrayMemoryLayoutVisualizerProps) {
  const elementSize = params.element_size_bytes || 4;
  const initialBase = params.base_address || "0x1000";
  const customItems = Array.isArray(params.items) && params.items.length > 0 ? params.items : [42, 87, 19, 56];
  const arrayName = params.arrayName || "arr";

  // Single Source of Truth: derive step directly from activeStep prop
  const currentStep = Math.min(Math.max(activeStep ?? 0, 0), 3);

  const stepConfigs = [
    {
      base: initialBase,
      cap: Math.max(customItems.length, 4),
      items: customItems.slice(0, 4),
      selected: 0,
      reallocated: false,
      log: `Step 1: Contiguous memory chunk allocated for ${arrayName} starting at base address ${initialBase}.`,
    },
    {
      base: initialBase,
      cap: Math.max(customItems.length, 4),
      items: customItems.slice(0, 4),
      selected: Math.min(1, customItems.length - 1),
      reallocated: false,
      log: `Step 2: Element offset calculated: address = base + (index * ${elementSize} bytes).`,
    },
    {
      base: initialBase,
      cap: Math.max(customItems.length, 4),
      items: customItems.slice(0, 4),
      selected: Math.min(2, customItems.length - 1),
      reallocated: false,
      log: `Step 3: Direct indexing in ${arrayName}[i] completes in O(1) time without traversing elements.`,
    },
    {
      base: "0x2000",
      cap: Math.max(customItems.length * 2, 8),
      items: customItems.concat(params.appendItem ?? 99),
      selected: customItems.length,
      reallocated: true,
      log: `Step 4: Dynamic array doubles capacity when reallocation threshold is reached.`,
    },
  ];

  const cfg = stepConfigs[currentStep];
  const baseAddress = cfg.base;
  const capacity = cfg.cap;
  const items = cfg.items;
  const selectedIndex = cfg.selected;
  const logMessage = cfg.log;
  const reallocated = cfg.reallocated;

  // Address arithmetic: Base + Index * Size
  const calculateAddress = (idx: number, baseStr = baseAddress) => {
    const baseInt = parseInt(baseStr, 16);
    const offset = idx * elementSize;
    return `0x${(baseInt + offset).toString(16).toUpperCase()}`;
  };

  const handleAppend = () => {
    onParamChange?.("activeStep", 3);
  };

  const handlePop = () => {
    onParamChange?.("activeStep", 0);
  };

  const handleReset = () => {
    onParamChange?.("activeStep", 0);
  };

  const selectedAddr = calculateAddress(selectedIndex);

  return (
    <div className="w-full bg-slate-50 text-slate-900 rounded-2xl p-5 border border-slate-200 space-y-5 select-none">
      {/* Top Banner */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 text-xs bg-white p-3 rounded-xl border border-slate-200">
        <div className="flex items-center gap-2">
          <span className="w-2 h-2 rounded-full bg-indigo-400" />
          <span className="font-mono text-indigo-700 font-bold">MEMORY ARITHMETIC:</span>
          <span className="text-slate-700 font-mono">
            &amp;{arrayName}[i] = Base + (i &times; {elementSize} bytes)
          </span>
        </div>
        <div className="flex items-center gap-2 text-[10px] font-mono text-slate-600">
          <span>Length: <strong className="text-slate-900">{items.length}</strong></span>
          <span>&middot;</span>
          <span>Capacity: <strong className="text-amber-700">{capacity}</strong></span>
        </div>
      </div>

      {/* Selected Index Formula Callout */}
      <div className="bg-indigo-50 border border-indigo-200 rounded-xl p-3 flex flex-col sm:flex-row sm:items-center justify-between gap-2 text-xs">
        <div>
          <span className="text-slate-600">Inspecting Index [{selectedIndex}]: </span>
          <span className="font-mono text-indigo-700 font-bold">
            {baseAddress} + ({selectedIndex} &times; {elementSize}) ={" "}
            <span className="text-emerald-700 underline underline-offset-2">{selectedAddr}</span>
          </span>
        </div>
        <span className="text-[11px] text-slate-600">
          Value: <strong className="text-slate-900 font-mono">{items[selectedIndex] ?? "empty"}</strong>
        </span>
      </div>

      {/* Main Memory Slots Visualization */}
      <div className="bg-white border border-slate-200 rounded-xl p-5 space-y-3">
        <div className="flex items-center justify-between text-xs text-slate-600 pb-1 border-b border-slate-200">
          <span className="font-mono">Base Address: {baseAddress}</span>
          {reallocated && (
            <span className="text-[10px] uppercase font-bold text-amber-700 bg-amber-100 px-2 py-0.5 rounded border border-amber-500/30">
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
                onClick={() => onParamChange?.("activeStep", idx % 4)}
                className={`p-3 rounded-xl border text-center transition-all cursor-pointer ${
                  isSelected
                    ? "bg-indigo-600 text-white border-indigo-400 shadow-lg ring-2 ring-indigo-400/50 scale-105"
                    : hasItem
                    ? "bg-slate-50 hover:bg-slate-100 border-slate-300 text-slate-800"
                    : "bg-slate-50 border-dashed border-slate-200 text-slate-600"
                }`}
              >
                <div className="text-[10px] font-mono text-slate-600 mb-1">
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
      <div className="pt-2 border-t border-slate-200 flex flex-wrap items-center justify-between gap-3 text-xs">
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
            className="px-3 py-2 rounded-lg bg-slate-100 hover:bg-slate-200 text-slate-700 font-semibold border border-slate-300 transition disabled:opacity-50"
          >
            &minus; Pop Element
          </button>
          <button
            onClick={handleReset}
            className="px-3 py-2 rounded-lg bg-slate-100 hover:bg-slate-200 text-slate-600 font-semibold border border-slate-300 transition"
          >
            Reset
          </button>
        </div>

        <div className="text-[11px] text-slate-600">
          {logMessage}
        </div>
      </div>
    </div>
  );
}
