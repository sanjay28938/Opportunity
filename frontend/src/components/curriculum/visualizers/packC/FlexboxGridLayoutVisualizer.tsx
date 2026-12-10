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
  const initialMode = params.mode === "grid" ? "grid" : "flexbox";
  const [layoutMode, setLayoutMode] = useState<"flexbox" | "grid">(initialMode);

  // Flexbox state
  const [direction, setDirection] = useState<"row" | "column">(params.direction || "row");
  const [justify, setJustify] = useState<string>(params.justify || "space-between");
  const [align, setAlign] = useState<string>(params.align || "center");
  const [gap, setGap] = useState<string>(params.gap || "1rem");

  // Grid state
  const [gridColumns, setGridColumns] = useState<string>(params.gridTemplateColumns || "repeat(3, 1fr)");
  const [gridRows, setGridRows] = useState<string>("auto");

  useEffect(() => {
    const stepNormalized = (activeStep || 0) % 4;
    if (layoutMode === "flexbox") {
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
    } else {
      // Grid steps
      if (stepNormalized === 0) {
        setGridColumns("repeat(3, 1fr)");
        setGridRows("auto");
      } else if (stepNormalized === 1) {
        setGridColumns("180px 1fr 1fr");
        setGridRows("auto");
      } else if (stepNormalized === 2) {
        setGridColumns("repeat(2, 1fr)");
        setGridRows("repeat(2, 90px)");
      } else if (stepNormalized === 3) {
        setGridColumns("repeat(auto-fit, minmax(130px, 1fr))");
        setGridRows("auto");
      }
    }
  }, [activeStep, layoutMode]);

  return (
    <div className="space-y-4 text-slate-800 select-none">
      {/* Top Presets */}
      <div className="flex flex-wrap items-center justify-between gap-3 bg-white p-3 rounded-xl border border-slate-200">
        <div className="flex items-center gap-2">
          <span className="text-xs text-indigo-700 font-bold uppercase tracking-wider">
            🎨 {layoutMode === "grid" ? "CSS Grid Layout Studio" : "CSS Flexbox Studio"}
          </span>
          <span className="text-[10px] bg-indigo-100 text-indigo-700 px-2 py-0.5 rounded-full border border-indigo-500/30">
            {layoutMode === "grid" ? "Two-Dimensional Grid Tracks" : "One-Dimensional Axis Flow"}
          </span>
        </div>

        <div className="flex items-center gap-2">
          <div className="flex rounded-lg overflow-hidden border border-slate-300 bg-slate-100 p-0.5 text-xs">
            <button
              onClick={() => setLayoutMode("flexbox")}
              className={`px-2 py-1 rounded font-bold transition ${
                layoutMode === "flexbox" ? "bg-indigo-600 text-white" : "text-slate-600 hover:text-slate-900"
              }`}
            >
              Flexbox
            </button>
            <button
              onClick={() => setLayoutMode("grid")}
              className={`px-2 py-1 rounded font-bold transition ${
                layoutMode === "grid" ? "bg-indigo-600 text-white" : "text-slate-600 hover:text-slate-900"
              }`}
            >
              CSS Grid
            </button>
          </div>

          {layoutMode === "flexbox" ? (
            <>
              <button
                onClick={() => setDirection(direction === "row" ? "column" : "row")}
                className="px-2.5 py-1 rounded bg-slate-100 hover:bg-slate-200 text-xs font-mono font-bold text-cyan-700 border border-slate-300"
              >
                direction: {direction}
              </button>
              <button
                onClick={() => setJustify(justify === "space-between" ? "center" : "space-between")}
                className="px-2.5 py-1 rounded bg-slate-100 hover:bg-slate-200 text-xs font-mono font-bold text-amber-700 border border-slate-300"
              >
                justify: {justify}
              </button>
            </>
          ) : (
            <button
              onClick={() =>
                setGridColumns((prev) =>
                  prev.includes("3") ? "repeat(2, 1fr)" : "repeat(3, 1fr)"
                )
              }
              className="px-2.5 py-1 rounded bg-slate-100 hover:bg-slate-200 text-xs font-mono font-bold text-cyan-700 border border-slate-300"
            >
              cols: {gridColumns.length > 18 ? gridColumns.slice(0, 16) + "..." : gridColumns}
            </button>
          )}
        </div>
      </div>

      {/* 3D Viewport Layout Container */}
      <div className="bg-slate-50 p-6 rounded-2xl border border-slate-200 min-h-[350px] flex flex-col justify-center">
        {layoutMode === "flexbox" ? (
          <div
            className="border-2 border-dashed border-indigo-500/50 p-6 rounded-xl bg-white transition-all duration-500 flex"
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
                className="p-4 rounded-xl bg-gradient-to-br from-indigo-50 to-white border border-indigo-500/40 text-slate-900 font-mono text-xs font-bold shadow-lg transition-all duration-300 flex items-center justify-center min-w-[140px]"
              >
                {title}
              </div>
            ))}
          </div>
        ) : (
          <div
            className="border-2 border-dashed border-purple-500/50 p-6 rounded-xl bg-white transition-all duration-500 grid"
            style={{
              gridTemplateColumns: gridColumns,
              gridAutoRows: gridRows,
              gap: gap,
              minHeight: "240px",
            }}
          >
            {[
              "Item 1 (Track 1)",
              "Item 2 (Track 2)",
              "Item 3 (Track 3)",
              "Item 4 (Track 4)",
              "Item 5 (Track 5)",
              "Item 6 (Track 6)",
            ].map((title, idx) => (
              <div
                key={idx}
                className="p-4 rounded-xl bg-gradient-to-br from-purple-50 to-white border border-purple-500/40 text-slate-900 font-mono text-xs font-bold shadow-lg transition-all duration-300 flex flex-col items-center justify-center min-h-[75px]"
              >
                <span>{title}</span>
                <span className="text-[10px] text-purple-700 opacity-70 mt-1">cell [{idx + 1}]</span>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Live CSS Output */}
      <div className="bg-white p-4 rounded-xl border border-slate-200 font-mono text-xs text-cyan-700">
        <span className="text-slate-500 block mb-1 uppercase tracking-wider text-[10px] font-bold">
          Compiled CSS Rule:
        </span>
        <code>
          {layoutMode === "flexbox"
            ? `.container { display: flex; flex-direction: ${direction}; justify-content: ${justify}; align-items: ${align}; gap: ${gap}; }`
            : `.container { display: grid; grid-template-columns: ${gridColumns}; gap: ${gap}; }`}
        </code>
      </div>
    </div>
  );
}
