"use client";

import { useState } from "react";

interface CSSBoxModelVisualizerProps {
  params?: Record<string, any>;
  activeStep?: number;
  reducedMotion?: boolean;
  onParamChange?: (k: string, v: any) => void;
}

export default function CSSBoxModelVisualizer({
  params = {},
  activeStep = 0,
  reducedMotion = false,
  onParamChange,
}: CSSBoxModelVisualizerProps) {
  // Single Source of Truth: derive active layer highlighting from activeStep prop
  const activeLayerIndex = Math.min(Math.max(activeStep ?? 0, 0), 4);
  const activeLayer = ["content", "padding", "border", "margin", "sizing"][activeLayerIndex];

  const [margin, setMargin] = useState<number>(params.margin !== undefined ? params.margin : 24);
  const [border, setBorder] = useState<number>(params.border !== undefined ? params.border : 6);
  const [padding, setPadding] = useState<number>(params.padding !== undefined ? params.padding : 20);
  const [width, setWidth] = useState<number>(params.width !== undefined ? params.width : 220);
  const [height, setHeight] = useState<number>(params.height !== undefined ? params.height : 100);
  const [boxSizing, setBoxSizing] = useState<"content-box" | "border-box">(
    activeLayer === "sizing" ? "border-box" : (params.box_sizing || "content-box")
  );
  const [is3DIsometric, setIs3DIsometric] = useState(false);

  // Compute Total Dimensions
  const totalOccupiedWidth =
    boxSizing === "content-box"
      ? width + 2 * (padding + border + margin)
      : width + 2 * margin;

  const totalOccupiedHeight =
    boxSizing === "content-box"
      ? height + 2 * (padding + border + margin)
      : height + 2 * margin;

  const actualContentWidth =
    boxSizing === "content-box"
      ? width
      : Math.max(0, width - 2 * (padding + border));

  const actualContentHeight =
    boxSizing === "content-box"
      ? height
      : Math.max(0, height - 2 * (padding + border));

  return (
    <div className="space-y-4 text-slate-800">
      {/* Top Toggle & Presets Bar */}
      <div className="flex flex-wrap items-center justify-between gap-3 bg-white p-3 rounded-xl border border-slate-200">
        <div className="flex items-center gap-2">
          <span className="text-xs text-slate-600 font-semibold uppercase tracking-wider">box-sizing:</span>
          <button
            onClick={() => {
              setBoxSizing("content-box");
              onParamChange?.("activeStep", 0);
            }}
            className={`px-3 py-1 text-xs rounded-lg font-mono font-bold transition ${
              boxSizing === "content-box"
                ? "bg-cyan-600 text-white shadow"
                : "bg-slate-100 text-slate-600 hover:text-slate-900"
            }`}
          >
            content-box (Standard)
          </button>
          <button
            onClick={() => {
              setBoxSizing("border-box");
              onParamChange?.("activeStep", 4);
            }}
            className={`px-3 py-1 text-xs rounded-lg font-mono font-bold transition ${
              boxSizing === "border-box"
                ? "bg-emerald-600 text-white shadow"
                : "bg-slate-100 text-slate-600 hover:text-slate-900"
            }`}
          >
            border-box (Modern)
          </button>
        </div>

        <button
          onClick={() => setIs3DIsometric(!is3DIsometric)}
          className={`px-3 py-1 text-xs rounded-lg font-mono transition ${
            is3DIsometric
              ? "bg-purple-600 text-white font-bold"
              : "bg-slate-100 text-slate-700 hover:bg-slate-200"
          }`}
        >
          {is3DIsometric ? "3D Exploded View ON" : "2D Flat View"}
        </button>
      </div>

      {/* Interactive Sliders Panel */}
      <div className="grid grid-cols-2 sm:grid-cols-5 gap-3 bg-white border border-slate-200 p-3 rounded-xl text-xs font-mono">
        <div>
          <div className="flex justify-between text-amber-700 mb-1">
            <span>Margin:</span>
            <span>{margin}px</span>
          </div>
          <input
            type="range"
            min={0}
            max={50}
            value={margin}
            onChange={(e) => setMargin(Number(e.target.value))}
            className="w-full accent-amber-500"
          />
        </div>

        <div>
          <div className="flex justify-between text-amber-700 mb-1">
            <span>Border:</span>
            <span>{border}px</span>
          </div>
          <input
            type="range"
            min={0}
            max={20}
            value={border}
            onChange={(e) => setBorder(Number(e.target.value))}
            className="w-full accent-yellow-400"
          />
        </div>

        <div>
          <div className="flex justify-between text-emerald-700 mb-1">
            <span>Padding:</span>
            <span>{padding}px</span>
          </div>
          <input
            type="range"
            min={0}
            max={40}
            value={padding}
            onChange={(e) => setPadding(Number(e.target.value))}
            className="w-full accent-emerald-500"
          />
        </div>

        <div>
          <div className="flex justify-between text-cyan-700 mb-1">
            <span>Width:</span>
            <span>{width}px</span>
          </div>
          <input
            type="range"
            min={120}
            max={320}
            value={width}
            onChange={(e) => setWidth(Number(e.target.value))}
            className="w-full accent-cyan-500"
          />
        </div>

        <div>
          <div className="flex justify-between text-cyan-700 mb-1">
            <span>Height:</span>
            <span>{height}px</span>
          </div>
          <input
            type="range"
            min={50}
            max={180}
            value={height}
            onChange={(e) => setHeight(Number(e.target.value))}
            className="w-full accent-cyan-500"
          />
        </div>
      </div>

      {/* Layered Box Model Visual Container */}
      <div className="bg-slate-50 border border-slate-200 rounded-xl p-6 flex flex-col items-center justify-center min-h-[320px] overflow-hidden">
        <div
          className={`transition-all duration-300 flex items-center justify-center ${
            is3DIsometric ? "transform -rotate-6 rotate-x-12 skew-y-3" : ""
          } ${activeLayer === "margin" ? "ring-4 ring-amber-400 shadow-xl" : ""}`}
          style={{
            padding: `${margin}px`,
            backgroundColor: "rgba(245, 158, 11, 0.15)", // Margin (amber)
            border: "2px dashed #f59e0b",
            borderRadius: "12px",
          }}
        >
          {/* Margin Label */}
          <div className="relative">
            <span className="absolute -top-5 left-1 text-[10px] font-mono text-amber-700 font-bold uppercase">
              margin: {margin}px
            </span>

            {/* Border Layer */}
            <div
              className={`transition-all ${activeLayer === "border" ? "ring-4 ring-yellow-400 shadow-xl" : ""}`}
              style={{
                borderWidth: `${border}px`,
                borderColor: "#eab308", // Yellow border
                borderStyle: "solid",
                borderRadius: "8px",
              }}
            >
              {/* Padding Layer */}
              <div
                className={`transition-all ${activeLayer === "padding" ? "ring-4 ring-emerald-400 shadow-xl" : ""}`}
                style={{
                  padding: `${padding}px`,
                  backgroundColor: "rgba(16, 185, 129, 0.2)", // Emerald padding
                }}
              >
                <span className="block text-[10px] font-mono text-emerald-700 font-bold mb-1 uppercase">
                  padding: {padding}px
                </span>

                {/* Content Core Box */}
                <div
                  className={`flex flex-col items-center justify-center bg-cyan-50 border border-cyan-500 rounded text-center shadow-inner transition-all ${
                    activeLayer === "content" ? "ring-4 ring-cyan-400 shadow-xl scale-102" : ""
                  }`}
                  style={{
                    width: `${actualContentWidth}px`,
                    height: `${actualContentHeight}px`,
                    minWidth: "60px",
                    minHeight: "40px",
                  }}
                >
                  <span className="text-xs font-bold text-cyan-700 font-mono">
                    Content
                  </span>
                  <span className="text-[11px] font-mono text-slate-700">
                    {actualContentWidth}px × {actualContentHeight}px
                  </span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Arithmetic Dimension Breakdown Banner */}
      <div className="p-3 bg-white border border-slate-200 rounded-xl text-xs font-mono space-y-1.5">
        <div className="flex items-center justify-between text-slate-700">
          <span className="text-cyan-700 font-bold">Total Layout Space Occupied:</span>
          <span className="text-emerald-700 font-bold">
            {totalOccupiedWidth}px (Width) × {totalOccupiedHeight}px (Height)
          </span>
        </div>
        <p className="text-slate-600 text-[11px] leading-relaxed">
          {boxSizing === "content-box" ? (
            <span>
              <strong>content-box:</strong> Total Width = CSS width ({width}px) + 2 × (Padding {padding}px + Border {border}px + Margin {margin}px) = <strong>{totalOccupiedWidth}px</strong>.
            </span>
          ) : (
            <span>
              <strong>border-box:</strong> CSS width ({width}px) absorbs padding and border! Content automatically shrinks to ({actualContentWidth}px). Total element width on page = {width + 2 * margin}px.
            </span>
          )}
        </p>
      </div>
    </div>
  );
}
