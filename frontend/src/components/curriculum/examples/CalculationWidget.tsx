"use client";

import { useState } from "react";

interface CalculationWidgetProps {
  formulaText?: string;
  params?: Record<string, any>;
  expectedResult?: any;
}

export default function CalculationWidget({
  formulaText = "Address = Base + (Index * ElementSize)",
  params = {},
  expectedResult,
}: CalculationWidgetProps) {
  const [baseAddress, setBaseAddress] = useState<number>(0x1000);
  const [index, setIndex] = useState<number>(params.index !== undefined ? params.index : 4);
  const [elementSize, setElementSize] = useState<number>(params.size !== undefined ? params.size : 4);

  // Compute
  const offsetBytes = index * elementSize;
  const targetAddress = baseAddress + offsetBytes;
  const targetHex = `0x${targetAddress.toString(16).toUpperCase()}`;

  return (
    <div className="space-y-4 bg-slate-900 border border-slate-800 rounded-xl p-4 text-slate-200">
      {/* Header */}
      <div className="border-b border-slate-800 pb-2 flex items-center justify-between">
        <div>
          <span className="text-xs font-bold text-cyan-400 uppercase tracking-wider block">
            Mathematical Calculation Engine
          </span>
          <span className="text-[11px] font-mono text-slate-400">{formulaText}</span>
        </div>
        <span className="text-xs font-mono text-emerald-400 font-bold bg-emerald-950/80 px-2 py-0.5 rounded border border-emerald-800">
          Result: {targetHex}
        </span>
      </div>

      {/* Sliders Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 text-xs font-mono">
        {/* Base Address */}
        <div className="bg-slate-950/70 p-3 rounded-lg border border-slate-800 space-y-1.5">
          <div className="flex justify-between text-slate-400">
            <span>Base Address:</span>
            <span className="text-amber-400 font-bold">0x{baseAddress.toString(16).toUpperCase()}</span>
          </div>
          <select
            value={baseAddress}
            onChange={(e) => setBaseAddress(Number(e.target.value))}
            className="w-full bg-slate-900 border border-slate-700 rounded px-2 py-1 text-xs text-white"
          >
            <option value={0x1000}>0x1000 (RAM Slot 1)</option>
            <option value={0x2000}>0x2000 (RAM Slot 2)</option>
            <option value={0x4000}>0x4000 (Heap Base)</option>
          </select>
        </div>

        {/* Index (i) */}
        <div className="bg-slate-950/70 p-3 rounded-lg border border-slate-800 space-y-1.5">
          <div className="flex justify-between text-slate-400">
            <span>Index (i):</span>
            <span className="text-cyan-400 font-bold">{index}</span>
          </div>
          <input
            type="range"
            min={0}
            max={15}
            value={index}
            onChange={(e) => setIndex(Number(e.target.value))}
            className="w-full accent-cyan-500"
          />
        </div>

        {/* Element Size */}
        <div className="bg-slate-950/70 p-3 rounded-lg border border-slate-800 space-y-1.5">
          <div className="flex justify-between text-slate-400">
            <span>Element Size:</span>
            <span className="text-purple-400 font-bold">{elementSize} Bytes</span>
          </div>
          <div className="grid grid-cols-4 gap-1">
            {[1, 2, 4, 8].map((s) => (
              <button
                key={s}
                onClick={() => setElementSize(s)}
                className={`py-1 text-center rounded border transition text-[11px] ${
                  elementSize === s
                    ? "bg-purple-600 text-white font-bold border-purple-500"
                    : "bg-slate-900 text-slate-400 border-slate-800 hover:text-white"
                }`}
              >
                {s}B
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Step-by-Step Derivation Breakdown */}
      <div className="p-3 bg-slate-950 border border-slate-800 rounded-lg font-mono text-xs space-y-2">
        <span className="text-[10px] text-slate-500 uppercase tracking-wider block font-bold">
          Step-by-Step Arithmetic Breakdown:
        </span>
        <div className="space-y-1 text-slate-300">
          <div>
            1. Byte Offset = Index ({index}) × Size ({elementSize} bytes) ={" "}
            <span className="text-cyan-400 font-bold">{offsetBytes} bytes (0x{offsetBytes.toString(16).toUpperCase()})</span>
          </div>
          <div>
            2. Memory Pointer = Base (0x{baseAddress.toString(16).toUpperCase()}) + Offset (0x{offsetBytes.toString(16).toUpperCase()}) ={" "}
            <span className="text-emerald-400 font-bold">{targetHex}</span>
          </div>
        </div>
      </div>
    </div>
  );
}
