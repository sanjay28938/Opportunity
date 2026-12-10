"use client";

import { useState, useEffect } from "react";

interface NeuralNetworkVisualizerProps {
  params?: Record<string, any>;
  activeStep?: number;
  reducedMotion?: boolean;
  onParamChange?: (k: string, v: any) => void;
}

export default function NeuralNetworkVisualizer({
  params = {},
  activeStep = 0,
  reducedMotion = false,
}: NeuralNetworkVisualizerProps) {
  const [activation, setActivation] = useState<string>(params.activation || "relu");
  const [learningRate, setLearningRate] = useState<number>(params.learningRate || 0.01);
  const [epoch, setEpoch] = useState<number>(1);
  const [loss, setLoss] = useState<number>(0.85);

  useEffect(() => {
    const step = (activeStep || 0) % 5;
    if (step === 0) {
      setEpoch(1);
      setLoss(0.85);
    } else if (step === 1) {
      setEpoch(10);
      setLoss(0.52);
    } else if (step === 2) {
      setEpoch(25);
      setLoss(0.28);
    } else if (step === 3) {
      setEpoch(50);
      setLoss(0.12);
    } else if (step === 4) {
      setEpoch(100);
      setLoss(0.04);
    }
  }, [activeStep]);

  return (
    <div className="space-y-4 text-slate-800 select-none">
      {/* Top Banner */}
      <div className="flex flex-wrap items-center justify-between gap-3 bg-white p-3 rounded-xl border border-slate-200">
        <div className="flex items-center gap-2">
          <span className="text-xs text-purple-700 font-bold uppercase tracking-wider">
            🧠 Deep Neural Network Forward Pass &amp; Backpropagation
          </span>
          <span className="text-[10px] bg-purple-100 text-purple-700 px-2 py-0.5 rounded-full border border-purple-500/30 font-mono">
            Multilayer Perceptron
          </span>
        </div>

        <div className="flex items-center gap-3 font-mono text-xs">
          <span className="text-slate-600">
            Epoch: <strong className="text-purple-700">{epoch}</strong>
          </span>
          <span className="text-slate-600">
            Loss: <strong className={loss < 0.2 ? "text-emerald-700" : "text-amber-700"}>{loss.toFixed(3)}</strong>
          </span>
          <span className="text-slate-600">
            LR: <strong className="text-cyan-700">{learningRate}</strong>
          </span>
        </div>
      </div>

      {/* Neural Network SVG Architecture */}
      <div className="bg-white p-4 rounded-xl border border-slate-200 flex flex-col items-center justify-center min-h-[260px]">
        <svg viewBox="0 0 540 220" className="w-full max-w-[540px] h-auto overflow-visible">
          {/* Synaptic Connections (Weights) */}
          <g stroke="rgba(59, 130, 246, 0.35)" strokeWidth="1.2">
            {[40, 110, 180].map((y1, i) =>
              [25, 75, 125, 175].map((y2, j) => (
                <line key={`i-h1-${i}-${j}`} x1="70" y1={y1} x2="200" y2={y2} />
              ))
            )}
            {[25, 75, 125, 175].map((y1, i) =>
              [45, 110, 175].map((y2, j) => (
                <line key={`h1-h2-${i}-${j}`} x1="200" y1={y1} x2="340" y2={y2} stroke="rgba(139, 92, 246, 0.35)" />
              ))
            )}
            {[45, 110, 175].map((y1, i) =>
              [75, 145].map((y2, j) => (
                <line key={`h2-out-${i}-${j}`} x1="340" y1={y1} x2="470" y2={y2} stroke="rgba(16, 185, 129, 0.4)" />
              ))
            )}
          </g>

          {/* Input Layer */}
          <g>
            <text x="70" y="15" textAnchor="middle" fill="#475569" fontSize="10" fontWeight="bold">INPUT (X)</text>
            {[40, 110, 180].map((y, idx) => (
              <g key={`in-${idx}`}>
                <circle cx="70" cy={y} r="14" fill="#eff6ff" stroke="#2563eb" strokeWidth="2" />
                <text x="70" y={y + 4} textAnchor="middle" fill="#1d4ed8" fontSize="9" fontWeight="bold">x{idx + 1}</text>
              </g>
            ))}
          </g>

          {/* Hidden 1 */}
          <g>
            <text x="200" y="15" textAnchor="middle" fill="#475569" fontSize="10" fontWeight="bold">DENSE 1 (ReLU)</text>
            {[25, 75, 125, 175].map((y, idx) => (
              <g key={`h1-${idx}`}>
                <circle cx="200" cy={y} r="14" fill="#f5f3ff" stroke="#7c3aed" strokeWidth="2" />
                <text x="200" y={y + 4} textAnchor="middle" fill="#6d28d9" fontSize="9" fontWeight="bold">h{idx + 1}</text>
              </g>
            ))}
          </g>

          {/* Hidden 2 */}
          <g>
            <text x="340" y="15" textAnchor="middle" fill="#475569" fontSize="10" fontWeight="bold">DENSE 2 (ReLU)</text>
            {[45, 110, 175].map((y, idx) => (
              <g key={`h2-${idx}`}>
                <circle cx="340" cy={y} r="14" fill="#faf5ff" stroke="#9333ea" strokeWidth="2" />
                <text x="340" y={y + 4} textAnchor="middle" fill="#7e22ce" fontSize="9" fontWeight="bold">a{idx + 1}</text>
              </g>
            ))}
          </g>

          {/* Output Layer */}
          <g>
            <text x="470" y="15" textAnchor="middle" fill="#475569" fontSize="10" fontWeight="bold">OUTPUT (Softmax)</text>
            {[75, 145].map((y, idx) => (
              <g key={`out-${idx}`}>
                <circle cx="470" cy={y} r="16" fill="#ecfdf5" stroke="#059669" strokeWidth="2.5" />
                <text x="470" y={y + 4} textAnchor="middle" fill="#065f46" fontSize="10" fontWeight="bold">
                  {idx === 0 ? "ŷ1" : "ŷ2"}
                </text>
              </g>
            ))}
          </g>
        </svg>
      </div>

      {/* Control Buttons */}
      <div className="flex flex-wrap items-center justify-between gap-3 bg-white p-3 rounded-xl border border-slate-200 text-xs">
        <div className="flex items-center gap-2">
          <span className="text-slate-600 font-semibold">Activation:</span>
          {(["relu", "gelu", "sigmoid", "tanh"] as const).map((fn) => (
            <button
              key={fn}
              onClick={() => setActivation(fn)}
              className={`px-2.5 py-1 rounded-lg uppercase font-mono text-[11px] font-bold transition ${
                activation === fn ? "bg-purple-600 text-white shadow-xs" : "bg-slate-100 text-slate-700 hover:bg-slate-200"
              }`}
            >
              {fn}
            </button>
          ))}
        </div>

        <div className="flex items-center gap-2">
          <span className="text-slate-600 font-semibold">Loss Function:</span>
          <span className="px-2.5 py-1 rounded-lg bg-slate-100 text-purple-700 font-mono text-[11px] font-bold border border-slate-300">
            Cross-Entropy (L = -Σ y·log(ŷ))
          </span>
        </div>
      </div>
    </div>
  );
}
