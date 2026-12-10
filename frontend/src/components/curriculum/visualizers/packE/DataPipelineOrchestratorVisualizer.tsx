"use client";

import { useState, useEffect } from "react";

interface DataPipelineOrchestratorVisualizerProps {
  params?: Record<string, any>;
  activeStep?: number;
  reducedMotion?: boolean;
  onParamChange?: (k: string, v: any) => void;
}

export default function DataPipelineOrchestratorVisualizer({
  params = {},
  activeStep = 0,
  reducedMotion = false,
}: DataPipelineOrchestratorVisualizerProps) {
  const [pipelineState, setPipelineState] = useState<number>(0);

  useEffect(() => {
    setPipelineState((activeStep || 0) % 5);
  }, [activeStep]);

  const stages = [
    { id: "extract", label: "Extract (S3 / DB)", desc: "CDC event streams and batch ingestion", icon: "📥" },
    { id: "validate", label: "Schema Validation", desc: "Data quality contracts & null checks", icon: "🛡️" },
    { id: "transform", label: "Spark / dbt Transform", desc: "Windowed deduplication & joins", icon: "⚙️" },
    { id: "load", label: "Load (Delta / Iceberg)", desc: "ACID commit & partition layout", icon: "💾" },
    { id: "serve", label: "Analytics Warehouse", desc: "BI dashboards & ML feature store", icon: "📊" },
  ];

  return (
    <div className="space-y-4 text-slate-800 select-none">
      {/* Top Banner */}
      <div className="flex flex-wrap items-center justify-between gap-3 bg-white p-3 rounded-xl border border-slate-200">
        <div className="flex items-center gap-2">
          <span className="text-xs text-cyan-700 font-bold uppercase tracking-wider">
            🔄 End-to-End Data Pipeline &amp; DAG Orchestration
          </span>
          <span className="text-[10px] bg-cyan-100 text-cyan-700 px-2 py-0.5 rounded-full border border-cyan-500/30 font-mono">
            Airflow / dbt / Spark DAG
          </span>
        </div>

        <div className="flex items-center gap-3 font-mono text-xs">
          <span className="text-slate-600">
            Active Stage: <strong className="text-cyan-700">{stages[pipelineState]?.label}</strong>
          </span>
          <span className="text-slate-600">
            Status: <strong className="text-emerald-700">HEALTHY</strong>
          </span>
        </div>
      </div>

      {/* DAG Node Workflow */}
      <div className="bg-white p-5 rounded-xl border border-slate-200 flex flex-col md:flex-row items-center justify-between gap-3 overflow-x-auto">
        {stages.map((stage, idx) => {
          const isActive = idx === pipelineState;
          const isDone = idx < pipelineState;

          return (
            <div key={stage.id} className="flex items-center gap-3 w-full md:w-auto">
              {/* Stage Card */}
              <div
                className={`p-3 rounded-xl border transition-all duration-300 flex-1 md:w-44 text-center ${
                  isActive
                    ? "bg-cyan-50 border-cyan-400 shadow-md shadow-xs ring-1 ring-cyan-400"
                    : isDone
                    ? "bg-emerald-50 border-emerald-600/50 text-slate-700"
                    : "bg-slate-100 border-slate-200 text-slate-500"
                }`}
              >
                <div className="text-xl mb-1">{stage.icon}</div>
                <div className={`text-xs font-bold ${isActive ? "text-cyan-800" : isDone ? "text-emerald-700" : "text-slate-600"}`}>
                  {stage.label}
                </div>
                <div className="text-[10px] text-slate-600 mt-1 line-clamp-2">
                  {stage.desc}
                </div>
                <div className="mt-2">
                  <span
                    className={`text-[9px] px-2 py-0.5 rounded-full uppercase font-mono font-bold ${
                      isActive
                        ? "bg-cyan-500 text-slate-950"
                        : isDone
                        ? "bg-emerald-100 text-emerald-700 border border-emerald-500/30"
                        : "bg-slate-100 text-slate-500"
                    }`}
                  >
                    {isActive ? "Executing" : isDone ? "Committed" : "Queued"}
                  </span>
                </div>
              </div>

              {/* Arrow Connector */}
              {idx < stages.length - 1 && (
                <div className={`hidden md:block text-lg font-mono ${idx < pipelineState ? "text-emerald-700" : "text-slate-600"}`}>
                  ➔
                </div>
              )}
            </div>
          );
        })}
      </div>

      {/* DAG Operational Telemetry */}
      <div className="bg-white p-3 rounded-xl border border-slate-200 grid grid-cols-2 md:grid-cols-4 gap-3 text-xs font-mono">
        <div>
          <span className="text-slate-500 text-[10px] block uppercase">Partition Ingested:</span>
          <span className="text-slate-800 font-bold">2026-11-18/hour=14</span>
        </div>
        <div>
          <span className="text-slate-500 text-[10px] block uppercase">Record Throughput:</span>
          <span className="text-cyan-700 font-bold">142,500 rows/sec</span>
        </div>
        <div>
          <span className="text-slate-500 text-[10px] block uppercase">Data Quality Score:</span>
          <span className="text-emerald-700 font-bold">99.98% Passing</span>
        </div>
        <div>
          <span className="text-slate-500 text-[10px] block uppercase">ACID Commit:</span>
          <span className="text-purple-700 font-bold">Delta Snapshot v42</span>
        </div>
      </div>
    </div>
  );
}
