"use client";

import { useState, useEffect } from "react";

interface FlexboxGridLayoutVisualizerProps {
  params?: Record<string, any>;
  activeStep?: number;
  reducedMotion?: boolean;
  onParamChange?: (k: string, v: any) => void;
}

export default function FlexboxGridLayoutVisualizer({
  params = {},
  activeStep = 0,
  reducedMotion = false,
}: FlexboxGridLayoutVisualizerProps) {
  const [direction, setDirection] = useState<"row" | "column">("row");
  const [justify, setJustify] = useState<string>("space-between");
  const [align, setAlign] = useState<string>("center");
  const [gap, setGap] = useState<string>("1rem");

  useEffect(() => {
    const stepNormalized = (activeStep || 0) % 4;
    if (stepNormalized === 0) {
      setDirection("row");
      setJustify("flex-start");
    } else if (stepNormalized === 1) {
      setDirection("row");
      setJustify("space-between");
    } else if (stepNormalized === 2) {
      setDirection("column");
      setJustify("center");
    } else if (stepNormalized === 3) {
      setDirection("row");
      setJustify("space-around");
    }
  }, [activeStep]);

  return (
    <div className="space-y-4 text-slate-200 select-none">
      {/* Top Presets */}
      <div className="flex flex-wrap items-center justify-between gap-3 bg-slate-900/90 p-3 rounded-xl border border-slate-800">
        <div className="flex items-center gap-2">
          <span className="text-xs text-indigo-400 font-bold uppercase tracking-wider">
            🎨 Modern CSS Flexbox &amp; Grid Studio
          </span>
          <span className="text-[10px] bg-indigo-500/20 text-indigo-300 px-2 py-0.5 rounded-full border border-indigo-500/30">
            Multi-Axis Alignment
          </span>
        </div>

        <div className="flex items-center gap-2">
          <button
            onClick={() => setDirection(direction === "row" ? "column" : "row")}
            className="px-2.5 py-1 rounded bg-slate-800 hover:bg-slate-700 text-xs font-mono font-bold text-cyan-300 border border-slate-700"
          >
            direction: {direction}
          </button>
          <button
            onClick={() => setJustify(justify === "space-between" ? "center" : "space-between")}
            className="px-2.5 py-1 rounded bg-slate-800 hover:bg-slate-700 text-xs font-mono font-bold text-amber-300 border border-slate-700"
          >
            justify: {justify}
          </button>
        </div>
      </div>

      {/* 3D Viewport Layout Container */}
      <div className="bg-slate-950 p-6 rounded-2xl border border-slate-800 min-h-[350px] flex flex-col justify-center">
        <div
          className="border-2 border-dashed border-indigo-500/50 p-6 rounded-xl bg-slate-900/50 transition-all duration-500 flex"
          style={{
            flexDirection: direction,
            justifyContent: justify,
            alignItems: align,
            gap: gap,
            minHeight: "240px",
          }}
        >
          {["Card 1 (Flex Item)", "Card 2 (Flex Item)", "Card 3 (Flex Item)"].map((title, idx) => (
            <div
              key={idx}
              className="p-4 rounded-xl bg-gradient-to-br from-indigo-950 to-slate-900 border border-indigo-500/40 text-white font-mono text-xs font-bold shadow-lg transition-all duration-300 flex items-center justify-center min-w-[140px]"
            >
              {title}
            </div>
          ))}
        </div>
      </div>

      {/* Live CSS Output */}
      <div className="bg-slate-900/80 p-4 rounded-xl border border-slate-800 font-mono text-xs text-cyan-300">
        <span className="text-slate-500 block mb-1 uppercase tracking-wider text-[10px] font-bold">
          Compiled CSS Rule:
        </span>
        <code>{`.container { display: flex; flex-direction: ${direction}; justify-content: ${justify}; align-items: ${align}; gap: ${gap}; }`}</code>
      </div>
    </div>
  );
}
