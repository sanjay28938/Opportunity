"use client";

import { useState, useEffect } from "react";
import { Concept, ContentBlock, DayTask } from "@/types/curriculum";
import { curriculumApi } from "@/lib/api";
import {
  X,
  BookOpen,
  Code2,
  CheckCircle2,
  Play,
  Send,
  Copy,
  Check,
  RotateCcw,
  Sparkles,
  Clock,
  AlertCircle,
  Terminal,
  ArrowRight,
  ArrowLeft,
  Lightbulb,
  ShieldCheck,
  Award,
  Landmark,
  Compass,
  Settings,
  Microscope,
  AlertTriangle,
  Scale,
  Briefcase,
  XCircle,
} from "lucide-react";
import VisualizerHost from "./visualizers/VisualizerHost";
import { resolveVisualizer, ResolvedVisualizer } from "./visualizers/registry";

function renderCleanText(text: string) {
  if (!text) return null;
  const parts = text.split(/(\*\*.*?\*\*)/g);
  return (
    <>
      {parts.map((part, idx) => {
        if (part.startsWith("**") && part.endsWith("**")) {
          const clean = part.slice(2, -2).trim();
          return (
            <span
              key={idx}
              className="font-bold text-indigo-950 bg-indigo-50 px-2 py-0.5 rounded border border-indigo-200 mr-1.5 inline-block text-xs uppercase tracking-wider"
            >
              {clean}
            </span>
          );
        }
        return <span key={idx}>{part}</span>;
      })}
    </>
  );
}

interface TopicPillarsModalProps {
  concept: Concept;
  dayTitle: string;
  weekNum: number;
  dayNum: number;
  task?: DayTask | null;
  onClose: () => void;
  onCompleted?: (conceptId: string) => void;
}

export default function TopicPillarsModal({
  concept,
  dayTitle,
  weekNum,
  dayNum,
  task,
  onClose,
  onCompleted,
}: TopicPillarsModalProps) {
  const [activePillar, setActivePillar] = useState<"theory" | "example" | "visualizer" | "problem">("theory");
  const resolvedVis = resolveVisualizer(concept, weekNum, dayTitle);

  // Extract blocks or synthesize defaults from concept data
  const pointsBlocks = concept.content_blocks?.filter((b: any) => b.type === "points") || [];
  const exampleBlocks = concept.content_blocks?.filter((b: any) => b.type === "example") || [];
  const programBlocks = concept.content_blocks?.filter((b: any) => b.type === "program") || [];
  const takeawayBlock = (concept.content_blocks?.find((b: any) => b.type === "takeaway") as any);
  const programBlock = (concept.content_blocks?.find((b: any) => b.type === "program") as any);
  const theoryDeepDiveBlock = (concept.content_blocks?.find((b: any) => b.type === "theory_deep_dive") as any);

  // Extract multi-paragraph overview cleanly
  let overviewParagraphs: string[] = [];
  const firstPointItems = (pointsBlocks[0] as any)?.items;
  if (theoryDeepDiveBlock?.paragraphs && theoryDeepDiveBlock.paragraphs.length > 0) {
    overviewParagraphs = theoryDeepDiveBlock.paragraphs;
  } else if (firstPointItems?.[0]?.paragraphs && firstPointItems[0].paragraphs.length > 0) {
    overviewParagraphs = firstPointItems[0].paragraphs;
  } else if (pointsBlocks.length > 0) {
    const rawSubs: string[] = firstPointItems?.[0]?.subpoints || [];
    const filtered = rawSubs.filter(
      (s: string) =>
        !s.toLowerCase().includes("analogy") &&
        !s.toLowerCase().includes("mechanics") &&
        !s.toLowerCase().includes("problem solved") &&
        !s.toLowerCase().includes("step ")
    );
    overviewParagraphs = filtered.length > 0 ? filtered : [rawSubs[0] || `Explore the core architecture of ${concept.title}.`];
  } else {
    overviewParagraphs = [
      `This module explores the core principles, syntax invariants, and operational trade-offs of ${concept.title}. Students understand how the runtime executes instructions, manages memory pointers, and enforces defensive software engineering practices.`,
    ];
  }

  // 10-Part Textbook-Grade Chapter Extractions
  const formalFoundations: string[] = theoryDeepDiveBlock?.formal_foundations || [];
  const codeAnatomy: string[] = theoryDeepDiveBlock?.code_anatomy || [];
  const failureModes: string[] = theoryDeepDiveBlock?.failure_modes || [];
  const tradeoffs = theoryDeepDiveBlock?.tradeoffs_matrix || null;
  const interviewQA: Array<{ question: string; answer: string }> = theoryDeepDiveBlock?.interview_qa || [];

  // Extract analogy text
  let analogyText: string = theoryDeepDiveBlock?.analogy || "";
  if (!analogyText && pointsBlocks.length > 0) {
    const rawSubs: string[] = firstPointItems?.[0]?.subpoints || [];
    const found = rawSubs.find((s: string) => s.toLowerCase().includes("analogy"));
    if (found) {
      analogyText = found
        .replace(/^\*\*Everyday Analogy\*\*:\s*/i, "")
        .replace(/^Everyday Analogy:\s*/i, "")
        .replace(/^Intuitive Analogy:\s*/i, "");
    }
  }

  // Extract internal mechanics
  const mechanicsExp: string = theoryDeepDiveBlock?.mechanics_explanation || "";
  let mechanicsSteps: string[] = theoryDeepDiveBlock?.mechanics || [];
  if (mechanicsSteps.length === 0 && pointsBlocks.length > 0) {
    const rawSubs: string[] = firstPointItems?.[0]?.subpoints || [];
    mechanicsSteps = rawSubs
      .filter((s: string) => s.toLowerCase().includes("mechanics") || s.toLowerCase().includes("step "))
      .map((s: string) =>
        s
          .replace(/^\*\*Engine Mechanics\*\*:\s*/i, "")
          .replace(/^Engine Mechanics:\s*/i, "")
      );
  }

  // Extract real-world problem solved
  let problemSolvedText: string = theoryDeepDiveBlock?.problem_solved || "";
  if (!problemSolvedText && pointsBlocks.length > 0) {
    const rawSubs: string[] = firstPointItems?.[0]?.subpoints || [];
    const found = rawSubs.find(
      (s: string) => s.toLowerCase().includes("problem solved") || s.toLowerCase().includes("production application")
    );
    if (found) {
      problemSolvedText = found
        .replace(/^\*\*Real-World Problem Solved\*\*:\s*/i, "")
        .replace(/^Real-World Problem Solved:\s*/i, "")
        .replace(/^Production Application:\s*/i, "");
    }
  }

  // Code editor & live sandbox state for Pillar 4 (Real Problem)
  const defaultStarter =
    (programBlocks[0] as any)?.code ||
    task?.starter_code ||
    (exampleBlocks[0] as any)?.code ||
    `// Practice Drill: ${concept.title}\nfunction solve() {\n  return 'Verified: ${concept.title}';\n}\nconsole.log(solve());`;

  const isSpreadsheetGuided = task?.task_type === "spreadsheet_analysis" && !(programBlocks[0] as any)?.code;
  const isSQL =
    !isSpreadsheetGuided &&
    (defaultStarter.toLowerCase().includes("select ") ||
      defaultStarter.toLowerCase().includes("create table") ||
      defaultStarter.toLowerCase().includes("create index") ||
      defaultStarter.toLowerCase().includes("from customers"));
  const isJavaScript =
    !isSpreadsheetGuided &&
    !isSQL &&
    (defaultStarter.includes("console.log") ||
      defaultStarter.includes("function") ||
      defaultStarter.includes("const ") ||
      defaultStarter.includes("let ") ||
      defaultStarter.includes("export "));
  const executionLanguage = isSpreadsheetGuided
    ? "spreadsheet"
    : isSQL
    ? "sql"
    : isJavaScript
    ? "javascript"
    : "python";
  const sandboxLabel = isSpreadsheetGuided
    ? "Spreadsheet Formula Guided Mode (Non-Executable Preview)"
    : isSQL
    ? "SQLite In-Memory Sandbox"
    : isJavaScript
    ? "Node.js v22 Sandbox"
    : "Python 3.13 Sandbox";

  const [studentCode, setStudentCode] = useState<string>(defaultStarter);
  const [isRunning, setIsRunning] = useState(false);
  const [isGrading, setIsGrading] = useState(false);
  const [terminalOutput, setTerminalOutput] = useState<{ stdout: string; stderr: string; status?: string } | null>(null);
  const [gradeResult, setGradeResult] = useState<{
    passed: boolean;
    score: number;
    feedback: string;
    actual_output?: string;
    expected_output?: string;
    reference_solution?: string;
  } | null>(null);

  const [unlockedHintIndex, setUnlockedHintIndex] = useState<number>(0);
  const [copiedCode, setCopiedCode] = useState(false);

  // Synchronize state whenever a new concept is viewed
  useEffect(() => {
    setStudentCode(defaultStarter);
    setTerminalOutput(null);
    setGradeResult(null);
    setUnlockedHintIndex(0);
    setCopiedCode(false);
  }, [concept.id, defaultStarter]);

  // Progressive hints
  const targetExpectedOutput = programBlock?.expected_output || task?.expected_output;
  const hints = [
    `Analyze the underlying mechanics of ${concept.title}. Pay attention to edge cases and boundary values.`,
    `Review the syntax in the Example tab. Invariants and types must match the expected output.`,
    targetExpectedOutput
      ? `Expected program output must precisely match:\n${targetExpectedOutput}`
      : `Ensure all function outputs match requirements without extra debug statements.`,
  ];

  const handleRunCode = async () => {
    try {
      setIsRunning(true);
      setTerminalOutput(null);
      const taskId = task?.id || 1;
      const res = await curriculumApi.runCode(taskId, studentCode, executionLanguage);
      setTerminalOutput({
        stdout: res.stdout || "(No standard output)",
        stderr: res.stderr || "",
        status: res.status,
      });
    } catch (err: any) {
      setTerminalOutput({
        stdout: "",
        stderr: err.message || "Failed to execute code in sandbox.",
        status: "error",
      });
    } finally {
      setIsRunning(false);
    }
  };

  const handleGradeCode = async () => {
    try {
      setIsGrading(true);
      const taskId = task?.id || 1;
      if (isSpreadsheetGuided && task?.id) {
        const res = await curriculumApi.submitTaskAttempt(taskId, studentCode);
        setGradeResult({
          passed: false,
          score: 0,
          feedback:
            "Spreadsheet formula draft saved in guided mode (automated Excel formula execution is not available). Compare your formulas with the reference solution below.",
          reference_solution: res.reference_solution || undefined,
        });
        return;
      }
      const res = await curriculumApi.gradeTask(taskId, studentCode, executionLanguage);
      setGradeResult({
        passed: res.passed,
        score: res.score,
        feedback: res.feedback,
        actual_output: res.actual_output || undefined,
        expected_output: res.expected_output || undefined,
        reference_solution: res.reference_solution || undefined,
      });
      if (res.passed && onCompleted) {
        onCompleted(concept.id);
      }
    } catch (err: any) {
      setGradeResult({
        passed: false,
        score: 0,
        feedback: err.message || "Grading failed.",
      });
    } finally {
      setIsGrading(false);
    }
  };

  const handleCopyCode = (text: string) => {
    navigator.clipboard.writeText(text);
    setCopiedCode(true);
    setTimeout(() => setCopiedCode(false), 2000);
  };

  return (
    <div className="fixed inset-0 z-50 overflow-y-auto bg-slate-900/50 backdrop-blur-xs flex justify-center p-2 sm:p-6 animate-in fade-in duration-150">
      <div className="bg-white border border-slate-200 rounded-3xl w-full max-w-5xl max-h-[92vh] flex flex-col shadow-2xl overflow-hidden my-auto text-slate-900">
        
        {/* Header */}
        <div className="px-6 py-4 border-b border-slate-200 bg-white flex flex-wrap items-center justify-between gap-3 sticky top-0 z-20">
          <div>
            <div className="flex items-center gap-2 mb-1">
              <span className="text-[11px] font-bold uppercase tracking-wider px-2.5 py-0.5 rounded-full bg-indigo-50 border border-indigo-200 text-indigo-700">
                Week {weekNum} • Day {dayNum}
              </span>
              <span className="text-xs text-slate-500 font-medium">
                {dayTitle}
              </span>
              <span className="text-slate-300">•</span>
              <span className="text-xs text-slate-500 inline-flex items-center gap-1 font-medium">
                <Clock className="w-3 h-3 text-slate-400" />
                <span>{concept.estimated_minutes || 25} mins</span>
              </span>
            </div>
            <h2 className="text-xl sm:text-2xl font-extrabold text-slate-900 tracking-tight">
              {concept.title}
            </h2>
          </div>

          <div className="flex items-center gap-3">
            <button
              onClick={onClose}
              className="p-2 text-slate-400 hover:text-slate-700 rounded-xl hover:bg-slate-100 transition"
              aria-label="Close"
            >
              <X className="w-5 h-5" />
            </button>
          </div>
        </div>

        {/* 4 Pillars Navigation Bar */}
        <div className="bg-slate-50 border-b border-slate-200 px-6 py-2.5 flex items-center gap-2 sm:gap-3 overflow-x-auto">
          <button
            onClick={() => setActivePillar("theory")}
            className={`px-4 py-2 rounded-xl text-xs sm:text-sm font-bold flex items-center gap-2 transition whitespace-nowrap ${
              activePillar === "theory"
                ? "bg-indigo-600 text-white shadow-xs"
                : "text-slate-600 hover:text-slate-900 hover:bg-slate-200/60"
            }`}
          >
            <BookOpen className="w-4 h-4" />
            <span>1. Theory Deep-Dive (Textbook)</span>
            <span className={`text-[10px] px-1.5 py-0.5 rounded border uppercase ${
              activePillar === "theory"
                ? "bg-white/20 text-white border-white/30"
                : "bg-indigo-50 text-indigo-700 border-indigo-200"
            }`}>
              ~8–10 Pages
            </span>
          </button>

          <button
            onClick={() => setActivePillar("example")}
            className={`px-4 py-2 rounded-xl text-xs sm:text-sm font-bold flex items-center gap-2 transition whitespace-nowrap ${
              activePillar === "example"
                ? "bg-indigo-600 text-white shadow-xs"
                : "text-slate-600 hover:text-slate-900 hover:bg-slate-200/60"
            }`}
          >
            <Code2 className="w-4 h-4" />
            <span>2. Production Code</span>
          </button>

          <button
            onClick={() => setActivePillar("visualizer")}
            className={`px-4 py-2 rounded-xl text-xs sm:text-sm font-bold flex items-center gap-2 transition whitespace-nowrap ${
              activePillar === "visualizer"
                ? "bg-violet-600 text-white shadow-xs"
                : "text-slate-600 hover:text-slate-900 hover:bg-slate-200/60"
            }`}
          >
            <Sparkles className="w-4 h-4" />
            <span>3. Visual Learning</span>
            <span className={`text-[10px] px-1.5 py-0.5 rounded border uppercase ${
              activePillar === "visualizer"
                ? "bg-white/20 text-white border-white/30"
                : "bg-violet-50 text-violet-700 border-violet-200"
            }`}>
              {resolvedVis ? (resolvedVis.meta.kind === "3d" ? "Interactive 3D" : "Interactive") : "Available"}
            </span>
          </button>

          <button
            onClick={() => setActivePillar("problem")}
            className={`px-4 py-2 rounded-xl text-xs sm:text-sm font-bold flex items-center gap-2 transition whitespace-nowrap ${
              activePillar === "problem"
                ? "bg-emerald-600 text-white shadow-xs"
                : "text-slate-600 hover:text-slate-900 hover:bg-slate-200/60"
            }`}
          >
            <CheckCircle2 className="w-4 h-4" />
            <span>4. Hands-on Challenge</span>
            <span className={`text-[10px] px-1.5 py-0.5 rounded border uppercase ${
              activePillar === "problem"
                ? "bg-white/20 text-white border-white/30"
                : "bg-emerald-50 text-emerald-800 border-emerald-200"
            }`}>
              Auto-Graded
            </span>
          </button>
        </div>

        {/* Pillar Content Area */}
        <div className="flex-1 overflow-y-auto p-6 space-y-6">

          {/* PILLAR 1: THEORY */}
          {activePillar === "theory" && (
            <div className="space-y-6 animate-in fade-in duration-150">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2 text-indigo-700 font-bold uppercase text-xs tracking-wider">
                  <span className="w-2.5 h-2.5 rounded-full bg-indigo-600" />
                  <span>Foundational Theory &amp; Architectural Deep-Dive</span>
                </div>
                <span className="text-xs font-mono text-slate-500 bg-slate-100 px-2.5 py-1 rounded-full border border-slate-200">
                  Concept ID: {concept.id}
                </span>
              </div>

              {/* Visualizer Discoverability Banner */}
              {resolvedVis && (
                <div className="bg-gradient-to-r from-violet-500/10 via-indigo-500/10 to-transparent border border-violet-200/80 rounded-2xl p-4 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3 shadow-2xs">
                  <div className="flex items-start sm:items-center gap-3">
                    <div className="w-10 h-10 rounded-xl bg-violet-600 text-white flex items-center justify-center shrink-0 shadow-xs">
                      <Sparkles className="w-5 h-5" />
                    </div>
                    <div>
                      <div className="flex items-center gap-2">
                        <span className="text-xs font-bold uppercase tracking-wider text-violet-700">Interactive Visualizer Available</span>
                        <span className="text-[10px] px-2 py-0.5 rounded-full bg-violet-100 text-violet-800 font-semibold border border-violet-200 uppercase">
                          {resolvedVis.meta.kind === "3d" ? "Interactive 3D" : "Interactive Simulation"}
                        </span>
                      </div>
                      <h4 className="text-sm font-extrabold text-slate-900 mt-0.5">
                        {resolvedVis.title}
                      </h4>
                      <p className="text-xs text-slate-600 line-clamp-1">
                        {resolvedVis.altText || resolvedVis.meta.description}
                      </p>
                    </div>
                  </div>
                  <button
                    onClick={() => setActivePillar("visualizer")}
                    className="px-4 py-2 rounded-xl bg-violet-600 hover:bg-violet-700 text-white font-bold text-xs shadow-xs transition flex items-center gap-1.5 shrink-0 self-end sm:self-auto cursor-pointer"
                  >
                    <span>Launch Visualizer</span>
                    <ArrowRight className="w-3.5 h-3.5" />
                  </button>
                </div>
              )}

              {/* 1. Core Architectural Overview (Comprehensive Paragraphs) */}
              <div className="bg-white border border-slate-200 rounded-2xl p-6 space-y-4 shadow-2xs">
                <div className="flex items-center gap-2.5 text-slate-900 font-bold text-base border-b border-slate-100 pb-3">
                  <Landmark className="w-5 h-5 text-blue-600" />
                  <span>Core Architecture &amp; Fundamental Principles</span>
                </div>
                <div className="space-y-3.5 text-slate-700 text-sm sm:text-base leading-relaxed">
                  {overviewParagraphs.map((para: string, pIdx: number) => (
                    <p key={pIdx} className="leading-relaxed">
                      {renderCleanText(para)}
                    </p>
                  ))}
                </div>
              </div>

              {/* 2. Formal Theoretical Foundations & Algorithmic Invariants */}
              {formalFoundations.length > 0 && (
                <div className="bg-white border border-slate-200 rounded-2xl p-6 space-y-4 shadow-2xs">
                  <div className="flex items-center gap-2.5 text-slate-900 font-bold text-base border-b border-slate-100 pb-3">
                    <Compass className="w-5 h-5 text-purple-600" />
                    <span>Formal Invariants &amp; Algorithmic Principles</span>
                  </div>
                  <div className="space-y-3.5 text-slate-700 text-sm sm:text-base leading-relaxed">
                    {formalFoundations.map((para: string, fIdx: number) => (
                      <p key={fIdx} className="leading-relaxed">
                        {renderCleanText(para)}
                      </p>
                    ))}
                  </div>
                </div>
              )}

              {/* 3. Real-World Analogy & Mental Model Card */}
              {analogyText && (
                <div className="bg-amber-50/60 border border-amber-200 rounded-2xl p-6 space-y-3">
                  <div className="flex items-center gap-2.5 text-amber-950 font-bold text-base border-b border-amber-200/70 pb-3">
                    <Lightbulb className="w-5 h-5 text-amber-600" />
                    <span>Everyday Analogy &amp; Intuitive Mental Model</span>
                  </div>
                  <p className="text-amber-950 text-sm sm:text-base leading-relaxed">
                    {renderCleanText(analogyText)}
                  </p>
                </div>
              )}

              {/* 4. Under-The-Hood Engine Mechanics */}
              {(mechanicsSteps.length > 0 || mechanicsExp) && (
                <div className="bg-white border border-slate-200 rounded-2xl p-6 space-y-4 shadow-2xs">
                  <div className="flex items-center gap-2.5 text-slate-900 font-bold text-base border-b border-slate-100 pb-3">
                    <Settings className="w-5 h-5 text-cyan-600" />
                    <span>Internal Engine Mechanics &amp; Execution Lifecycle</span>
                  </div>
                  {mechanicsExp && (
                    <p className="text-slate-700 text-sm sm:text-base leading-relaxed">
                      {renderCleanText(mechanicsExp)}
                    </p>
                  )}
                  {mechanicsSteps.length > 0 && (
                    <div className="space-y-2.5 pt-1">
                      {mechanicsSteps.map((step: string, sIdx: number) => (
                        <div
                          key={sIdx}
                          className="bg-slate-50 border border-slate-200 rounded-xl p-3.5 flex items-start gap-3 text-slate-800 text-sm"
                        >
                          <span className="w-6 h-6 rounded-lg bg-indigo-50 text-indigo-700 border border-indigo-200 flex items-center justify-center text-xs font-bold shrink-0 mt-0.5">
                            {sIdx + 1}
                          </span>
                          <span className="leading-relaxed">{renderCleanText(step)}</span>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              )}

              {/* 5. Real-World Problem Solved in Production */}
              {problemSolvedText && (
                <div className="bg-emerald-50/60 border border-emerald-200 rounded-2xl p-6 space-y-3">
                  <div className="flex items-center gap-2.5 text-emerald-950 font-bold text-base border-b border-emerald-200/70 pb-3">
                    <ShieldCheck className="w-5 h-5 text-emerald-600" />
                    <span>Enterprise Problem Solved &amp; Production Reliability</span>
                  </div>
                  <p className="text-emerald-950 text-sm sm:text-base leading-relaxed">
                    {renderCleanText(problemSolvedText)}
                  </p>
                </div>
              )}

              {/* 6. Line-by-Line Code Anatomy & Implementation Breakdown */}
              {codeAnatomy.length > 0 && (
                <div className="bg-white border border-slate-200 rounded-2xl p-6 space-y-4 shadow-2xs">
                  <div className="flex items-center gap-2.5 text-slate-900 font-bold text-base border-b border-slate-100 pb-3">
                    <Microscope className="w-5 h-5 text-indigo-600" />
                    <span>Line-by-Line Code Anatomy &amp; Design Decisions</span>
                  </div>
                  <div className="space-y-2.5">
                    {codeAnatomy.map((item: string, cIdx: number) => (
                      <div
                        key={cIdx}
                        className="bg-slate-50 border border-slate-200 rounded-xl p-3 flex items-start gap-3 text-slate-800 text-xs sm:text-sm font-mono"
                      >
                        <span className="text-indigo-600 font-bold shrink-0 mt-0.5">•</span>
                        <span className="leading-relaxed">{renderCleanText(item)}</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* 7. Production Failure Modes & Anti-Patterns */}
              {failureModes.length > 0 && (
                <div className="bg-rose-50/50 border border-rose-200 rounded-2xl p-6 space-y-4">
                  <div className="flex items-center gap-2.5 text-rose-950 font-bold text-base border-b border-rose-200/70 pb-3">
                    <AlertTriangle className="w-5 h-5 text-rose-600" />
                    <span>Common Failure Modes, Anti-Patterns &amp; Defensive Coding</span>
                  </div>
                  <div className="space-y-2.5">
                    {failureModes.map((item: string, fIdx: number) => (
                      <div
                        key={fIdx}
                        className="bg-white border border-rose-200 rounded-xl p-3.5 flex items-start gap-3 text-rose-950 text-xs sm:text-sm"
                      >
                        <XCircle className="w-4 h-4 text-rose-600 shrink-0 mt-0.5" />
                        <span className="leading-relaxed">{renderCleanText(item)}</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* 8. Architectural Trade-offs & Complexity Matrix */}
              {tradeoffs && (
                <div className="bg-white border border-slate-200 rounded-2xl p-6 space-y-4 shadow-2xs">
                  <div className="flex items-center gap-2.5 text-slate-900 font-bold text-base border-b border-slate-100 pb-3">
                    <Scale className="w-5 h-5 text-cyan-600" />
                    <span>Architectural Trade-offs &amp; Complexity Matrix</span>
                  </div>
                  <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs font-mono">
                    <div className="bg-slate-50 p-3 rounded-xl border border-slate-200">
                      <span className="text-slate-500 block text-[10px] uppercase font-bold">Time Complexity</span>
                      <span className="text-slate-900 font-bold">{tradeoffs.time_complexity || "O(1) amortized"}</span>
                    </div>
                    <div className="bg-slate-50 p-3 rounded-xl border border-slate-200">
                      <span className="text-slate-500 block text-[10px] uppercase font-bold">Space Complexity</span>
                      <span className="text-slate-900 font-bold">{tradeoffs.space_complexity || "O(N) memory"}</span>
                    </div>
                    <div className="bg-slate-50 p-3 rounded-xl border border-slate-200">
                      <span className="text-slate-500 block text-[10px] uppercase font-bold">Cache Hit Rate</span>
                      <span className="text-emerald-700 font-bold">{tradeoffs.cache_locality || "High / Contiguous"}</span>
                    </div>
                    <div className="bg-slate-50 p-3 rounded-xl border border-slate-200">
                      <span className="text-slate-500 block text-[10px] uppercase font-bold">Concurrency</span>
                      <span className="text-indigo-700 font-bold">{tradeoffs.concurrency || "Lock-Free / Safe"}</span>
                    </div>
                  </div>
                </div>
              )}

              {/* 9. Senior Engineer Interview Deep-Dive */}
              {interviewQA.length > 0 && (
                <div className="bg-white border border-slate-200 rounded-2xl p-6 space-y-4 shadow-2xs">
                  <div className="flex items-center gap-2.5 text-slate-900 font-bold text-base border-b border-slate-100 pb-3">
                    <Briefcase className="w-5 h-5 text-amber-600" />
                    <span>Senior Engineer &amp; Architect Interview Deep-Dive</span>
                  </div>
                  <div className="space-y-3">
                    {interviewQA.map((qa: any, qIdx: number) => (
                      <div key={qIdx} className="bg-slate-50 border border-slate-200 rounded-xl p-4 space-y-2">
                        <div className="text-xs sm:text-sm font-bold text-amber-900 flex items-start gap-2">
                          <span className="text-amber-600 shrink-0">Q{qIdx + 1}:</span>
                          <span>{qa.question}</span>
                        </div>
                        <div className="text-xs sm:text-sm text-slate-700 leading-relaxed border-t border-slate-200 pt-2">
                          <span className="text-slate-500 text-[10px] uppercase block mb-1 font-semibold">Architectural Answer:</span>
                          <p>{renderCleanText(qa.answer)}</p>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* 10. Key Takeaway & Mental Model Box */}
              <div className="bg-indigo-50/70 border border-indigo-200 rounded-2xl p-5 space-y-2 text-xs sm:text-sm text-indigo-950">
                <span className="font-bold uppercase tracking-wider block text-indigo-800">
                  Key Takeaway &amp; Mental Model: {concept.title}
                </span>
                <p className="leading-relaxed text-sm sm:text-base text-indigo-950">
                  {renderCleanText(
                    takeawayBlock?.content ||
                      `Mastering ${concept.title} enables you to reason about system architecture from first principles. Always enforce clear invariants and verify internal engine mechanics in production.`
                  )}
                </p>
              </div>

              <div className="pt-2 flex justify-end">
                <button
                  onClick={() => setActivePillar("example")}
                  className="px-5 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-700 text-white font-bold text-xs sm:text-sm transition flex items-center gap-2 shadow-xs"
                >
                  <span>Next: View Working Example</span>
                  <ArrowRight className="w-4 h-4" />
                </button>
              </div>
            </div>
          )}

          {/* PILLAR 2: EXAMPLE */}
          {activePillar === "example" && (
            <div className="space-y-6 animate-in fade-in duration-150">
              <div className="flex items-center gap-2 text-indigo-700 font-bold uppercase text-xs tracking-wider">
                <span className="w-2.5 h-2.5 rounded-full bg-indigo-600" />
                <span>Working Example &amp; Line-by-Line Mechanics</span>
              </div>

              {/* Visualizer Discoverability Banner */}
              {resolvedVis && (
                <div className="bg-gradient-to-r from-violet-500/10 via-indigo-500/10 to-transparent border border-violet-200/80 rounded-2xl p-4 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3 shadow-2xs">
                  <div className="flex items-start sm:items-center gap-3">
                    <div className="w-10 h-10 rounded-xl bg-violet-600 text-white flex items-center justify-center shrink-0 shadow-xs">
                      <Sparkles className="w-5 h-5" />
                    </div>
                    <div>
                      <div className="flex items-center gap-2">
                        <span className="text-xs font-bold uppercase tracking-wider text-violet-700">Step Through Code Visually</span>
                        <span className="text-[10px] px-2 py-0.5 rounded-full bg-violet-100 text-violet-800 font-semibold border border-violet-200 uppercase">
                          {resolvedVis.meta.kind === "3d" ? "Interactive 3D" : "Interactive Simulation"}
                        </span>
                      </div>
                      <h4 className="text-sm font-extrabold text-slate-900 mt-0.5">
                        {resolvedVis.title}
                      </h4>
                      <p className="text-xs text-slate-600 line-clamp-1">
                        Step through runtime states, memory allocations, and execution mechanics interactively.
                      </p>
                    </div>
                  </div>
                  <button
                    onClick={() => setActivePillar("visualizer")}
                    className="px-4 py-2 rounded-xl bg-violet-600 hover:bg-violet-700 text-white font-bold text-xs shadow-xs transition flex items-center gap-1.5 shrink-0 self-end sm:self-auto cursor-pointer"
                  >
                    <span>Launch Visualizer</span>
                    <ArrowRight className="w-3.5 h-3.5" />
                  </button>
                </div>
              )}

              {exampleBlocks.length > 0 ? (
                exampleBlocks.map((b: any, idx: number) => (
                  <div key={idx} className="bg-white border border-slate-200 rounded-2xl p-6 space-y-4 shadow-2xs">
                    <div className="flex items-center justify-between">
                      <h4 className="font-bold text-slate-900 text-base">{b.title}</h4>
                      {b.code && (
                        <button
                          onClick={() => handleCopyCode(b.code)}
                          className="px-3 py-1 rounded-lg bg-white hover:bg-slate-50 text-slate-700 text-xs font-semibold border border-slate-200 transition shadow-2xs flex items-center gap-1.5"
                        >
                          {copiedCode ? (
                            <>
                              <Check className="w-3.5 h-3.5 text-emerald-600" />
                              <span>Copied</span>
                            </>
                          ) : (
                            <>
                              <Copy className="w-3.5 h-3.5 text-slate-500" />
                              <span>Copy Code</span>
                            </>
                          )}
                        </button>
                      )}
                    </div>
                    <p className="text-slate-600 text-sm">{b.explanation}</p>
                    {b.code && (
                      <div className="bg-slate-50 border border-slate-200 rounded-xl p-4 font-mono text-xs sm:text-sm text-slate-900 overflow-x-auto shadow-2xs">
                        <pre>{b.code}</pre>
                      </div>
                    )}
                    {b.output && (
                      <div className="bg-slate-100/70 border border-slate-200 rounded-xl p-3 font-mono text-xs text-slate-700">
                        <span className="text-slate-500 block mb-1 uppercase tracking-wider text-[10px] font-bold">
                          Expected Console Output:
                        </span>
                        <pre className="text-emerald-700 font-semibold">{b.output}</pre>
                      </div>
                    )}
                  </div>
                ))
              ) : programBlocks.length > 0 ? (
                programBlocks.map((b: any, idx: number) => (
                  <div key={idx} className="bg-white border border-slate-200 rounded-2xl p-6 space-y-4 shadow-2xs">
                    <h4 className="font-bold text-slate-900 text-base">{b.title}</h4>
                    <p className="text-slate-600 text-xs sm:text-sm"><strong className="text-indigo-600">Goal:</strong> {b.goal}</p>
                    <div className="bg-slate-50 border border-slate-200 rounded-xl p-4 font-mono text-xs sm:text-sm text-slate-900 overflow-x-auto shadow-2xs">
                      <pre>{b.code}</pre>
                    </div>
                    <div className="bg-slate-100/70 border border-slate-200 rounded-xl p-3 font-mono text-xs text-slate-700">
                      <span className="text-slate-500 block mb-1 uppercase tracking-wider text-[10px] font-bold">
                        Expected Output:
                      </span>
                      <pre className="text-emerald-700 font-semibold">{b.expected_output}</pre>
                    </div>
                  </div>
                ))
              ) : (
                <div className="bg-white border border-slate-200 rounded-2xl p-6 space-y-4 shadow-2xs">
                  <h4 className="font-bold text-slate-900 text-base">Example Syntax: {concept.title}</h4>
                  <div className="bg-slate-50 border border-slate-200 rounded-xl p-4 font-mono text-xs sm:text-sm text-slate-900 overflow-x-auto">
                    <pre>{defaultStarter}</pre>
                  </div>
                </div>
              )}

              <div className="pt-2 flex justify-between items-center">
                <button
                  onClick={() => setActivePillar("theory")}
                  className="px-4 py-2 rounded-xl bg-white hover:bg-slate-50 text-slate-700 border border-slate-200 font-semibold text-xs sm:text-sm transition flex items-center gap-1.5"
                >
                  <ArrowLeft className="w-4 h-4" />
                  <span>Back to Theory</span>
                </button>
                <div className="flex items-center gap-2">
                  {resolvedVis && (
                    <button
                      onClick={() => setActivePillar("visualizer")}
                      className="px-4 py-2.5 rounded-xl bg-violet-600 hover:bg-violet-700 text-white font-bold text-xs sm:text-sm transition flex items-center gap-1.5 shadow-xs"
                    >
                      <Sparkles className="w-4 h-4" />
                      <span>Next: Visual Learning</span>
                      <ArrowRight className="w-4 h-4" />
                    </button>
                  )}
                  <button
                    onClick={() => setActivePillar("problem")}
                    className={`px-4 py-2.5 rounded-xl font-bold text-xs sm:text-sm transition flex items-center gap-1.5 ${
                      resolvedVis
                        ? "bg-slate-100 hover:bg-slate-200 text-slate-700 border border-slate-200"
                        : "bg-emerald-600 hover:bg-emerald-700 text-white shadow-xs"
                    }`}
                  >
                    <span>Hands-on Challenge</span>
                    <ArrowRight className="w-4 h-4" />
                  </button>
                </div>
              </div>
            </div>
          )}

          {/* PILLAR 3: VISUAL LEARNING */}
          {activePillar === "visualizer" && (
            <div className="space-y-6 animate-in fade-in duration-150">
              {resolvedVis ? (
                <>
                  <div className="bg-gradient-to-r from-violet-50 via-indigo-50/70 to-white text-slate-900 rounded-2xl p-5 shadow-xs border border-violet-200">
                    <div className="flex flex-wrap items-center justify-between gap-3">
                      <div>
                        <div className="flex items-center gap-2 mb-1">
                          <span className="text-[10px] font-bold uppercase tracking-wider px-2.5 py-0.5 rounded-full bg-violet-100 text-violet-800 border border-violet-200">
                            Pillar 3 · Visual Learning
                          </span>
                          <span className="text-[10px] font-bold uppercase tracking-wider px-2 py-0.5 rounded-full bg-white text-indigo-700 border border-indigo-200">
                            {resolvedVis.meta.kind === "3d" ? "Interactive 3D Model" : "Interactive Simulation"}
                          </span>
                          <span className="text-[10px] font-mono px-2 py-0.5 rounded-md bg-slate-100 text-slate-700 border border-slate-200">
                            ID: {resolvedVis.visualizerId}
                          </span>
                        </div>
                        <h3 className="text-lg sm:text-xl font-extrabold tracking-tight text-slate-900">
                          {resolvedVis.title}
                        </h3>
                        <p className="text-xs sm:text-sm text-slate-600 mt-1 max-w-3xl leading-relaxed">
                          {resolvedVis.altText || resolvedVis.meta.description}
                        </p>
                      </div>
                      <div className="flex items-center gap-2">
                        <button
                          onClick={() => setActivePillar("theory")}
                          className="px-3 py-1.5 rounded-lg bg-white hover:bg-slate-50 text-xs font-semibold text-slate-700 border border-slate-200 shadow-2xs transition flex items-center gap-1"
                        >
                          <BookOpen className="w-3.5 h-3.5 text-indigo-600" />
                          <span>Theory</span>
                        </button>
                        <button
                          onClick={() => setActivePillar("example")}
                          className="px-3 py-1.5 rounded-lg bg-white hover:bg-slate-50 text-xs font-semibold text-slate-700 border border-slate-200 shadow-2xs transition flex items-center gap-1"
                        >
                          <Code2 className="w-3.5 h-3.5 text-indigo-600" />
                          <span>Code</span>
                        </button>
                      </div>
                    </div>
                  </div>

                  {/* Visualizer Host Container */}
                  <div className="rounded-2xl border border-slate-200 overflow-hidden bg-white shadow-xs">
                    <VisualizerHost
                      visualizerId={resolvedVis.visualizerId}
                      params={resolvedVis.params}
                      steps={resolvedVis.steps}
                      altText={resolvedVis.altText}
                      title={resolvedVis.title}
                    />
                  </div>

                  {/* Navigation footer */}
                  <div className="pt-2 flex justify-between items-center">
                    <button
                      onClick={() => setActivePillar("example")}
                      className="px-4 py-2 rounded-xl bg-white hover:bg-slate-50 text-slate-700 border border-slate-200 font-semibold text-xs sm:text-sm transition flex items-center gap-1.5"
                    >
                      <ArrowLeft className="w-4 h-4" />
                      <span>Back to Code Example</span>
                    </button>
                    <button
                      onClick={() => setActivePillar("problem")}
                      className="px-5 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-xs sm:text-sm shadow-xs transition flex items-center gap-1.5"
                    >
                      <span>Proceed to Hands-on Challenge</span>
                      <ArrowRight className="w-4 h-4" />
                    </button>
                  </div>
                </>
              ) : (
                <div className="text-center py-16 px-4 bg-slate-50 rounded-2xl border border-slate-200 space-y-4">
                  <div className="w-12 h-12 rounded-2xl bg-indigo-50 border border-indigo-200 text-indigo-600 mx-auto flex items-center justify-center">
                    <Sparkles className="w-6 h-6" />
                  </div>
                  <h3 className="text-lg font-bold text-slate-900">
                    Conceptual Topic Focus
                  </h3>
                  <p className="text-sm text-slate-500 max-w-md mx-auto">
                    This unit focuses on formal theory, syntax specifications, and direct challenge execution. Explore the full textbook chapter or proceed directly to the code challenge.
                  </p>
                  <div className="flex justify-center gap-3 pt-2">
                    <button
                      onClick={() => setActivePillar("theory")}
                      className="px-4 py-2 rounded-xl bg-white border border-slate-200 text-slate-700 font-semibold text-xs hover:bg-slate-50 transition"
                    >
                      Read Theory Deep-Dive
                    </button>
                    <button
                      onClick={() => setActivePillar("problem")}
                      className="px-4 py-2 rounded-xl bg-emerald-600 text-white font-semibold text-xs hover:bg-emerald-700 transition"
                    >
                      Start Hands-on Challenge
                    </button>
                  </div>
                </div>
              )}
            </div>
          )}

          {/* PILLAR 4: REAL PROBLEM (Sandboxed CodeRunner & Auto-Grader) */}
          {activePillar === "problem" && (
            <div className="space-y-6 animate-in fade-in duration-150">
              <div className="flex items-center gap-2 text-emerald-700 font-bold uppercase text-xs tracking-wider">
                <span className="w-2.5 h-2.5 rounded-full bg-emerald-600" />
                <span>Hands-on Coding Challenge &amp; Auto-Grader</span>
              </div>

              {/* Problem Statement Card */}
              <div className="bg-white border border-slate-200 rounded-2xl p-6 space-y-3 shadow-2xs">
                <div className="flex items-center justify-between">
                  <h4 className="text-base font-bold text-slate-900">
                    {programBlock?.title || `Coding Challenge: ${concept.title}`}
                  </h4>
                  <span className="text-xs font-mono px-2.5 py-0.5 rounded-full bg-emerald-50 border border-emerald-200 text-emerald-800 font-medium">
                    {sandboxLabel}
                  </span>
                </div>
                <p className="text-slate-700 text-sm leading-relaxed">
                  {programBlock?.goal ||
                    task?.statement ||
                    `Write a clean, production-grade solution demonstrating ${concept.title}. Your program must run without syntax errors and produce exact expected output.`}
                </p>
                {(programBlock?.expected_output || task?.verification_criteria) && (
                  <div className="bg-slate-50 p-3 rounded-xl border border-slate-200 text-xs text-slate-700">
                    <span className="font-bold text-emerald-700">Acceptance Criteria: </span>
                    {programBlock?.expected_output
                      ? `Must execute cleanly and produce output matching: "${programBlock.expected_output}"`
                      : task?.verification_criteria}
                  </div>
                )}
              </div>

              {/* Hints Accordion */}
              <div className="space-y-2">
                <div className="flex items-center justify-between text-xs text-slate-500 font-medium">
                  <span className="font-semibold uppercase tracking-wider">Progressive Guidance</span>
                  <span>Unlocked: {unlockedHintIndex} of {hints.length}</span>
                </div>
                <div className="space-y-2">
                  {hints.map((hintText, idx) => {
                    const isUnlocked = idx < unlockedHintIndex;
                    return (
                      <div
                        key={idx}
                        className={`p-3 rounded-xl border text-xs transition ${
                          isUnlocked
                            ? "bg-amber-50/80 border-amber-200 text-amber-950"
                            : "bg-slate-50 border-slate-200 text-slate-500"
                        }`}
                      >
                        <div className="flex items-center justify-between">
                          <span className="font-bold">Hint {idx + 1}</span>
                          {!isUnlocked && idx === unlockedHintIndex && (
                            <button
                              onClick={() => setUnlockedHintIndex((i) => i + 1)}
                              className="px-2.5 py-1 rounded-lg bg-amber-600 hover:bg-amber-700 text-white font-bold text-[11px] transition shadow-2xs"
                            >
                              Unlock Hint {idx + 1}
                            </button>
                          )}
                        </div>
                        {isUnlocked && <p className="mt-1.5 whitespace-pre-line leading-relaxed">{hintText}</p>}
                      </div>
                    );
                  })}
                </div>
              </div>

              {/* Code Editor */}
              <div className="space-y-2">
                <div className="flex items-center justify-between text-xs text-slate-600">
                  <span className="font-bold uppercase tracking-wider text-slate-700">Solution Code Editor</span>
                  <span className="font-mono text-indigo-600 font-medium">{sandboxLabel}</span>
                </div>

                <div className="relative rounded-2xl overflow-hidden border border-slate-300 bg-white shadow-2xs">
                  <textarea
                    rows={10}
                    value={studentCode}
                    onChange={(e) => setStudentCode(e.target.value)}
                    spellCheck={false}
                    className="w-full bg-white text-slate-900 font-mono text-xs sm:text-sm p-4 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 resize-y leading-relaxed"
                  />
                </div>
              </div>

              {/* Action Buttons */}
              <div className="flex flex-wrap items-center justify-between gap-3 pt-1">
                {isSpreadsheetGuided ? (
                  <button
                    disabled={isRunning || isGrading || !studentCode.trim()}
                    onClick={handleGradeCode}
                    className="px-6 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 disabled:opacity-50 text-white font-bold text-xs sm:text-sm transition flex items-center gap-2 shadow-xs cursor-pointer"
                  >
                    <Send className="w-3.5 h-3.5" />
                    <span>{isGrading ? "Saving Formula Draft..." : "Save Formula Draft & Compare Reference"}</span>
                  </button>
                ) : (
                  <div className="flex items-center gap-3">
                    <button
                      disabled={isRunning || isGrading}
                      onClick={handleRunCode}
                      className="px-5 py-2.5 rounded-xl bg-white hover:bg-slate-50 disabled:opacity-50 text-slate-700 font-bold text-xs sm:text-sm transition flex items-center gap-2 border border-slate-300 shadow-2xs"
                    >
                      <Play className="w-3.5 h-3.5 text-slate-600" />
                      <span>{isRunning ? "Running in Sandbox..." : "Run Code"}</span>
                    </button>

                    <button
                      disabled={isRunning || isGrading}
                      onClick={handleGradeCode}
                      className="px-6 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 disabled:opacity-50 text-white font-bold text-xs sm:text-sm transition flex items-center gap-2 shadow-xs"
                    >
                      <Send className="w-3.5 h-3.5" />
                      <span>{isGrading ? "Auto-Grading..." : "Auto-Grade & Submit"}</span>
                    </button>
                  </div>
                )}

                {gradeResult?.passed && (
                  <span className="px-3 py-1 rounded-full bg-emerald-50 border border-emerald-300 text-emerald-800 text-xs font-bold flex items-center gap-1.5 shadow-2xs">
                    <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600" />
                    <span>Passed! Score: {gradeResult.score}%</span>
                  </span>
                )}
              </div>

              {/* Terminal Console Output */}
              {terminalOutput && (
                <div className="bg-slate-50 border border-slate-200 rounded-2xl p-4 font-mono text-xs space-y-2 shadow-2xs">
                  <div className="flex items-center justify-between text-slate-500 text-[11px] uppercase tracking-wider pb-1 border-b border-slate-200">
                    <span className="flex items-center gap-1.5 font-bold">
                      <Terminal className="w-3.5 h-3.5" />
                      <span>Terminal Console</span>
                    </span>
                    <span className={terminalOutput.status === "error" ? "text-rose-600 font-bold" : "text-emerald-700 font-bold"}>
                      Status: {terminalOutput.status}
                    </span>
                  </div>
                  {terminalOutput.stdout && (
                    <div>
                      <span className="text-slate-500 block text-[10px] font-bold">STDOUT:</span>
                      <pre className="text-slate-800 whitespace-pre-wrap">{terminalOutput.stdout}</pre>
                    </div>
                  )}
                  {terminalOutput.stderr && (
                    <div>
                      <span className="text-rose-600 block text-[10px] font-bold">STDERR:</span>
                      <pre className="text-rose-700 whitespace-pre-wrap">{terminalOutput.stderr}</pre>
                    </div>
                  )}
                </div>
              )}

              {/* Grading Feedback Results */}
              {gradeResult && (
                <div
                  className={`p-5 rounded-2xl border space-y-3 font-mono text-xs shadow-xs ${
                    gradeResult.passed
                      ? "bg-emerald-50 border-emerald-300 text-emerald-950"
                      : "bg-rose-50 border-rose-300 text-rose-950"
                  }`}
                >
                  <div className="flex items-center justify-between">
                    <span className="font-bold text-sm inline-flex items-center gap-1.5">
                      {gradeResult.passed ? (
                        <>
                          <CheckCircle2 className="w-4 h-4 text-emerald-600" />
                          <span>Test Passed!</span>
                        </>
                      ) : (
                        <>
                          <AlertCircle className="w-4 h-4 text-rose-600" />
                          <span>Test Failed</span>
                        </>
                      )}
                    </span>
                    <span className="font-bold text-sm">Score: {gradeResult.score}%</span>
                  </div>
                  <p className="font-sans text-sm leading-relaxed">{gradeResult.feedback}</p>

                  {gradeResult.expected_output && (
                    <div className="space-y-1 pt-1 border-t border-slate-200">
                      <span className="text-slate-600 block text-[10px] uppercase font-bold">Expected Output:</span>
                      <pre className="bg-white p-2.5 rounded-lg border border-slate-200 text-slate-800">
                        {gradeResult.expected_output}
                      </pre>
                    </div>
                  )}

                  {gradeResult.actual_output && !gradeResult.passed && (
                    <div className="space-y-1">
                      <span className="text-rose-700 block text-[10px] uppercase font-bold">Your Output:</span>
                      <pre className="bg-white p-2.5 rounded-lg border border-rose-200 text-rose-800">
                        {gradeResult.actual_output}
                      </pre>
                    </div>
                  )}

                  {gradeResult.reference_solution && (
                    <div className="space-y-1 pt-2 border-t border-slate-200">
                      <span className="text-emerald-800 font-bold block text-[10px] uppercase">
                        Reference Solution:
                      </span>
                      <pre className="bg-white p-3 rounded-lg border border-emerald-300 text-emerald-950 overflow-x-auto">
                        {gradeResult.reference_solution}
                      </pre>
                    </div>
                  )}
                </div>
              )}

              <div className="pt-2 flex justify-between">
                <button
                  onClick={() => setActivePillar(resolvedVis ? "visualizer" : "example")}
                  className="px-4 py-2 rounded-xl bg-white hover:bg-slate-50 text-slate-700 border border-slate-200 font-semibold text-xs sm:text-sm transition flex items-center gap-1.5"
                >
                  <ArrowLeft className="w-4 h-4" />
                  <span>{resolvedVis ? "Back to Visual Learning" : "Back to Code Example"}</span>
                </button>
                <button
                  onClick={onClose}
                  className="px-6 py-2.5 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-700 font-bold text-xs sm:text-sm transition border border-slate-200"
                >
                  Close &amp; Return to Syllabus
                </button>
              </div>
            </div>
          )}

        </div>
      </div>
    </div>
  );
}
