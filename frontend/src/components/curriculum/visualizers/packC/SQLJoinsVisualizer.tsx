"use client";

import React from "react";

type JoinType = "INNER" | "LEFT" | "RIGHT" | "FULL";

interface SQLJoinsVisualizerProps {
  params?: Record<string, any>;
  activeStep?: number;
  reducedMotion?: boolean;
  onParamChange?: (k: string, v: any) => void;
}

const JOIN_TYPES: JoinType[] = ["INNER", "LEFT", "RIGHT", "FULL"];

export default function SQLJoinsVisualizer({
  params = {},
  activeStep = 0,
  reducedMotion = false,
  onParamChange,
}: SQLJoinsVisualizerProps) {
  const stepIndex = Math.abs(activeStep ?? 0) % JOIN_TYPES.length;
  const joinType: JoinType = params.join_type && JOIN_TYPES.includes(params.join_type)
    ? params.join_type
    : JOIN_TYPES[stepIndex];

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
    <div className="space-y-4 text-slate-800">
      {/* Join Type Selector Bar */}
      <div className="flex flex-wrap items-center justify-between gap-3 bg-white p-3 rounded-xl border border-slate-200">
        <div className="flex flex-wrap items-center gap-2">
          <span className="text-xs text-slate-600 font-semibold uppercase tracking-wider">Join Type:</span>
          {JOIN_TYPES.map((t, idx) => (
            <button
              key={t}
              onClick={() => onParamChange?.("activeStep", idx)}
              className={`px-3 py-1 text-xs rounded-lg font-mono font-bold transition ${
                joinType === t
                  ? "bg-cyan-600 text-white shadow-md shadow-xs"
                  : "bg-slate-100 text-slate-600 hover:text-slate-900"
              }`}
            >
              {t} JOIN
            </button>
          ))}
        </div>

        <span className="text-xs font-mono text-cyan-700">
          Result: {joinedRows.length} rows returned
        </span>
      </div>

      {/* Side-by-Side Source Tables & Venn Visualization */}
      <div className="grid grid-cols-1 md:grid-cols-12 gap-4">
        {/* Table A (Employees) - 4 cols */}
        <div className="md:col-span-4 bg-white border border-slate-200 rounded-xl p-3 space-y-2">
          <div className="flex justify-between items-center border-b border-slate-200 pb-1 text-xs">
            <span className="font-bold text-cyan-700 font-mono">Table A: employees</span>
            <span className="text-slate-500 text-[10px]">4 rows</span>
          </div>
          <table className="w-full text-xs font-mono text-left">
            <thead>
              <tr className="text-slate-500 border-b border-slate-200 text-[10px]">
                <th className="py-1">id</th>
                <th>name</th>
                <th>dept_id</th>
              </tr>
            </thead>
            <tbody>
              {employees.map((e) => (
                <tr key={e.emp_id} className="border-b border-slate-200 text-slate-700">
                  <td className="py-1 text-slate-600">{e.emp_id}</td>
                  <td className="text-slate-900">{e.name}</td>
                  <td className="text-cyan-700">{e.dept_id !== null ? e.dept_id : "NULL"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        {/* Interactive Venn Diagram - 4 cols */}
        <div className="md:col-span-4 bg-white border border-slate-200 rounded-xl p-3 flex flex-col items-center justify-center">
          <div className="text-[10px] text-slate-600 font-mono uppercase tracking-wider mb-2">
            Venn Intersection Model
          </div>
          <svg viewBox="0 0 200 110" className="w-48 h-28">
            {/* Left Circle (A) */}
            <circle
              cx="75"
              cy="55"
              r="45"
              fill={joinType === "LEFT" || joinType === "FULL" ? "#0284c7" : "#f1f5f9"}
              fillOpacity={joinType === "LEFT" || joinType === "FULL" ? "0.8" : "0.9"}
              stroke="#0284c7"
              strokeWidth="2"
            />
            {/* Right Circle (B) */}
            <circle
              cx="125"
              cy="55"
              r="45"
              fill={joinType === "RIGHT" || joinType === "FULL" ? "#8b5cf6" : "#f1f5f9"}
              fillOpacity={joinType === "RIGHT" || joinType === "FULL" ? "0.8" : "0.9"}
              stroke="#8b5cf6"
              strokeWidth="2"
            />
            {/* Overlap highlight for INNER */}
            {(joinType === "INNER" || joinType === "LEFT" || joinType === "RIGHT" || joinType === "FULL") && (
              <path
                d="M 100,19 A 45,45 0 0,1 100,91 A 45,45 0 0,1 100,19"
                fill="#10b981"
                fillOpacity="0.85"
              />
            )}
            <text
              x="50"
              y="58"
              fill={joinType === "LEFT" || joinType === "FULL" ? "#ffffff" : "#475569"}
              fontSize="10"
              fontWeight="bold"
            >
              A
            </text>
            <text x="96" y="58" fill="#ffffff" fontSize="9" fontWeight="bold">
              ∩
            </text>
            <text
              x="142"
              y="58"
              fill={joinType === "RIGHT" || joinType === "FULL" ? "#ffffff" : "#475569"}
              fontSize="10"
              fontWeight="bold"
            >
              B
            </text>
          </svg>
          <div className="text-[10px] font-mono text-emerald-700 mt-1 font-semibold">
            {joinType} JOIN active
          </div>
        </div>

        {/* Table B (Departments) - 4 cols */}
        <div className="md:col-span-4 bg-white border border-slate-200 rounded-xl p-3 space-y-2">
          <div className="flex justify-between items-center border-b border-slate-200 pb-1 text-xs">
            <span className="font-bold text-purple-700 font-mono">Table B: departments</span>
            <span className="text-slate-500 text-[10px]">3 rows</span>
          </div>
          <table className="w-full text-xs font-mono text-left">
            <thead>
              <tr className="text-slate-500 border-b border-slate-200 text-[10px]">
                <th className="py-1">dept_id</th>
                <th>dept_name</th>
              </tr>
            </thead>
            <tbody>
              {departments.map((d) => (
                <tr key={d.dept_id} className="border-b border-slate-200 text-slate-700">
                  <td className="py-1 text-cyan-700">{d.dept_id}</td>
                  <td className="text-slate-900">{d.dept_name}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* SQL Query & Combined Result Table */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {/* SQL Code Box */}
        <div className="bg-slate-50 border border-slate-200 rounded-xl p-3.5 font-mono text-xs text-cyan-700">
          <span className="text-[10px] text-slate-500 uppercase tracking-wider block mb-1 font-bold">
            Generated SQL Query:
          </span>
          <pre>{getQueryPreview()}</pre>
        </div>

        {/* Joined Results Table */}
        <div className="bg-white border border-slate-200 rounded-xl p-3.5 space-y-2 overflow-x-auto">
          <span className="text-xs font-bold text-emerald-700 uppercase tracking-wider block border-b border-slate-200 pb-1">
            Joined Result Set
          </span>
          <table className="w-full text-xs font-mono text-left">
            <thead>
              <tr className="text-slate-500 border-b border-slate-200 text-[10px]">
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
                  className={`border-b border-slate-200 ${
                    r.matchType === "both"
                      ? "text-emerald-700 bg-emerald-50"
                      : "text-amber-700 bg-amber-50"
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
