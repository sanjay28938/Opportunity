"use client";

import { useState } from "react";

type JoinType = "INNER" | "LEFT" | "RIGHT" | "FULL";

interface SQLJoinsVisualizerProps {
  params?: Record<string, any>;
  activeStep?: number;
  reducedMotion?: boolean;
  onParamChange?: (k: string, v: any) => void;
}

export default function SQLJoinsVisualizer({
  params = {},
  activeStep = 0,
  reducedMotion = false,
}: SQLJoinsVisualizerProps) {
  const [joinType, setJoinType] = useState<JoinType>(params.join_type || "INNER");

  // Table A: Employees
  const employees = [
    { emp_id: 1, name: "Alice", dept_id: 10 },
    { emp_id: 2, name: "Bob", dept_id: 20 },
    { emp_id: 3, name: "Charlie", dept_id: 30 }, // Unmatched dept
    { emp_id: 4, name: "David", dept_id: null }, // NULL dept
  ];

  // Table B: Departments
  const departments = [
    { dept_id: 10, dept_name: "Engineering" },
    { dept_id: 20, dept_name: "Design" },
    { dept_id: 40, dept_name: "Marketing" }, // Unmatched in employees
  ];

  // Compute Joined Result Rows based on JoinType
  const computeJoinedRows = () => {
    switch (joinType) {
      case "INNER":
        return [
          { emp_id: 1, name: "Alice", dept_id: 10, dept_name: "Engineering", matchType: "both" },
          { emp_id: 2, name: "Bob", dept_id: 20, dept_name: "Design", matchType: "both" },
        ];
      case "LEFT":
        return [
          { emp_id: 1, name: "Alice", dept_id: 10, dept_name: "Engineering", matchType: "both" },
          { emp_id: 2, name: "Bob", dept_id: 20, dept_name: "Design", matchType: "both" },
          { emp_id: 3, name: "Charlie", dept_id: 30, dept_name: "NULL", matchType: "left_only" },
          { emp_id: 4, name: "David", dept_id: null, dept_name: "NULL", matchType: "left_only" },
        ];
      case "RIGHT":
        return [
          { emp_id: 1, name: "Alice", dept_id: 10, dept_name: "Engineering", matchType: "both" },
          { emp_id: 2, name: "Bob", dept_id: 20, dept_name: "Design", matchType: "both" },
          { emp_id: "NULL", name: "NULL", dept_id: 40, dept_name: "Marketing", matchType: "right_only" },
        ];
      case "FULL":
        return [
          { emp_id: 1, name: "Alice", dept_id: 10, dept_name: "Engineering", matchType: "both" },
          { emp_id: 2, name: "Bob", dept_id: 20, dept_name: "Design", matchType: "both" },
          { emp_id: 3, name: "Charlie", dept_id: 30, dept_name: "NULL", matchType: "left_only" },
          { emp_id: 4, name: "David", dept_id: null, dept_name: "NULL", matchType: "left_only" },
          { emp_id: "NULL", name: "NULL", dept_id: 40, dept_name: "Marketing", matchType: "right_only" },
        ];
    }
  };

  const joinedRows = computeJoinedRows();

  const getQueryPreview = () => {
    const joinClause =
      joinType === "INNER"
        ? "INNER JOIN"
        : joinType === "LEFT"
        ? "LEFT OUTER JOIN"
        : joinType === "RIGHT"
        ? "RIGHT OUTER JOIN"
        : "FULL OUTER JOIN";

    return `SELECT e.emp_id, e.name, d.dept_name\nFROM employees e\n${joinClause} departments d\n  ON e.dept_id = d.dept_id;`;
  };

  return (
    <div className="space-y-4 text-slate-200">
      {/* Join Type Selector Bar */}
      <div className="flex flex-wrap items-center justify-between gap-3 bg-slate-900/80 p-3 rounded-xl border border-slate-800">
        <div className="flex flex-wrap items-center gap-2">
          <span className="text-xs text-slate-400 font-semibold uppercase tracking-wider">Join Type:</span>
          {(["INNER", "LEFT", "RIGHT", "FULL"] as const).map((t) => (
            <button
              key={t}
              onClick={() => setJoinType(t)}
              className={`px-3 py-1 text-xs rounded-lg font-mono font-bold transition ${
                joinType === t
                  ? "bg-cyan-600 text-white shadow-md shadow-cyan-900/50"
                  : "bg-slate-800 text-slate-400 hover:text-white"
              }`}
            >
              {t} JOIN
            </button>
          ))}
        </div>

        <span className="text-xs font-mono text-cyan-400">
          Result: {joinedRows.length} rows returned
        </span>
      </div>

      {/* Side-by-Side Source Tables & Venn Visualization */}
      <div className="grid grid-cols-1 md:grid-cols-12 gap-4">
        {/* Table A (Employees) - 4 cols */}
        <div className="md:col-span-4 bg-slate-900 border border-slate-800 rounded-xl p-3 space-y-2">
          <div className="flex justify-between items-center border-b border-slate-800 pb-1 text-xs">
            <span className="font-bold text-cyan-400 font-mono">Table A: employees</span>
            <span className="text-slate-500 text-[10px]">4 rows</span>
          </div>
          <table className="w-full text-xs font-mono text-left">
            <thead>
              <tr className="text-slate-500 border-b border-slate-800 text-[10px]">
                <th className="py-1">id</th>
                <th>name</th>
                <th>dept_id</th>
              </tr>
            </thead>
            <tbody>
              {employees.map((e) => (
                <tr key={e.emp_id} className="border-b border-slate-800/60 text-slate-300">
                  <td className="py-1 text-slate-400">{e.emp_id}</td>
                  <td className="text-white">{e.name}</td>
                  <td className="text-cyan-300">{e.dept_id !== null ? e.dept_id : "NULL"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        {/* Interactive Venn Diagram - 4 cols */}
        <div className="md:col-span-4 bg-slate-900 border border-slate-800 rounded-xl p-3 flex flex-col items-center justify-center">
          <div className="text-[10px] text-slate-400 font-mono uppercase tracking-wider mb-2">
            Venn Intersection Model
          </div>
          <svg viewBox="0 0 200 110" className="w-48 h-28">
            {/* Left Circle (A) */}
            <circle
              cx="75"
              cy="55"
              r="45"
              fill={joinType === "LEFT" || joinType === "FULL" ? "#0284c7" : "#1e293b"}
              fillOpacity={joinType === "LEFT" || joinType === "FULL" ? "0.6" : "0.3"}
              stroke="#0284c7"
              strokeWidth="2"
            />
            {/* Right Circle (B) */}
            <circle
              cx="125"
              cy="55"
              r="45"
              fill={joinType === "RIGHT" || joinType === "FULL" ? "#8b5cf6" : "#1e293b"}
              fillOpacity={joinType === "RIGHT" || joinType === "FULL" ? "0.6" : "0.3"}
              stroke="#8b5cf6"
              strokeWidth="2"
            />
            {/* Overlap highlight for INNER */}
            {(joinType === "INNER" || joinType === "LEFT" || joinType === "RIGHT" || joinType === "FULL") && (
              <path
                d="M 100,19 A 45,45 0 0,1 100,91 A 45,45 0 0,1 100,19"
                fill="#10b981"
                fillOpacity="0.7"
              />
            )}
            <text x="50" y="58" fill="#94a3b8" fontSize="10" fontWeight="bold">
              A
            </text>
            <text x="96" y="58" fill="#ffffff" fontSize="9" fontWeight="bold">
              ∩
            </text>
            <text x="142" y="58" fill="#94a3b8" fontSize="10" fontWeight="bold">
              B
            </text>
          </svg>
          <div className="text-[10px] font-mono text-emerald-400 mt-1 font-semibold">
            {joinType} JOIN active
          </div>
        </div>

        {/* Table B (Departments) - 4 cols */}
        <div className="md:col-span-4 bg-slate-900 border border-slate-800 rounded-xl p-3 space-y-2">
          <div className="flex justify-between items-center border-b border-slate-800 pb-1 text-xs">
            <span className="font-bold text-purple-400 font-mono">Table B: departments</span>
            <span className="text-slate-500 text-[10px]">3 rows</span>
          </div>
          <table className="w-full text-xs font-mono text-left">
            <thead>
              <tr className="text-slate-500 border-b border-slate-800 text-[10px]">
                <th className="py-1">dept_id</th>
                <th>dept_name</th>
              </tr>
            </thead>
            <tbody>
              {departments.map((d) => (
                <tr key={d.dept_id} className="border-b border-slate-800/60 text-slate-300">
                  <td className="py-1 text-cyan-300">{d.dept_id}</td>
                  <td className="text-white">{d.dept_name}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* SQL Query & Combined Result Table */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {/* SQL Code Box */}
        <div className="bg-slate-950 border border-slate-800 rounded-xl p-3.5 font-mono text-xs text-cyan-300">
          <span className="text-[10px] text-slate-500 uppercase tracking-wider block mb-1 font-bold">
            Generated SQL Query:
          </span>
          <pre>{getQueryPreview()}</pre>
        </div>

        {/* Joined Results Table */}
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-3.5 space-y-2 overflow-x-auto">
          <span className="text-xs font-bold text-emerald-400 uppercase tracking-wider block border-b border-slate-800 pb-1">
            Joined Result Set
          </span>
          <table className="w-full text-xs font-mono text-left">
            <thead>
              <tr className="text-slate-500 border-b border-slate-800 text-[10px]">
                <th className="py-1">emp_id</th>
                <th>name</th>
                <th>dept_id</th>
                <th>dept_name</th>
              </tr>
            </thead>
            <tbody>
              {joinedRows.map((r, idx) => (
                <tr
                  key={idx}
                  className={`border-b border-slate-800/60 ${
                    r.matchType === "both"
                      ? "text-emerald-300 bg-emerald-950/20"
                      : "text-amber-300 bg-amber-950/20"
                  }`}
                >
                  <td className="py-1">{String(r.emp_id)}</td>
                  <td>{r.name}</td>
                  <td>{r.dept_id !== null ? String(r.dept_id) : "NULL"}</td>
                  <td>{r.dept_name}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
