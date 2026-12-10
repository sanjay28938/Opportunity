"use client";

import CodePlayground from "./CodePlayground";
import APISimulator from "./APISimulator";
import CalculationWidget from "./CalculationWidget";

interface WorkingExampleHostProps {
  block: {
    type: "working_example";
    kind: "playground" | "api_simulator" | "calculation";
    starter: string;
    title?: string;
    description?: string;
    params?: Record<string, any>;
    checks?: any[];
    expected_result?: any;
  };
}

export default function WorkingExampleHost({ block }: WorkingExampleHostProps) {
  const getKindBadge = () => {
    switch (block.kind) {
      case "playground":
        return { label: "Interactive Code Playground", color: "bg-cyan-50 text-cyan-800 border-cyan-200" };
      case "api_simulator":
        return { label: "Mock REST API Simulator", color: "bg-purple-50 text-purple-800 border-purple-200" };
      case "calculation":
        return { label: "Live Formula Derivation", color: "bg-emerald-50 text-emerald-800 border-emerald-200" };
      default:
        return { label: "Interactive Example", color: "bg-slate-100 text-slate-700 border-slate-200" };
    }
  };

  const badge = getKindBadge();

  return (
    <div className="space-y-3 bg-white border border-slate-200 rounded-2xl p-5 shadow-xs">
      <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-200 pb-3">
        <div>
          <span className={`text-[10px] uppercase tracking-wider font-semibold px-2.5 py-0.5 rounded-full border ${badge.color}`}>
            {badge.label}
          </span>
          <h4 className="text-base font-bold text-slate-900 mt-1.5">
            {block.title || "Working Example"}
          </h4>
          {block.description && (
            <p className="text-xs text-slate-600 mt-0.5">{block.description}</p>
          )}
        </div>
      </div>

      {/* Render matching interactive widget */}
      {block.kind === "playground" && (
        <CodePlayground
          starterCode={block.starter}
          checks={block.checks}
          expectedResult={block.expected_result}
        />
      )}

      {block.kind === "api_simulator" && (
        <APISimulator
          starterEndpoint={block.starter.startsWith("/") ? block.starter : "/api/v1/students"}
          params={block.params}
        />
      )}

      {block.kind === "calculation" && (
        <CalculationWidget
          formulaText={block.starter}
          params={block.params}
          expectedResult={block.expected_result}
        />
      )}
    </div>
  );
}
