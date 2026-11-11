"use client";

import { useState, useEffect } from "react";
import { Concept, ContentBlock, DayTask } from "@/types/curriculum";
import { curriculumApi } from "@/lib/api";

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
              className="font-bold text-white bg-slate-800/80 px-2 py-0.5 rounded border border-slate-700/80 mr-1.5 inline-block text-xs uppercase tracking-wider"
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
  const [activePillar, setActivePillar] = useState<"theory" | "example" | "problem">("theory");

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

  const isSQL =
    defaultStarter.toLowerCase().includes("select ") ||
    defaultStarter.toLowerCase().includes("create table") ||
    defaultStarter.toLowerCase().includes("create index") ||
    defaultStarter.toLowerCase().includes("from customers");
  const isJavaScript =
    !isSQL && (
      defaultStarter.includes("console.log") ||
      defaultStarter.includes("function") ||
      defaultStarter.includes("const ") ||
      defaultStarter.includes("let ") ||
      defaultStarter.includes("export ")
    );
  const executionLanguage = isSQL ? "sql" : isJavaScript ? "javascript" : "python";
  const sandboxLabel = isSQL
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
    <div className="fixed inset-0 z-50 overflow-y-auto bg-slate-950/80 backdrop-blur-md flex justify-center p-2 sm:p-6 animate-in fade-in duration-200">
      <div className="bg-slate-900 border border-slate-700/80 rounded-3xl w-full max-w-5xl max-h-[92vh] flex flex-col shadow-2xl overflow-hidden my-auto">
        
        {/* Header */}
        <div className="px-6 py-4 border-b border-slate-800 bg-slate-900 flex flex-wrap items-center justify-between gap-3 sticky top-0 z-20">
          <div>
            <div className="flex items-center gap-2 mb-1">
              <span className="text-[11px] font-bold uppercase tracking-wider px-2.5 py-0.5 rounded-full bg-indigo-950 border border-indigo-700 text-indigo-300">
                Week {weekNum} • Day {dayNum}
              </span>
              <span className="text-xs text-slate-400 font-medium">
                {dayTitle}
              </span>
              <span className="text-slate-600">•</span>
              <span className="text-xs text-slate-400">
                ⏱️ {concept.estimated_minutes || 25} mins
              </span>
            </div>
            <h2 className="text-xl sm:text-2xl font-extrabold text-white tracking-tight">
              {concept.title}
            </h2>
          </div>

          <div className="flex items-center gap-3">
            <button
              onClick={onClose}
              className="p-2 text-slate-400 hover:text-white rounded-xl hover:bg-slate-800 transition text-lg"
              aria-label="Close"
            >
              ✕
            </button>
          </div>
        </div>

        {/* 3 Pillars Navigation Bar */}
        <div className="bg-slate-950/60 border-b border-slate-800 px-6 py-2.5 flex items-center gap-2 sm:gap-3 overflow-x-auto">
          <button
            onClick={() => setActivePillar("theory")}
            className={`px-4 py-2 rounded-xl text-xs sm:text-sm font-bold flex items-center gap-2 transition whitespace-nowrap ${
              activePillar === "theory"
                ? "bg-blue-600 text-white shadow-md shadow-blue-600/30"
                : "text-slate-400 hover:text-slate-200 hover:bg-slate-800/60"
            }`}
          >
            <span>📖</span>
            <span>1. Theory Deep-Dive (Textbook)</span>
            <span className="text-[10px] bg-blue-500/20 text-blue-300 px-1.5 py-0.5 rounded border border-blue-500/30 uppercase">
              ~8–10 Pages
            </span>
          </button>

          <button
            onClick={() => setActivePillar("example")}
            className={`px-4 py-2 rounded-xl text-xs sm:text-sm font-bold flex items-center gap-2 transition whitespace-nowrap ${
              activePillar === "example"
                ? "bg-indigo-600 text-white shadow-md shadow-indigo-600/30"
                : "text-slate-400 hover:text-slate-200 hover:bg-slate-800/60"
            }`}
          >
            <span>💻</span>
            <span>2. Production Code</span>
          </button>

          <button
            onClick={() => setActivePillar("problem")}
            className={`px-4 py-2 rounded-xl text-xs sm:text-sm font-bold flex items-center gap-2 transition whitespace-nowrap ${
              activePillar === "problem"
                ? "bg-emerald-600 text-white shadow-md shadow-emerald-600/30"
                : "text-slate-400 hover:text-slate-200 hover:bg-slate-800/60"
            }`}
          >
            <span>🎯</span>
            <span>3. Hands-on Challenge</span>
            <span className="text-[10px] bg-emerald-500/20 text-emerald-300 px-1.5 py-0.5 rounded border border-emerald-500/30 uppercase">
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
                <div className="flex items-center gap-2 text-blue-400 font-bold uppercase text-xs tracking-wider">
                  <span className="w-2.5 h-2.5 rounded-full bg-blue-500" />
                  <span>Foundational Theory &amp; Architectural Deep-Dive</span>
                </div>
                <span className="text-xs font-mono text-slate-400 bg-slate-800/80 px-2.5 py-1 rounded-full border border-slate-700/60">
                  Concept ID: {concept.id}
                </span>
              </div>

              {/* 1. Core Architectural Overview (Comprehensive Paragraphs) */}
              <div className="bg-slate-800/50 border border-slate-700/60 rounded-2xl p-6 space-y-4">
                <div className="flex items-center gap-2.5 text-slate-100 font-bold text-base border-b border-slate-700/60 pb-3">
                  <span className="text-blue-400 text-lg">🏛️</span>
                  <span>Core Architecture &amp; Fundamental Principles</span>
                </div>
                <div className="space-y-3.5 text-slate-200 text-sm sm:text-base leading-relaxed">
                  {overviewParagraphs.map((para: string, pIdx: number) => (
                    <p key={pIdx} className="leading-relaxed">
                      {renderCleanText(para)}
                    </p>
                  ))}
                </div>
              </div>

              {/* 2. Formal Theoretical Foundations & Algorithmic Invariants */}
              {formalFoundations.length > 0 && (
                <div className="bg-slate-800/50 border border-slate-700/60 rounded-2xl p-6 space-y-4">
                  <div className="flex items-center gap-2.5 text-slate-100 font-bold text-base border-b border-slate-700/60 pb-3">
                    <span className="text-purple-400 text-lg">📐</span>
                    <span>Formal Invariants &amp; Algorithmic Principles</span>
                  </div>
                  <div className="space-y-3.5 text-slate-200 text-sm sm:text-base leading-relaxed">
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
                <div className="bg-amber-950/20 border border-amber-800/50 rounded-2xl p-6 space-y-3">
                  <div className="flex items-center gap-2.5 text-amber-300 font-bold text-base border-b border-amber-900/50 pb-3">
                    <span className="text-amber-400 text-lg">💡</span>
                    <span>Everyday Analogy &amp; Intuitive Mental Model</span>
                  </div>
                  <p className="text-amber-100/90 text-sm sm:text-base leading-relaxed">
                    {renderCleanText(analogyText)}
                  </p>
                </div>
              )}

              {/* 4. Under-The-Hood Engine Mechanics */}
              {(mechanicsSteps.length > 0 || mechanicsExp) && (
                <div className="bg-slate-800/50 border border-slate-700/60 rounded-2xl p-6 space-y-4">
                  <div className="flex items-center gap-2.5 text-slate-100 font-bold text-base border-b border-slate-700/60 pb-3">
                    <span className="text-cyan-400 text-lg">⚙️</span>
                    <span>Internal Engine Mechanics &amp; Execution Lifecycle</span>
                  </div>
                  {mechanicsExp && (
                    <p className="text-slate-200 text-sm sm:text-base leading-relaxed">
                      {renderCleanText(mechanicsExp)}
                    </p>
                  )}
                  {mechanicsSteps.length > 0 && (
                    <div className="space-y-2.5 pt-1">
                      {mechanicsSteps.map((step: string, sIdx: number) => (
                        <div
                          key={sIdx}
                          className="bg-slate-900/80 border border-slate-800 rounded-xl p-3.5 flex items-start gap-3 text-slate-200 text-sm"
                        >
                          <span className="w-6 h-6 rounded-lg bg-cyan-950 text-cyan-400 border border-cyan-800 flex items-center justify-center text-xs font-bold shrink-0 mt-0.5">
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
                <div className="bg-emerald-950/20 border border-emerald-800/50 rounded-2xl p-6 space-y-3">
                  <div className="flex items-center gap-2.5 text-emerald-300 font-bold text-base border-b border-emerald-900/50 pb-3">
                    <span className="text-emerald-400 text-lg">🛡️</span>
                    <span>Enterprise Problem Solved &amp; Production Reliability</span>
                  </div>
                  <p className="text-emerald-100/90 text-sm sm:text-base leading-relaxed">
                    {renderCleanText(problemSolvedText)}
                  </p>
                </div>
              )}

              {/* 6. Line-by-Line Code Anatomy & Implementation Breakdown */}
              {codeAnatomy.length > 0 && (
                <div className="bg-slate-800/50 border border-slate-700/60 rounded-2xl p-6 space-y-4">
                  <div className="flex items-center gap-2.5 text-slate-100 font-bold text-base border-b border-slate-700/60 pb-3">
                    <span className="text-indigo-400 text-lg">🔬</span>
                    <span>Line-by-Line Code Anatomy &amp; Design Decisions</span>
                  </div>
                  <div className="space-y-2.5">
                    {codeAnatomy.map((item: string, cIdx: number) => (
                      <div
                        key={cIdx}
                        className="bg-slate-900/80 border border-slate-800 rounded-xl p-3 flex items-start gap-3 text-slate-200 text-xs sm:text-sm font-mono"
                      >
                        <span className="text-indigo-400 font-bold shrink-0 mt-0.5">•</span>
                        <span className="leading-relaxed">{renderCleanText(item)}</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* 7. Production Failure Modes & Anti-Patterns */}
              {failureModes.length > 0 && (
                <div className="bg-rose-950/20 border border-rose-800/50 rounded-2xl p-6 space-y-4">
                  <div className="flex items-center gap-2.5 text-rose-300 font-bold text-base border-b border-rose-900/50 pb-3">
                    <span className="text-rose-400 text-lg">⚠️</span>
                    <span>Common Failure Modes, Anti-Patterns &amp; Defensive Coding</span>
                  </div>
                  <div className="space-y-2.5">
                    {failureModes.map((item: string, fIdx: number) => (
                      <div
                        key={fIdx}
                        className="bg-slate-900/80 border border-rose-950/80 rounded-xl p-3.5 flex items-start gap-3 text-slate-200 text-xs sm:text-sm"
                      >
                        <span className="text-rose-400 font-bold shrink-0 mt-0.5">✕</span>
                        <span className="leading-relaxed">{renderCleanText(item)}</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* 8. Architectural Trade-offs & Complexity Matrix */}
              {tradeoffs && (
                <div className="bg-slate-800/50 border border-slate-700/60 rounded-2xl p-6 space-y-4">
                  <div className="flex items-center gap-2.5 text-slate-100 font-bold text-base border-b border-slate-700/60 pb-3">
                    <span className="text-cyan-400 text-lg">⚖️</span>
                    <span>Architectural Trade-offs &amp; Complexity Matrix</span>
                  </div>
                  <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs font-mono">
                    <div className="bg-slate-900/80 p-3 rounded-xl border border-slate-800">
                      <span className="text-slate-500 block text-[10px] uppercase">Time Complexity</span>
                      <span className="text-white font-bold">{tradeoffs.time_complexity || "O(1) amortized"}</span>
                    </div>
                    <div className="bg-slate-900/80 p-3 rounded-xl border border-slate-800">
                      <span className="text-slate-500 block text-[10px] uppercase">Space Complexity</span>
                      <span className="text-white font-bold">{tradeoffs.space_complexity || "O(N) memory"}</span>
                    </div>
                    <div className="bg-slate-900/80 p-3 rounded-xl border border-slate-800">
                      <span className="text-slate-500 block text-[10px] uppercase">Cache Hit Rate</span>
                      <span className="text-emerald-400 font-bold">{tradeoffs.cache_locality || "High / Contiguous"}</span>
                    </div>
                    <div className="bg-slate-900/80 p-3 rounded-xl border border-slate-800">
                      <span className="text-slate-500 block text-[10px] uppercase">Concurrency</span>
                      <span className="text-indigo-400 font-bold">{tradeoffs.concurrency || "Lock-Free / Safe"}</span>
                    </div>
                  </div>
                </div>
              )}

              {/* 9. Senior Engineer Interview Deep-Dive */}
              {interviewQA.length > 0 && (
                <div className="bg-slate-800/50 border border-slate-700/60 rounded-2xl p-6 space-y-4">
                  <div className="flex items-center gap-2.5 text-slate-100 font-bold text-base border-b border-slate-700/60 pb-3">
                    <span className="text-amber-400 text-lg">💼</span>
                    <span>Senior Engineer &amp; Architect Interview Deep-Dive</span>
                  </div>
                  <div className="space-y-3">
                    {interviewQA.map((qa: any, qIdx: number) => (
                      <div key={qIdx} className="bg-slate-900/80 border border-slate-800 rounded-xl p-4 space-y-2">
                        <div className="text-xs sm:text-sm font-bold text-amber-300 flex items-start gap-2">
                          <span className="text-amber-500 shrink-0">Q{qIdx + 1}:</span>
                          <span>{qa.question}</span>
                        </div>
                        <div className="text-xs sm:text-sm text-slate-300 leading-relaxed border-t border-slate-800/80 pt-2">
                          <span className="text-slate-500 text-[10px] uppercase block mb-1">Architectural Answer:</span>
                          <p>{renderCleanText(qa.answer)}</p>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* 10. Key Takeaway & Mental Model Box */}
              <div className="bg-blue-950/30 border border-blue-900/60 rounded-2xl p-5 space-y-2 text-xs sm:text-sm text-blue-200">
                <span className="font-bold uppercase tracking-wider block text-blue-400">
                  Key Takeaway &amp; Mental Model: {concept.title}
                </span>
                <p className="leading-relaxed text-sm sm:text-base text-blue-100">
                  {renderCleanText(
                    takeawayBlock?.content ||
                      `Mastering ${concept.title} enables you to reason about system architecture from first principles. Always enforce clear invariants and verify internal engine mechanics in production.`
                  )}
                </p>
              </div>

              <div className="pt-2 flex justify-end">
                <button
                  onClick={() => setActivePillar("example")}
                  className="px-5 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white font-bold text-xs sm:text-sm transition flex items-center gap-2 shadow-md"
                >
                  <span>Next: View Working Example</span>
                  <span>→</span>
                </button>
              </div>
            </div>
          )}

          {/* PILLAR 2: EXAMPLE */}
          {activePillar === "example" && (
            <div className="space-y-6 animate-in fade-in duration-150">
              <div className="flex items-center gap-2 text-indigo-400 font-bold uppercase text-xs tracking-wider">
                <span className="w-2.5 h-2.5 rounded-full bg-indigo-500" />
                <span>Working Example &amp; Line-by-Line Mechanics</span>
              </div>

              {exampleBlocks.length > 0 ? (
                exampleBlocks.map((b: any, idx: number) => (
                  <div key={idx} className="bg-slate-800/50 border border-slate-700/60 rounded-2xl p-6 space-y-4">
                    <div className="flex items-center justify-between">
                      <h4 className="font-bold text-white text-base">{b.title}</h4>
                      {b.code && (
                        <button
                          onClick={() => handleCopyCode(b.code)}
                          className="px-3 py-1 rounded-lg bg-slate-700 hover:bg-slate-600 text-slate-200 text-xs font-semibold transition"
                        >
                          {copiedCode ? "✓ Copied" : "Copy Code"}
                        </button>
                      )}
                    </div>
                    <p className="text-slate-300 text-sm">{b.explanation}</p>
                    {b.code && (
                      <div className="bg-slate-950 border border-slate-800 rounded-xl p-4 font-mono text-xs sm:text-sm text-cyan-300 overflow-x-auto shadow-inner">
                        <pre>{b.code}</pre>
                      </div>
                    )}
                    {b.output && (
                      <div className="bg-slate-950/80 border border-slate-800 rounded-xl p-3 font-mono text-xs text-slate-300">
                        <span className="text-slate-500 block mb-1 uppercase tracking-wider text-[10px] font-bold">
                          Expected Console Output:
                        </span>
                        <pre className="text-emerald-400">{b.output}</pre>
                      </div>
                    )}
                  </div>
                ))
              ) : programBlocks.length > 0 ? (
                programBlocks.map((b: any, idx: number) => (
                  <div key={idx} className="bg-slate-800/50 border border-slate-700/60 rounded-2xl p-6 space-y-4">
                    <h4 className="font-bold text-white text-base">{b.title}</h4>
                    <p className="text-slate-300 text-xs sm:text-sm"><strong className="text-indigo-400">Goal:</strong> {b.goal}</p>
                    <div className="bg-slate-950 border border-slate-800 rounded-xl p-4 font-mono text-xs sm:text-sm text-cyan-300 overflow-x-auto shadow-inner">
                      <pre>{b.code}</pre>
                    </div>
                    <div className="bg-slate-950/80 border border-slate-800 rounded-xl p-3 font-mono text-xs text-slate-300">
                      <span className="text-slate-500 block mb-1 uppercase tracking-wider text-[10px] font-bold">
                        Expected Output:
                      </span>
                      <pre className="text-emerald-400">{b.expected_output}</pre>
                    </div>
                  </div>
                ))
              ) : (
                <div className="bg-slate-800/50 border border-slate-700/60 rounded-2xl p-6 space-y-4">
                  <h4 className="font-bold text-white text-base">Example Syntax: {concept.title}</h4>
                  <div className="bg-slate-950 border border-slate-800 rounded-xl p-4 font-mono text-xs sm:text-sm text-cyan-300 overflow-x-auto">
                    <pre>{defaultStarter}</pre>
                  </div>
                </div>
              )}

              <div className="pt-2 flex justify-between">
                <button
                  onClick={() => setActivePillar("theory")}
                  className="px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-300 font-semibold text-xs sm:text-sm transition"
                >
                  ← Back to Theory
                </button>
                <button
                  onClick={() => setActivePillar("problem")}
                  className="px-5 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white font-bold text-xs sm:text-sm transition flex items-center gap-2 shadow-md"
                >
                  <span>Next: Solve Hands-on Challenge</span>
                  <span>→</span>
                </button>
              </div>
            </div>
          )}

          {/* PILLAR 4: REAL PROBLEM (Sandboxed CodeRunner & Auto-Grader) */}
          {activePillar === "problem" && (
            <div className="space-y-6 animate-in fade-in duration-150">
              <div className="flex items-center gap-2 text-emerald-400 font-bold uppercase text-xs tracking-wider">
                <span className="w-2.5 h-2.5 rounded-full bg-emerald-500" />
                <span>Hands-on Coding Challenge &amp; Auto-Grader</span>
              </div>

              {/* Problem Statement Card */}
              <div className="bg-slate-800/60 border border-slate-700/80 rounded-2xl p-6 space-y-3">
                <div className="flex items-center justify-between">
                  <h4 className="text-base font-bold text-white">
                    {programBlock?.title || `Coding Challenge: ${concept.title}`}
                  </h4>
                  <span className="text-xs font-mono px-2.5 py-0.5 rounded-full bg-emerald-950 border border-emerald-800 text-emerald-300">
                    {sandboxLabel}
                  </span>
                </div>
                <p className="text-slate-200 text-sm leading-relaxed">
                  {programBlock?.goal ||
                    task?.statement ||
                    `Write a clean, production-grade solution demonstrating ${concept.title}. Your program must run without syntax errors and produce exact expected output.`}
                </p>
                {(programBlock?.expected_output || task?.verification_criteria) && (
                  <div className="bg-slate-900/60 p-3 rounded-xl border border-slate-800 text-xs text-slate-300">
                    <span className="font-bold text-emerald-400">Acceptance Criteria: </span>
                    {programBlock?.expected_output
                      ? `Must execute cleanly and produce output matching: "${programBlock.expected_output}"`
                      : task?.verification_criteria}
                  </div>
                )}
              </div>

              {/* Hints Accordion */}
              <div className="space-y-2">
                <div className="flex items-center justify-between text-xs text-slate-400">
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
                            ? "bg-amber-950/40 border-amber-800/80 text-amber-200"
                            : "bg-slate-900/40 border-slate-800 text-slate-500"
                        }`}
                      >
                        <div className="flex items-center justify-between">
                          <span className="font-bold">Hint {idx + 1}</span>
                          {!isUnlocked && idx === unlockedHintIndex && (
                            <button
                              onClick={() => setUnlockedHintIndex((i) => i + 1)}
                              className="px-2.5 py-0.5 rounded bg-amber-600/80 hover:bg-amber-500 text-white font-bold text-[11px] transition"
                            >
                              Unlock Hint {idx + 1}
                            </button>
                          )}
                        </div>
                        {isUnlocked && <p className="mt-1.5 whitespace-pre-line">{hintText}</p>}
                      </div>
                    );
                  })}
                </div>
              </div>

              {/* Code Editor */}
              <div className="space-y-2">
                <div className="flex items-center justify-between text-xs text-slate-400">
                  <span className="font-bold uppercase tracking-wider text-slate-300">Solution Code Editor</span>
                  <span className="font-mono text-cyan-400">{sandboxLabel}</span>
                </div>

                <div className="relative rounded-2xl overflow-hidden border border-slate-700 bg-slate-950 shadow-inner">
                  <textarea
                    rows={10}
                    value={studentCode}
                    onChange={(e) => setStudentCode(e.target.value)}
                    spellCheck={false}
                    className="w-full bg-slate-950 text-cyan-300 font-mono text-xs sm:text-sm p-4 focus:outline-none resize-y leading-relaxed"
                  />
                </div>
              </div>

              {/* Action Buttons */}
              <div className="flex flex-wrap items-center justify-between gap-3 pt-1">
                <div className="flex items-center gap-3">
                  <button
                    disabled={isRunning || isGrading}
                    onClick={handleRunCode}
                    className="px-5 py-2.5 rounded-xl bg-slate-800 hover:bg-slate-700 disabled:opacity-50 text-slate-100 font-bold text-xs sm:text-sm transition flex items-center gap-2 border border-slate-700 shadow-md"
                  >
                    <span>{isRunning ? "Running in Sandbox..." : "▶ Run Code"}</span>
                  </button>

                  <button
                    disabled={isRunning || isGrading}
                    onClick={handleGradeCode}
                    className="px-6 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-500 disabled:opacity-50 text-white font-bold text-xs sm:text-sm transition flex items-center gap-2 shadow-lg shadow-emerald-600/30"
                  >
                    <span>{isGrading ? "Auto-Grading..." : "★ Auto-Grade & Submit"}</span>
                  </button>
                </div>

                {gradeResult?.passed && (
                  <span className="px-3 py-1 rounded-full bg-emerald-950 border border-emerald-700 text-emerald-300 text-xs font-bold flex items-center gap-1.5 animate-pulse">
                    <span>✓ Passed! Score: {gradeResult.score}%</span>
                  </span>
                )}
              </div>

              {/* Terminal Console Output */}
              {terminalOutput && (
                <div className="bg-slate-950 border border-slate-800 rounded-2xl p-4 font-mono text-xs space-y-2 shadow-inner">
                  <div className="flex items-center justify-between text-slate-500 text-[11px] uppercase tracking-wider pb-1 border-b border-slate-800">
                    <span>Terminal Console</span>
                    <span className={terminalOutput.status === "error" ? "text-rose-400" : "text-emerald-400"}>
                      Status: {terminalOutput.status}
                    </span>
                  </div>
                  {terminalOutput.stdout && (
                    <div>
                      <span className="text-slate-500 block text-[10px]">STDOUT:</span>
                      <pre className="text-slate-200 whitespace-pre-wrap">{terminalOutput.stdout}</pre>
                    </div>
                  )}
                  {terminalOutput.stderr && (
                    <div>
                      <span className="text-rose-400 block text-[10px]">STDERR:</span>
                      <pre className="text-rose-300 whitespace-pre-wrap">{terminalOutput.stderr}</pre>
                    </div>
                  )}
                </div>
              )}

              {/* Grading Feedback Results */}
              {gradeResult && (
                <div
                  className={`p-5 rounded-2xl border space-y-3 font-mono text-xs shadow-lg ${
                    gradeResult.passed
                      ? "bg-emerald-950/40 border-emerald-700/80 text-emerald-200"
                      : "bg-rose-950/40 border-rose-800 text-rose-200"
                  }`}
                >
                  <div className="flex items-center justify-between">
                    <span className="font-bold text-sm">
                      {gradeResult.passed ? "✓ Test Passed!" : "✗ Test Failed"}
                    </span>
                    <span className="font-bold text-sm">Score: {gradeResult.score}%</span>
                  </div>
                  <p className="font-sans text-sm">{gradeResult.feedback}</p>

                  {gradeResult.expected_output && (
                    <div className="space-y-1 pt-1 border-t border-slate-700/60">
                      <span className="text-slate-400 block text-[10px] uppercase">Expected Output:</span>
                      <pre className="bg-slate-950/80 p-2.5 rounded border border-slate-800 text-cyan-300">
                        {gradeResult.expected_output}
                      </pre>
                    </div>
                  )}

                  {gradeResult.actual_output && !gradeResult.passed && (
                    <div className="space-y-1">
                      <span className="text-rose-400 block text-[10px] uppercase">Your Output:</span>
                      <pre className="bg-slate-950/80 p-2.5 rounded border border-rose-900/60 text-rose-300">
                        {gradeResult.actual_output}
                      </pre>
                    </div>
                  )}

                  {gradeResult.reference_solution && (
                    <div className="space-y-1 pt-2 border-t border-slate-700/60">
                      <span className="text-emerald-400 font-bold block text-[10px] uppercase">
                        Reference Solution:
                      </span>
                      <pre className="bg-slate-950/90 p-3 rounded border border-emerald-800 text-emerald-300 overflow-x-auto">
                        {gradeResult.reference_solution}
                      </pre>
                    </div>
                  )}
                </div>
              )}

              <div className="pt-2 flex justify-between">
                <button
                  onClick={() => setActivePillar("example")}
                  className="px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-300 font-semibold text-xs sm:text-sm transition"
                >
                  ← Back to Code Example
                </button>
                <button
                  onClick={onClose}
                  className="px-6 py-2.5 rounded-xl bg-slate-800 hover:bg-slate-700 text-white font-bold text-xs sm:text-sm transition"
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
