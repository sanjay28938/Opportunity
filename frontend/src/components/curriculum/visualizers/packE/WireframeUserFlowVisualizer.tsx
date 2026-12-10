"use client";

import { useState, useEffect } from "react";

interface WireframeUserFlowVisualizerProps {
  params?: Record<string, any>;
  activeStep?: number;
  reducedMotion?: boolean;
  onParamChange?: (k: string, v: any) => void;
}

export default function WireframeUserFlowVisualizer({
  params = {},
  activeStep = 0,
  reducedMotion = false,
}: WireframeUserFlowVisualizerProps) {
  const [activeScreenIndex, setActiveScreenIndex] = useState<number>(0);

  useEffect(() => {
    setActiveScreenIndex((activeStep || 0) % 3);
  }, [activeStep]);

  const screens = [
    {
      title: "1. Discovery & Dashboard Screen",
      desc: "User lands on main portfolio overview; scans summary metrics.",
      wireframe: (
        <div className="space-y-2 text-xs">
          <div className="h-6 bg-slate-200 rounded w-1/3 mb-3 flex items-center px-2 text-[10px] text-slate-700">Logo / Nav</div>
          <div className="grid grid-cols-3 gap-2">
            <div className="h-12 bg-slate-100 rounded p-1.5 border border-slate-300"><div className="h-2 bg-slate-600 rounded w-1/2 mb-1"></div><div className="h-4 bg-indigo-500/40 rounded"></div></div>
            <div className="h-12 bg-slate-100 rounded p-1.5 border border-slate-300"><div className="h-2 bg-slate-600 rounded w-1/2 mb-1"></div><div className="h-4 bg-emerald-500/40 rounded"></div></div>
            <div className="h-12 bg-slate-100 rounded p-1.5 border border-slate-300"><div className="h-2 bg-slate-600 rounded w-1/2 mb-1"></div><div className="h-4 bg-amber-500/40 rounded"></div></div>
          </div>
          <div className="h-16 bg-slate-100 rounded border border-slate-300 p-2"><div className="h-3 bg-slate-600 rounded w-2/3 mb-2"></div><div className="h-2 bg-slate-200 rounded w-full mb-1"></div><div className="h-2 bg-slate-200 rounded w-4/5"></div></div>
        </div>
      ),
    },
    {
      title: "2. Interactive Detail Modal Flow",
      desc: "User triggers deep-dive modal; focus trapped with accessible ESC handler.",
      wireframe: (
        <div className="space-y-2 text-xs relative">
          <div className="opacity-30 space-y-2">
            <div className="h-6 bg-slate-200 rounded w-1/3"></div>
            <div className="grid grid-cols-3 gap-2"><div className="h-10 bg-slate-100 rounded"></div><div className="h-10 bg-slate-100 rounded"></div><div className="h-10 bg-slate-100 rounded"></div></div>
          </div>
          <div className="absolute inset-0 bg-white/95 border border-indigo-400 rounded-lg p-2.5 shadow-xl flex flex-col justify-between">
            <div>
              <div className="flex justify-between items-center mb-1.5"><span className="font-bold text-indigo-700 text-[10px]">Concept Pillars Modal</span><span className="text-[10px] text-slate-600">✕</span></div>
              <div className="h-2 bg-slate-200 rounded w-3/4 mb-1"></div>
              <div className="h-2 bg-slate-200 rounded w-1/2"></div>
            </div>
            <div className="flex justify-end gap-1"><div className="h-4 bg-slate-100 border border-slate-300 rounded px-2 text-[9px] text-slate-700 flex items-center">Cancel</div><div className="h-4 bg-indigo-600 rounded px-2 text-[9px] text-white flex items-center">Confirm</div></div>
          </div>
        </div>
      ),
    },
    {
      title: "3. Success Feedback & Telemetry State",
      desc: "Instant positive feedback; inline badge updates without full page refresh.",
      wireframe: (
        <div className="space-y-2 text-xs flex flex-col items-center justify-center p-3 text-center">
          <div className="w-10 h-10 rounded-full bg-emerald-100 border border-emerald-400 flex items-center justify-center text-emerald-700 text-lg mb-1">✓</div>
          <span className="font-bold text-emerald-700 text-xs">Action Completed Successfully</span>
          <p className="text-[10px] text-slate-600 max-w-[200px]">State synchronized and user progress recorded in local storage.</p>
        </div>
      ),
    },
  ];

  return (
    <div className="space-y-4 text-slate-800 select-none">
      {/* Top Banner */}
      <div className="flex flex-wrap items-center justify-between gap-3 bg-white p-3 rounded-xl border border-slate-200">
        <div className="flex items-center gap-2">
          <span className="text-xs text-rose-700 font-bold uppercase tracking-wider">
            📐 Wireframe Architecture &amp; User Flow State Machine
          </span>
          <span className="text-[10px] bg-rose-100 text-rose-700 px-2 py-0.5 rounded-full border border-rose-500/30 font-mono">
            User Experience Journey
          </span>
        </div>

        <div className="flex items-center gap-3 font-mono text-xs">
          <span className="text-slate-600">
            Active Screen: <strong className="text-rose-700">{activeScreenIndex + 1} / 3</strong>
          </span>
        </div>
      </div>

      {/* Screen Cards Comparison */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
        {screens.map((scr, idx) => {
          const isActive = idx === activeScreenIndex;

          return (
            <div
              key={idx}
              onClick={() => setActiveScreenIndex(idx)}
              className={`p-3.5 rounded-xl border cursor-pointer transition-all ${
                isActive
                  ? "bg-slate-100 border-rose-400 ring-1 ring-rose-400 shadow-md shadow-xs"
                  : "bg-white border-slate-200 opacity-60 hover:opacity-100"
              }`}
            >
              <h5 className={`text-xs font-bold mb-1 ${isActive ? "text-rose-800" : "text-slate-700"}`}>
                {scr.title}
              </h5>
              <p className="text-[10px] text-slate-600 mb-3 min-h-[28px] leading-snug">
                {scr.desc}
              </p>
              <div className="bg-slate-50 p-2.5 rounded-lg border border-slate-200 min-h-[110px]">
                {scr.wireframe}
              </div>
            </div>
          );
        })}
      </div>

      {/* Usability & Navigation Rules */}
      <div className="bg-white p-3 rounded-xl border border-slate-200 flex flex-wrap items-center justify-between gap-3 text-xs font-mono">
        <span className="text-slate-600">Interaction Model: <strong className="text-rose-700">Fitts' Law &amp; Progressive Disclosure</strong></span>
        <span className="text-slate-600">Feedback Latency: <strong className="text-emerald-700">&lt; 100ms (Optimistic UI)</strong></span>
      </div>
    </div>
  );
}
