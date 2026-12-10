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
    <div className="space-y-4 bg-white border border-slate-200 rounded-xl p-4 text-slate-800 shadow-2xs">
      {/* Header */}
      <div className="border-b border-slate-200 pb-2 flex items-center justify-between">
        <div>
          <span className="text-xs font-bold text-cyan-700 uppercase tracking-wider block">
            Mathematical Calculation Engine
          </span>
          <span className="text-[11px] font-mono text-slate-600">{formulaText}</span>
        </div>
        <span className="text-xs font-mono text-emerald-800 font-bold bg-emerald-50 px-2 py-0.5 rounded border border-emerald-200">
          Result: {targetHex}
        </span>
      </div>

      {/* Sliders Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 text-xs font-mono">
        {/* Base Address */}
        <div className="bg-slate-50 p-3 rounded-lg border border-slate-200 space-y-1.5">
          <div className="flex justify-between text-slate-600">
            <span>Base Address:</span>
            <span className="text-amber-700 font-bold">0x{baseAddress.toString(16).toUpperCase()}</span>
          </div>
          <select
            value={baseAddress}
            onChange={(e) => setBaseAddress(Number(e.target.value))}
            className="w-full bg-white border border-slate-300 rounded px-2 py-1 text-xs text-slate-900"
          >
            <option value={0x1000}>0x1000 (RAM Slot 1)</option>
            <option value={0x2000}>0x2000 (RAM Slot 2)</option>
            <option value={0x4000}>0x4000 (Heap Base)</option>
          </select>
        </div>

        {/* Index (i) */}
        <div className="bg-slate-50 p-3 rounded-lg border border-slate-200 space-y-1.5">
          <div className="flex justify-between text-slate-600">
            <span>Index (i):</span>
            <span className="text-cyan-700 font-bold">{index}</span>
          </div>
          <input
            type="range"
            min={0}
            max={15}
            value={index}
            onChange={(e) => setIndex(Number(e.target.value))}
            className="w-full accent-cyan-600"
          />
        </div>

        {/* Element Size */}
        <div className="bg-slate-50 p-3 rounded-lg border border-slate-200 space-y-1.5">
          <div className="flex justify-between text-slate-600">
            <span>Element Size:</span>
            <span className="text-purple-700 font-bold">{elementSize} Bytes</span>
          </div>
          <div className="grid grid-cols-4 gap-1">
            {[1, 2, 4, 8].map((s) => (
              <button
                key={s}
                onClick={() => setElementSize(s)}
                className={`py-1 text-center rounded border transition text-[11px] ${
                  elementSize === s
                    ? "bg-purple-600 text-white font-bold border-purple-600"
                    : "bg-white text-slate-600 border-slate-300 hover:text-slate-900 hover:bg-slate-100"
                }`}
              >
                {s}B
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Step-by-Step Derivation Breakdown */}
      <div className="p-3 bg-slate-50 border border-slate-200 rounded-lg font-mono text-xs space-y-2">
        <span className="text-[10px] text-slate-500 uppercase tracking-wider block font-bold">
          Step-by-Step Arithmetic Breakdown:
        </span>
        <div className="space-y-1 text-slate-700">
          <div>
            1. Byte Offset = Index ({index}) × Size ({elementSize} bytes) ={" "}
            <span className="text-cyan-700 font-bold">{offsetBytes} bytes (0x{offsetBytes.toString(16).toUpperCase()})</span>
          </div>
          <div>
            2. Memory Pointer = Base (0x{baseAddress.toString(16).toUpperCase()}) + Offset (0x{offsetBytes.toString(16).toUpperCase()}) ={" "}
            <span className="text-emerald-700 font-bold">{targetHex}</span>
          </div>
        </div>
      </div>
    </div>
  );
}
