"use client";

import { useState } from "react";

interface StringSlicingVisualizerProps {
  params?: Record<string, any>;
  activeStep?: number;
  reducedMotion?: boolean;
}

export default function StringSlicingVisualizer({
  params = {},
  activeStep = 0,
  reducedMotion = false,
}: StringSlicingVisualizerProps) {
  const text = "OPPORTUNITY";
  const len = text.length;

  const [start, setStart] = useState<number>(0);
  const [stop, setStop] = useState<number>(7);
  const [step, setStep] = useState<number>(1);

  // Compute sliced indices
  const getSlicedIndices = () => {
    const indices: number[] = [];
    if (step > 0) {
      for (let i = start; i < Math.min(stop, len); i += step) {
        indices.push(i);
      }
    } else if (step < 0) {
      for (let i = start; i > Math.max(stop, -1); i += step) {
        indices.push(i);
      }
    }
    return indices;
  };

  const slicedIndices = getSlicedIndices();
  const slicedResult = slicedIndices.map((i) => text[i]).join("");

  return (
    <div className="w-full bg-slate-950 text-slate-100 rounded-2xl p-5 border border-slate-800 space-y-5 select-none">
      {/* Top Banner */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 text-xs bg-slate-900/80 p-3 rounded-xl border border-slate-800">
        <div className="flex items-center gap-2">
          <span className="w-2 h-2 rounded-full bg-indigo-400" />
          <span className="font-mono text-indigo-400 font-bold">SLICE NOTATION:</span>
          <span className="font-mono text-amber-300 font-bold text-sm">
            text[{start}:{stop}:{step}]
          </span>
        </div>
        <div className="font-mono text-xs text-slate-400">
          Output: <strong className="text-emerald-400 text-sm">&quot;{slicedResult}&quot;</strong>
        </div>
      </div>

      {/* Main String Character Blocks */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 overflow-x-auto space-y-2">
        {/* Positive Indices Header */}
        <div className="flex gap-2 min-w-[500px]">
          {text.split("").map((_, idx) => (
            <div key={idx} className="flex-1 text-center font-mono text-[10px] text-slate-500">
              +{idx}
            </div>
          ))}
        </div>

        {/* Character Tiles */}
        <div className="flex gap-2 min-w-[500px]">
          {text.split("").map((char, idx) => {
            const isIncluded = slicedIndices.includes(idx);

            return (
              <div
                key={idx}
                className={`flex-1 h-12 rounded-xl flex items-center justify-center text-lg font-mono font-black border transition-all ${
                  isIncluded
                    ? "bg-indigo-600 text-white border-indigo-400 shadow-md scale-105"
                    : "bg-slate-950 text-slate-600 border-slate-800"
                }`}
              >
                {char}
              </div>
            );
          })}
        </div>

        {/* Negative Indices Footer */}
        <div className="flex gap-2 min-w-[500px]">
          {text.split("").map((_, idx) => (
            <div key={idx} className="flex-1 text-center font-mono text-[10px] text-slate-500">
              {idx - len}
            </div>
          ))}
        </div>
      </div>

      {/* Controls Bar */}
      <div className="pt-2 border-t border-slate-800/80 grid grid-cols-1 sm:grid-cols-3 gap-4 text-xs">
        <label className="flex items-center justify-between text-slate-400">
          <span>Start: <strong className="text-white font-mono">{start}</strong></span>
          <input
            type="range"
            min={0}
            max={len}
            value={start}
            onChange={(e) => setStart(Number(e.target.value))}
            className="accent-indigo-500 cursor-pointer w-28"
          />
        </label>

        <label className="flex items-center justify-between text-slate-400">
          <span>Stop: <strong className="text-white font-mono">{stop}</strong></span>
          <input
            type="range"
            min={0}
            max={len}
            value={stop}
            onChange={(e) => setStop(Number(e.target.value))}
            className="accent-indigo-500 cursor-pointer w-28"
          />
        </label>

        <label className="flex items-center justify-between text-slate-400">
          <span>Step: <strong className="text-white font-mono">{step}</strong></span>
          <input
            type="range"
            min={1}
            max={3}
            value={step}
            onChange={(e) => setStep(Number(e.target.value))}
            className="accent-indigo-500 cursor-pointer w-28"
          />
        </label>
      </div>
    </div>
  );
}
