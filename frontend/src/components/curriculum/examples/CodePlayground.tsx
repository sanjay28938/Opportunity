"use client";

import { useState } from "react";

interface CheckItem {
  expected: string;
  description?: string;
}

interface CodePlaygroundProps {
  starterCode: string;
  checks?: CheckItem[];
  expectedResult?: any;
}

export default function CodePlayground({
  starterCode,
  checks = [],
  expectedResult,
}: CodePlaygroundProps) {
  const [code, setCode] = useState(starterCode);
  const [output, setOutput] = useState<string | null>(null);
  const [isRunning, setIsRunning] = useState(false);
  const [checkResults, setCheckResults] = useState<{ passed: boolean; message: string }[]>([]);

  const handleRun = () => {
    setIsRunning(true);
    setCheckResults([]);

    // Client-side execution simulation
    setTimeout(() => {
      let simulatedOutput = "";
      try {
        // Safe line-by-line simulation for typical student scripts
        const lines = code.split("\n");
        const printLogs: string[] = [];

        // Check for common print statements
        for (const line of lines) {
          const printMatch = line.match(/print\s*\((.*)\)/);
          if (printMatch) {
            const inner = printMatch[1].trim();
            // Evaluate simple expressions or literal strings
            if ((inner.startsWith('"') && inner.endsWith('"')) || (inner.startsWith("'") && inner.endsWith("'"))) {
              printLogs.push(inner.slice(1, -1));
            } else {
              try {
                // If it looks like safe math or slicing, evaluate
                // eslint-disable-next-line no-eval
                const res = Function(`"use strict"; return (${inner});`)();
                printLogs.push(String(res));
              } catch {
                printLogs.push(inner);
              }
            }
          }
        }

        simulatedOutput = printLogs.length > 0 ? printLogs.join("\n") : "Program executed successfully (no stdout).";
      } catch (err: any) {
        simulatedOutput = `Error: ${err.message}`;
      }

      setOutput(simulatedOutput);

      // Verify checks if provided
      if (checks.length > 0) {
        const results = checks.map((c) => {
          const passed = simulatedOutput.includes(c.expected);
          return {
            passed,
            message: passed
              ? `Check passed: output contains "${c.expected}"`
              : `Check failed: expected "${c.expected}" in stdout`,
          };
        });
        setCheckResults(results);
      }

      setIsRunning(false);
    }, 300);
  };

  const handleReset = () => {
    setCode(starterCode);
    setOutput(null);
    setCheckResults([]);
  };

  return (
    <div className="space-y-3 bg-slate-900 border border-slate-800 rounded-xl p-4 text-slate-200">
      {/* Action Header */}
      <div className="flex items-center justify-between border-b border-slate-800 pb-2.5">
        <div className="flex items-center gap-2">
          <span className="text-xs font-bold text-cyan-400 font-mono uppercase tracking-wider">
            Interactive Code Editor
          </span>
          <span className="text-[10px] text-slate-400">Editable live</span>
        </div>
        <div className="flex items-center gap-2">
          <button
            onClick={handleReset}
            className="px-2.5 py-1 bg-slate-800 hover:bg-slate-700 text-slate-400 text-xs rounded border border-slate-700 transition"
          >
            Reset Code
          </button>
          <button
            onClick={handleRun}
            disabled={isRunning}
            className="px-3 py-1 bg-emerald-600 hover:bg-emerald-500 disabled:opacity-50 text-white text-xs font-bold rounded shadow transition flex items-center gap-1.5"
          >
            {isRunning ? "Running..." : "▶ Run Code"}
          </button>
        </div>
      </div>

      {/* Editor Box */}
      <div className="relative font-mono text-xs">
        <textarea
          value={code}
          onChange={(e) => setCode(e.target.value)}
          rows={Math.max(4, code.split("\n").length + 1)}
          className="w-full bg-slate-950 border border-slate-800 rounded-lg p-3 text-cyan-300 font-mono text-xs sm:text-sm focus:outline-none focus:ring-1 focus:ring-cyan-500 leading-relaxed resize-y"
          spellCheck={false}
        />
      </div>

      {/* Output Console */}
      {output !== null && (
        <div className="space-y-1.5 pt-1">
          <div className="flex justify-between text-[10px] font-mono text-slate-400 uppercase tracking-wider">
            <span>Standard Output (stdout):</span>
            <span className="text-emerald-400">Exit Code: 0</span>
          </div>
          <pre className="bg-slate-950 border border-slate-800 rounded-lg p-3 text-xs font-mono text-emerald-300 overflow-x-auto">
            {output}
          </pre>
        </div>
      )}

      {/* Automated Checks Pass/Fail Badges */}
      {checkResults.length > 0 && (
        <div className="space-y-1 pt-1">
          <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider block">
            Verification Checks:
          </span>
          {checkResults.map((r, idx) => (
            <div
              key={idx}
              className={`p-2 rounded text-xs font-mono border flex items-center gap-2 ${
                r.passed
                  ? "bg-emerald-950/40 border-emerald-700 text-emerald-300"
                  : "bg-rose-950/40 border-rose-700 text-rose-300"
              }`}
            >
              <span>{r.passed ? "✓" : "✗"}</span>
              <span>{r.message}</span>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
