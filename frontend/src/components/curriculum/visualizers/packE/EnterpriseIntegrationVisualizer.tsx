"use client";

import { useState, useEffect } from "react";

interface EnterpriseIntegrationVisualizerProps {
  params?: Record<string, any>;
  activeStep?: number;
  reducedMotion?: boolean;
  onParamChange?: (k: string, v: any) => void;
}

export default function EnterpriseIntegrationVisualizer({
  params = {},
  activeStep = 0,
  reducedMotion = false,
}: EnterpriseIntegrationVisualizerProps) {
  const [activeStage, setActiveStage] = useState<number>(0);

  useEffect(() => {
    setActiveStage((activeStep || 0) % 4);
  }, [activeStep]);

  const stages = [
    { title: "Client Legacy Schema", desc: "Undocumented CSV/SQL feeds & REST webhooks", icon: "🏢" },
    { title: "FDE Ingress & Protocol Adapter", desc: "HMAC cryptographic verification & payload normalization", icon: "🛡️" },
    { title: "Dead-Letter Queue & Retry Buffer", desc: "Exponential backoff isolation on transient network error", icon: "📬" },
    { title: "Core Platform Ingestion", desc: "Deterministic persistence into enterprise multi-tenant database", icon: "☁️" },
  ];

  return (
    <div className="space-y-4 text-slate-800 select-none">
      {/* Top Banner */}
      <div className="flex flex-wrap items-center justify-between gap-3 bg-white p-3 rounded-xl border border-slate-200">
        <div className="flex items-center gap-2">
          <span className="text-xs text-indigo-700 font-bold uppercase tracking-wider">
            🏛️ Enterprise Forward Deployed Integration Topology
          </span>
          <span className="text-[10px] bg-indigo-100 text-indigo-700 px-2 py-0.5 rounded-full border border-indigo-500/30 font-mono">
            Client Adapter Architecture
          </span>
        </div>

        <div className="flex items-center gap-3 font-mono text-xs">
          <span className="text-slate-600">
            Tenant: <strong className="text-indigo-700">Enterprise-Acme-Corp</strong>
          </span>
          <span className="text-slate-600">
            State: <strong className="text-emerald-700">VERIFIED</strong>
          </span>
        </div>
      </div>

      {/* Integration Pipeline Flow */}
      <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-4 gap-3 bg-white p-4 rounded-xl border border-slate-200">
        {stages.map((st, idx) => {
          const isActive = idx === activeStage;
          const isDone = idx < activeStage;

          return (
            <div
              key={idx}
              className={`p-4 rounded-xl border transition-all text-center flex flex-col justify-between ${
                isActive
                  ? "bg-indigo-50 border-indigo-400 shadow-md ring-1 ring-indigo-400"
                  : isDone
                  ? "bg-emerald-50 border-emerald-600/40"
                  : "bg-slate-100 border-slate-200 text-slate-500"
              }`}
            >
              <div>
                <div className="text-2xl mb-1">{st.icon}</div>
                <h5 className={`text-xs font-bold ${isActive ? "text-indigo-800" : isDone ? "text-emerald-700" : "text-slate-600"}`}>
                  {st.title}
                </h5>
                <p className="text-[11px] text-slate-600 mt-1 leading-snug">
                  {st.desc}
                </p>
              </div>

              <div className="mt-3">
                <span
                  className={`text-[9px] px-2 py-0.5 rounded-full uppercase font-mono font-bold ${
                    isActive
                      ? "bg-indigo-500 text-slate-950"
                      : isDone
                      ? "bg-emerald-100 text-emerald-700 border border-emerald-500/30"
                      : "bg-slate-100 text-slate-500"
                  }`}
                >
                  {isActive ? "Active Stage" : isDone ? "Verified" : "Pending"}
                </span>
              </div>
            </div>
          );
        })}
      </div>

      {/* SLA & Security Invariants */}
      <div className="bg-white p-3 rounded-xl border border-slate-200 flex flex-wrap items-center justify-between gap-3 text-xs font-mono">
        <span className="text-slate-600">Signature: <strong className="text-purple-700">HMAC-SHA256 Validated</strong></span>
        <span className="text-slate-600">Circuit Breaker: <strong className="text-emerald-700">CLOSED (Normal)</strong></span>
        <span className="text-slate-600">Max Latency SLA: <strong className="text-cyan-700">&lt; 150ms</strong></span>
      </div>
    </div>
  );
}
