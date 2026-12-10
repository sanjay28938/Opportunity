"use client";

import { useState } from "react";

interface StringSlicingVisualizerProps {
  params?: Record<string, any>;
  activeStep?: number;
  reducedMotion?: boolean;
  onParamChange?: (k: string, v: any) => void;
}

export default function StringSlicingVisualizer({
  params = {},
  activeStep = 0,
  reducedMotion = false,
  onParamChange,
}: StringSlicingVisualizerProps) {
  const text = "OPPORTUNITY";
  const len = text.length;

  // Single Source of Truth: derive slice parameters directly from activeStep prop
  const SLICE_PRESETS = [
    { start: 0, stop: 7, step: 1, label: "Prefix [0:7]" },
    { start: 2, stop: 9, step: 2, label: "Step 2 [2:9:2]" },
    { start: 7, stop: 11, step: 1, label: "Suffix [7:11]" },
    { start: 10, stop: -1, step: -1, label: "Reverse [10::-1]" },
  ];
  const effectiveStep = Math.min(Math.max(activeStep ?? 0, 0), SLICE_PRESETS.length - 1);
  const currentPreset = SLICE_PRESETS[effectiveStep];
  const start = currentPreset.start;
  const stop = currentPreset.stop;
  const step = currentPreset.step;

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
    <div className="w-full bg-slate-50 text-slate-900 rounded-2xl p-5 border border-slate-200 space-y-5 select-none">
      {/* Top Banner */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 text-xs bg-white p-3 rounded-xl border border-slate-200">
        <div className="flex items-center gap-2">
          <span className="w-2 h-2 rounded-full bg-indigo-400" />
          <span className="font-mono text-indigo-700 font-bold">SLICE NOTATION:</span>
          <span className="font-mono text-amber-700 font-bold text-sm">
            text[{start}:{stop}:{step}]
          </span>
        </div>
        <div className="font-mono text-xs text-slate-600">
          Output: <strong className="text-emerald-700 text-sm">&quot;{slicedResult}&quot;</strong>
        </div>
      </div>

      {/* Main String Character Blocks */}
      <div className="bg-white border border-slate-200 rounded-xl p-5 overflow-x-auto space-y-2">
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
                    : "bg-slate-50 text-slate-600 border-slate-200"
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
      <div className="pt-2 border-t border-slate-200 flex flex-wrap items-center justify-between gap-3 text-xs">
        <div className="flex flex-wrap items-center gap-1.5">
          <span className="text-slate-500 font-semibold uppercase text-[10px] mr-1">Presets:</span>
          {SLICE_PRESETS.map((p, idx) => (
            <button
              key={idx}
              onClick={() => onParamChange?.("activeStep", idx)}
              className={`px-2.5 py-1 rounded font-mono text-xs transition ${
                effectiveStep === idx
                  ? "bg-indigo-600 text-white font-bold shadow"
                  : "bg-slate-100 text-slate-600 hover:text-slate-900"
              }`}
            >
              {p.label}
            </button>
          ))}
        </div>
        <div className="text-[11px] font-mono text-slate-600">
          Step {effectiveStep + 1} of {SLICE_PRESETS.length}
        </div>
      </div>
    </div>
  );
}
