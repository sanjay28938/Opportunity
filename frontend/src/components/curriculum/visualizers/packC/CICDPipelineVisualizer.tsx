"use client";

import { useState, useEffect } from "react";

interface CICDPipelineVisualizerProps {
  params?: Record<string, any>;
  activeStep?: number;
  reducedMotion?: boolean;
  onParamChange?: (k: string, v: any) => void;
}

export default function CICDPipelineVisualizer({
  params = {},
  activeStep = 0,
  reducedMotion = false,
}: CICDPipelineVisualizerProps) {
  const [currentStage, setCurrentStage] = useState<number>(2);

  const stages = [
    { name: "1. Commit Push", tool: "git push", log: "[Git] SHA: 8a4f91b committed to main branch." },
    { name: "2. Lint & Types", tool: "tsc --noEmit", log: "[TS] Checked 482 files: 0 type errors detected." },
    { name: "3. Unit Tests", tool: "pytest -v", log: "[Pytest] 166 passed, 0 failed in 70.4s." },
    { name: "4. Docker Build", tool: "docker build", log: "[Docker] Container image tagged app:release-v4." },
    { name: "5. Deploy Staging", tool: "k8s apply", log: "[K8s] Rolling update: pods healthy on staging cluster." },
    { name: "6. Production", tool: "traffic shift", log: "[Prod] Shifted 100% user traffic to new deployment." },
  ];

  useEffect(() => {
    const stepNormalized = (activeStep || 0) % 6;
    setCurrentStage(stepNormalized);
  }, [activeStep]);

  return (
    <div className="space-y-4 text-slate-800 select-none">
      {/* Top Presets */}
      <div className="flex flex-wrap items-center justify-between gap-3 bg-white p-3 rounded-xl border border-slate-200">
        <div className="flex items-center gap-2">
          <span className="text-xs text-indigo-700 font-bold uppercase tracking-wider">
            🚀 CI/CD Pipeline &amp; Automated Deployment
          </span>
          <span className="text-[10px] bg-indigo-100 text-indigo-700 px-2 py-0.5 rounded-full border border-indigo-500/30">
            GitHub Actions Runner
          </span>
        </div>
      </div>

      {/* Assembly Line */}
      <div className="bg-slate-50 p-6 rounded-2xl border border-slate-200 min-h-[350px] flex flex-col justify-center gap-6">
        <div className="grid grid-cols-2 sm:grid-cols-6 gap-2">
          {stages.map((st, idx) => {
            const isCompleted = idx < currentStage;
            const isCurrent = idx === currentStage;
            return (
              <div
                key={idx}
                onClick={() => setCurrentStage(idx)}
                className={`cursor-pointer p-3 rounded-xl border transition-all flex flex-col justify-between min-h-[110px] ${
                  isCurrent
                    ? "bg-white border-indigo-400 ring-4 ring-indigo-500/30 scale-105 shadow-xl"
                    : isCompleted
                    ? "bg-white border-emerald-500/60"
                    : "bg-white border-slate-200 text-slate-500"
                }`}
              >
                <div>
                  <span className="text-[9px] font-mono text-slate-600">Stage {idx + 1}</span>
                  <h4 className="text-xs font-bold text-slate-900 mt-0.5 leading-tight">{st.name}</h4>
                  <span className="font-mono text-[10px] text-indigo-700 block mt-1">{st.tool}</span>
                </div>
                <div className="text-[10px] font-bold">
                  {isCurrent && <span className="text-amber-700 animate-pulse">● Running</span>}
                  {isCompleted && <span className="text-emerald-700">✓ Passed</span>}
                  {!isCurrent && !isCompleted && <span className="text-slate-600">Pending</span>}
                </div>
              </div>
            );
          })}
        </div>

        {/* Live Runner Terminal Console */}
        <div className="bg-white p-4 rounded-xl border border-slate-200 font-mono text-xs">
          <div className="flex items-center justify-between pb-2 mb-2 border-b border-slate-200 text-[10px] text-slate-600">
            <span>Terminal Runner Console — Stage #{currentStage + 1}</span>
            <span className="text-emerald-700">Exit Code: 0</span>
          </div>
          <p className="text-cyan-700 font-bold">$ {stages[currentStage].tool}</p>
          <p className="text-emerald-700 mt-1">{stages[currentStage].log}</p>
        </div>
      </div>
    </div>
  );
}
