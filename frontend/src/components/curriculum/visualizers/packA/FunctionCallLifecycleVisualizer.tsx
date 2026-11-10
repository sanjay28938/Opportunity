"use client";

import { useState } from "react";

interface FunctionCallLifecycleVisualizerProps {
  params?: Record<string, any>;
  activeStep?: number;
  reducedMotion?: boolean;
}

export default function FunctionCallLifecycleVisualizer({
  params = {},
  activeStep = 0,
  reducedMotion = false,
}: FunctionCallLifecycleVisualizerProps) {
  const [passMode, setPassMode] = useState<"value" | "reference">(
    params.pass_by === "value" ? "value" : "reference"
  );
  const [currentStep, setCurrentStep] = useState<number>(1);

  // States
  // In value mode: caller_val is integer 10
  // In reference mode: caller_val is list [10, 20]
  const [callerVal, setCallerVal] = useState<any>(passMode === "value" ? 10 : [10, 20]);
  const [calleeParam, setCalleeParam] = useState<any>(null);

  const handleModeSwitch = (mode: "value" | "reference") => {
    setPassMode(mode);
    setCurrentStep(1);
    setCallerVal(mode === "value" ? 10 : [10, 20]);
    setCalleeParam(null);
  };

  const handleStepForward = () => {
    if (currentStep === 1) {
      // Step 2: Call function and bind parameter in callee scope
      setCalleeParam(passMode === "value" ? 10 : [10, 20]);
      setCurrentStep(2);
    } else if (currentStep === 2) {
      // Step 3: Callee modifies the parameter
      if (passMode === "value") {
        setCalleeParam(999); // reassigns local integer
      } else {
        // Mutates list in-place
        const mutated = [...(calleeParam || [10, 20]), 99];
        setCalleeParam(mutated);
        setCallerVal(mutated); // shared reference mutated!
      }
      setCurrentStep(3);
    } else if (currentStep === 3) {
      // Step 4: Return to caller
      setCurrentStep(4);
    }
  };

  const handleReset = () => {
    setCurrentStep(1);
    setCallerVal(passMode === "value" ? 10 : [10, 20]);
    setCalleeParam(null);
  };

  return (
    <div className="w-full bg-slate-950 text-slate-100 rounded-2xl p-5 border border-slate-800 space-y-5 select-none">
      {/* Top Banner */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 text-xs bg-slate-900/80 p-3 rounded-xl border border-slate-800">
        <div className="flex items-center gap-2">
          <span className="w-2 h-2 rounded-full bg-purple-400" />
          <span className="font-mono text-purple-400 font-bold">LIFECYCLE:</span>
          <span className="text-slate-300">
            {passMode === "value"
              ? "Pass-by-Value (Immutable): Local modification does NOT affect caller"
              : "Pass-by-Object-Sharing (Mutable): In-place mutation updates caller object"}
          </span>
        </div>
        <div className="flex items-center gap-1.5 bg-slate-950 p-1 rounded-lg border border-slate-800 text-[11px]">
          <button
            onClick={() => handleModeSwitch("reference")}
            className={`px-2.5 py-1 rounded font-bold transition ${
              passMode === "reference" ? "bg-purple-600 text-white" : "text-slate-400 hover:text-white"
            }`}
          >
            Object Reference (List)
          </button>
          <button
            onClick={() => handleModeSwitch("value")}
            className={`px-2.5 py-1 rounded font-bold transition ${
              passMode === "value" ? "bg-purple-600 text-white" : "text-slate-400 hover:text-white"
            }`}
          >
            Value (Int/Str)
          </button>
        </div>
      </div>

      {/* Main Two-Scope Diagram */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
        {/* Caller Scope */}
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-4 space-y-3">
          <div className="flex items-center justify-between border-b border-slate-800 pb-2">
            <h4 className="text-xs font-black uppercase tracking-wider text-indigo-400">
              Caller Frame (main)
            </h4>
            <span className="text-[10px] text-slate-500 font-mono">Caller Scope</span>
          </div>

          <div className="p-3 bg-slate-950 border border-slate-800 rounded-lg space-y-2 text-xs">
            <div className="flex items-center justify-between font-mono">
              <span className="text-slate-400">Variable:</span>
              <span className="font-bold text-white">data</span>
            </div>
            <div className="flex items-center justify-between font-mono">
              <span className="text-slate-400">Value:</span>
              <span className="font-bold text-emerald-400">
                {JSON.stringify(callerVal)}
              </span>
            </div>
            <div className="flex items-center justify-between font-mono text-[11px]">
              <span className="text-slate-400">Memory Address:</span>
              <span className="text-indigo-300">0x7FFF00</span>
            </div>
          </div>

          {currentStep === 4 && (
            <div className="p-2.5 rounded-lg text-[11px] bg-slate-950 border border-slate-800 text-slate-300">
              {passMode === "value" ? (
                <span className="text-emerald-400">
                  ✓ Unchanged! In pass-by-value, caller variable &apos;data&apos; retains its original value.
                </span>
              ) : (
                <span className="text-amber-400">
                  ⚠️ Mutated! In pass-by-reference, caller variable &apos;data&apos; reflects the callee&apos;s mutation.
                </span>
              )}
            </div>
          )}
        </div>

        {/* Callee Scope */}
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-4 space-y-3">
          <div className="flex items-center justify-between border-b border-slate-800 pb-2">
            <h4 className="text-xs font-black uppercase tracking-wider text-purple-400">
              Callee Frame (modify_data)
            </h4>
            <span className="text-[10px] text-slate-500 font-mono">
              {currentStep > 1 && currentStep < 4 ? "Active Execution" : "Inactive"}
            </span>
          </div>

          {currentStep === 1 ? (
            <div className="p-6 text-center text-xs text-slate-500 italic bg-slate-950/50 rounded-lg border border-dashed border-slate-800">
              Function has not yet been called. Click &quot;Call Function&quot; to push callee frame.
            </div>
          ) : (
            <div className="p-3 bg-slate-950 border border-purple-900/50 rounded-lg space-y-2 text-xs">
              <div className="flex items-center justify-between font-mono">
                <span className="text-slate-400">Parameter:</span>
                <span className="font-bold text-white">param</span>
              </div>
              <div className="flex items-center justify-between font-mono">
                <span className="text-slate-400">Bound Value:</span>
                <span className="font-bold text-amber-300">
                  {JSON.stringify(calleeParam)}
                </span>
              </div>
              <div className="flex items-center justify-between font-mono text-[11px]">
                <span className="text-slate-400">Target Address:</span>
                <span className="text-purple-300">
                  {passMode === "reference" ? "0x7FFF00 (Shared)" : "0x9AAA40 (Independent)"}
                </span>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Controls Bar */}
      <div className="pt-2 border-t border-slate-800/80 flex flex-wrap items-center justify-between gap-3 text-xs">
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
              className="px-4 py-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-white font-semibold border border-slate-700 transition"
            >
              Reset Simulation
            </button>
          )}
        </div>

        <span className="text-[11px] text-slate-400 font-mono">
          Step {currentStep} of 4
        </span>
      </div>
    </div>
  );
}
