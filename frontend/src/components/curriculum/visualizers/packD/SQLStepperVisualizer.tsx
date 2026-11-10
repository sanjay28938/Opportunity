"use client";

import { useState, useEffect } from "react";

interface SQLStepperVisualizerProps {
  params?: Record<string, any>;
  activeStep?: number;
  reducedMotion?: boolean;
  onParamChange?: (k: string, v: any) => void;
}

interface SQLStage {
  num: number;
  keyword: string;
  action: string;
  rowsIn: number;
  rowsOut: number;
  codeSnippet: string;
  detail: string;
}

export default function SQLStepperVisualizer({
  params = {},
  activeStep = 0,
  reducedMotion = false,
}: SQLStepperVisualizerProps) {
  const [currentStage, setCurrentStage] = useState<number>(1);

  const stages: SQLStage[] = [
    {
      num: 1,
      keyword: "FROM & JOIN",
      action: "Table Ingestion",
      rowsIn: 1000,
      rowsOut: 1000,
      codeSnippet: "FROM orders o JOIN customers c ON o.cust_id = c.id",
      detail: "Loads 'orders' and 'customers' from disk heap into memory buffer and evaluates join predicate.",
    },
    {
      num: 2,
      keyword: "WHERE",
      action: "Row-Level Filtering",
      rowsIn: 1000,
      rowsOut: 420,
      codeSnippet: "WHERE o.status = 'completed' AND o.order_date >= '2026-01-01'",
      detail: "Filters raw rows before any grouping occurs. Discards 580 cancelled or pending orders.",
    },
    {
      num: 3,
      keyword: "GROUP BY",
      action: "Bucket Aggregation",
      rowsIn: 420,
      rowsOut: 8,
      codeSnippet: "GROUP BY c.region, o.category",
      detail: "Collapses 420 individual order records into 8 distinct categorical groups for aggregation.",
    },
    {
      num: 4,
      keyword: "HAVING",
      action: "Group-Level Filtering",
      rowsIn: 8,
      rowsOut: 5,
      codeSnippet: "HAVING SUM(o.amount) >= 50000",
      detail: "Filters aggregate metrics. Discards 3 regions whose combined sales were below $50,000 threshold.",
    },
    {
      num: 5,
      keyword: "SELECT",
      action: "Projection & Math",
      rowsIn: 5,
      rowsOut: 5,
      codeSnippet: "SELECT c.region, o.category, SUM(o.amount) AS total_sales, COUNT(*) AS volume",
      detail: "Evaluates expressions, computes SUM and COUNT aggregates, and assigns column aliases.",
    },
    {
      num: 6,
      keyword: "ORDER BY & LIMIT",
      action: "Sorting & Window",
      rowsIn: 5,
      rowsOut: 3,
      codeSnippet: "ORDER BY total_sales DESC LIMIT 3",
      detail: "Sorts final 5 records by total_sales descending and extracts top 3 rows for client response.",
    },
  ];

  useEffect(() => {
    const step = (activeStep || 0) % 6;
    setCurrentStage(step + 1);
  }, [activeStep]);

  const activeStageObj = stages.find((s) => s.num === currentStage) || stages[0];

  return (
    <div className="space-y-4 text-slate-200 select-none">
      {/* Top Banner */}
      <div className="flex flex-wrap items-center justify-between gap-3 bg-slate-900/90 p-3 rounded-xl border border-slate-800">
        <div className="flex items-center gap-2">
          <span className="text-xs text-amber-400 font-bold uppercase tracking-wider">
            ⚡ SQL Logical Query Execution Stepper
          </span>
          <span className="text-[10px] bg-amber-500/20 text-amber-300 px-2 py-0.5 rounded-full border border-amber-500/30 font-mono">
            RDBMS Pipeline
          </span>
        </div>

        <div className="flex items-center gap-2">
          <span className="text-xs text-slate-400 font-mono">Stage:</span>
          <span className="text-xs text-amber-300 font-mono font-bold">
            {currentStage} of 6: {activeStageObj.keyword}
          </span>
        </div>
      </div>

      {/* Assembly Pipeline Cards */}
      <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-2">
        {stages.map((stage) => {
          const isActive = stage.num === currentStage;
          const isPassed = stage.num < currentStage;

          return (
            <button
              key={stage.num}
              onClick={() => setCurrentStage(stage.num)}
              className={`p-2.5 rounded-xl text-left border transition-all ${
                isActive
                  ? "bg-amber-500/15 border-amber-500/80 shadow-lg shadow-amber-500/10 ring-1 ring-amber-400/50"
                  : isPassed
                  ? "bg-slate-900/70 border-slate-700/60 opacity-80 hover:opacity-100"
                  : "bg-slate-950/60 border-slate-800/80 opacity-50 hover:opacity-80"
              }`}
            >
              <div className="flex items-center justify-between mb-1">
                <span className="text-[10px] font-mono text-slate-400">Step {stage.num}</span>
                {isPassed && <span className="text-[10px] text-emerald-400">✓</span>}
                {isActive && <span className="text-[10px] text-amber-400 animate-pulse">●</span>}
              </div>
              <div
                className={`text-xs font-bold font-mono truncate ${
                  isActive ? "text-amber-300" : isPassed ? "text-slate-200" : "text-slate-400"
                }`}
              >
                {stage.keyword}
              </div>
              <div className="text-[10px] text-slate-400 truncate mt-0.5">{stage.action}</div>
            </button>
          );
        })}
      </div>

      {/* Active Stage Inspector */}
      <div className="bg-slate-950 rounded-xl border border-slate-800 p-4 space-y-3">
        <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-800 pb-2.5">
          <div className="flex items-center gap-2">
            <span className="text-sm font-bold text-amber-400 font-mono">
              Stage {activeStageObj.num}: {activeStageObj.keyword}
            </span>
            <span className="text-xs bg-slate-800 text-slate-300 px-2 py-0.5 rounded font-mono">
              {activeStageObj.action}
            </span>
          </div>

          <div className="flex items-center gap-3 font-mono text-xs">
            <span className="text-slate-400">
              In: <strong className="text-slate-200">{activeStageObj.rowsIn} rows</strong>
            </span>
            <span className="text-slate-500">&rarr;</span>
            <span className="text-amber-400">
              Out: <strong>{activeStageObj.rowsOut} rows</strong>
            </span>
          </div>
        </div>

        {/* Code Clause */}
        <div className="bg-slate-900 p-3 rounded-lg border border-slate-800/80 font-mono text-xs text-amber-200 overflow-x-auto">
          {activeStageObj.codeSnippet}
        </div>

        {/* Detail */}
        <p className="text-xs text-slate-300 leading-relaxed">{activeStageObj.detail}</p>
      </div>

      {/* Logic Insight Callout */}
      <div className="bg-slate-900/80 border border-slate-800 p-3 rounded-xl flex items-center justify-between text-xs">
        <div className="flex items-center gap-2">
          <span className="text-emerald-400 font-bold">🧠 Why This Matters:</span>
          <span className="text-slate-300">
            SQL is not executed top-to-bottom! WHERE runs before SELECT, which is why aliases like{" "}
            <code className="text-amber-300 font-mono bg-slate-800 px-1 py-0.5 rounded">total_sales</code> cannot be
            used in the WHERE clause.
          </span>
        </div>
      </div>
    </div>
  );
}
