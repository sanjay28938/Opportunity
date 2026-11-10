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
        return { label: "Interactive Code Playground", color: "bg-cyan-950 text-cyan-300 border-cyan-800" };
      case "api_simulator":
        return { label: "Mock REST API Simulator", color: "bg-purple-950 text-purple-300 border-purple-800" };
      case "calculation":
        return { label: "Live Formula Derivation", color: "bg-emerald-950 text-emerald-300 border-emerald-800" };
      default:
        return { label: "Interactive Example", color: "bg-slate-800 text-slate-300 border-slate-700" };
    }
  };

  const badge = getKindBadge();

  return (
    <div className="space-y-3 bg-slate-900/60 border border-slate-800 rounded-2xl p-5 shadow-lg">
      <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-800 pb-3">
        <div>
          <span className={`text-[10px] uppercase tracking-wider font-semibold px-2.5 py-0.5 rounded-full border ${badge.color}`}>
            {badge.label}
          </span>
          <h4 className="text-base font-bold text-white mt-1.5">
            {block.title || "Working Example"}
          </h4>
          {block.description && (
            <p className="text-xs text-slate-400 mt-0.5">{block.description}</p>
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
