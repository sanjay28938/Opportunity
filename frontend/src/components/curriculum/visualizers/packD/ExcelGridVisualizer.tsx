"use client";

import { useState, useEffect } from "react";

interface ExcelGridVisualizerProps {
  params?: Record<string, any>;
  activeStep?: number;
  reducedMotion?: boolean;
  onParamChange?: (k: string, v: any) => void;
}

export default function ExcelGridVisualizer({
  params = {},
  activeStep = 0,
  reducedMotion = false,
}: ExcelGridVisualizerProps) {
  const initialFormula = params.formulaType || "vlookup";
  const [selectedFormula, setSelectedFormula] = useState<"vlookup" | "sumifs" | "if_logic" | "xlookup">(initialFormula);
  const [highlightedCells, setHighlightedCells] = useState<string[]>([]);
  const [targetCell, setTargetCell] = useState<string>("D2");
  const [formulaString, setFormulaString] = useState<string>('=VLOOKUP("P102", A2:C5, 3, FALSE)');
  const [evaluatedResult, setEvaluatedResult] = useState<string>("$850.00");
  const [explanation, setExplanation] = useState<string>("Scans Column A for 'P102', moves 3 columns right, returns $850.00.");

  const gridData = [
    { row: 1, A: "Product_ID", B: "Category", C: "Revenue", D: "Target_Formula", E: "Status" },
    { row: 2, A: "P101", B: "Electronics", C: "$1,200", D: "$850.00", E: "High Tier" },
    { row: 3, A: "P102", B: "Furniture", C: "$850", D: "-", E: "Standard" },
    { row: 4, A: "P103", B: "Electronics", C: "$450", D: "-", E: "Standard" },
    { row: 5, A: "P104", B: "Appliances", C: "$2,100", D: "-", E: "High Tier" },
  ];

  useEffect(() => {
    if (params.formulaType) {
      applyFormula(params.formulaType);
      return;
    }
    const step = (activeStep || 0) % 4;
    if (step === 0) applyFormula("vlookup");
    else if (step === 1) applyFormula("xlookup");
    else if (step === 2) applyFormula("sumifs");
    else if (step === 3) applyFormula("if_logic");
  }, [activeStep, params.formulaType]);

  const applyFormula = (type: "vlookup" | "xlookup" | "sumifs" | "if_logic") => {
    setSelectedFormula(type);
    if (type === "vlookup") {
      setHighlightedCells(["A3", "B3", "C3"]);
      setTargetCell("D2");
      setFormulaString('=VLOOKUP("P102", A2:C5, 3, FALSE)');
      setEvaluatedResult("$850.00");
      setExplanation("Lookup 'P102' in A2:C5: Matches Row 3, extracts Column 3 (Revenue) = $850.00.");
    } else if (type === "xlookup") {
      setHighlightedCells(["A3", "C3"]);
      setTargetCell("D2");
      setFormulaString('=XLOOKUP("P102", A2:A5, C2:C5, "Not Found")');
      setEvaluatedResult("$850.00");
      setExplanation("Modern XLOOKUP: Looks in A2:A5, returns directly from C2:C5 without index offsets.");
    } else if (type === "sumifs") {
      setHighlightedCells(["C2", "B2", "C4", "B4"]);
      setTargetCell("D2");
      setFormulaString('=SUMIFS(C2:C5, B2:B5, "Electronics")');
      setEvaluatedResult("$1,650.00");
      setExplanation("SUMIFS adds values in C where Category is 'Electronics': $1,200 + $450 = $1,650.00.");
    } else if (type === "if_logic") {
      setHighlightedCells(["C2", "E2"]);
      setTargetCell("E2");
      setFormulaString('=IF(C2>=1000, "High Tier", "Standard")');
      setEvaluatedResult("High Tier");
      setExplanation("Logical IF: Revenue $1,200 >= $1,000 evaluates TRUE, returns 'High Tier'.");
    }
  };

  return (
    <div className="space-y-4 text-slate-800 select-none">
      {/* Top Controls */}
      <div className="flex flex-wrap items-center justify-between gap-3 bg-white p-3 rounded-xl border border-slate-200">
        <div className="flex items-center gap-2">
          <span className="text-xs text-emerald-700 font-bold uppercase tracking-wider">
            📊 Excel &amp; Spreadsheet Formula Matrix
          </span>
          <span className="text-[10px] bg-emerald-100 text-emerald-700 px-2 py-0.5 rounded-full border border-emerald-500/30 font-mono">
            Dynamic Cell Graph
          </span>
        </div>

        <div className="flex flex-wrap items-center gap-1.5">
          <button
            onClick={() => applyFormula("vlookup")}
            className={`px-2.5 py-1 rounded text-xs font-mono font-bold transition ${
              selectedFormula === "vlookup" ? "bg-emerald-600 text-white" : "bg-slate-100 text-slate-700 hover:text-slate-900"
            }`}
          >
            VLOOKUP()
          </button>
          <button
            onClick={() => applyFormula("xlookup")}
            className={`px-2.5 py-1 rounded text-xs font-mono font-bold transition ${
              selectedFormula === "xlookup" ? "bg-emerald-600 text-white" : "bg-slate-100 text-slate-700 hover:text-slate-900"
            }`}
          >
            XLOOKUP()
          </button>
          <button
            onClick={() => applyFormula("sumifs")}
            className={`px-2.5 py-1 rounded text-xs font-mono font-bold transition ${
              selectedFormula === "sumifs" ? "bg-emerald-600 text-white" : "bg-slate-100 text-slate-700 hover:text-slate-900"
            }`}
          >
            SUMIFS()
          </button>
          <button
            onClick={() => applyFormula("if_logic")}
            className={`px-2.5 py-1 rounded text-xs font-mono font-bold transition ${
              selectedFormula === "if_logic" ? "bg-emerald-600 text-white" : "bg-slate-100 text-slate-700 hover:text-slate-900"
            }`}
          >
            IF()
          </button>
        </div>
      </div>

      {/* Formula Bar */}
      <div className="flex items-center gap-2 bg-slate-50 p-2.5 rounded-lg border border-slate-200 font-mono text-xs">
        <div className="bg-slate-100 text-slate-700 px-2 py-1 rounded font-bold">{targetCell}</div>
        <div className="text-slate-500 font-bold">fx</div>
        <div className="flex-1 text-emerald-700 font-semibold truncate">{formulaString}</div>
        <div className="text-slate-600">Result: <span className="text-emerald-700 font-bold">{evaluatedResult}</span></div>
      </div>

      {/* Spreadsheet Grid */}
      <div className="overflow-x-auto rounded-xl border border-slate-200 bg-slate-50 shadow-inner">
        <table className="w-full text-left font-mono text-xs border-collapse">
          <thead>
            <tr className="bg-white text-slate-600 border-b border-slate-200">
              <th className="py-2 px-3 w-10 text-center border-r border-slate-200 font-normal">#</th>
              <th className="py-2 px-4 border-r border-slate-200">A</th>
              <th className="py-2 px-4 border-r border-slate-200">B</th>
              <th className="py-2 px-4 border-r border-slate-200">C</th>
              <th className="py-2 px-4 border-r border-slate-200">D</th>
              <th className="py-2 px-4">E</th>
            </tr>
          </thead>
          <tbody>
            {gridData.map((row, idx) => {
              const isHeader = idx === 0;
              return (
                <tr
                  key={row.row}
                  className={`border-b border-slate-200 transition-colors ${
                    isHeader ? "bg-white text-slate-700 font-semibold" : "hover:bg-white text-slate-800"
                  }`}
                >
                  <td className="py-2.5 px-3 text-center border-r border-slate-200 text-slate-500 bg-white">
                    {row.row}
                  </td>
                  {["A", "B", "C", "D", "E"].map((col) => {
                    const cellKey = `${col}${row.row}`;
                    const isHighlighted = highlightedCells.includes(cellKey);
                    const isTarget = targetCell === cellKey;
                    const val = (row as any)[col];

                    let cellStyle = "border-r border-slate-200 py-2.5 px-4 transition-all ";
                    if (isTarget) {
                      cellStyle += "bg-emerald-100 text-emerald-800 font-bold ring-2 ring-emerald-400/80";
                    } else if (isHighlighted) {
                      cellStyle += "bg-amber-100 text-amber-800 font-semibold ring-1 ring-amber-400/60";
                    } else if (isHeader) {
                      cellStyle += "text-slate-600";
                    }

                    return (
                      <td key={col} className={cellStyle}>
                        {val}
                      </td>
                    );
                  })}
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>

      {/* Explanation Banner */}
      <div className="bg-white border border-slate-200 p-3 rounded-xl flex items-center justify-between text-xs">
        <div className="flex items-center gap-2">
          <span className="text-amber-700 font-bold">💡 Precedent Flow:</span>
          <span className="text-slate-700">{explanation}</span>
        </div>
        <div className="text-[10px] text-slate-500 font-mono hidden sm:block">
          Grid: 5 Rows × 5 Columns
        </div>
      </div>
    </div>
  );
}
