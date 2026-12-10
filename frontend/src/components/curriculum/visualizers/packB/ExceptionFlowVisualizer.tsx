"use client";

import { useState } from "react";
import { ChevronLeft, ChevronRight } from "lucide-react";

type ExceptionChoice = "none" | "arithmetic" | "null_pointer" | "uncaught";

interface StepInfo {
  lineNum: number;
  label: string;
  scope: "try" | "catch_arith" | "catch_npe" | "catch_generic" | "finally" | "caller";
  explanation: string;
}

interface ExceptionFlowVisualizerProps {
  params?: Record<string, any>;
  activeStep?: number;
  reducedMotion?: boolean;
  onParamChange?: (k: string, v: any) => void;
}

export default function ExceptionFlowVisualizer({
  params = {},
  activeStep: propActiveStep,
  reducedMotion = false,
  onParamChange,
}: ExceptionFlowVisualizerProps) {
  const [selectedException, setSelectedException] = useState<ExceptionChoice>("arithmetic");

  // Generate sequence of executed steps based on selectedException
  const getExecutionSteps = (choice: ExceptionChoice): StepInfo[] => {
    switch (choice) {
      case "none":
        return [
          { lineNum: 2, label: "try {", scope: "try", explanation: "Entering protected try block." },
          { lineNum: 3, label: "int result = a / b; (10 / 2 = 5)", scope: "try", explanation: "Calculates clean division without error." },
          { lineNum: 4, label: "System.out.println(result);", scope: "try", explanation: "Prints 5 to console." },
          { lineNum: 14, label: "finally {", scope: "finally", explanation: "Normal try completion: finally block always runs." },
          { lineNum: 15, label: "cleanupResources();", scope: "finally", explanation: "Releases database/file handles." },
          { lineNum: 18, label: "return result; // 5", scope: "caller", explanation: "Returns cleanly to caller." },
        ];
      case "arithmetic":
        return [
          { lineNum: 2, label: "try {", scope: "try", explanation: "Entering protected try block." },
          { lineNum: 3, label: "int result = a / b; // b == 0!", scope: "try", explanation: "THROWS java.lang.ArithmeticException: / by zero! Normal try execution halts immediately." },
          { lineNum: 6, label: "catch (ArithmeticException ex) {", scope: "catch_arith", explanation: "MATCH! Exception matches first catch handler." },
          { lineNum: 7, label: "logger.warn('Division by zero caught');", scope: "catch_arith", explanation: "Handles error and provides fallback result = 0." },
          { lineNum: 14, label: "finally {", scope: "finally", explanation: "CRITICAL: finally block executes even after catch block handles error!" },
          { lineNum: 15, label: "cleanupResources();", scope: "finally", explanation: "Guaranteed resource release." },
          { lineNum: 18, label: "return fallback; // 0", scope: "caller", explanation: "Method returns recovered fallback." },
        ];
      case "null_pointer":
        return [
          { lineNum: 2, label: "try {", scope: "try", explanation: "Entering protected try block." },
          { lineNum: 3, label: "user.getName(); // user == null!", scope: "try", explanation: "THROWS java.lang.NullPointerException! Line 3 aborts." },
          { lineNum: 6, label: "catch (ArithmeticException ex) {", scope: "catch_arith", explanation: "MISMATCH: NullPointerException is not an ArithmeticException. Skipping..." },
          { lineNum: 9, label: "catch (NullPointerException ex) {", scope: "catch_npe", explanation: "MATCH! Exception matches second catch handler." },
          { lineNum: 10, label: "logger.error('Null user object', ex);", scope: "catch_npe", explanation: "Logs stack trace." },
          { lineNum: 14, label: "finally {", scope: "finally", explanation: "GUARANTEED: finally executes prior to returning." },
          { lineNum: 15, label: "cleanupResources();", scope: "finally", explanation: "Releases database/file handles." },
          { lineNum: 18, label: "return defaultUser;", scope: "caller", explanation: "Method completes with default recovery." },
        ];
      case "uncaught":
        return [
          { lineNum: 2, label: "try {", scope: "try", explanation: "Entering protected try block." },
          { lineNum: 3, label: "throw new OutOfMemoryError();", scope: "try", explanation: "THROWS java.lang.OutOfMemoryError (Error, not caught by Exception catches)!" },
          { lineNum: 6, label: "catch (ArithmeticException ex) {", scope: "catch_arith", explanation: "MISMATCH: No handler matches OutOfMemoryError." },
          { lineNum: 9, label: "catch (NullPointerException ex) {", scope: "catch_npe", explanation: "MISMATCH: No handler matches OutOfMemoryError." },
          { lineNum: 14, label: "finally {", scope: "finally", explanation: "GUARANTEED EXECUTION: Even with an UNCAUGHT error, finally executes before thread termination!" },
          { lineNum: 15, label: "cleanupResources();", scope: "finally", explanation: "Cleanly closes native handles." },
          { lineNum: 18, label: "THREAD UNCAUGHT EXCEPTION PROPAGATION", scope: "caller", explanation: "Exception bubbles up call stack to UncaughtExceptionHandler." },
        ];
    }
  };

  const steps = getExecutionSteps(selectedException);
  // Single Source of Truth: derive step directly from activeStep prop
  const currentStepIndex = Math.min(Math.max(propActiveStep ?? 0, 0), Math.max(0, steps.length - 1));
  const currentStep = steps[currentStepIndex];

  const handleNext = () => {
    if (currentStepIndex < steps.length - 1) {
      onParamChange?.("activeStep", currentStepIndex + 1);
    }
  };

  const handlePrev = () => {
    if (currentStepIndex > 0) {
      onParamChange?.("activeStep", currentStepIndex - 1);
    }
  };

  const handleReset = () => {
    onParamChange?.("activeStep", 0);
  };

  const handleSelectException = (choice: ExceptionChoice) => {
    setSelectedException(choice);
    onParamChange?.("activeStep", 0);
  };

  return (
    <div className="space-y-4 text-slate-800">
      {/* Top scenario selector */}
      <div className="flex flex-wrap items-center justify-between gap-3 bg-white p-3 rounded-xl border border-slate-200">
        <div className="flex flex-wrap items-center gap-2">
          <span className="text-xs text-slate-600 font-semibold uppercase tracking-wider">Throw Scenario:</span>
          {(
            [
              { id: "none", label: "Clean (No Exception)" },
              { id: "arithmetic", label: "ArithmeticException" },
              { id: "null_pointer", label: "NullPointerException" },
              { id: "uncaught", label: "Uncaught Error" },
            ] as const
          ).map((opt) => (
            <button
              key={opt.id}
              onClick={() => handleSelectException(opt.id)}
              className={`px-2.5 py-1 text-xs rounded-lg font-mono transition ${
                selectedException === opt.id
                  ? "bg-cyan-600 text-white font-semibold shadow"
                  : "bg-slate-100 text-slate-600 hover:text-slate-900"
              }`}
            >
              {opt.label}
            </button>
          ))}
        </div>

        {/* Stepper buttons */}
        <div className="flex items-center gap-2">
          <button
            onClick={handlePrev}
            disabled={currentStepIndex === 0}
            className="px-2.5 py-1 bg-slate-100 hover:bg-slate-200 disabled:opacity-40 text-xs font-semibold text-slate-700 rounded border border-slate-300 inline-flex items-center gap-1"
          >
            <ChevronLeft className="w-3.5 h-3.5" />
            <span>Back</span>
          </button>
          <span className="text-xs font-mono text-cyan-700">
            Step {currentStepIndex + 1} / {steps.length}
          </span>
          <button
            onClick={handleNext}
            disabled={currentStepIndex === steps.length - 1}
            className="px-2.5 py-1 bg-cyan-600 hover:bg-cyan-500 disabled:opacity-40 text-white text-xs font-semibold rounded shadow inline-flex items-center gap-1"
          >
            <span>Step</span>
            <ChevronRight className="w-3.5 h-3.5" />
          </button>
          <button
            onClick={handleReset}
            className="px-2 py-1 bg-slate-100 hover:bg-slate-200 text-slate-600 text-xs rounded border border-slate-300"
          >
            Reset
          </button>
        </div>
      </div>

      {/* Code Display with Active Instruction Highlight */}
      <div className="bg-slate-50 border border-slate-200 rounded-xl p-4 font-mono text-xs sm:text-sm overflow-x-auto shadow-inner">
        <div className="text-slate-500 mb-2 text-[11px] font-sans font-semibold uppercase tracking-wider border-b border-slate-200 pb-1.5 flex justify-between">
          <span>Java Exception Handling Engine</span>
          <span className="text-cyan-700">Active Scope: {currentStep.scope.toUpperCase()}</span>
        </div>

        {[
          { num: 1, text: "public int executeOperation() {" },
          { num: 2, text: "    try {" },
          { num: 3, text: selectedException === "arithmetic" ? "        int result = 10 / 0; // THROW" : selectedException === "null_pointer" ? "        user.getName(); // THROW" : selectedException === "uncaught" ? "        throw new OutOfMemoryError();" : "        int result = 10 / 2;" },
          { num: 4, text: '        System.out.println("Computed: " + result);' },
          { num: 5, text: "    }" },
          { num: 6, text: "    catch (ArithmeticException ex) {" },
          { num: 7, text: '        logger.warn("Division by zero caught");' },
          { num: 8, text: "    }" },
          { num: 9, text: "    catch (NullPointerException ex) {" },
          { num: 10, text: '        logger.error("Null user object", ex);' },
          { num: 11, text: "    }" },
          { num: 12, text: "    catch (Exception ex) {" },
          { num: 13, text: '        logger.error("Generic error", ex);' },
          { num: 14, text: "    }" },
          { num: 15, text: "    finally {" },
          { num: 16, text: "        cleanupResources(); // ALWAYS EXECUTES" },
          { num: 17, text: "    }" },
          { num: 18, text: "    return result;" },
          { num: 19, text: "}" },
        ].map((line) => {
          const isActive = currentStep.lineNum === line.num;
          const isFinally = line.num >= 15 && line.num <= 17;
          const isCatch = line.num >= 6 && line.num <= 14;

          return (
            <div
              key={line.num}
              className={`flex items-center gap-3 px-2 py-0.5 rounded transition-all duration-150 ${
                isActive
                  ? "bg-cyan-50 border-l-4 border-cyan-400 text-slate-900 font-bold"
                  : isFinally
                  ? "text-amber-800/90"
                  : isCatch
                  ? "text-purple-700/80"
                  : "text-slate-600"
              }`}
            >
              <span className={`w-6 text-right select-none text-[11px] ${isActive ? "text-cyan-700" : "text-slate-600"}`}>
                {line.num}
              </span>
              <span className="font-mono">{line.text}</span>
              {isActive && (
                <span className="ml-auto text-[10px] uppercase font-sans font-bold bg-cyan-100 text-cyan-800 px-2 py-0.2 rounded border border-cyan-300">
                  Current PC
                </span>
              )}
            </div>
          );
        })}
      </div>

      {/* Explanation Banner */}
      <div className="p-3 bg-white border border-slate-300 rounded-xl space-y-1">
        <div className="flex items-center gap-2 text-xs font-semibold text-cyan-700">
          <span>🔍 Step Analysis:</span>
          <span className="font-mono text-slate-900">{currentStep.label}</span>
        </div>
        <p className="text-xs text-slate-700 leading-relaxed">{currentStep.explanation}</p>
      </div>
    </div>
  );
}
