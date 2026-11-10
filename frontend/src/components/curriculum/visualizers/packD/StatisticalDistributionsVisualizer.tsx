"use client";

import { useState, useEffect } from "react";

interface StatisticalDistributionsVisualizerProps {
  params?: Record<string, any>;
  activeStep?: number;
  reducedMotion?: boolean;
  onParamChange?: (k: string, v: any) => void;
}

export default function StatisticalDistributionsVisualizer({
  params = {},
  activeStep = 0,
  reducedMotion = false,
}: StatisticalDistributionsVisualizerProps) {
  const [mean, setMean] = useState<number>(100);
  const [stdDev, setStdDev] = useState<number>(15);
  const [sampleValue, setSampleValue] = useState<number>(130);

  useEffect(() => {
    const step = (activeStep || 0) % 4;
    if (step === 0) {
      setMean(100);
      setStdDev(15);
      setSampleValue(100); // exactly at mean, Z = 0
    } else if (step === 1) {
      setSampleValue(115); // +1 sigma
    } else if (step === 2) {
      setSampleValue(130); // +2 sigma (statistically significant, Z = 2.0)
    } else if (step === 3) {
      setSampleValue(145); // +3 sigma (rare outlier, Z = 3.0)
    }
  }, [activeStep]);

  const zScore = (sampleValue - mean) / stdDev;
  const isSignificant = Math.abs(zScore) >= 1.96;

  // Approximate normal distribution curve SVG points
  const points: { x: number; y: number }[] = [];
  const svgWidth = 500;
  const svgHeight = 160;

  for (let i = 0; i <= 100; i++) {
    const z = -3.5 + (7 * i) / 100;
    const yVal = Math.exp(-0.5 * z * z);
    const x = (i / 100) * svgWidth;
    const y = svgHeight - yVal * (svgHeight - 20) - 10;
    points.push({ x, y });
  }

  const pathD = points.map((p, idx) => `${idx === 0 ? "M" : "L"} ${p.x.toFixed(1)} ${p.y.toFixed(1)}`).join(" ");

  // Current sample point coordinates
  const sampleNormalizedX = ((zScore + 3.5) / 7) * svgWidth;
  const clampedX = Math.max(10, Math.min(svgWidth - 10, sampleNormalizedX));

  return (
    <div className="space-y-4 text-slate-200 select-none">
      {/* Top Banner */}
      <div className="flex flex-wrap items-center justify-between gap-3 bg-slate-900/90 p-3 rounded-xl border border-slate-800">
        <div className="flex items-center gap-2">
          <span className="text-xs text-purple-400 font-bold uppercase tracking-wider">
            📐 Normal Distribution &amp; Hypothesis Significance Curve
          </span>
          <span className="text-[10px] bg-purple-500/20 text-purple-300 px-2 py-0.5 rounded-full border border-purple-500/30 font-mono">
            Gaussian PDF
          </span>
        </div>

        <div className="flex items-center gap-3 font-mono text-xs">
          <span className="text-slate-400">
            &mu; = <strong className="text-purple-300">{mean}</strong>
          </span>
          <span className="text-slate-400">
            &sigma; = <strong className="text-purple-300">{stdDev}</strong>
          </span>
          <span className="text-slate-400">
            X = <strong className="text-amber-300">{sampleValue}</strong>
          </span>
        </div>
      </div>

      {/* Interactive Sliders */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 bg-slate-950 p-3 rounded-xl border border-slate-800">
        <div>
          <label className="text-[10px] text-slate-400 block mb-1 font-mono">
            Population Mean (&mu;): {mean}
          </label>
          <input
            type="range"
            min="50"
            max="150"
            value={mean}
            onChange={(e) => setMean(Number(e.target.value))}
            className="w-full accent-purple-500"
          />
        </div>

        <div>
          <label className="text-[10px] text-slate-400 block mb-1 font-mono">
            Standard Dev (&sigma;): {stdDev}
          </label>
          <input
            type="range"
            min="5"
            max="30"
            value={stdDev}
            onChange={(e) => setStdDev(Number(e.target.value))}
            className="w-full accent-purple-500"
          />
        </div>

        <div>
          <label className="text-[10px] text-slate-400 block mb-1 font-mono">
            Sample Metric (X): {sampleValue}
          </label>
          <input
            type="range"
            min={mean - stdDev * 3.5}
            max={mean + stdDev * 3.5}
            value={sampleValue}
            onChange={(e) => setSampleValue(Number(e.target.value))}
            className="w-full accent-amber-500"
          />
        </div>
      </div>

      {/* Interactive Distribution Graph */}
      <div className="bg-slate-950 rounded-xl border border-slate-800 p-4 relative overflow-hidden">
        <svg viewBox={`0 0 ${svgWidth} ${svgHeight}`} className="w-full h-44 overflow-visible">
          {/* Shaded Rejection Regions (Z < -1.96 and Z > +1.96) */}
          <rect
            x={0}
            y={0}
            width={(( -1.96 + 3.5) / 7) * svgWidth}
            height={svgHeight}
            className="fill-red-500/15"
          />
          <rect
            x={(( 1.96 + 3.5) / 7) * svgWidth}
            y={0}
            width={svgWidth - (( 1.96 + 3.5) / 7) * svgWidth}
            height={svgHeight}
            className="fill-red-500/15"
          />

          {/* Center acceptance region */}
          <rect
            x={(( -1.96 + 3.5) / 7) * svgWidth}
            y={0}
            width={(((1.96 - (-1.96)) / 7) * svgWidth)}
            height={svgHeight}
            className="fill-emerald-500/5"
          />

          {/* Grid lines at -2s, -1s, 0, +1s, +2s */}
          {[-2, -1, 0, 1, 2].map((sigma) => {
            const x = ((sigma + 3.5) / 7) * svgWidth;
            return (
              <g key={sigma}>
                <line x1={x} y1={10} x2={x} y2={svgHeight} stroke="#334155" strokeDasharray="3,3" />
                <text x={x} y={svgHeight + 14} fill="#64748b" fontSize="9" textAnchor="middle" fontFamily="monospace">
                  {sigma === 0 ? "μ" : `${sigma > 0 ? "+" : ""}${sigma}σ`}
                </text>
              </g>
            );
          })}

          {/* Bell Curve Stroke */}
          <path d={pathD} fill="none" stroke="#a855f7" strokeWidth="2.5" />

          {/* Sample Marker Point */}
          <line
            x1={clampedX}
            y1={10}
            x2={clampedX}
            y2={svgHeight}
            stroke="#f59e0b"
            strokeWidth="2"
            strokeDasharray="4,4"
          />
          <circle cx={clampedX} cy={40} r="5" className="fill-amber-400 stroke-slate-900" strokeWidth="2" />
        </svg>

        {/* Floating Metrics Badge */}
        <div className="mt-6 flex flex-wrap items-center justify-between gap-3 border-t border-slate-800/80 pt-3 text-xs">
          <div className="flex items-center gap-2">
            <span className="text-slate-400">Calculated Z-Score:</span>
            <span className="text-amber-300 font-mono font-bold">
              Z = ({sampleValue} - {mean}) / {stdDev} = {zScore.toFixed(2)}
            </span>
          </div>

          <div className="flex items-center gap-2">
            <span className="text-slate-400">Hypothesis Verdict (&alpha; = 0.05):</span>
            <span
              className={`px-2.5 py-0.5 rounded-full font-mono text-[11px] font-bold ${
                isSignificant
                  ? "bg-red-500/20 text-red-300 border border-red-500/40"
                  : "bg-emerald-500/20 text-emerald-300 border border-emerald-500/40"
              }`}
            >
              {isSignificant ? "Reject H0 (Statistically Significant!)" : "Fail to Reject H0 (Normal Variance)"}
            </span>
          </div>
        </div>
      </div>

      {/* Explanation Banner */}
      <div className="bg-slate-900/80 border border-slate-800 p-3 rounded-xl flex items-center justify-between text-xs">
        <div className="flex items-center gap-2">
          <span className="text-purple-400 font-bold">📊 Empirical Rule (68-95-99.7):</span>
          <span className="text-slate-300">
            68.2% of data lies within &plusmn;1&sigma;, 95.4% within &plusmn;2&sigma;, and 99.7% within &plusmn;3&sigma;. Any
            sample with |Z| &gt; 1.96 has less than a 5% probability of occurring by random chance.
          </span>
        </div>
      </div>
    </div>
  );
}
