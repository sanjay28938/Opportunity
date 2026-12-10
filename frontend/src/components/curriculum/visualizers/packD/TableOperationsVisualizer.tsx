"use client";

import { useState, useEffect } from "react";

interface TableOperationsVisualizerProps {
  params?: Record<string, any>;
  activeStep?: number;
  reducedMotion?: boolean;
  onParamChange?: (k: string, v: any) => void;
}

interface DataRow {
  id: string;
  category: string;
  revenue: number;
  units: number;
  region: string;
}

export default function TableOperationsVisualizer({
  params = {},
  activeStep = 0,
  reducedMotion = false,
}: TableOperationsVisualizerProps) {
  const [opMode, setOpMode] = useState<"raw" | "filter" | "groupby" | "sort" | "derived">("raw");

  const initialRows: DataRow[] = [
    { id: "C-101", category: "Electronics", revenue: 1200, units: 4, region: "North" },
    { id: "C-102", category: "Furniture", revenue: 450, units: 1, region: "West" },
    { id: "C-103", category: "Electronics", revenue: 850, units: 2, region: "East" },
    { id: "C-104", category: "Appliances", revenue: 2100, units: 3, region: "North" },
    { id: "C-105", category: "Furniture", revenue: 380, units: 2, region: "South" },
    { id: "C-106", category: "Electronics", revenue: 620, units: 1, region: "West" },
  ];

  useEffect(() => {
    const step = (activeStep || 0) % 5;
    if (step === 0) setOpMode("raw");
    else if (step === 1) setOpMode("filter");
    else if (step === 2) setOpMode("groupby");
    else if (step === 3) setOpMode("sort");
    else if (step === 4) setOpMode("derived");
  }, [activeStep]);

  return (
    <div className="space-y-4 text-slate-800 select-none">
      {/* Top Presets */}
      <div className="flex flex-wrap items-center justify-between gap-3 bg-white p-3 rounded-xl border border-slate-200">
        <div className="flex items-center gap-2">
          <span className="text-xs text-sky-700 font-bold uppercase tracking-wider">
            🐼 Pandas DataFrame &amp; Vectorized Matrix
          </span>
          <span className="text-[10px] bg-sky-100 text-sky-700 px-2 py-0.5 rounded-full border border-sky-500/30 font-mono">
            In-Memory C-Array
          </span>
        </div>

        <div className="flex flex-wrap items-center gap-1.5">
          <button
            onClick={() => setOpMode("raw")}
            className={`px-2.5 py-1 rounded text-xs font-mono font-bold transition ${
              opMode === "raw" ? "bg-sky-600 text-white" : "bg-slate-100 text-slate-700 hover:text-slate-900"
            }`}
          >
            df.head()
          </button>
          <button
            onClick={() => setOpMode("filter")}
            className={`px-2.5 py-1 rounded text-xs font-mono font-bold transition ${
              opMode === "filter" ? "bg-sky-600 text-white" : "bg-slate-100 text-slate-700 hover:text-slate-900"
            }`}
          >
            Filter (&gt;= $600)
          </button>
          <button
            onClick={() => setOpMode("groupby")}
            className={`px-2.5 py-1 rounded text-xs font-mono font-bold transition ${
              opMode === "groupby" ? "bg-sky-600 text-white" : "bg-slate-100 text-slate-700 hover:text-slate-900"
            }`}
          >
            df.groupby()
          </button>
          <button
            onClick={() => setOpMode("sort")}
            className={`px-2.5 py-1 rounded text-xs font-mono font-bold transition ${
              opMode === "sort" ? "bg-sky-600 text-white" : "bg-slate-100 text-slate-700 hover:text-slate-900"
            }`}
          >
            sort_values()
          </button>
          <button
            onClick={() => setOpMode("derived")}
            className={`px-2.5 py-1 rounded text-xs font-mono font-bold transition ${
              opMode === "derived" ? "bg-sky-600 text-white" : "bg-slate-100 text-slate-700 hover:text-slate-900"
            }`}
          >
            Vectorized Math
          </button>
        </div>
      </div>

      {/* Code Snippet Display */}
      <div className="bg-slate-50 p-2.5 rounded-lg border border-slate-200 font-mono text-xs flex items-center justify-between">
        <div className="flex items-center gap-2">
          <span className="text-slate-500 font-bold">&gt;&gt;&gt;</span>
          <span className="text-sky-700 font-semibold">
            {opMode === "raw" && "df.head(6)"}
            {opMode === "filter" && "df[df['revenue'] >= 600]  # Boolean series indexing"}
            {opMode === "groupby" && "df.groupby('category')['revenue'].agg(['sum', 'count'])"}
            {opMode === "sort" && "df.sort_values(by='revenue', ascending=False)"}
            {opMode === "derived" && "df['unit_price'] = df['revenue'] / df['units']  # SIMD vector"}
          </span>
        </div>
        <span className="text-[10px] text-slate-500 font-mono">
          {opMode === "groupby" ? "Shape: (3, 2)" : opMode === "filter" ? "Shape: (4, 4)" : "Shape: (6, 5)"}
        </span>
      </div>

      {/* Render Table */}
      {opMode === "groupby" ? (
        <div className="overflow-x-auto rounded-xl border border-slate-200 bg-slate-50 shadow-inner">
          <table className="w-full text-left font-mono text-xs border-collapse">
            <thead>
              <tr className="bg-white text-slate-600 border-b border-slate-200">
                <th className="py-2.5 px-4">category (Index)</th>
                <th className="py-2.5 px-4 text-right">revenue_sum ($)</th>
                <th className="py-2.5 px-4 text-right">order_count</th>
              </tr>
            </thead>
            <tbody>
              <tr className="border-b border-slate-200 bg-sky-50 text-sky-800">
                <td className="py-2.5 px-4 font-bold text-sky-700">Appliances</td>
                <td className="py-2.5 px-4 text-right font-mono">$2,100</td>
                <td className="py-2.5 px-4 text-right">1</td>
              </tr>
              <tr className="border-b border-slate-200 bg-sky-50 text-sky-800">
                <td className="py-2.5 px-4 font-bold text-sky-700">Electronics</td>
                <td className="py-2.5 px-4 text-right font-mono">$2,670</td>
                <td className="py-2.5 px-4 text-right">3</td>
              </tr>
              <tr className="border-b border-slate-200 bg-sky-50 text-sky-800">
                <td className="py-2.5 px-4 font-bold text-sky-700">Furniture</td>
                <td className="py-2.5 px-4 text-right font-mono">$830</td>
                <td className="py-2.5 px-4 text-right">2</td>
              </tr>
            </tbody>
          </table>
        </div>
      ) : (
        <div className="overflow-x-auto rounded-xl border border-slate-200 bg-slate-50 shadow-inner">
          <table className="w-full text-left font-mono text-xs border-collapse">
            <thead>
              <tr className="bg-white text-slate-600 border-b border-slate-200">
                <th className="py-2 px-3 w-10 text-center border-r border-slate-200 font-normal">#</th>
                <th className="py-2 px-4 border-r border-slate-200">customer_id</th>
                <th className="py-2 px-4 border-r border-slate-200">category</th>
                <th className="py-2 px-4 border-r border-slate-200 text-right">revenue</th>
                <th className="py-2 px-4 border-r border-slate-200 text-right">units</th>
                {opMode === "derived" && <th className="py-2 px-4 text-emerald-700 text-right">unit_price ($)</th>}
                <th className="py-2 px-4">region</th>
              </tr>
            </thead>
            <tbody>
              {(opMode === "sort"
                ? [...initialRows].sort((a, b) => b.revenue - a.revenue)
                : initialRows
              ).map((row, idx) => {
                const matchesFilter = opMode === "filter" ? row.revenue >= 600 : true;
                const unitPrice = (row.revenue / row.units).toFixed(2);

                return (
                  <tr
                    key={row.id}
                    className={`border-b border-slate-200 transition-all ${
                      !matchesFilter
                        ? "opacity-30 bg-slate-50 line-through"
                        : opMode === "filter"
                        ? "bg-sky-50 text-sky-800"
                        : "hover:bg-white text-slate-800"
                    }`}
                  >
                    <td className="py-2.5 px-3 text-center border-r border-slate-200 text-slate-500 bg-white">
                      {idx}
                    </td>
                    <td className="py-2.5 px-4 border-r border-slate-200 font-bold">{row.id}</td>
                    <td className="py-2.5 px-4 border-r border-slate-200">{row.category}</td>
                    <td className="py-2.5 px-4 border-r border-slate-200 text-right font-mono font-semibold">
                      ${row.revenue.toLocaleString()}
                    </td>
                    <td className="py-2.5 px-4 border-r border-slate-200 text-right">{row.units}</td>
                    {opMode === "derived" && (
                      <td className="py-2.5 px-4 border-r border-slate-200 text-right font-bold text-emerald-700 bg-emerald-50">
                        ${unitPrice}
                      </td>
                    )}
                    <td className="py-2.5 px-4 text-slate-600">{row.region}</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}

      {/* Explanation Banner */}
      <div className="bg-white border border-slate-200 p-3 rounded-xl flex items-center justify-between text-xs">
        <div className="flex items-center gap-2">
          <span className="text-amber-700 font-bold">⚡ Engine Transformation:</span>
          <span className="text-slate-700">
            {opMode === "raw" && "Contiguous PyArray columnar memory structure loaded into RAM."}
            {opMode === "filter" && "Boolean bitmask vector applied in O(N) time without Python for-loops."}
            {opMode === "groupby" && "Hash-partition grouping computes aggregate revenue in parallel."}
            {opMode === "sort" && "Timsort algorithm orders 6 rows with O(N log N) time complexity."}
            {opMode === "derived" && "Vectorized column-wise division executed in C without pointer overhead."}
          </span>
        </div>
      </div>
    </div>
  );
}
