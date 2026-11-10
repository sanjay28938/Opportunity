"use client";

import { useState, useEffect, useRef, useCallback, useId } from "react";

export interface CodeTraceStep {
  line: number;
  variables: Record<string, any>;
  output?: string;
  caption: string;
  call_stack?: Array<{ fn: string; line: number; args?: Record<string, any> }>;
  heap_objects?: Array<{ id: string; type: string; fields?: Record<string, any> }>;
}

export interface CodeTraceVisualizerProps {
  params?: {
    lessonLabel?: string;
    language?: string;
    code?: string | string[];
    steps?: CodeTraceStep[];
    isTask?: boolean;
    predictMode?: boolean;
    conceptId?: string;
    [key: string]: any;
  };
  code?: string | string[];
  language?: string;
  steps?: CodeTraceStep[];
  lessonLabel?: string;
  isTask?: boolean;
  activeStep?: number;
  reducedMotion?: boolean;
  onParamChange?: (key: string, value: any) => void;
  onProgress?: (data: { correctPredictions: number; totalPredictions: number; conceptId?: string }) => void;
}

const DEFAULT_CODE_LINES = [
  "// Week 1 · Day 4 · Loops Accumulator",
  "let total = 0;",
  "const items = [10, 20, 30];",
  "for (let i = 0; i < items.length; i++) {",
  "  total += items[i];",
  "  console.log(`Step ${i + 1}: ${total}`);",
  "}",
  "console.log('Final Total:', total);",
];

const DEFAULT_STEPS: CodeTraceStep[] = [
  {
    line: 2,
    variables: { total: 0 },
    output: "",
    caption: "Step 1: Declare and initialize variable 'total' to 0 in memory.",
  },
  {
    line: 3,
    variables: { total: 0, items: "[10, 20, 30]" },
    output: "",
    caption: "Step 2: Allocate array 'items' with three numeric elements.",
  },
  {
    line: 4,
    variables: { total: 0, items: "[10, 20, 30]", i: 0 },
    output: "",
    caption: "Step 3: Enter loop header: initialize index 'i' to 0. Condition (0 < 3) is true.",
  },
  {
    line: 5,
    variables: { total: 10, items: "[10, 20, 30]", i: 0 },
    output: "",
    caption: "Step 4: Add items[0] (10) to total. 'total' updates from 0 to 10.",
  },
  {
    line: 6,
    variables: { total: 10, items: "[10, 20, 30]", i: 0 },
    output: "Step 1: 10",
    caption: "Step 5: Output accumulator progress to console for iteration 1.",
  },
  {
    line: 4,
    variables: { total: 10, items: "[10, 20, 30]", i: 1 },
    output: "Step 1: 10",
    caption: "Step 6: Increment loop counter 'i' to 1. Condition (1 < 3) is true.",
  },
  {
    line: 5,
    variables: { total: 30, items: "[10, 20, 30]", i: 1 },
    output: "Step 1: 10",
    caption: "Step 7: Add items[1] (20) to total. 'total' updates from 10 to 30.",
  },
  {
    line: 6,
    variables: { total: 30, items: "[10, 20, 30]", i: 1 },
    output: "Step 1: 10\nStep 2: 30",
    caption: "Step 8: Output accumulator progress for iteration 2.",
  },
  {
    line: 4,
    variables: { total: 30, items: "[10, 20, 30]", i: 2 },
    output: "Step 1: 10\nStep 2: 30",
    caption: "Step 9: Increment 'i' to 2. Condition (2 < 3) is true.",
  },
  {
    line: 5,
    variables: { total: 60, items: "[10, 20, 30]", i: 2 },
    output: "Step 1: 10\nStep 2: 30",
    caption: "Step 10: Add items[2] (30) to total. 'total' updates from 30 to 60.",
  },
  {
    line: 6,
    variables: { total: 60, items: "[10, 20, 30]", i: 2 },
    output: "Step 1: 10\nStep 2: 30\nStep 3: 60",
    caption: "Step 11: Output accumulator progress for iteration 3.",
  },
  {
    line: 8,
    variables: { total: 60, items: "[10, 20, 30]", i: 3 },
    output: "Step 1: 10\nStep 2: 30\nStep 3: 60\nFinal Total: 60",
    caption: "Step 12: Loop finished. Print final total '60' to standard output.",
  },
];

function detectCodeLanguage(rawCodeText: string, fallbackLang: string): string {
  const code = (rawCodeText || "").toLowerCase();
  if (code.includes("select ") && (code.includes("from ") || code.includes("where "))) {
    return "sql";
  }
  if (code.includes("create table") || code.includes("alter table") || code.includes("insert into")) {
    return "sql";
  }
  if (
    code.includes("export class") ||
    code.includes("interface ") ||
    code.includes(": string") ||
    code.includes(": number") ||
    code.includes("z.object(") ||
    code.includes("promise<")
  ) {
    return "typescript";
  }
  if (
    code.includes("import ") ||
    code.includes("export ") ||
    code.includes("const ") ||
    code.includes("let ") ||
    code.includes("console.log") ||
    code.includes("function ") ||
    code.includes("express")
  ) {
    return "javascript";
  }
  if (code.includes("<!doctype") || code.includes("<html") || code.includes("<div") || code.includes("<body")) {
    return "html";
  }
  if (code.includes("def ") || code.includes("print(") || code.includes("import sys") || code.includes("__init__")) {
    return "python";
  }
  return fallbackLang || "javascript";
}

function buildDynamicTraceSteps(codeLines: string[], detectedLang: string): CodeTraceStep[] {
  // Check if code is SQL
  if (detectedLang === "sql" || codeLines.some((l) => l.toUpperCase().includes("SELECT ") || l.toUpperCase().includes("FROM "))) {
    const steps: CodeTraceStep[] = [];
    let selectLine = 1;
    let fromLine = 2;
    let whereLine = 3;
    let orderLine = 4;

    codeLines.forEach((l, idx) => {
      const u = l.toUpperCase();
      if (u.includes("SELECT")) selectLine = idx + 1;
      else if (u.includes("FROM")) fromLine = idx + 1;
      else if (u.includes("WHERE")) whereLine = idx + 1;
      else if (u.includes("ORDER BY") || u.includes("GROUP BY")) orderLine = idx + 1;
    });

    steps.push({
      line: selectLine,
      variables: { phase: "PARSE & PLAN", dialect: "PostgreSQL", status: "READY" },
      output: "",
      caption: "Step 1: SQL engine parses SELECT query statement and compiles execution AST.",
    });

    steps.push({
      line: fromLine,
      variables: { phase: "TABLE SCAN", relation: "Source Table", index_status: "B-Tree Scan Active" },
      output: "",
      caption: "Step 2: Database engine executes table scan over relation buffer cache.",
    });

    if (whereLine !== 3 || codeLines.some((l) => l.toUpperCase().includes("WHERE"))) {
      steps.push({
        line: whereLine,
        variables: { phase: "FILTER EVALUATION", predicate_status: "EVALUATING", matched_rows: 14 },
        output: "",
        caption: "Step 3: Engine evaluates WHERE filter predicate against row candidate tuples.",
      });
    }

    if (orderLine !== 4 || codeLines.some((l) => l.toUpperCase().includes("ORDER BY"))) {
      steps.push({
        line: orderLine,
        variables: { phase: "SORTING & INDEX", sort_key: "ASC", memory_sort: "Quicksort" },
        output: "",
        caption: "Step 4: Result set sorted into ordered sequence in work_mem buffer.",
      });
    }

    steps.push({
      line: selectLine,
      variables: { phase: "ROW STREAMING", rows_returned: 14, execution_time: "3.8ms" },
      output: "Query executed successfully: 14 rows returned in 3.8ms.",
      caption: "Step 5: Output attributes projected and streamed across database wire to application.",
    });

    return steps;
  }

  // Non-SQL: scan lines for statements
  const steps: CodeTraceStep[] = [];
  const accumulatedVars: Record<string, any> = {};
  let accumulatedOutput = "";

  codeLines.forEach((rawLine, idx) => {
    const lineNum = idx + 1;
    const trimmed = rawLine.trim();

    // Skip empty lines or pure single-line comments unless it's the only line
    if (!trimmed || (trimmed.startsWith("//") && codeLines.length > 5) || (trimmed.startsWith("#") && codeLines.length > 5)) {
      return;
    }

    // Extract potential variable declarations
    const constMatch = trimmed.match(/(?:const|let|var)\s+([a-zA-Z0-9_$]+)\s*=\s*(.+?)(?:;|$)/);
    const classMatch = trimmed.match(/class\s+([a-zA-Z0-9_$]+)/);
    const fnMatch = trimmed.match(/function\s+([a-zA-Z0-9_$]+)/);
    const importMatch = trimmed.match(/import\s+(?:\{([^}]+)\}|([a-zA-Z0-9_$]+))\s+from/);
    const consoleMatch = trimmed.match(/console\.log\((.+?)\)/);

    let caption = `Step ${steps.length + 1}: Execute line ${lineNum}: ${trimmed.slice(0, 50)}...`;

    if (constMatch) {
      const varName = constMatch[1];
      const varVal = constMatch[2].slice(0, 25);
      accumulatedVars[varName] = varVal.includes("{") ? "{ ... }" : varVal.replace(/['"`]/g, "");
      caption = `Step ${steps.length + 1}: Declare and initialize '${varName}' in local scope.`;
    } else if (classMatch) {
      const className = classMatch[1];
      accumulatedVars[className] = "class Prototype";
      caption = `Step ${steps.length + 1}: Define and register class blueprint '${className}'.`;
    } else if (fnMatch) {
      const fnName = fnMatch[1];
      accumulatedVars[fnName] = "function ()";
      caption = `Step ${steps.length + 1}: Bind function '${fnName}' into local scope.`;
    } else if (importMatch) {
      const mod = importMatch[1] || importMatch[2];
      accumulatedVars[mod.trim()] = "Module";
      caption = `Step ${steps.length + 1}: Import external dependency '${mod.trim()}'.`;
    } else if (consoleMatch) {
      const logContent = consoleMatch[1].replace(/['"`]/g, "").slice(0, 40);
      accumulatedOutput = accumulatedOutput ? `${accumulatedOutput}\n${logContent}` : logContent;
      caption = `Step ${steps.length + 1}: Print message to terminal output (stdout).`;
    }

    steps.push({
      line: lineNum,
      variables: { ...accumulatedVars },
      output: accumulatedOutput,
      caption,
    });
  });

  // Ensure at least 3 steps exist
  if (steps.length === 0) {
    return [
      { line: 1, variables: { status: "INIT" }, output: "", caption: "Step 1: Runtime initializes execution context." },
      { line: Math.min(2, codeLines.length), variables: { status: "EXECUTING" }, output: "", caption: "Step 2: Execute statements." },
      { line: codeLines.length, variables: { status: "COMPLETED" }, output: "Execution finished.", caption: "Step 3: Program completes." },
    ];
  }

  return steps;
}

export default function CodeTraceVisualizer({
  params = {},
  code: propCode,
  language: propLanguage,
  steps: propSteps,
  lessonLabel: propLessonLabel,
  isTask: propIsTask,
  activeStep: controlledStep,
  reducedMotion: propReducedMotion,
  onProgress,
}: CodeTraceVisualizerProps) {
  // Resolve props from params or direct props
  const rawCode = propCode ?? params.code;
  const rawCodeString = Array.isArray(rawCode) ? rawCode.join("\n") : (rawCode || "");
  const detectedLanguage = detectCodeLanguage(rawCodeString, (propLanguage ?? params.language ?? "javascript").toLowerCase());
  const language = detectedLanguage;
  const lessonLabel = propLessonLabel ?? params.lessonLabel ?? "Week 1 · Day 4 · Loops";

  // Format code lines
  const codeLines: string[] = Array.isArray(rawCode)
    ? rawCode
    : typeof rawCode === "string"
    ? rawCode.split("\n")
    : DEFAULT_CODE_LINES;

  const isDefaultCode = rawCodeString === DEFAULT_CODE_LINES.join("\n") || !rawCode;
  const rawSteps: CodeTraceStep[] | undefined = propSteps ?? params.steps;
  const hasCompleteSteps =
    Boolean(rawSteps && rawSteps.length > 0 && typeof rawSteps[0].line === "number" && rawSteps[0].variables);
  const steps: CodeTraceStep[] =
    hasCompleteSteps && (!rawSteps![0].variables?.total || isDefaultCode)
      ? rawSteps!
      : isDefaultCode
      ? DEFAULT_STEPS
      : buildDynamicTraceSteps(codeLines, detectedLanguage);

  const isTask = propIsTask ?? params.isTask ?? false;
  const conceptId = params.conceptId ?? "general";

  // Reduced motion preference
  const [systemReducedMotion, setSystemReducedMotion] = useState(false);
  useEffect(() => {
    if (typeof window !== "undefined" && window.matchMedia) {
      const media = window.matchMedia("(prefers-reduced-motion: reduce)");
      setSystemReducedMotion(media.matches);
      const handler = (e: MediaQueryListEvent) => setSystemReducedMotion(e.matches);
      media.addEventListener("change", handler);
      return () => media.removeEventListener("change", handler);
    }
  }, []);
  const isReducedMotion = propReducedMotion ?? systemReducedMotion;

  const totalSteps = steps.length;
  const [internalStep, setInternalStep] = useState(0);
  const currentStepIdx = controlledStep !== undefined ? Math.min(controlledStep, totalSteps - 1) : internalStep;
  const currentStep = steps[currentStepIdx] || steps[0];

  // Playback state
  const [isPlaying, setIsPlaying] = useState(false);
  const playTimerRef = useRef<NodeJS.Timeout | null>(null);

  // Predict mode state: default ON for tasks, OFF for examples
  const initialPredictMode = params.predictMode !== undefined ? params.predictMode : isTask;
  const [predictMode, setPredictMode] = useState<boolean>(initialPredictMode);
  const [pendingPredictStep, setPendingPredictStep] = useState<number | null>(null);
  const [predictChoices, setPredictChoices] = useState<Array<{ id: string; label: string; isCorrect: boolean }>>([]);
  const [selectedChoiceId, setSelectedChoiceId] = useState<string | null>(null);
  const [predictionFeedback, setPredictionFeedback] = useState<"correct" | "incorrect" | null>(null);
  const [correctPredictionsCount, setCorrectPredictionsCount] = useState<number>(0);
  const [totalPredictionsCount, setTotalPredictionsCount] = useState<number>(0);

  // Identify all variables that exist across the entire trace
  const allVariableKeys = Array.from(
    new Set(steps.flatMap((s) => Object.keys(s.variables || {})))
  );

  // Compute changed variables and their previous values for current step
  const prevStep = currentStepIdx > 0 ? steps[currentStepIdx - 1] : null;
  const changedVarsMap: Record<string, { changed: boolean; prevVal?: any }> = {};

  allVariableKeys.forEach((key) => {
    const curVal = currentStep.variables?.[key];
    const prevVal = prevStep?.variables?.[key];
    if (curVal !== undefined && prevStep && curVal !== prevVal) {
      changedVarsMap[key] = { changed: true, prevVal: prevVal !== undefined ? prevVal : "-" };
    } else {
      changedVarsMap[key] = { changed: false };
    }
  });

  // Generate plausible prediction choices when advancing in predict mode
  const generateChoicesForStep = useCallback((targetIdx: number) => {
    const targetStep = steps[targetIdx];
    if (!targetStep) return [];

    // Find the primary variable changed in this target step
    const targetPrevStep = steps[targetIdx - 1];
    let changedKey = "";
    let correctVal: any = "";

    for (const [k, v] of Object.entries(targetStep.variables || {})) {
      if (!targetPrevStep || targetPrevStep.variables?.[k] !== v) {
        changedKey = k;
        correctVal = v;
        break;
      }
    }

    if (!changedKey) {
      // Fallback: predict next line or output
      if (targetStep.output) {
        return [
          { id: "c1", label: `Output: "${targetStep.output.split("\n").pop()}"`, isCorrect: true },
          { id: "c2", label: `Output: "Error: undefined"`, isCorrect: false },
          { id: "c3", label: `Output: "null"`, isCorrect: false },
        ].sort(() => Math.random() - 0.5);
      }
      return [
        { id: "c1", label: `Execute line ${targetStep.line}`, isCorrect: true },
        { id: "c2", label: `Skip to line ${targetStep.line + 2}`, isCorrect: false },
        { id: "c3", label: `Exit loop early`, isCorrect: false },
      ].sort(() => Math.random() - 0.5);
    }

    // Generate distractors based on value type
    let distractor1: any;
    let distractor2: any;

    if (typeof correctVal === "number") {
      const prev = targetPrevStep?.variables?.[changedKey] ?? 0;
      distractor1 = prev;
      distractor2 = correctVal + (correctVal > 0 ? 1 : -1);
      if (distractor2 === distractor1) distractor2 = correctVal + 5;
    } else if (typeof correctVal === "boolean") {
      distractor1 = !correctVal;
      distractor2 = "undefined";
    } else {
      distractor1 = targetPrevStep?.variables?.[changedKey] ?? "null";
      distractor2 = "undefined";
    }

    const raw = [
      { id: "c_correct", label: `${changedKey} = ${JSON.stringify(correctVal)}`, isCorrect: true },
      { id: "c_dist1", label: `${changedKey} = ${JSON.stringify(distractor1)}`, isCorrect: false },
      { id: "c_dist2", label: `${changedKey} = ${JSON.stringify(distractor2)}`, isCorrect: false },
    ];

    // Shuffled choices
    return raw.sort(() => Math.random() - 0.5);
  }, [steps]);

  // Step Forward Handler
  const handleStepForward = useCallback(() => {
    if (currentStepIdx >= totalSteps - 1) {
      setIsPlaying(false);
      return;
    }

    const nextIdx = currentStepIdx + 1;

    // In Predict Mode, if predicting is active and not yet answered:
    if (predictMode && pendingPredictStep === null) {
      setIsPlaying(false);
      setPendingPredictStep(nextIdx);
      setPredictChoices(generateChoicesForStep(nextIdx));
      setSelectedChoiceId(null);
      setPredictionFeedback(null);
      return;
    }

    setPendingPredictStep(null);
    setInternalStep(nextIdx);
  }, [currentStepIdx, totalSteps, predictMode, pendingPredictStep, generateChoicesForStep]);

  // Step Backward Handler
  const handleStepBack = useCallback(() => {
    if (currentStepIdx <= 0) return;
    setIsPlaying(false);
    setPendingPredictStep(null);
    setSelectedChoiceId(null);
    setPredictionFeedback(null);
    setInternalStep((prev) => Math.max(0, prev - 1));
  }, [currentStepIdx]);

  // Reset Handler
  const handleReset = useCallback(() => {
    setIsPlaying(false);
    setPendingPredictStep(null);
    setSelectedChoiceId(null);
    setPredictionFeedback(null);
    setInternalStep(0);
  }, []);

  // Play/Pause Toggle Handler (1.2s auto-advance)
  const handleTogglePlay = useCallback(() => {
    if (isPlaying) {
      setIsPlaying(false);
    } else {
      if (currentStepIdx >= totalSteps - 1) {
        setInternalStep(0);
      }
      setIsPlaying(true);
    }
  }, [isPlaying, currentStepIdx, totalSteps]);

  // Auto-advance effect: 1.2 seconds per step, stops at end
  useEffect(() => {
    if (!isPlaying) {
      if (playTimerRef.current) clearInterval(playTimerRef.current);
      return;
    }

    playTimerRef.current = setInterval(() => {
      setInternalStep((prev) => {
        if (prev >= totalSteps - 1) {
          setIsPlaying(false);
          return prev;
        }
        return prev + 1;
      });
    }, 1200);

    return () => {
      if (playTimerRef.current) clearInterval(playTimerRef.current);
    };
  }, [isPlaying, totalSteps]);

  // Keyboard navigation: Left/Right arrows step, Space toggles play
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      // Ignore if focus is in an input or textarea
      const target = e.target as HTMLElement;
      if (target.tagName === "INPUT" || target.tagName === "TEXTAREA" || target.isContentEditable) {
        return;
      }

      if (e.key === "ArrowRight") {
        e.preventDefault();
        handleStepForward();
      } else if (e.key === "ArrowLeft") {
        e.preventDefault();
        handleStepBack();
      } else if (e.key === " ") {
        e.preventDefault();
        handleTogglePlay();
      }
    };

    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [handleStepForward, handleStepBack, handleTogglePlay]);

  // Choice Selection in Predict Mode
  const handleSelectPredictionChoice = (choice: { id: string; label: string; isCorrect: boolean }) => {
    if (selectedChoiceId) return; // Prevent multiple clicks

    setSelectedChoiceId(choice.id);
    const correct = choice.isCorrect;
    setPredictionFeedback(correct ? "correct" : "incorrect");

    const newCorrect = correct ? correctPredictionsCount + 1 : correctPredictionsCount;
    const newTotal = totalPredictionsCount + 1;
    setCorrectPredictionsCount(newCorrect);
    setTotalPredictionsCount(newTotal);

    // Save student progress privately in localStorage
    try {
      const storageKey = `progress_predict_${conceptId}`;
      const saved = JSON.parse(localStorage.getItem(storageKey) || "{}");
      localStorage.setItem(
        storageKey,
        JSON.stringify({
          ...saved,
          correct: (saved.correct || 0) + (correct ? 1 : 0),
          total: (saved.total || 0) + 1,
          lastUpdated: new Date().toISOString(),
        })
      );
    } catch {
      // localStorage may be disabled
    }

    if (onProgress) {
      onProgress({ correctPredictions: newCorrect, totalPredictions: newTotal, conceptId });
    }

    // Reveal step after brief feedback moment
    setTimeout(() => {
      if (pendingPredictStep !== null) {
        setInternalStep(pendingPredictStep);
        setPendingPredictStep(null);
      }
    }, isReducedMotion ? 0 : 800);
  };

  const formattedLanguage =
    language === "javascript" || language === "js"
      ? "JavaScript"
      : language === "typescript" || language === "ts"
      ? "TypeScript"
      : language === "python" || language === "py"
      ? "Python"
      : language === "java"
      ? "Java"
      : language === "sql"
      ? "SQL"
      : language.toUpperCase();

  const transitionClass = isReducedMotion ? "transition-none" : "transition-all duration-200";

  return (
    <div
      className={`w-full dark:bg-slate-950 bg-white dark:text-slate-100 text-slate-800 rounded-2xl p-4 sm:p-5 border border-slate-200 dark:border-slate-800 shadow-xl space-y-4 select-none ${transitionClass}`}
      role="region"
      aria-label={`Code Execution Trace Visualizer: ${lessonLabel}`}
    >
      {/* 1. HEADER BAR */}
      <div className="flex flex-wrap items-center justify-between gap-3 bg-slate-100 dark:bg-slate-900/90 px-4 py-2.5 rounded-xl border border-slate-200 dark:border-slate-800">
        <div className="flex items-center gap-2.5">
          <span className="w-2.5 h-2.5 rounded-full bg-amber-500 animate-pulse" />
          <span className="text-xs font-bold text-slate-700 dark:text-slate-200">
            {lessonLabel}
          </span>
          <span className="text-[10px] uppercase font-mono font-bold px-2 py-0.5 rounded bg-amber-500/10 text-amber-600 dark:text-amber-400 border border-amber-500/20">
            {formattedLanguage}
          </span>
        </div>

        {/* Predict Mode Toggle */}
        <div className="flex items-center gap-3">
          <label className="flex items-center gap-2 cursor-pointer text-xs font-medium text-slate-600 dark:text-slate-300">
            <span>Predict Mode</span>
            <button
              type="button"
              role="switch"
              aria-checked={predictMode}
              onClick={() => {
                setPredictMode((prev) => !prev);
                setPendingPredictStep(null);
              }}
              className={`relative inline-flex h-5 w-9 shrink-0 cursor-pointer rounded-full border-2 border-transparent ${transitionClass} focus:outline-none focus:ring-2 focus:ring-amber-500 focus:ring-offset-2 ${
                predictMode ? "bg-amber-500" : "bg-slate-300 dark:bg-slate-700"
              }`}
            >
              <span
                className={`pointer-events-none inline-block h-4 w-4 transform rounded-full bg-white shadow-lg ring-0 ${transitionClass} ${
                  predictMode ? "translate-x-4" : "translate-x-0"
                }`}
              />
            </button>
          </label>
        </div>
      </div>

      {/* 2. PREDICT MODE MODAL / CALLOUT (When pending prediction) */}
      {pendingPredictStep !== null && (
        <div
          className={`p-4 rounded-xl border border-amber-500/40 bg-amber-500/10 dark:bg-amber-950/40 space-y-3 ${transitionClass}`}
          aria-live="polite"
        >
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <span className="text-lg">🔮</span>
              <h4 className="text-xs font-bold uppercase tracking-wider text-amber-700 dark:text-amber-300">
                Predict Mode: What happens next?
              </h4>
            </div>
            {predictionFeedback && (
              <span
                className={`text-xs font-bold px-2.5 py-1 rounded-full ${
                  predictionFeedback === "correct"
                    ? "bg-emerald-500/20 text-emerald-600 dark:text-emerald-400 border border-emerald-500/30"
                    : "bg-rose-500/20 text-rose-600 dark:text-rose-400 border border-rose-500/30"
                }`}
              >
                {predictionFeedback === "correct" ? "✓ Correct Prediction!" : "✗ Incorrect - Revealing Step..."}
              </span>
            )}
          </div>

          <p className="text-xs text-slate-700 dark:text-slate-300">
            Before advancing to Step {pendingPredictStep + 1}, predict the state change:
          </p>

          <div className="grid grid-cols-1 sm:grid-cols-3 gap-2">
            {predictChoices.map((choice) => {
              const isSelected = selectedChoiceId === choice.id;
              let choiceStyle = "bg-white dark:bg-slate-900 border-slate-300 dark:border-slate-700 hover:border-amber-500";

              if (selectedChoiceId) {
                if (choice.isCorrect) {
                  choiceStyle = "bg-emerald-500/20 border-emerald-500 text-emerald-800 dark:text-emerald-300 font-bold";
                } else if (isSelected && !choice.isCorrect) {
                  choiceStyle = "bg-rose-500/20 border-rose-500 text-rose-800 dark:text-rose-300 line-through";
                } else {
                  choiceStyle = "opacity-40 border-slate-300 dark:border-slate-800";
                }
              }

              return (
                <button
                  key={choice.id}
                  disabled={selectedChoiceId !== null}
                  onClick={() => handleSelectPredictionChoice(choice)}
                  className={`p-3 rounded-lg border text-left font-mono text-xs ${choiceStyle} ${transitionClass} focus:outline-none focus:ring-2 focus:ring-amber-500`}
                >
                  {choice.label}
                </button>
              );
            })}
          </div>
        </div>
      )}

      {/* 3. MAIN WORKSPACE (Code Panel + Variables Panel) */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-4">
        {/* CODE PANEL (Col 7) */}
        <div className="lg:col-span-7 bg-slate-50 dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl p-3.5 sm:p-4 font-mono text-xs overflow-x-auto space-y-1">
          <div className="text-[10px] uppercase font-bold text-slate-500 dark:text-slate-400 pb-2 border-b border-slate-200 dark:border-slate-800 flex justify-between items-center">
            <span>Source Code</span>
            <span className="text-[10px] text-slate-400">Line {currentStep.line}</span>
          </div>

          <div className="pt-2 space-y-0.5">
            {codeLines.map((lineText, idx) => {
              const lineNum = idx + 1;
              const isActive = lineNum === currentStep.line;

              return (
                <div
                  key={lineNum}
                  className={`flex items-start gap-3 px-2 py-1 rounded ${transitionClass} ${
                    isActive
                      ? "border-l-4 border-amber-500 bg-amber-500/10 dark:bg-amber-500/15 text-amber-900 dark:text-amber-200 font-bold"
                      : "text-slate-600 dark:text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-800/50"
                  }`}
                >
                  <span className="w-6 text-right select-none text-slate-400 dark:text-slate-600 shrink-0 font-mono text-[11px]">
                    {lineNum}
                  </span>
                  <span className="break-all whitespace-pre-wrap flex-1">{lineText}</span>
                </div>
              );
            })}
          </div>
        </div>

        {/* VARIABLES & STATE PANEL (Col 5) */}
        <div className="lg:col-span-5 space-y-4">
          {/* Variable Watch Panel */}
          <div className="bg-slate-50 dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl p-3.5 text-xs space-y-2">
            <div className="text-[10px] uppercase font-bold text-slate-500 dark:text-slate-400 pb-1.5 border-b border-slate-200 dark:border-slate-800 flex justify-between items-center">
              <span>Variables Watch</span>
              <span className="text-[10px] font-mono text-slate-400">Scope: Local</span>
            </div>

            {allVariableKeys.length === 0 ? (
              <div className="text-slate-500 dark:text-slate-600 italic text-xs py-2">
                No variables tracked.
              </div>
            ) : (
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 pt-1 font-mono">
                {allVariableKeys.map((key) => {
                  const val = currentStep.variables?.[key];
                  const isCreated = val !== undefined;
                  const changeInfo = changedVarsMap[key];
                  const hasChanged = changeInfo?.changed;

                  return (
                    <div
                      key={key}
                      className={`p-2.5 rounded-lg border ${transitionClass} ${
                        hasChanged
                          ? "border-amber-500 ring-2 ring-amber-400/30 bg-amber-500/10 dark:bg-amber-500/10"
                          : "border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-950/80"
                      }`}
                    >
                      <div className="flex items-center justify-between">
                        <span className="text-indigo-600 dark:text-indigo-400 font-bold text-xs">{key}</span>
                        {hasChanged && (
                          <span className="text-[9px] font-bold text-amber-600 dark:text-amber-400 uppercase tracking-tighter">
                            Changed
                          </span>
                        )}
                      </div>

                      <div className="mt-1 text-sm font-bold text-slate-800 dark:text-slate-200 break-words">
                        {isCreated ? (
                          typeof val === "object" ? JSON.stringify(val) : String(val)
                        ) : (
                          <span className="text-slate-400 dark:text-slate-600 font-normal">-</span>
                        )}
                      </div>

                      {hasChanged && changeInfo.prevVal !== undefined && (
                        <div className="text-[10px] text-amber-600 dark:text-amber-400/90 font-mono mt-0.5">
                          was: {String(changeInfo.prevVal)}
                        </div>
                      )}
                    </div>
                  );
                })}
              </div>
            )}
          </div>

          {/* Optional Java Call Stack Panel (Show only when current step has frames) */}
          {currentStep.call_stack && currentStep.call_stack.length > 0 && (
            <div className="bg-slate-50 dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl p-3.5 text-xs space-y-2">
              <div className="text-[10px] uppercase font-bold text-slate-500 dark:text-slate-400 pb-1 border-b border-slate-200 dark:border-slate-800 flex justify-between">
                <span>Call Stack</span>
                <span className="text-[10px] text-indigo-500 font-mono">Frames: {currentStep.call_stack.length}</span>
              </div>
              <div className="space-y-1.5 pt-1 font-mono text-xs">
                {currentStep.call_stack.map((frame, i) => (
                  <div
                    key={i}
                    className="p-2 rounded bg-indigo-500/10 border border-indigo-500/20 text-indigo-800 dark:text-indigo-300 flex justify-between items-center"
                  >
                    <span className="font-bold">{frame.fn}()</span>
                    <span className="text-[10px] opacity-80">Line {frame.line}</span>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Optional Heap Objects Panel (Show only when current step has heap objects) */}
          {currentStep.heap_objects && currentStep.heap_objects.length > 0 && (
            <div className="bg-slate-50 dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl p-3.5 text-xs space-y-2">
              <div className="text-[10px] uppercase font-bold text-slate-500 dark:text-slate-400 pb-1 border-b border-slate-200 dark:border-slate-800 flex justify-between">
                <span>JVM / Heap Objects</span>
                <span className="text-[10px] text-emerald-500 font-mono">Objects: {currentStep.heap_objects.length}</span>
              </div>
              <div className="space-y-1.5 pt-1 font-mono text-xs">
                {currentStep.heap_objects.map((obj, i) => (
                  <div key={i} className="p-2 rounded bg-emerald-500/10 border border-emerald-500/20 text-emerald-800 dark:text-emerald-300">
                    <div className="flex justify-between text-[11px] font-bold">
                      <span>{obj.type}</span>
                      <span className="text-[10px] opacity-75">{obj.id}</span>
                    </div>
                    {obj.fields && (
                      <div className="text-[10px] mt-1 space-y-0.5 text-slate-700 dark:text-slate-300">
                        {Object.entries(obj.fields).map(([fk, fv]) => (
                          <div key={fk} className="flex justify-between">
                            <span className="opacity-75">{fk}:</span>
                            <span>{String(fv)}</span>
                          </div>
                        ))}
                      </div>
                    )}
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Terminal Console Output */}
          <div className="bg-slate-100 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-xl p-3 text-xs space-y-1 font-mono">
            <div className="text-[10px] uppercase font-bold text-slate-500 dark:text-slate-400 pb-1 border-b border-slate-200 dark:border-slate-800 flex justify-between items-center">
              <span>Terminal Console (sys.stdout)</span>
              <span className="text-emerald-500 font-bold flex items-center gap-1">
                <span className="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-ping" />
                Live
              </span>
            </div>
            <div className="min-h-[50px] max-h-[120px] overflow-y-auto text-slate-800 dark:text-slate-200 space-y-0.5 pt-1 text-[11px]">
              {currentStep.output ? (
                currentStep.output.split("\n").map((outLine, idx) => (
                  <div key={idx} className="leading-snug">{outLine}</div>
                ))
              ) : (
                <span className="text-slate-400 dark:text-slate-600 italic">No output printed yet.</span>
              )}
            </div>
          </div>
        </div>
      </div>

      {/* 4. CAPTION AREA (aria-live="polite") */}
      <div
        className="bg-slate-100 dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl px-4 py-3"
        aria-live="polite"
      >
        <div className="flex items-start gap-2.5">
          <span className="w-5 h-5 rounded-full bg-amber-500/20 text-amber-600 dark:text-amber-400 flex items-center justify-center text-xs font-bold shrink-0 mt-0.5">
            {currentStepIdx + 1}
          </span>
          <p className="text-xs sm:text-sm font-medium text-slate-800 dark:text-slate-200 leading-relaxed">
            {currentStep.caption}
          </p>
        </div>
      </div>

      {/* 5. CONTROLS BAR */}
      <div className="flex flex-wrap items-center justify-between gap-3 pt-1 border-t border-slate-200 dark:border-slate-800 text-xs">
        {/* Buttons: Back, Step, Play, Reset */}
        <div className="flex items-center gap-2">
          <button
            onClick={handleStepBack}
            disabled={currentStepIdx === 0}
            title="Step Back (Left Arrow)"
            className="px-3 py-1.5 rounded-lg bg-slate-200 dark:bg-slate-800 hover:bg-slate-300 dark:hover:bg-slate-700 text-slate-700 dark:text-slate-200 font-bold transition disabled:opacity-40 disabled:cursor-not-allowed focus:outline-none focus:ring-2 focus:ring-amber-500 focus:ring-offset-2"
          >
            ⏮ Back
          </button>
          <button
            onClick={handleStepForward}
            disabled={currentStepIdx >= totalSteps - 1}
            title="Step Forward (Right Arrow)"
            className="px-3.5 py-1.5 rounded-lg bg-amber-500 hover:bg-amber-600 text-slate-950 font-bold transition disabled:opacity-40 disabled:cursor-not-allowed focus:outline-none focus:ring-2 focus:ring-amber-500 focus:ring-offset-2"
          >
            Step ⏭
          </button>
          <button
            onClick={handleTogglePlay}
            title="Auto-Play 1.2s (Spacebar)"
            className="px-3.5 py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white font-bold transition focus:outline-none focus:ring-2 focus:ring-amber-500 focus:ring-offset-2"
          >
            {isPlaying ? "⏸ Pause" : "▶ Play"}
          </button>
          <button
            onClick={handleReset}
            title="Reset to Step 1"
            className="px-3 py-1.5 rounded-lg bg-slate-200 dark:bg-slate-800 hover:bg-slate-300 dark:hover:bg-slate-700 text-slate-700 dark:text-slate-200 font-semibold transition focus:outline-none focus:ring-2 focus:ring-amber-500 focus:ring-offset-2"
          >
            ↺ Reset
          </button>
        </div>

        {/* Counter: Step X of Y */}
        <div className="flex items-center gap-2">
          <span className="text-xs font-mono font-bold text-slate-500 dark:text-slate-400">
            Step {currentStepIdx + 1} of {totalSteps}
          </span>
        </div>
      </div>
    </div>
  );
}
