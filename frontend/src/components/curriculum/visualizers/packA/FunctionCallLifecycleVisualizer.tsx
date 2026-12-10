"use client";

import { useState } from "react";

interface FunctionCallLifecycleVisualizerProps {
  params?: Record<string, any>;
  activeStep?: number;
  reducedMotion?: boolean;
  onParamChange?: (k: string, v: any) => void;
}

export default function FunctionCallLifecycleVisualizer({
  params = {},
  activeStep = 0,
  reducedMotion = false,
  onParamChange,
}: FunctionCallLifecycleVisualizerProps) {
  const [passMode, setPassMode] = useState<"value" | "reference">(
    params.pass_by === "value" ? "value" : "reference"
  );

  // Single Source of Truth: derive step directly from activeStep prop (1 to 4)
  const currentStep = Math.min(Math.max((activeStep ?? 0) + 1, 1), 4);

  // Derive callerVal and calleeParam directly from passMode and currentStep
  const isValue = passMode === "value";
  const initialCaller = isValue ? 10 : [10, 20];
  const mutatedList = [10, 20, 99];

  let callerVal: any = initialCaller;
  let calleeParam: any = null;

  if (currentStep === 1) {
    callerVal = initialCaller;
    calleeParam = null;
  } else if (currentStep === 2) {
    callerVal = initialCaller;
    calleeParam = isValue ? 10 : [10, 20];
  } else if (currentStep === 3) {
    calleeParam = isValue ? 999 : mutatedList;
    callerVal = isValue ? 10 : mutatedList;
  } else if (currentStep === 4) {
    calleeParam = null;
    callerVal = isValue ? 10 : mutatedList;
  }

  const handleModeSwitch = (mode: "value" | "reference") => {
    setPassMode(mode);
    onParamChange?.("activeStep", 0);
  };

  const handleStepForward = () => {
    if (currentStep < 4) {
      onParamChange?.("activeStep", currentStep);
    }
  };

  const handleReset = () => {
    onParamChange?.("activeStep", 0);
  };

  return (
    <div className="w-full bg-slate-50 text-slate-900 rounded-2xl p-5 border border-slate-200 space-y-5 select-none">
      {/* Top Banner */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 text-xs bg-white p-3 rounded-xl border border-slate-200">
        <div className="flex items-center gap-2">
          <span className="w-2 h-2 rounded-full bg-purple-400" />
          <span className="font-mono text-purple-700 font-bold">LIFECYCLE:</span>
          <span className="text-slate-700">
            {passMode === "value"
              ? "Pass-by-Value (Immutable): Local modification does NOT affect caller"
              : "Pass-by-Object-Sharing (Mutable): In-place mutation updates caller object"}
          </span>
        </div>
        <div className="flex items-center gap-1.5 bg-slate-50 p-1 rounded-lg border border-slate-200 text-[11px]">
          <button
            onClick={() => handleModeSwitch("reference")}
            className={`px-2.5 py-1 rounded font-bold transition ${
              passMode === "reference" ? "bg-purple-600 text-white" : "text-slate-600 hover:text-slate-900"
            }`}
          >
            Object Reference (List)
          </button>
          <button
            onClick={() => handleModeSwitch("value")}
            className={`px-2.5 py-1 rounded font-bold transition ${
              passMode === "value" ? "bg-purple-600 text-white" : "text-slate-600 hover:text-slate-900"
            }`}
          >
            Value (Int/Str)
          </button>
        </div>
      </div>

      {/* Main Two-Scope Diagram */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
        {/* Caller Scope */}
        <div className="bg-white border border-slate-200 rounded-xl p-4 space-y-3">
          <div className="flex items-center justify-between border-b border-slate-200 pb-2">
            <h4 className="text-xs font-black uppercase tracking-wider text-indigo-700">
              Caller Frame (main)
            </h4>
            <span className="text-[10px] text-slate-500 font-mono">Caller Scope</span>
          </div>

          <div className="p-3 bg-slate-50 border border-slate-200 rounded-lg space-y-2 text-xs">
            <div className="flex items-center justify-between font-mono">
              <span className="text-slate-600">Variable:</span>
              <span className="font-bold text-slate-900">data</span>
            </div>
            <div className="flex items-center justify-between font-mono">
              <span className="text-slate-600">Value:</span>
              <span className="font-bold text-emerald-700">
                {JSON.stringify(callerVal)}
              </span>
            </div>
            <div className="flex items-center justify-between font-mono text-[11px]">
              <span className="text-slate-600">Memory Address:</span>
              <span className="text-indigo-700">0x7FFF00</span>
            </div>
          </div>

          {currentStep === 4 && (
            <div className="p-2.5 rounded-lg text-[11px] bg-slate-50 border border-slate-200 text-slate-700">
              {passMode === "value" ? (
                <span className="text-emerald-700">
                  ✓ Unchanged! In pass-by-value, caller variable &apos;data&apos; retains its original value.
                </span>
              ) : (
                <span className="text-amber-700">
                  ⚠️ Mutated! In pass-by-reference, caller variable &apos;data&apos; reflects the callee&apos;s mutation.
                </span>
              )}
            </div>
          )}
        </div>

        {/* Callee Scope */}
        <div className="bg-white border border-slate-200 rounded-xl p-4 space-y-3">
          <div className="flex items-center justify-between border-b border-slate-200 pb-2">
            <h4 className="text-xs font-black uppercase tracking-wider text-purple-700">
              Callee Frame (modify_data)
            </h4>
            <span className="text-[10px] text-slate-500 font-mono">
              {currentStep > 1 && currentStep < 4 ? "Active Execution" : "Inactive"}
            </span>
          </div>

          {currentStep === 1 ? (
            <div className="p-6 text-center text-xs text-slate-500 italic bg-slate-50 rounded-lg border border-dashed border-slate-200">
              Function has not yet been called. Click &quot;Call Function&quot; to push callee frame.
            </div>
          ) : (
            <div className="p-3 bg-slate-50 border border-purple-200 rounded-lg space-y-2 text-xs">
              <div className="flex items-center justify-between font-mono">
                <span className="text-slate-600">Parameter:</span>
                <span className="font-bold text-slate-900">param</span>
              </div>
              <div className="flex items-center justify-between font-mono">
                <span className="text-slate-600">Bound Value:</span>
                <span className="font-bold text-amber-700">
                  {JSON.stringify(calleeParam)}
                </span>
              </div>
              <div className="flex items-center justify-between font-mono text-[11px]">
                <span className="text-slate-600">Target Address:</span>
                <span className="text-purple-700">
                  {passMode === "reference" ? "0x7FFF00 (Shared)" : "0x9AAA40 (Independent)"}
                </span>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Controls Bar */}
      <div className="pt-2 border-t border-slate-200 flex flex-wrap items-center justify-between gap-3 text-xs">
        <div className="flex items-center gap-2">
          {currentStep === 1 && (
            <button
              onClick={handleStepForward}
              className="px-4 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white font-bold transition"
            >
              1. Call modify_data(data) &rarr;
            </button>
          )}
          {currentStep === 2 && (
            <button
              onClick={handleStepForward}
              className="px-4 py-2 rounded-lg bg-amber-600 hover:bg-amber-500 text-white font-bold transition"
            >
              2. Mutate / Reassign inside modify_data &rarr;
            </button>
          )}
          {currentStep === 3 && (
            <button
              onClick={handleStepForward}
              className="px-4 py-2 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-white font-bold transition"
            >
              3. Return to Caller &rarr;
            </button>
          )}
          {currentStep === 4 && (
            <button
              onClick={handleReset}
              className="px-4 py-2 rounded-lg bg-slate-100 hover:bg-slate-200 text-slate-900 font-semibold border border-slate-300 transition"
            >
              Reset Simulation
            </button>
          )}
        </div>

        <span className="text-[11px] text-slate-600 font-mono">
          Step {currentStep} of 4
        </span>
      </div>
    </div>
  );
}
