"use client";

import { useState, useEffect } from "react";

interface DesignSystemTokensVisualizerProps {
  params?: Record<string, any>;
  activeStep?: number;
  reducedMotion?: boolean;
  onParamChange?: (k: string, v: any) => void;
}

export default function DesignSystemTokensVisualizer({
  params = {},
  activeStep = 0,
  reducedMotion = false,
}: DesignSystemTokensVisualizerProps) {
  const [activeTokenCategory, setActiveTokenCategory] = useState<string>("color");

  useEffect(() => {
    const step = (activeStep || 0) % 3;
    if (step === 0) setActiveTokenCategory("color");
    else if (step === 1) setActiveTokenCategory("typography");
    else if (step === 2) setActiveTokenCategory("spacing");
  }, [activeStep]);

  const colorTokens = [
    { name: "--color-brand-primary", hex: "#4f46e5", contrast: "7.2:1 (AAA)" },
    { name: "--color-surface-bg", hex: "#f8fafc", contrast: "14.8:1 (AAA)" },
    { name: "--color-status-success", hex: "#10b981", contrast: "4.8:1 (AA)" },
    { name: "--color-status-warning", hex: "#f59e0b", contrast: "5.1:1 (AA)" },
  ];

  const typeTokens = [
    { level: "Display", size: "32px / 2.0rem", weight: "800 Extrabold", sample: "Design Systems Scale" },
    { level: "Heading 1", size: "24px / 1.5rem", weight: "700 Bold", sample: "Interface Architecture" },
    { level: "Body Text", size: "16px / 1.0rem", weight: "400 Regular", sample: "Accessible, consistent user interfaces." },
    { level: "Caption", size: "12px / 0.75rem", weight: "500 Medium", sample: "WCAG 2.1 AA Compliant" },
  ];

  const spaceTokens = [
    { token: "--space-xs", px: 4, width: "16px" },
    { token: "--space-sm", px: 8, width: "32px" },
    { token: "--space-md", px: 16, width: "64px" },
    { token: "--space-lg", px: 24, width: "96px" },
    { token: "--space-xl", px: 32, width: "128px" },
  ];

  return (
    <div className="space-y-4 text-slate-800 select-none">
      {/* Top Banner */}
      <div className="flex flex-wrap items-center justify-between gap-3 bg-white p-3 rounded-xl border border-slate-200">
        <div className="flex items-center gap-2">
          <span className="text-xs text-pink-700 font-bold uppercase tracking-wider">
            🎨 Design System Tokens &amp; WCAG Accessibility
          </span>
          <span className="text-[10px] bg-pink-100 text-pink-700 px-2 py-0.5 rounded-full border border-pink-500/30 font-mono">
            UI/UX Design Engine
          </span>
        </div>

        {/* Tab switch */}
        <div className="flex items-center gap-1.5 bg-slate-100 p-1 rounded-lg text-xs">
          {(["color", "typography", "spacing"] as const).map((cat) => (
            <button
              key={cat}
              onClick={() => setActiveTokenCategory(cat)}
              className={`px-2.5 py-1 rounded-md uppercase font-bold text-[10px] transition ${
                activeTokenCategory === cat ? "bg-pink-600 text-white" : "text-slate-600 hover:text-slate-900"
              }`}
            >
              {cat}
            </button>
          ))}
        </div>
      </div>

      {/* Main View Area */}
      <div className="bg-white p-4 rounded-xl border border-slate-200">
        {activeTokenCategory === "color" && (
          <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-4 gap-3">
            {colorTokens.map((c) => (
              <div key={c.name} className="p-3 bg-slate-100 rounded-xl border border-slate-300 space-y-2">
                <div className="h-14 rounded-lg shadow-inner flex items-center justify-center font-mono font-bold text-xs" style={{ backgroundColor: c.hex }}>
                  <span className="bg-white/90 px-2 py-0.5 rounded text-slate-900">{c.hex}</span>
                </div>
                <div className="font-mono text-[11px] text-slate-700 font-semibold truncate">{c.name}</div>
                <div className="text-[10px] text-emerald-700 font-mono flex items-center gap-1">
                  <span>✓</span> {c.contrast}
                </div>
              </div>
            ))}
          </div>
        )}

        {activeTokenCategory === "typography" && (
          <div className="space-y-3">
            {typeTokens.map((t) => (
              <div key={t.level} className="p-3 bg-slate-100 rounded-xl border border-slate-300 flex flex-col md:flex-row md:items-center justify-between gap-2">
                <div>
                  <span className="text-[10px] uppercase font-bold text-pink-700 font-mono mr-2">{t.level}</span>
                  <span className="text-slate-800 font-bold">{t.sample}</span>
                </div>
                <div className="font-mono text-xs text-slate-600 shrink-0">
                  {t.size} · {t.weight}
                </div>
              </div>
            ))}
          </div>
        )}

        {activeTokenCategory === "spacing" && (
          <div className="space-y-2.5">
            {spaceTokens.map((s) => (
              <div key={s.token} className="p-2.5 bg-slate-100 rounded-xl border border-slate-300 flex items-center gap-4">
                <span className="font-mono text-xs text-pink-700 w-32 shrink-0">{s.token} ({s.px}px)</span>
                <div className="h-4 bg-pink-500 rounded-md" style={{ width: s.width }} />
              </div>
            ))}
          </div>
        )}
      </div>

      {/* WCAG Compliance Badge */}
      <div className="bg-white p-3 rounded-xl border border-slate-200 flex items-center justify-between text-xs font-mono">
        <span className="text-slate-600">WCAG 2.1 Standard: <strong className="text-emerald-700">Level AAA Pass (Contrast &ge; 7:1)</strong></span>
        <span className="text-slate-600">Design Token Format: <strong className="text-pink-700">W3C Community Group JSON</strong></span>
      </div>
    </div>
  );
}
