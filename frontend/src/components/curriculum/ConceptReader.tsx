"use client";

import { useState } from "react";
import {
  Concept,
  QuickCheckQuestion,
  QuickCheckQuestionGradedResult,
  ShortLesson,
  GoDeeper,
} from "@/types/curriculum";
import { curriculumApi } from "@/lib/api";
import VisualizerHost from "./visualizers/VisualizerHost";
import WorkingExampleHost from "./examples/WorkingExampleHost";

interface ConceptReaderProps {
  concept: Concept;
  onClose: () => void;
  onCompleted: (conceptId: string, status: string) => void;
}

export default function ConceptReader({ concept, onClose, onCompleted }: ConceptReaderProps) {
  const [selectedAnswers, setSelectedAnswers] = useState<Record<number, number>>({});
  const [gradingResults, setGradingResults] = useState<Record<number, QuickCheckQuestionGradedResult>>({});
  const [submittingQId, setSubmittingQId] = useState<number | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [attemptsCount, setAttemptsCount] = useState(0);

  // Go Deeper expandable toggle and tabs
  const [isGoDeeperOpen, setIsGoDeeperOpen] = useState(false);
  const [activeDeepTab, setActiveDeepTab] = useState<"internals" | "corner_cases" | "architecture">("internals");
  const [copiedCode, setCopiedCode] = useState(false);

  // Group raw content blocks for backward compatibility and fallback synthesis
  const pointsBlocks: any[] = concept.content_blocks?.filter((b: any) => b.type === "points") || [];
  const exampleBlocks: any[] = concept.content_blocks?.filter((b: any) => b.type === "example") || [];
  const programBlocks: any[] = concept.content_blocks?.filter((b: any) => b.type === "program") || [];
  const visualBlocks: any[] = concept.content_blocks?.filter((b: any) => b.type === "visual") || [];
  const workingExampleBlocks: any[] = concept.content_blocks?.filter((b: any) => b.type === "working_example") || [];
  const commonMistakesBlocks: any[] = concept.content_blocks?.filter((b: any) => b.type === "common_mistakes") || [];
  const keyTermsBlocks: any[] = concept.content_blocks?.filter((b: any) => b.type === "key_terms") || [];
  const summaryBlocks: any[] = concept.content_blocks?.filter((b: any) => b.type === "summary") || [];


  // Synthesize or use API provided ShortLesson & GoDeeper
  const shortLesson: ShortLesson = concept.short_lesson || {
    definition:
      (concept.content_blocks?.find((b: any) => b.type === "theory_deep_dive") as any)?.paragraphs?.[0] ||
      (pointsBlocks[0] as any)?.items?.[0]?.text ||
      summaryBlocks[0]?.items?.[0] ||
      `Foundational concept and operational invariants for ${concept.title}.`,
    mental_model:
      (concept.content_blocks?.find((b: any) => b.type === "theory_deep_dive") as any)?.analogy ||
      (concept.content_blocks?.find((b: any) => b.type === "takeaway") as any)?.content ||
      null,
    working_example: exampleBlocks[0]?.code
      ? {
          title: exampleBlocks[0].title,
          code: exampleBlocks[0].code,
          explanation: exampleBlocks[0].explanation,
          expected_output: exampleBlocks[0].output,
        }
      : programBlocks[0]?.code
      ? {
          title: programBlocks[0].title,
          code: programBlocks[0].code,
          explanation: programBlocks[0].goal,
          expected_output: programBlocks[0].expected_output,
        }
      : {
          title: `${concept.title} Standard Execution`,
          code: `# Practical execution for ${concept.title}\nprint("Executed ${concept.title}")`,
          explanation: "Executable syntax demonstrating core invariants.",
          expected_output: `Executed ${concept.title}`,
        },
    visualizer: visualBlocks[0]
      ? {
          visualizer: visualBlocks[0].visualizer,
          alt_text: visualBlocks[0].alt_text,
          params: visualBlocks[0].params,
          steps: visualBlocks[0].steps,
        }
      : null,
    takeaways:
      (concept.content_blocks?.find((b: any) => b.type === "takeaway") as any)?.content
        ? [
            (concept.content_blocks?.find((b: any) => b.type === "takeaway") as any).content,
            ...(summaryBlocks[0]?.items || []),
          ].slice(0, 4)
        : summaryBlocks[0]?.items ||
          (pointsBlocks[0] as any)?.items?.map((it: any) => it.text).slice(0, 4) || [
            `Enforce strict type and state invariants when invoking ${concept.title}.`,
            "Separate state representation from presentation logic.",
            "Always inspect and sanitize untrusted inputs.",
          ],
  };

  const goDeeper: GoDeeper = concept.go_deeper || {
    runtime_internals:
      (concept.content_blocks?.find((b: any) => b.type === "theory_deep_dive") as any)?.mechanics ||
      programBlocks[0]?.steps?.map((s: any) => `Line ${s.line}: ${s.explanation}`) || [
        `Step 1: Bytecode Compilation — Source parsed into an AST for ${concept.title}.`,
        "Step 2: Memory Allocation — Stack frames and heap references initialized.",
        "Step 3: Invariant Enforcement — Type and scope invariants verified at instruction dispatch.",
      ],
    memory_or_engine_layout: `Heap Allocation & Execution Stack for ${concept.title}`,
    corner_cases_and_mistakes:
      commonMistakesBlocks.flatMap((b: any) => b.items || []).map((m: any) => ({
        case_or_mistake: m.mistake,
        why_it_happens: m.why,
        defensive_solution: m.correction,
      })) || [],
    defensive_coding_rules:
      commonMistakesBlocks.flatMap((b: any) => b.items || []).map((m: any) => m.correction) || [
        "Enforce strict boundary validation before executing mutations.",
        "Catch specific exceptions rather than broad catch-all blocks.",
      ],
    architectural_problem_solved:
      (concept.content_blocks?.find((b: any) => b.type === "theory_deep_dive") as any)?.problem_solved ||
      `Eliminates unpredictable runtime state corruption and enables reliable production scaling for ${concept.title}.`,
    tradeoffs_matrix:
      (concept.content_blocks?.find((b: any) => b.type === "theory_deep_dive") as any)?.tradeoffs_matrix || {
        "Time Complexity": "O(1) optimal lookup / O(N) linear traversal",
        "Space Complexity": "O(1) auxiliary memory footprint",
        Pros: "High readability, deterministic state transitions, fast developer iteration",
        Cons: "Requires defensive boundary checks under high-concurrency throughput",
      },
    interview_qa:
      (concept.content_blocks?.find((b: any) => b.type === "theory_deep_dive") as any)?.interview_qa || [
        {
          question: `How does the runtime optimize ${concept.title} under high concurrency?`,
          answer:
            "The runtime caches immutable references and minimizes heap allocations. Engineers must ensure thread-safety and avoid leaking state across concurrent workers.",
        },
      ],
    key_terms: keyTermsBlocks.flatMap((b: any) => b.items || []) || [
      {
        term: "Invariant",
        definition: "A condition that must always remain true throughout execution lifecycle.",
      },
    ],
  };

  const totalQuestions = concept.quick_checks?.length || 0;
  const gradedQuestionsCount = Object.keys(gradingResults).length;
  const correctCount = Object.values(gradingResults).filter((r) => r.is_correct).length;
  const allGraded = totalQuestions > 0 && gradedQuestionsCount === totalQuestions;
  const hasPassed = correctCount >= Math.min(2, totalQuestions);

  const handleSelectOption = (questionId: number, optionIdx: number) => {
    if (gradingResults[questionId]) return;
    setSelectedAnswers((prev) => ({ ...prev, [questionId]: optionIdx }));
  };

  const handleGradeQuestion = async (q: QuickCheckQuestion) => {
    const selectedIdx = selectedAnswers[q.id];
    if (selectedIdx === undefined) return;

    try {
      setSubmittingQId(q.id);
      setErrorMsg(null);
      const res: QuickCheckQuestionGradedResult = await curriculumApi.gradeQuickCheck(q.id, selectedIdx);
      setGradingResults((prev) => {
        const next = { ...prev, [q.id]: res };
        const nextGradedCount = Object.keys(next).length;
        if (nextGradedCount === totalQuestions) {
          const nextCorrect = Object.values(next).filter((r) => r.is_correct).length;
          if (nextCorrect >= Math.min(2, totalQuestions)) {
            curriculumApi.completeConcept(concept.id).then(() => {
              onCompleted(concept.id, "completed");
            });
          } else {
            setAttemptsCount((c) => c + 1);
          }
        }
        return next;
      });
    } catch (err: any) {
      setErrorMsg(err.message || "Failed to submit answer.");
    } finally {
      setSubmittingQId(null);
    }
  };

  const handleRetryQuiz = () => {
    setSelectedAnswers({});
    setGradingResults({});
  };

  const handleProceedNeedsRevision = async () => {
    try {
      await curriculumApi.completeConcept(concept.id);
      onCompleted(concept.id, "needs_revision");
    } catch (err: any) {
      setErrorMsg(err.message || "Failed to mark progress.");
    }
  };

  const handleCopyCode = (codeText: string) => {
    navigator.clipboard.writeText(codeText);
    setCopiedCode(true);
    setTimeout(() => setCopiedCode(false), 2000);
  };

  return (
    <div className="fixed inset-0 z-50 overflow-y-auto bg-slate-950/85 backdrop-blur-md flex justify-center p-2.5 sm:p-6 animate-in fade-in duration-200">
      <div className="bg-slate-900 border border-slate-700/80 rounded-2xl w-full max-w-4xl max-h-[94vh] flex flex-col shadow-2xl overflow-hidden my-auto">
        
        {/* Top Header */}
        <div className="px-5 sm:px-7 py-4 border-b border-slate-800 bg-slate-850/90 flex items-center justify-between sticky top-0 z-20 backdrop-blur-sm">
          <div>
            <div className="flex items-center gap-2 mb-1 flex-wrap">
              <span className="text-[11px] uppercase tracking-wider font-bold text-indigo-400 bg-indigo-950/90 border border-indigo-800/60 px-2.5 py-0.5 rounded-full">
                {concept.difficulty}
              </span>
              <span className="text-xs text-slate-400 flex items-center gap-1 font-medium">
                ⏱️ {concept.estimated_minutes} min drill
              </span>
              {concept.is_core && (
                <span className="text-[11px] font-bold text-emerald-400 bg-emerald-950/80 border border-emerald-800/60 px-2 py-0.5 rounded-full">
                  Core Concept
                </span>
              )}
            </div>
            <h2 className="text-lg sm:text-2xl font-extrabold text-white tracking-tight">
              {concept.title}
            </h2>
          </div>
          <button
            onClick={onClose}
            className="p-2 text-slate-400 hover:text-white rounded-xl hover:bg-slate-800 transition"
            aria-label="Close"
          >
            ✕
          </button>
        </div>

        {/* Scrollable Lesson Body */}
        <div className="overflow-y-auto px-5 sm:px-7 py-6 space-y-7 flex-1 text-slate-200 text-sm sm:text-base leading-relaxed">

          {/* ================================================================ */}
          {/* TIER 1: DIGESTIBLE SHORT LESSON UPFRONT                          */}
          {/* ================================================================ */}
          <div className="space-y-6">
            
            {/* 1. Core Definition & Mental Model */}
            <section className="bg-gradient-to-br from-slate-850 to-slate-900 border border-slate-750 rounded-2xl p-5 sm:p-6 shadow-sm space-y-4">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-indigo-400">
                  <span className="w-2 h-2 rounded-full bg-indigo-500 animate-pulse" />
                  1. Core Definition &amp; Mental Model
                </div>
                <span className="text-[11px] font-semibold text-slate-400 bg-slate-800 px-2 py-0.5 rounded-md">
                  Short Lesson
                </span>
              </div>

              {/* Primary Definition */}
              <p className="text-slate-100 text-sm sm:text-base font-medium leading-relaxed">
                {shortLesson.definition}
              </p>

              {/* Intuitive Mental Model / Analogy */}
              {shortLesson.mental_model && (
                <div className="bg-amber-950/25 border border-amber-800/50 rounded-xl p-4 text-amber-200/90 text-xs sm:text-sm flex items-start gap-3">
                  <span className="text-lg shrink-0 mt-0.5">💡</span>
                  <div>
                    <span className="font-bold text-amber-300 block mb-0.5 text-xs uppercase tracking-wide">
                      Intuitive Mental Model
                    </span>
                    <p className="leading-relaxed">{shortLesson.mental_model}</p>
                  </div>
                </div>
              )}
            </section>

            {/* 2. Working Code Example & Live Visualizer */}
            {shortLesson.working_example && (
              <section className="bg-slate-850/80 border border-slate-750 rounded-2xl p-5 sm:p-6 shadow-sm space-y-4">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-emerald-400">
                    <span className="w-2 h-2 rounded-full bg-emerald-500" />
                    2. Working Code Example &amp; Expected Output
                  </div>
                  <button
                    onClick={() => handleCopyCode(shortLesson.working_example!.code)}
                    className="text-xs font-semibold px-2.5 py-1 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 hover:text-white transition flex items-center gap-1.5"
                  >
                    <span>{copiedCode ? "✓ Copied" : "📋 Copy Code"}</span>
                  </button>
                </div>

                {shortLesson.working_example.explanation && (
                  <p className="text-xs sm:text-sm text-slate-300">
                    {shortLesson.working_example.explanation}
                  </p>
                )}

                {/* Code Window */}
                <div className="bg-slate-950 border border-slate-800 rounded-xl overflow-hidden shadow-inner">
                  <div className="px-4 py-2 border-b border-slate-800/80 bg-slate-900/60 flex items-center justify-between text-xs text-slate-400 font-mono">
                    <span className="font-semibold text-slate-300">{shortLesson.working_example.title}</span>
                    <span className="text-[11px] text-slate-500 uppercase">Executable Syntax</span>
                  </div>
                  <div className="p-4 font-mono text-xs sm:text-sm text-cyan-300 overflow-x-auto leading-relaxed">
                    <pre>{shortLesson.working_example.code}</pre>
                  </div>
                </div>

                {/* Console Output */}
                {shortLesson.working_example.expected_output && (
                  <div className="bg-slate-950/80 border border-slate-800/90 rounded-xl p-3.5 font-mono text-xs text-slate-300">
                    <span className="text-emerald-400 font-bold block mb-1 uppercase tracking-wider text-[10px]">
                      &gt; Console Output:
                    </span>
                    <pre className="text-emerald-300 overflow-x-auto">{shortLesson.working_example.expected_output}</pre>
                  </div>
                )}

                {/* Interactive Visualizer Integration */}
                {visualBlocks.length > 0 ? (
                  <div className="pt-2 border-t border-slate-800">
                    <span className="text-xs font-bold uppercase tracking-wider text-cyan-400 block mb-3 flex items-center gap-1.5">
                      <span>🎨</span> Interactive State Visualizer
                    </span>
                    {visualBlocks.map((vb: any, vIdx: number) => (
                      <VisualizerHost
                        key={vIdx}
                        visualizerId={vb.visualizer}
                        params={vb.params}
                        steps={vb.steps}
                        altText={vb.alt_text}
                        title={vb.alt_text || vb.visualizer}
                      />
                    ))}

                  </div>
                ) : workingExampleBlocks.length > 0 ? (
                  <div className="pt-2 border-t border-slate-800">
                    {workingExampleBlocks.map((wb: any, wIdx: number) => (
                      <WorkingExampleHost key={wIdx} block={wb} />
                    ))}
                  </div>
                ) : null}
              </section>
            )}

            {/* 3. Core Rules of Thumb & Takeaways */}
            {shortLesson.takeaways.length > 0 && (
              <section className="bg-slate-850/60 border border-slate-750 rounded-2xl p-5 sm:p-6 shadow-sm space-y-3">
                <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-purple-400">
                  <span className="w-2 h-2 rounded-full bg-purple-500" />
                  3. Key Rules of Thumb &amp; Takeaways
                </div>
                <div className="grid gap-2.5 sm:grid-cols-2">
                  {shortLesson.takeaways.map((takeaway, tIdx) => (
                    <div
                      key={tIdx}
                      className="bg-slate-900/80 border border-slate-800 rounded-xl p-3.5 flex items-start gap-2.5 text-xs sm:text-sm text-slate-200"
                    >
                      <span className="text-emerald-400 font-bold shrink-0 mt-0.5">✓</span>
                      <span>{takeaway}</span>
                    </div>
                  ))}
                </div>
              </section>
            )}
          </div>

          {/* ================================================================ */}
          {/* TIER 2: EXPANDABLE / COLLAPSIBLE "GO DEEPER" (DEEP DIVE)         */}
          {/* ================================================================ */}
          <div className="border border-indigo-900/50 bg-gradient-to-b from-indigo-950/20 via-slate-900 to-slate-900 rounded-2xl overflow-hidden shadow-lg transition-all">
            {/* Go Deeper Header Button */}
            <button
              onClick={() => setIsGoDeeperOpen((prev) => !prev)}
              className="w-full p-5 sm:p-6 text-left flex flex-col sm:flex-row sm:items-center justify-between gap-3 hover:bg-indigo-950/30 transition group select-none"
            >
              <div className="flex items-start gap-3.5">
                <div className="w-9 h-9 rounded-xl bg-indigo-600/20 border border-indigo-500/40 text-indigo-400 flex items-center justify-center font-bold text-lg shrink-0 group-hover:scale-105 transition-transform">
                  🔬
                </div>
                <div>
                  <div className="flex items-center gap-2.5 flex-wrap">
                    <h3 className="text-base sm:text-lg font-extrabold text-white group-hover:text-indigo-300 transition">
                      Go Deeper: Runtime Internals &amp; Production Architecture
                    </h3>
                    <span className="text-[10px] font-black uppercase tracking-wider px-2 py-0.5 rounded-full bg-indigo-950 border border-indigo-700 text-indigo-300">
                      Deep Dive
                    </span>
                  </div>
                  <p className="text-xs text-slate-400 mt-0.5">
                    Engine mechanics, failure modes, memory layouts, and staff engineer tradeoffs.
                  </p>
                </div>
              </div>

              <div className="flex items-center gap-2.5 self-start sm:self-auto shrink-0">
                <span className="text-xs font-semibold px-2.5 py-1 rounded-lg bg-slate-800 text-slate-300 border border-slate-700">
                  {goDeeper.runtime_internals.length} Engine Steps · {goDeeper.corner_cases_and_mistakes.length} Corner Cases
                </span>
                <span className="text-xs font-bold px-3 py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white shadow-sm flex items-center gap-1.5 transition">
                  <span>{isGoDeeperOpen ? "Collapse Deep Dive" : "Expand Deep Dive"}</span>
                  <span>{isGoDeeperOpen ? "▲" : "▼"}</span>
                </span>
              </div>
            </button>

            {/* Go Deeper Expanded Content */}
            {isGoDeeperOpen && (
              <div className="px-5 sm:px-7 pb-7 pt-2 border-t border-slate-800/80 space-y-6 animate-in slide-in-from-top-2 duration-200">
                {/* Deep Tabs */}
                <div className="flex items-center gap-2 border-b border-slate-800 pb-3 flex-wrap">
                  <button
                    onClick={() => setActiveDeepTab("internals")}
                    className={`px-3.5 py-1.5 rounded-xl text-xs font-bold transition flex items-center gap-1.5 ${
                      activeDeepTab === "internals"
                        ? "bg-indigo-600 text-white shadow-sm"
                        : "bg-slate-800/70 text-slate-400 hover:text-white hover:bg-slate-800"
                    }`}
                  >
                    <span>⚙️</span> Engine Internals &amp; Memory
                  </button>
                  <button
                    onClick={() => setActiveDeepTab("corner_cases")}
                    className={`px-3.5 py-1.5 rounded-xl text-xs font-bold transition flex items-center gap-1.5 ${
                      activeDeepTab === "corner_cases"
                        ? "bg-rose-600 text-white shadow-sm"
                        : "bg-slate-800/70 text-slate-400 hover:text-white hover:bg-slate-800"
                    }`}
                  >
                    <span>⚠️</span> Corner Cases &amp; Pitfalls
                  </button>
                  <button
                    onClick={() => setActiveDeepTab("architecture")}
                    className={`px-3.5 py-1.5 rounded-xl text-xs font-bold transition flex items-center gap-1.5 ${
                      activeDeepTab === "architecture"
                        ? "bg-cyan-600 text-white shadow-sm"
                        : "bg-slate-800/70 text-slate-400 hover:text-white hover:bg-slate-800"
                    }`}
                  >
                    <span>🏛️</span> Production Architecture &amp; Q&amp;A
                  </button>
                </div>

                {/* Tab 1: Internals */}
                {activeDeepTab === "internals" && (
                  <div className="space-y-4">
                    {goDeeper.memory_or_engine_layout && (
                      <div className="p-3 bg-slate-850 border border-slate-750 rounded-xl text-xs text-indigo-300 font-mono flex items-center gap-2">
                        <span>🧠</span>
                        <span>{goDeeper.memory_or_engine_layout}</span>
                      </div>
                    )}

                    <div className="space-y-2.5">
                      <span className="text-xs font-bold uppercase tracking-wider text-indigo-400 block">
                        Engine Execution Mechanics:
                      </span>
                      {goDeeper.runtime_internals.map((step, sIdx) => (
                        <div
                          key={sIdx}
                          className="bg-slate-850/80 border border-slate-750 p-4 rounded-xl flex items-start gap-3.5 text-xs sm:text-sm text-slate-200"
                        >
                          <span className="w-6 h-6 rounded-lg bg-indigo-950 border border-indigo-700 text-indigo-300 flex items-center justify-center font-bold text-xs shrink-0">
                            {sIdx + 1}
                          </span>
                          <span className="leading-relaxed pt-0.5">{step}</span>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {/* Tab 2: Corner Cases */}
                {activeDeepTab === "corner_cases" && (
                  <div className="space-y-4">
                    <div className="grid gap-3.5 sm:grid-cols-2">
                      {goDeeper.corner_cases_and_mistakes.map((cc, cIdx) => (
                        <div
                          key={cIdx}
                          className="bg-rose-950/20 border border-rose-900/40 rounded-xl p-4 space-y-2.5"
                        >
                          <div className="flex items-center gap-2 text-rose-300 font-bold text-xs sm:text-sm">
                            <span>⚠️</span>
                            <span>{cc.case_or_mistake}</span>
                          </div>
                          <p className="text-slate-400 text-xs">
                            <strong className="text-slate-300">Why it fails:</strong> {cc.why_it_happens}
                          </p>
                          <div className="bg-slate-950/80 p-2.5 rounded-lg border border-slate-800 text-xs font-mono text-emerald-300">
                            <span className="text-slate-500 block text-[10px] font-sans font-semibold">
                              Defensive Guardrail:
                            </span>
                            {cc.defensive_solution}
                          </div>
                        </div>
                      ))}
                    </div>

                    {goDeeper.defensive_coding_rules.length > 0 && (
                      <div className="bg-slate-850 p-4 rounded-xl border border-slate-750 space-y-2">
                        <span className="text-xs font-bold uppercase tracking-wider text-emerald-400 block">
                          🛡️ Defensive Coding Checklist:
                        </span>
                        <ul className="space-y-1.5 text-xs text-slate-300">
                          {goDeeper.defensive_coding_rules.map((rule, rIdx) => (
                            <li key={rIdx} className="flex items-start gap-2">
                              <span className="text-emerald-400 font-bold">•</span>
                              <span>{rule}</span>
                            </li>
                          ))}
                        </ul>
                      </div>
                    )}
                  </div>
                )}

                {/* Tab 3: Architecture & Interview Q&A */}
                {activeDeepTab === "architecture" && (
                  <div className="space-y-5">
                    {/* Problem Solved */}
                    {goDeeper.architectural_problem_solved && (
                      <div className="bg-emerald-950/20 border border-emerald-900/40 rounded-xl p-4 text-emerald-200 text-xs sm:text-sm">
                        <span className="font-bold text-emerald-400 block mb-1 uppercase tracking-wider text-xs">
                          🛡️ Production Reliability Invariant Solved:
                        </span>
                        <p>{goDeeper.architectural_problem_solved}</p>
                      </div>
                    )}

                    {/* Tradeoffs Matrix */}
                    {goDeeper.tradeoffs_matrix && Object.keys(goDeeper.tradeoffs_matrix).length > 0 && (
                      <div className="bg-slate-850 border border-slate-750 rounded-xl p-4 space-y-2">
                        <span className="font-bold text-cyan-400 block mb-2 uppercase tracking-wider text-xs">
                          ⚖️ Complexity &amp; Tradeoffs Matrix:
                        </span>
                        <div className="grid gap-2 sm:grid-cols-2 text-xs">
                          {Object.entries(goDeeper.tradeoffs_matrix).map(([k, v], mIdx) => (
                            <div key={mIdx} className="bg-slate-900/80 p-2.5 rounded-lg border border-slate-800">
                              <span className="font-mono text-cyan-300 font-bold block mb-0.5">{k}:</span>
                              <span className="text-slate-300">{String(v)}</span>
                            </div>
                          ))}
                        </div>
                      </div>
                    )}

                    {/* Interview Q&A */}
                    {goDeeper.interview_qa.length > 0 && (
                      <div className="space-y-3">
                        <span className="font-bold text-indigo-400 block uppercase tracking-wider text-xs">
                          🎯 Staff/Principal Engineer Interview Q&amp;A:
                        </span>
                        {goDeeper.interview_qa.map((qa, qIdx) => (
                          <div
                            key={qIdx}
                            className="bg-slate-850 border border-slate-750 rounded-xl p-4 space-y-2 text-xs sm:text-sm"
                          >
                            <p className="font-bold text-white flex items-start gap-2">
                              <span className="text-indigo-400 font-mono">Q:</span>
                              <span>{qa.question}</span>
                            </p>
                            <div className="pl-5 text-slate-300 border-l border-indigo-900/60 leading-relaxed">
                              {qa.answer}
                            </div>
                          </div>
                        ))}
                      </div>
                    )}

                    {/* Key Technical Terms */}
                    {goDeeper.key_terms.length > 0 && (
                      <div className="space-y-2">
                        <span className="font-bold text-slate-400 block uppercase tracking-wider text-xs">
                          📖 Production Glossary:
                        </span>
                        <div className="grid gap-2 sm:grid-cols-2 text-xs">
                          {goDeeper.key_terms.map((kt, kIdx) => (
                            <div key={kIdx} className="bg-slate-850 p-3 rounded-lg border border-slate-800">
                              <span className="font-bold text-cyan-300 block mb-0.5">{kt.term}</span>
                              <span className="text-slate-400">{kt.definition}</span>
                            </div>
                          ))}
                        </div>
                      </div>
                    )}
                  </div>
                )}
              </div>
            )}
          </div>

          {/* ================================================================ */}
          {/* TIER 3: QUICK CHECK DRILL (Server-Side Graded)                   */}
          {/* ================================================================ */}
          {concept.quick_checks && concept.quick_checks.length > 0 && (
            <section className="border-t border-slate-800 pt-7 space-y-5">
              <div className="flex items-center justify-between">
                <div>
                  <div className="flex items-center gap-2 text-indigo-400 font-bold uppercase text-xs tracking-wider">
                    <span className="w-2 h-2 rounded-full bg-indigo-500" />
                    Quick Check Verification (Pass requires ≥ 2/3 correct)
                  </div>
                  <p className="text-slate-400 text-xs mt-0.5">
                    Reinforces mental model and syntax invariants. Answers evaluated server-side.
                  </p>
                </div>
                {allGraded && (
                  <div
                    className={`px-3 py-1 rounded-full text-xs font-bold border ${
                      hasPassed
                        ? "bg-emerald-950/80 border-emerald-700 text-emerald-300"
                        : "bg-amber-950/80 border-amber-700 text-amber-300"
                    }`}
                  >
                    Score: {correctCount}/{totalQuestions} {hasPassed ? "✓ Passed" : "Needs Review"}
                  </div>
                )}
              </div>

              {errorMsg && (
                <div className="bg-rose-950/50 border border-rose-800 text-rose-300 text-xs p-3 rounded-lg">
                  {errorMsg}
                </div>
              )}

              <div className="space-y-5">
                {concept.quick_checks.map((q, idx) => {
                  const graded = gradingResults[q.id];
                  const selected = selectedAnswers[q.id];

                  return (
                    <div key={q.id} className="bg-slate-850 border border-slate-750 rounded-xl p-5 space-y-3.5">
                      <div className="flex items-start gap-3">
                        <span className="text-xs font-bold text-indigo-400 bg-indigo-950/80 px-2 py-0.5 rounded border border-indigo-800/60">
                          Q{idx + 1}
                        </span>
                        <p className="font-medium text-white text-sm sm:text-base">{q.question}</p>
                      </div>

                      <div className="grid gap-2 sm:grid-cols-2 pt-1">
                        {q.options.map((opt, optIdx) => {
                          const isSelected = selected === optIdx;
                          let btnStyle = "border-slate-750 bg-slate-900/60 text-slate-300 hover:bg-slate-800";

                          if (graded) {
                            if (optIdx === graded.correct_option_index) {
                              btnStyle = "border-emerald-600 bg-emerald-950/70 text-emerald-200 font-semibold";
                            } else if (isSelected && !graded.is_correct) {
                              btnStyle = "border-rose-600 bg-rose-950/70 text-rose-200";
                            } else {
                              btnStyle = "border-slate-800 bg-slate-950/40 text-slate-500 opacity-60";
                            }
                          } else if (isSelected) {
                            btnStyle = "border-indigo-500 bg-indigo-950/60 text-white font-medium ring-1 ring-indigo-500";
                          }

                          return (
                            <button
                              key={optIdx}
                              disabled={!!graded}
                              onClick={() => handleSelectOption(q.id, optIdx)}
                              className={`text-left p-3 rounded-xl border text-xs sm:text-sm transition flex items-center gap-2.5 ${btnStyle}`}
                            >
                              <span className="font-mono text-xs opacity-60">
                                {String.fromCharCode(65 + optIdx)}.
                              </span>
                              <span>{opt}</span>
                            </button>
                          );
                        })}
                      </div>

                      {!graded ? (
                        <div className="pt-2 flex justify-end">
                          <button
                            disabled={selected === undefined || submittingQId === q.id}
                            onClick={() => handleGradeQuestion(q)}
                            className="px-4 py-1.5 text-xs font-bold rounded-lg bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 text-white transition shadow-sm"
                          >
                            {submittingQId === q.id ? "Checking..." : "Submit Answer"}
                          </button>
                        </div>
                      ) : (
                        <div
                          className={`p-3 rounded-lg text-xs border ${
                            graded.is_correct
                              ? "bg-emerald-950/30 border-emerald-800/60 text-emerald-300"
                              : "bg-rose-950/30 border-rose-800/60 text-rose-300"
                          }`}
                        >
                          <div className="font-bold mb-1 flex items-center gap-1.5">
                            <span>{graded.is_correct ? "✓ Correct!" : "✗ Incorrect"}</span>
                          </div>
                          <p className="text-slate-300 leading-normal">{graded.explanation}</p>
                        </div>
                      )}
                    </div>
                  );
                })}
              </div>

              {allGraded && !hasPassed && (
                <div className="bg-slate-850 border border-amber-600/60 rounded-xl p-4 flex flex-col sm:flex-row items-center justify-between gap-3">
                  <div className="text-xs text-amber-300">
                    You scored {correctCount}/{totalQuestions}. You can review your mistakes and retry, or proceed flagged as &ldquo;Needs Revision&rdquo;.
                  </div>
                  <div className="flex items-center gap-2">
                    <button
                      onClick={handleRetryQuiz}
                      className="px-3.5 py-1.5 rounded-lg border border-slate-600 hover:bg-slate-700 text-xs font-semibold text-white transition"
                    >
                      Retry Quiz
                    </button>
                    {attemptsCount >= 1 && (
                      <button
                        onClick={handleProceedNeedsRevision}
                        className="px-3.5 py-1.5 rounded-lg bg-amber-600 hover:bg-amber-500 text-xs font-semibold text-white transition"
                      >
                        Proceed (Needs Revision)
                      </button>
                    )}
                  </div>
                </div>
              )}
            </section>
          )}

        </div>

        {/* Modal Footer */}
        <div className="px-5 sm:px-7 py-4 border-t border-slate-800 bg-slate-850/90 flex items-center justify-between">
          <div className="text-xs text-slate-400">
            {hasPassed ? (
              <span className="text-emerald-400 font-bold flex items-center gap-1.5">
                ✓ Concept Drill Completed
              </span>
            ) : (
              <span>Pass the Quick Check drill above to complete this concept.</span>
            )}
          </div>
          <button
            onClick={onClose}
            className="px-5 py-2 text-xs font-bold rounded-xl bg-slate-800 hover:bg-slate-700 text-white transition border border-slate-700"
          >
            Close Lesson
          </button>
        </div>

      </div>
    </div>
  );
}
