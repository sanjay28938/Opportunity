"use client";

import { useState, useEffect } from "react";

interface ModelEvaluationVisualizerProps {
  params?: Record<string, any>;
  activeStep?: number;
  reducedMotion?: boolean;
  onParamChange?: (k: string, v: any) => void;
}

export default function ModelEvaluationVisualizer({
  params = {},
  activeStep = 0,
  reducedMotion = false,
}: ModelEvaluationVisualizerProps) {
  const [threshold, setThreshold] = useState<number>(0.5);

  useEffect(() => {
    const step = (activeStep || 0) % 4;
    if (step === 0) setThreshold(0.3);
    else if (step === 1) setThreshold(0.5);
    else if (step === 2) setThreshold(0.7);
    else if (step === 3) setThreshold(0.85);
  }, [activeStep]);

  // Derived metrics based on threshold
  const tp = Math.round(180 * (1 - threshold * 0.4));
  const fp = Math.round(50 * (1 - threshold * 0.8));
  const fn = Math.round(20 + threshold * 60);
  const tn = Math.round(750 + threshold * 30);

  const precision = tp / (tp + fp);
  const recall = tp / (tp + fn);
  const f1 = (2 * precision * recall) / (precision + recall);
  const accuracy = (tp + tn) / (tp + tn + fp + fn);

  return (
    <div className="space-y-4 text-slate-800 select-none">
      {/* Top Banner */}
      <div className="flex flex-wrap items-center justify-between gap-3 bg-white p-3 rounded-xl border border-slate-200">
        <div className="flex items-center gap-2">
          <span className="text-xs text-emerald-700 font-bold uppercase tracking-wider">
            📊 ML Classification Evaluation &amp; Confusion Matrix
          </span>
          <span className="text-[10px] bg-emerald-100 text-emerald-700 px-2 py-0.5 rounded-full border border-emerald-500/30 font-mono">
            Binary Metrics
          </span>
        </div>

        <div className="flex items-center gap-3 font-mono text-xs">
          <span className="text-slate-600">
            Threshold: <strong className="text-cyan-700">{threshold.toFixed(2)}</strong>
          </span>
          <span className="text-slate-600">
            Accuracy: <strong className="text-emerald-700">{(accuracy * 100).toFixed(1)}%</strong>
          </span>
          <span className="text-slate-600">
            F1-Score: <strong className="text-amber-700">{f1.toFixed(3)}</strong>
          </span>
        </div>
      </div>

      {/* Main Grid: Confusion Matrix + Metric Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {/* Confusion Matrix (2x2) */}
        <div className="bg-white p-4 rounded-xl border border-slate-200 flex flex-col items-center justify-center">
          <h4 className="text-xs font-bold text-slate-600 uppercase tracking-wider mb-3">
            Confusion Matrix (N = {tp + tn + fp + fn})
          </h4>
          <div className="grid grid-cols-2 gap-2 w-full max-w-[280px]">
            {/* TP */}
            <div className="bg-emerald-50 border border-emerald-500/40 p-3 rounded-lg text-center">
              <span className="text-[10px] uppercase font-bold text-emerald-700 block">True Positive (TP)</span>
              <span className="text-2xl font-mono font-extrabold text-emerald-800">{tp}</span>
              <span className="text-[9px] text-slate-600 block">Correctly Predicted +</span>
            </div>

            {/* FP */}
            <div className="bg-rose-50 border border-rose-500/40 p-3 rounded-lg text-center">
              <span className="text-[10px] uppercase font-bold text-rose-700 block">False Positive (FP)</span>
              <span className="text-2xl font-mono font-extrabold text-rose-800">{fp}</span>
              <span className="text-[9px] text-slate-600 block">Type I Error</span>
            </div>

            {/* FN */}
            <div className="bg-amber-50 border border-amber-500/40 p-3 rounded-lg text-center">
              <span className="text-[10px] uppercase font-bold text-amber-700 block">False Negative (FN)</span>
              <span className="text-2xl font-mono font-extrabold text-amber-800">{fn}</span>
              <span className="text-[9px] text-slate-600 block">Type II Error</span>
            </div>

            {/* TN */}
            <div className="bg-slate-100 border border-slate-300 p-3 rounded-lg text-center">
              <span className="text-[10px] uppercase font-bold text-slate-700 block">True Negative (TN)</span>
              <span className="text-2xl font-mono font-extrabold text-slate-800">{tn}</span>
              <span className="text-[9px] text-slate-600 block">Correctly Predicted -</span>
            </div>
          </div>
        </div>

        {/* Metric Gauges */}
        <div className="bg-white p-4 rounded-xl border border-slate-200 flex flex-col justify-between space-y-3">
          <h4 className="text-xs font-bold text-slate-600 uppercase tracking-wider">
            Operational Tradeoff Curves
          </h4>

          {/* Precision */}
          <div>
            <div className="flex justify-between text-xs font-mono mb-1">
              <span className="text-slate-700">Precision: TP / (TP + FP)</span>
              <span className="text-emerald-700 font-bold">{(precision * 100).toFixed(1)}%</span>
            </div>
            <div className="w-full bg-slate-100 h-2 rounded-full overflow-hidden">
              <div className="bg-emerald-500 h-full rounded-full transition-all duration-300" style={{ width: `${precision * 100}%` }} />
            </div>
          </div>

          {/* Recall */}
          <div>
            <div className="flex justify-between text-xs font-mono mb-1">
              <span className="text-slate-700">Recall (Sensitivity): TP / (TP + FN)</span>
              <span className="text-cyan-700 font-bold">{(recall * 100).toFixed(1)}%</span>
            </div>
            <div className="w-full bg-slate-100 h-2 rounded-full overflow-hidden">
              <div className="bg-cyan-500 h-full rounded-full transition-all duration-300" style={{ width: `${recall * 100}%` }} />
            </div>
          </div>

          {/* F1 Score */}
          <div>
            <div className="flex justify-between text-xs font-mono mb-1">
              <span className="text-slate-700">F1 Score (Harmonic Mean)</span>
              <span className="text-amber-700 font-bold">{(f1 * 100).toFixed(1)}%</span>
            </div>
            <div className="w-full bg-slate-100 h-2 rounded-full overflow-hidden">
              <div className="bg-amber-500 h-full rounded-full transition-all duration-300" style={{ width: `${f1 * 100}%` }} />
            </div>
          </div>
        </div>
      </div>

      {/* Threshold Slider Controls */}
      <div className="bg-white p-3 rounded-xl border border-slate-200 flex items-center gap-4 text-xs">
        <span className="text-slate-600 font-semibold shrink-0">Decision Threshold (τ):</span>
        <input
          type="range"
          min={0.1}
          max={0.9}
          step={0.05}
          value={threshold}
          onChange={(e) => setThreshold(parseFloat(e.target.value))}
          className="flex-1 accent-emerald-500 cursor-pointer"
        />
        <span className="font-mono text-emerald-700 font-bold w-12 text-right">{threshold.toFixed(2)}</span>
      </div>
    </div>
  );
}
