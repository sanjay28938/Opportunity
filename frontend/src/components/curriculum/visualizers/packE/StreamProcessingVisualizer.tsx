"use client";

import { useState, useEffect } from "react";

interface StreamProcessingVisualizerProps {
  params?: Record<string, any>;
  activeStep?: number;
  reducedMotion?: boolean;
  onParamChange?: (k: string, v: any) => void;
}

export default function StreamProcessingVisualizer({
  params = {},
  activeStep = 0,
  reducedMotion = false,
}: StreamProcessingVisualizerProps) {
  const [activePartition, setActivePartition] = useState<number>(0);

  useEffect(() => {
    setActivePartition((activeStep || 0) % 3);
  }, [activeStep]);

  const partitions = [
    { id: 0, currentOffset: 1420 + activeStep * 3, lag: 2 },
    { id: 1, currentOffset: 1380 + activeStep * 2, lag: 0 },
    { id: 2, currentOffset: 1495 + activeStep * 4, lag: 5 },
  ];

  return (
    <div className="space-y-4 text-slate-800 select-none">
      {/* Top Banner */}
      <div className="flex flex-wrap items-center justify-between gap-3 bg-white p-3 rounded-xl border border-slate-200">
        <div className="flex items-center gap-2">
          <span className="text-xs text-amber-700 font-bold uppercase tracking-wider">
            ⚡ Distributed Event Stream &amp; Partition Broker
          </span>
          <span className="text-[10px] bg-amber-100 text-amber-700 px-2 py-0.5 rounded-full border border-amber-500/30 font-mono">
            Kafka / Pulsar Architecture
          </span>
        </div>

        <div className="flex items-center gap-3 font-mono text-xs">
          <span className="text-slate-600">
            Consumer Group: <strong className="text-amber-700">order-analytics-cg</strong>
          </span>
          <span className="text-slate-600">
            Active Partition: <strong className="text-cyan-700">P-{activePartition}</strong>
          </span>
        </div>
      </div>

      {/* Partitions and Offset Commit View */}
      <div className="bg-white p-4 rounded-xl border border-slate-200 space-y-3">
        <h4 className="text-xs font-bold text-slate-600 uppercase tracking-wider">
          Topic: telemetry.events (3 Distributed Partitions)
        </h4>

        {partitions.map((part) => (
          <div
            key={part.id}
            className={`p-3 rounded-xl border transition-all ${
              part.id === activePartition
                ? "bg-slate-100 border-amber-400 ring-1 ring-amber-400/50"
                : "bg-white border-slate-200"
            }`}
          >
            <div className="flex justify-between items-center mb-2 text-xs font-mono">
              <span className="font-bold text-slate-700">Partition {part.id}</span>
              <span className="text-slate-600">
                Current Offset: <strong className="text-amber-700">{part.currentOffset}</strong>
                <span className="ml-3 text-cyan-700 font-semibold">(Lag: {part.lag} msgs)</span>
              </span>
            </div>

            {/* Offset Log Cells */}
            <div className="grid grid-cols-6 sm:grid-cols-12 gap-1.5 font-mono text-[10px] text-center">
              {Array.from({ length: 12 }).map((_, idx) => {
                const cellOffset = part.currentOffset - 11 + idx;
                const isCommitted = idx < 10;
                const isConsuming = idx === 10;

                return (
                  <div
                    key={idx}
                    className={`py-1.5 rounded border ${
                      isConsuming
                        ? "bg-amber-500 text-slate-950 font-extrabold border-amber-300 animate-pulse"
                        : isCommitted
                        ? "bg-emerald-50 text-emerald-700 border-emerald-200"
                        : "bg-slate-100 text-slate-500 border-slate-300"
                    }`}
                  >
                    {cellOffset % 100}
                  </div>
                );
              })}
            </div>
          </div>
        ))}
      </div>

      {/* Bottom Metrics */}
      <div className="bg-white p-3 rounded-xl border border-slate-200 flex flex-wrap items-center justify-between gap-3 text-xs font-mono">
        <span className="text-slate-600">Delivery Semantics: <strong className="text-emerald-700">At-Least-Once</strong></span>
        <span className="text-slate-600">Replication Factor: <strong className="text-purple-700">3 (ISR: 3/3)</strong></span>
        <span className="text-slate-600">Ack Mode: <strong className="text-cyan-700">acks=all (-1)</strong></span>
      </div>
    </div>
  );
}
