"use client";

import { useState, useEffect } from "react";
import {
  X,
  Lightbulb,
  Copy,
  Check,
  Sparkles,
  Code2,
  ChevronDown,
  ChevronUp,
  Settings,
  AlertTriangle,
  Landmark,
  Brain,
  ShieldCheck,
  Scale,
  Target,
  BookOpen,
  Clock,
  CheckCircle2,
  AlertCircle,
  XCircle,
} from "lucide-react";
import {
  Concept,
  QuickCheckQuestion,
  QuickCheckQuestionGradedResult,
  ShortLesson,
  GoDeeper,
} from "@/types/curriculum";
import { curriculumApi } from "@/lib/api";
import VisualizerHost from "./visualizers/VisualizerHost";
import { resolveVisualizer } from "./visualizers/registry";
import WorkingExampleHost from "./examples/WorkingExampleHost";
import UnderstandingPulse from "./UnderstandingPulse";

interface ConceptReaderProps {
  concept: Concept;
  onClose: () => void;
  onCompleted: (conceptId: string, status: string) => void;
}

export default function ConceptReader({ concept, onClose, onCompleted }: ConceptReaderProps) {
  const [selectedAnswers, setSelectedAnswers] = useState<Record<number, number>>({});
  const [gradingResults, setGradingResults] = useState<Record<number, QuickCheckQuestionGradedResult>>({});
  const [submittingQId, setSubmittingQId] = useState<number | null>(null);
  const [markingReviewed, setMarkingReviewed] = useState(false);
  const [markedReviewed, setMarkedReviewed] = useState(concept.user_status === "completed");
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [attemptsCount, setAttemptsCount] = useState(0);

  useEffect(() => {
    setMarkedReviewed(concept.user_status === "completed");
    setErrorMsg(null);
  }, [concept.id, concept.user_status]);

  // Go Deeper expandable toggle and tabs
  const [isGoDeeperOpen, setIsGoDeeperOpen] = useState(false);
  const [activeDeepTab, setActiveDeepTab] = useState<"internals" | "corner_cases" | "architecture">("internals");
  const [copiedCode, setCopiedCode] = useState(false);

  // Adaptive Pedagogy Tier state
  const [selectedTier, setSelectedTier] = useState<"beginner" | "intermediate" | "advanced" | "master">("beginner");
  const [pedagogyTierData, setPedagogyTierData] = useState<any | null>(null);
  const [loadingPedagogy, setLoadingPedagogy] = useState(false);

  // Track live viewport width so already-open modals adapt instantaneously on resize
  const [viewportWidth, setViewportWidth] = useState<number | null>(null);

  useEffect(() => {
    const syncViewportWidth = () => {
      if (typeof window !== "undefined") {
        setViewportWidth(window.innerWidth);
      }
    };
    syncViewportWidth();
    window.addEventListener("resize", syncViewportWidth);
    return () => window.removeEventListener("resize", syncViewportWidth);
  }, []);

  useEffect(() => {
    let isMounted = true;
    setPedagogyTierData(null);
    const fetchPedagogy = async () => {
      try {
        setLoadingPedagogy(true);
        const data = await curriculumApi.getPedagogy(concept.id, selectedTier).catch(() => null);
        if (isMounted && data) {
          setPedagogyTierData(data);
        }
      } catch {
        // Fall back gracefully to standard content
      } finally {
        if (isMounted) setLoadingPedagogy(false);
      }
    };
    fetchPedagogy();
    return () => {
      isMounted = false;
    };
  }, [concept.id, selectedTier]);

  const activeTierData =
    pedagogyTierData && pedagogyTierData.tier === selectedTier ? pedagogyTierData : null;

  // Group raw content blocks for backward compatibility and fallback synthesis
  const pointsBlocks: any[] = concept.content_blocks?.filter((b: any) => b.type === "points") || [];
  const exampleBlocks: any[] = concept.content_blocks?.filter((b: any) => b.type === "example") || [];
  const programBlocks: any[] = concept.content_blocks?.filter((b: any) => b.type === "program") || [];
  const visualBlocks: any[] = concept.content_blocks?.filter(
    (b: any) => b && (b.type === "visual" || b.type === "visual_interactive")
  ) || [];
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
          visualizer: visualBlocks[0].visualizer || visualBlocks[0].visualizer_id,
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
  const hasQuickChecks = totalQuestions > 0;
  const gradedQuestionsCount = Object.keys(gradingResults).length;
  const correctCount = Object.values(gradingResults).filter((r) => r.is_correct).length;
  const allGraded = hasQuickChecks && gradedQuestionsCount === totalQuestions;
  const hasPassed = hasQuickChecks && correctCount >= Math.min(2, totalQuestions);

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

  const handleCompleteNoQuickCheck = async () => {
    if (hasQuickChecks || markingReviewed) return;
    try {
      setMarkingReviewed(true);
      setErrorMsg(null);
      await curriculumApi.completeConcept(concept.id);
      setMarkedReviewed(true);
      onCompleted(concept.id, "completed");
    } catch (err: any) {
      setErrorMsg(err.message || "Failed to mark concept reviewed.");
    } finally {
      setMarkingReviewed(false);
    }
  };

  const handleCopyCode = (codeText: string) => {
    navigator.clipboard.writeText(codeText);
    setCopiedCode(true);
    setTimeout(() => setCopiedCode(false), 2000);
  };

  const modalMaxWidth =
    viewportWidth !== null
      ? `${Math.min(896, Math.max(280, viewportWidth - (viewportWidth >= 640 ? 48 : 20)))}px`
      : undefined;

  return (
    <div className="fixed inset-0 z-50 overflow-y-auto overflow-x-hidden bg-slate-900/40 backdrop-blur-xs flex justify-center p-2.5 sm:p-6 animate-in fade-in duration-200">
      <div
        role="dialog"
        aria-modal="true"
        style={modalMaxWidth ? { maxWidth: modalMaxWidth } : undefined}
        className="bg-white border border-slate-200/80 rounded-2xl w-full max-w-4xl min-w-0 max-h-[94vh] flex flex-col shadow-2xl overflow-hidden my-auto"
      >
        
        {/* Top Header */}
        <div className="px-4 sm:px-7 py-4 border-b border-slate-200/80 bg-white flex items-center justify-between gap-2 sticky top-0 z-20 backdrop-blur-xs min-w-0">
          <div className="min-w-0 flex-1">
            <div className="flex items-center gap-2 mb-1 flex-wrap">
              <span className="text-[11px] uppercase tracking-wider font-bold text-indigo-700 bg-indigo-50 border border-indigo-200/80 px-2.5 py-0.5 rounded-full">
                {concept.difficulty}
              </span>
              <span className="text-xs text-slate-500 flex items-center gap-1.5 font-medium">
                <Clock className="w-3.5 h-3.5 text-slate-400" /> {concept.estimated_minutes} min drill
              </span>
              {concept.is_core && (
                <span className="text-[11px] font-bold text-emerald-700 bg-emerald-50 border border-emerald-200/80 px-2 py-0.5 rounded-full">
                  Core Concept
                </span>
              )}
            </div>
            <h2 className="text-lg sm:text-2xl font-extrabold text-slate-900 tracking-tight break-words">
              {concept.title}
            </h2>
          </div>
          <button
            onClick={onClose}
            className="p-2 text-slate-400 hover:text-slate-700 rounded-xl hover:bg-slate-100 transition shrink-0"
            aria-label="Close"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Scrollable Lesson Body */}
        <div className="overflow-y-auto overflow-x-hidden px-4 sm:px-7 py-6 space-y-7 flex-1 min-w-0 text-slate-800 text-sm sm:text-base leading-relaxed bg-white">

          {/* ================================================================ */}
          {/* ADAPTIVE PEDAGOGY LEVEL SWITCHER                                 */}
          {/* ================================================================ */}
          <div className="bg-slate-50 border border-slate-200/90 rounded-2xl p-3.5 sm:p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-3 shadow-2xs min-w-0">
            <div className="flex items-center gap-2.5 min-w-0">
              <div className="w-8 h-8 rounded-xl bg-indigo-100 text-indigo-700 flex items-center justify-center font-bold text-xs shrink-0">
                <Brain className="w-4 h-4 text-indigo-600" />
              </div>
              <div className="min-w-0">
                <div className="flex items-center gap-2">
                  <span className="text-xs font-bold text-slate-900">Adaptive Teaching Mode</span>
                  <span className="text-[10px] font-bold text-indigo-700 bg-indigo-50 border border-indigo-200/80 px-2 py-0.5 rounded-full uppercase">
                    {selectedTier}
                  </span>
                </div>
                <p className="text-[11px] text-slate-500">
                  {selectedTier === "beginner" && "Intuitive real-world analogies & visual mental models."}
                  {selectedTier === "intermediate" && "Execution stack mechanics, state flows & local frames."}
                  {selectedTier === "advanced" && "Edge cases, failure modes, subtle traps & defensiveness."}
                  {selectedTier === "master" && "Runtime architecture, memory layout & production engineering tradeoffs."}
                </p>
              </div>
            </div>

            <div className="grid grid-cols-2 sm:flex sm:flex-wrap items-center gap-1 bg-white p-1 rounded-xl border border-slate-200 shadow-2xs w-full sm:w-auto">
              {(["beginner", "intermediate", "advanced", "master"] as const).map((tier) => (
                <button
                  key={tier}
                  type="button"
                  onClick={() => setSelectedTier(tier)}
                  className={`px-3 py-1.5 rounded-lg text-xs font-bold capitalize transition cursor-pointer text-center ${
                    selectedTier === tier
                      ? "bg-indigo-600 text-white shadow-xs"
                      : "text-slate-600 hover:text-slate-900 hover:bg-slate-50"
                  }`}
                >
                  {tier}
                </button>
              ))}
            </div>
          </div>

          {/* ================================================================ */}
          {/* TIER 1: DIGESTIBLE SHORT LESSON UPFRONT                          */}
          {/* ================================================================ */}
          <div className="space-y-6">
            
            {/* 1. Core Definition & Mental Model */}
            <section className="bg-white border border-slate-200/80 rounded-2xl p-5 sm:p-6 shadow-xs space-y-4">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-indigo-700">
                  <span className="w-2 h-2 rounded-full bg-indigo-600 animate-pulse" />
                  1. Core Definition &amp; Mental Model
                </div>
                <span className="text-[11px] font-semibold text-slate-500 bg-slate-100 px-2 py-0.5 rounded-md">
                  {selectedTier.toUpperCase()} Mode
                </span>
              </div>

              {/* Primary Definition */}
              {(() => {
                const primaryExplanation =
                  activeTierData?.core_explanation ||
                  activeTierData?.headline ||
                  shortLesson.definition;
                const tierMentalModel =
                  activeTierData?.mental_model_analogy ||
                  activeTierData?.mental_model ||
                  (selectedTier === "beginner" || selectedTier === "intermediate"
                    ? shortLesson.mental_model
                    : activeTierData?.headline || activeTierData?.key_invariants?.[0] || shortLesson.mental_model);

                return (
                  <>
                    <div className="space-y-1.5">
                      {activeTierData?.title && (
                        <h4 className="text-sm sm:text-base font-bold text-indigo-950">
                          {activeTierData.title}
                        </h4>
                      )}
                      <p className="text-slate-900 text-sm sm:text-base font-medium leading-relaxed">
                        {primaryExplanation}
                      </p>
                    </div>

                    {/* Intuitive Mental Model / Tier Focus */}
                    {tierMentalModel && (
                      <div className="bg-amber-50/80 border border-amber-200/80 rounded-xl p-4 text-amber-950 text-xs sm:text-sm flex items-start gap-3">
                        <Lightbulb className="w-5 h-5 text-amber-600 shrink-0 mt-0.5" />
                        <div>
                          <span className="font-bold text-amber-800 block mb-0.5 text-xs uppercase tracking-wide">
                            {selectedTier === "beginner" || selectedTier === "intermediate"
                              ? `${selectedTier.toUpperCase()} Pedagogical Mental Model`
                              : `${selectedTier.toUpperCase()} Architectural Focus`}
                          </span>
                          <p className="leading-relaxed">{tierMentalModel}</p>
                        </div>
                      </div>
                    )}
                  </>
                );
              })()}
            </section>

            {/* 2. Working Code Example & Live Visualizer */}
            {shortLesson.working_example && (
              <section className="bg-white border border-slate-200/80 rounded-2xl p-5 sm:p-6 shadow-xs space-y-4">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-emerald-700">
                    <span className="w-2 h-2 rounded-full bg-emerald-600" />
                    2. Working Code Example &amp; Expected Output
                  </div>
                  <button
                    onClick={() => handleCopyCode(shortLesson.working_example!.code)}
                    className="text-xs font-semibold px-2.5 py-1 rounded-lg bg-slate-100 hover:bg-slate-200 text-slate-700 transition flex items-center gap-1.5"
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
                </div>

                {shortLesson.working_example.explanation && (
                  <p className="text-xs sm:text-sm text-slate-600">
                    {shortLesson.working_example.explanation}
                  </p>
                )}

                {/* Code Window */}
                <div className="bg-slate-50 border border-slate-200 rounded-xl overflow-hidden min-w-0 max-w-full">
                  <div className="px-4 py-2 border-b border-slate-200 bg-slate-100/70 flex items-center justify-between gap-2 text-xs text-slate-600 font-mono min-w-0">
                    <span className="font-semibold text-slate-800 min-w-0 break-words">
                      {activeTierData?.code_example || activeTierData?.code_sample
                        ? `${selectedTier.toUpperCase()} Example: ${activeTierData.title || shortLesson.working_example.title}`
                        : shortLesson.working_example.title}
                    </span>
                    <span className="text-[11px] text-slate-500 uppercase shrink-0">Executable Syntax</span>
                  </div>
                  <div className="p-4 font-mono text-xs sm:text-sm text-slate-800 overflow-x-auto max-w-full leading-relaxed">
                    <pre className="min-w-0 max-w-full">{activeTierData?.code_example || activeTierData?.code_sample || shortLesson.working_example.code}</pre>
                  </div>
                </div>

                {/* Console Output */}
                {(activeTierData?.expected_output || shortLesson.working_example.expected_output) && (
                  <div className="bg-slate-50 border border-slate-200 rounded-xl p-3.5 font-mono text-xs text-slate-800 min-w-0 max-w-full overflow-hidden shadow-2xs">
                    <span className="text-emerald-700 font-bold block mb-1 uppercase tracking-wider text-[10px]">
                      &gt; Console Output:
                    </span>
                    <pre className="text-slate-900 overflow-x-auto max-w-full">
                      {activeTierData?.expected_output || shortLesson.working_example.expected_output}
                    </pre>
                  </div>
                )}

                {/* Interactive Visualizer Integration */}
                {(() => {
                  const resolvedVis = resolveVisualizer(concept);
                  const tierVisualizerId = activeTierData?.visualizer_id || activeTierData?.visualizer_type;
                  if (resolvedVis || tierVisualizerId) {
                    const effectiveVisualizer = resolvedVis?.visualizerId || tierVisualizerId || "concept_architecture_diagram";
                    const mergedParams = {
                      ...(resolvedVis?.params || {}),
                      ...(activeTierData?.visualizer_params || {}),
                      ...(effectiveVisualizer === "lexical_scope_closure" || effectiveVisualizer === "closure_scope" ? { mode: selectedTier } : {}),
                    };

                    return (
                      <div className="pt-2 border-t border-slate-200 min-w-0 max-w-full overflow-hidden">
                        <span className="text-xs font-bold uppercase tracking-wider text-indigo-700 block mb-3 flex items-center gap-1.5">
                          <Sparkles className="w-4 h-4 text-indigo-600" />
                          <span>Interactive State Visualizer ({selectedTier} mode)</span>
                        </span>
                        <VisualizerHost
                          visualizerId={effectiveVisualizer}
                          params={mergedParams}
                          steps={resolvedVis?.steps}
                          altText={resolvedVis?.altText}
                          title={resolvedVis?.title || activeTierData?.title || effectiveVisualizer}
                        />
                      </div>
                    );
                  }
                  if (workingExampleBlocks.length > 0) {
                    return (
                      <div className="pt-2 border-t border-slate-200">
                        {workingExampleBlocks.map((wb: any, wIdx: number) => (
                          <WorkingExampleHost key={wIdx} block={wb} />
                        ))}
                      </div>
                    );
                  }
                  return null;
                })()}
              </section>
            )}

            {/* 3. Core Rules of Thumb & Takeaways */}
            {shortLesson.takeaways.length > 0 && (
              <section className="bg-white border border-slate-200/80 rounded-2xl p-5 sm:p-6 shadow-xs space-y-3">
                <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-purple-700">
                  <span className="w-2 h-2 rounded-full bg-purple-600" />
                  3. Key Rules of Thumb &amp; Takeaways
                </div>
                <div className="grid gap-2.5 sm:grid-cols-2">
                  {shortLesson.takeaways.map((takeaway, tIdx) => (
                    <div
                      key={tIdx}
                      className="bg-slate-50/70 border border-slate-200/80 rounded-xl p-3.5 flex items-start gap-2.5 text-xs sm:text-sm text-slate-800"
                    >
                      <Check className="w-4 h-4 text-emerald-600 font-bold shrink-0 mt-0.5" />
                      <span>{takeaway}</span>
                    </div>
                  ))}
                </div>
              </section>
            )}

            {/* Conceptual Misconception Alert Card */}
            {(activeTierData?.common_pitfalls || activeTierData?.pitfalls_to_avoid)?.length > 0 && (
              <section className="bg-amber-50/70 border border-amber-200/90 rounded-2xl p-5 shadow-xs space-y-3">
                <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-amber-900">
                  <AlertTriangle className="w-4 h-4 text-amber-600 shrink-0" />
                  <span>Common Misconceptions &amp; Traps ({selectedTier.toUpperCase()} Level)</span>
                </div>
                <div className="space-y-2">
                  {(activeTierData?.common_pitfalls || activeTierData?.pitfalls_to_avoid).map((pitfall: string, pIdx: number) => (
                    <div
                      key={pIdx}
                      className="bg-white/80 border border-amber-200/60 rounded-xl p-3 text-xs sm:text-sm text-amber-950 flex items-start gap-2.5"
                    >
                      <span className="w-5 h-5 rounded-full bg-amber-100 text-amber-800 flex items-center justify-center font-bold text-xs shrink-0 mt-0.5">
                        !
                      </span>
                      <p className="leading-relaxed">{pitfall}</p>
                    </div>
                  ))}
                </div>
              </section>
            )}
          </div>

          {/* ================================================================ */}
          {/* TIER 2: EXPANDABLE / COLLAPSIBLE "GO DEEPER" (DEEP DIVE)         */}
          {/* ================================================================ */}
          <div className="border border-indigo-100 bg-indigo-50/20 rounded-2xl overflow-hidden shadow-xs transition-all">
            {/* Go Deeper Header Button */}
            <button
              onClick={() => setIsGoDeeperOpen((prev) => !prev)}
              className="w-full p-5 sm:p-6 text-left flex flex-col sm:flex-row sm:items-center justify-between gap-3 hover:bg-indigo-50/50 transition group select-none"
            >
              <div className="flex items-start gap-3.5">
                <div className="w-9 h-9 rounded-xl bg-indigo-100 border border-indigo-200 text-indigo-600 flex items-center justify-center font-bold text-lg shrink-0 group-hover:scale-105 transition-transform">
                  <BookOpen className="w-5 h-5 text-indigo-600" />
                </div>
                <div>
                  <div className="flex items-center gap-2.5 flex-wrap">
                    <h3 className="text-base sm:text-lg font-extrabold text-slate-900 group-hover:text-indigo-600 transition">
                      Go Deeper: Runtime Internals &amp; Production Architecture
                    </h3>
                    <span className="text-[10px] font-black uppercase tracking-wider px-2 py-0.5 rounded-full bg-indigo-100 border border-indigo-200 text-indigo-700">
                      Deep Dive
                    </span>
                  </div>
                  <p className="text-xs text-slate-500 mt-0.5">
                    Engine mechanics, failure modes, memory layouts, and staff engineer tradeoffs.
                  </p>
                </div>
              </div>

              <div className="flex items-center gap-2.5 self-start sm:self-auto shrink-0">
                <span className="text-xs font-semibold px-2.5 py-1 rounded-lg bg-white text-slate-700 border border-slate-200 shadow-2xs">
                  {goDeeper.runtime_internals.length} Engine Steps · {goDeeper.corner_cases_and_mistakes.length} Corner Cases
                </span>
                <span className="text-xs font-bold px-3 py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-700 text-white shadow-xs flex items-center gap-1.5 transition">
                  <span>{isGoDeeperOpen ? "Collapse Deep Dive" : "Expand Deep Dive"}</span>
                  {isGoDeeperOpen ? <ChevronUp className="w-3.5 h-3.5" /> : <ChevronDown className="w-3.5 h-3.5" />}
                </span>
              </div>
            </button>

            {/* Go Deeper Expanded Content */}
            {isGoDeeperOpen && (
              <div className="px-5 sm:px-7 pb-7 pt-2 border-t border-indigo-100 space-y-6 animate-in slide-in-from-top-2 duration-200 bg-white">
                {/* Deep Tabs */}
                <div className="flex items-center gap-2 border-b border-slate-200 pb-3 flex-wrap">
                  <button
                    onClick={() => setActiveDeepTab("internals")}
                    className={`px-3.5 py-1.5 rounded-xl text-xs font-bold transition flex items-center gap-1.5 ${
                      activeDeepTab === "internals"
                        ? "bg-indigo-600 text-white shadow-xs"
                        : "bg-slate-100 text-slate-700 hover:text-slate-900 hover:bg-slate-200"
                    }`}
                  >
                    <Settings className="w-3.5 h-3.5" />
                    <span>Engine Internals &amp; Memory</span>
                  </button>
                  <button
                    onClick={() => setActiveDeepTab("corner_cases")}
                    className={`px-3.5 py-1.5 rounded-xl text-xs font-bold transition flex items-center gap-1.5 ${
                      activeDeepTab === "corner_cases"
                        ? "bg-amber-600 text-white shadow-xs"
                        : "bg-slate-100 text-slate-700 hover:text-slate-900 hover:bg-slate-200"
                    }`}
                  >
                    <AlertTriangle className="w-3.5 h-3.5" />
                    <span>Corner Cases &amp; Pitfalls</span>
                  </button>
                  <button
                    onClick={() => setActiveDeepTab("architecture")}
                    className={`px-3.5 py-1.5 rounded-xl text-xs font-bold transition flex items-center gap-1.5 ${
                      activeDeepTab === "architecture"
                        ? "bg-cyan-700 text-white shadow-xs"
                        : "bg-slate-100 text-slate-700 hover:text-slate-900 hover:bg-slate-200"
                    }`}
                  >
                    <Landmark className="w-3.5 h-3.5" />
                    <span>Production Architecture &amp; Q&amp;A</span>
                  </button>
                </div>

                {/* Tab 1: Internals */}
                {activeDeepTab === "internals" && (
                  <div className="space-y-4">
                    {goDeeper.memory_or_engine_layout && (
                      <div className="p-3 bg-indigo-50/70 border border-indigo-100 rounded-xl text-xs text-indigo-900 font-mono flex items-center gap-2">
                        <Brain className="w-4 h-4 text-indigo-600 shrink-0" />
                        <span>{goDeeper.memory_or_engine_layout}</span>
                      </div>
                    )}

                    <div className="space-y-2.5">
                      <span className="text-xs font-bold uppercase tracking-wider text-indigo-700 block">
                        Engine Execution Mechanics:
                      </span>
                      {goDeeper.runtime_internals.map((step, sIdx) => (
                        <div
                          key={sIdx}
                          className="bg-slate-50 border border-slate-200/80 p-4 rounded-xl flex items-start gap-3.5 text-xs sm:text-sm text-slate-800"
                        >
                          <span className="w-6 h-6 rounded-lg bg-indigo-100 border border-indigo-200 text-indigo-700 flex items-center justify-center font-bold text-xs shrink-0">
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
                          className="bg-rose-50/50 border border-rose-200 rounded-xl p-4 space-y-2.5"
                        >
                          <div className="flex items-center gap-2 text-rose-900 font-bold text-xs sm:text-sm">
                            <AlertTriangle className="w-4 h-4 text-rose-600 shrink-0" />
                            <span>{cc.case_or_mistake}</span>
                          </div>
                          <p className="text-slate-600 text-xs">
                            <strong className="text-slate-800">Why it fails:</strong> {cc.why_it_happens}
                          </p>
                          <div className="bg-white p-2.5 rounded-lg border border-slate-200 text-xs font-mono text-emerald-800">
                            <span className="text-slate-500 block text-[10px] font-sans font-semibold">
                              Defensive Guardrail:
                            </span>
                            {cc.defensive_solution}
                          </div>
                        </div>
                      ))}
                    </div>

                    {goDeeper.defensive_coding_rules.length > 0 && (
                      <div className="bg-slate-50 p-4 rounded-xl border border-slate-200/80 space-y-2">
                        <span className="text-xs font-bold uppercase tracking-wider text-emerald-700 block flex items-center gap-1.5">
                          <ShieldCheck className="w-4 h-4 text-emerald-600" />
                          <span>Defensive Coding Checklist:</span>
                        </span>
                        <ul className="space-y-1.5 text-xs text-slate-700">
                          {goDeeper.defensive_coding_rules.map((rule, rIdx) => (
                            <li key={rIdx} className="flex items-start gap-2">
                              <span className="text-emerald-600 font-bold">•</span>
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
                      <div className="bg-emerald-50/70 border border-emerald-200 rounded-xl p-4 text-emerald-950 text-xs sm:text-sm">
                        <span className="font-bold text-emerald-800 block mb-1 uppercase tracking-wider text-xs flex items-center gap-1.5">
                          <ShieldCheck className="w-4 h-4 text-emerald-600" />
                          <span>Production Reliability Invariant Solved:</span>
                        </span>
                        <p>{goDeeper.architectural_problem_solved}</p>
                      </div>
                    )}

                    {/* Tradeoffs Matrix */}
                    {goDeeper.tradeoffs_matrix && Object.keys(goDeeper.tradeoffs_matrix).length > 0 && (
                      <div className="bg-slate-50 border border-slate-200/80 rounded-xl p-4 space-y-2">
                        <span className="font-bold text-slate-800 block mb-2 uppercase tracking-wider text-xs flex items-center gap-1.5">
                          <Scale className="w-4 h-4 text-slate-600" />
                          <span>Complexity &amp; Tradeoffs Matrix:</span>
                        </span>
                        <div className="grid gap-2 sm:grid-cols-2 text-xs">
                          {Object.entries(goDeeper.tradeoffs_matrix).map(([k, v], mIdx) => (
                            <div key={mIdx} className="bg-white p-2.5 rounded-lg border border-slate-200">
                              <span className="font-mono text-indigo-700 font-bold block mb-0.5">{k}:</span>
                              <span className="text-slate-700">{String(v)}</span>
                            </div>
                          ))}
                        </div>
                      </div>
                    )}

                    {/* Interview Q&A */}
                    {goDeeper.interview_qa.length > 0 && (
                      <div className="space-y-3">
                        <span className="font-bold text-indigo-700 block uppercase tracking-wider text-xs flex items-center gap-1.5">
                          <Target className="w-4 h-4 text-indigo-600" />
                          <span>Staff/Principal Engineer Interview Q&amp;A:</span>
                        </span>
                        {goDeeper.interview_qa.map((qa, qIdx) => (
                          <div
                            key={qIdx}
                            className="bg-white border border-slate-200/80 rounded-xl p-4 space-y-2 text-xs sm:text-sm shadow-xs"
                          >
                            <p className="font-bold text-slate-900 flex items-start gap-2">
                              <span className="text-indigo-600 font-mono">Q:</span>
                              <span>{qa.question}</span>
                            </p>
                            <div className="pl-5 text-slate-700 border-l-2 border-indigo-200 leading-relaxed">
                              {qa.answer}
                            </div>
                          </div>
                        ))}
                      </div>
                    )}

                    {/* Key Technical Terms */}
                    {goDeeper.key_terms.length > 0 && (
                      <div className="space-y-2">
                        <span className="font-bold text-slate-700 block uppercase tracking-wider text-xs flex items-center gap-1.5">
                          <BookOpen className="w-4 h-4 text-slate-500" />
                          <span>Production Glossary:</span>
                        </span>
                        <div className="grid gap-2 sm:grid-cols-2 text-xs">
                          {goDeeper.key_terms.map((kt, kIdx) => (
                            <div key={kIdx} className="bg-white p-3 rounded-lg border border-slate-200">
                              <span className="font-bold text-slate-900 block mb-0.5">{kt.term}</span>
                              <span className="text-slate-600">{kt.definition}</span>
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
            <section className="border-t border-slate-200 pt-7 space-y-5">
              <div className="flex items-center justify-between">
                <div>
                  <div className="flex items-center gap-2 text-indigo-700 font-bold uppercase text-xs tracking-wider">
                    <span className="w-2 h-2 rounded-full bg-indigo-600" />
                    Quick Check Verification (Pass requires ≥ 2/3 correct)
                  </div>
                  <p className="text-slate-600 text-xs mt-0.5">
                    Reinforces mental model and syntax invariants. Answers evaluated server-side.
                  </p>
                </div>
                {allGraded && (
                  <div
                    className={`px-3 py-1 rounded-full text-xs font-bold border flex items-center gap-1.5 ${
                      hasPassed
                        ? "bg-emerald-50 border-emerald-200 text-emerald-700"
                        : "bg-amber-50 border-amber-200 text-amber-700"
                    }`}
                  >
                    {hasPassed && <Check className="w-3.5 h-3.5 text-emerald-600" />}
                    <span>Score: {correctCount}/{totalQuestions} {hasPassed ? "Passed" : "Needs Review"}</span>
                  </div>
                )}
              </div>

              {errorMsg && (
                <div className="bg-rose-50 border border-rose-200 text-rose-800 text-xs p-3 rounded-xl flex items-start gap-2">
                  <AlertCircle className="w-4 h-4 text-rose-600 shrink-0 mt-0.5" />
                  <span>{errorMsg}</span>
                </div>
              )}

              <div className="space-y-5">
                {concept.quick_checks.map((q, idx) => {
                  const graded = gradingResults[q.id];
                  const selected = selectedAnswers[q.id];

                  return (
                    <div key={q.id} className="bg-slate-50/80 border border-slate-200/80 rounded-xl p-5 space-y-3.5">
                      <div className="flex items-start gap-3">
                        <span className="text-xs font-bold text-indigo-700 bg-indigo-50 px-2 py-0.5 rounded border border-indigo-200/80">
                          Q{idx + 1}
                        </span>
                        <p className="font-medium text-slate-900 text-sm sm:text-base">{q.question}</p>
                      </div>

                      <div className="grid gap-2 sm:grid-cols-2 pt-1">
                        {q.options.map((opt, optIdx) => {
                          const isSelected = selected === optIdx;
                          let btnStyle = "border-slate-200 bg-white text-slate-800 hover:bg-slate-50";

                          if (graded) {
                            if (optIdx === graded.correct_option_index) {
                              btnStyle = "border-emerald-300 bg-emerald-50 text-emerald-950 font-semibold shadow-xs";
                            } else if (isSelected && !graded.is_correct) {
                              btnStyle = "border-rose-300 bg-rose-50 text-rose-950";
                            } else {
                              btnStyle = "border-slate-200/60 bg-slate-50/60 text-slate-400 opacity-60";
                            }
                          } else if (isSelected) {
                            btnStyle = "border-indigo-500 bg-indigo-50 text-indigo-950 font-medium ring-1 ring-indigo-500";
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
                            className="px-4 py-1.5 text-xs font-bold rounded-lg bg-indigo-600 hover:bg-indigo-700 disabled:opacity-50 text-white transition shadow-xs"
                          >
                            {submittingQId === q.id ? "Checking..." : "Submit Answer"}
                          </button>
                        </div>
                      ) : (
                        <div
                          className={`p-3 rounded-lg text-xs border ${
                            graded.is_correct
                              ? "bg-emerald-50 border-emerald-200 text-emerald-900"
                              : "bg-rose-50 border-rose-200 text-rose-900"
                          }`}
                        >
                          <div className="font-bold mb-1 flex items-center gap-1.5">
                            {graded.is_correct ? (
                              <Check className="w-3.5 h-3.5 text-emerald-600" />
                            ) : (
                              <X className="w-3.5 h-3.5 text-rose-600" />
                            )}
                            <span>{graded.is_correct ? "Correct!" : "Incorrect"}</span>
                          </div>
                          <p className="text-slate-700 leading-normal">{graded.explanation}</p>
                        </div>
                      )}
                    </div>
                  );
                })}
              </div>

              {allGraded && !hasPassed && (
                <div className="bg-amber-50 border border-amber-200 rounded-xl p-4 flex flex-col sm:flex-row items-center justify-between gap-3">
                  <div className="text-xs text-amber-900">
                    You scored {correctCount}/{totalQuestions}. You can review your mistakes and retry, or proceed flagged as &ldquo;Needs Revision&rdquo;.
                  </div>
                  <div className="flex items-center gap-2">
                    <button
                      onClick={handleRetryQuiz}
                      className="px-3.5 py-1.5 rounded-lg border border-slate-300 bg-white hover:bg-slate-50 text-xs font-semibold text-slate-700 transition shadow-xs"
                    >
                      Retry Quiz
                    </button>
                    {attemptsCount >= 1 && (
                      <button
                        onClick={handleProceedNeedsRevision}
                        className="px-3.5 py-1.5 rounded-lg bg-amber-600 hover:bg-amber-700 text-xs font-semibold text-white transition shadow-xs"
                      >
                        Proceed (Needs Revision)
                      </button>
                    )}
                  </div>
                </div>
              )}
            </section>
          )}

          {!hasQuickChecks && (
            <section className="border-t border-slate-200 pt-7 space-y-4">
              <div className="bg-sky-50/70 border border-sky-200 rounded-2xl p-5 space-y-3">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="flex items-center gap-2 text-sky-900 font-bold uppercase text-xs tracking-wider">
                    <AlertCircle className="w-4 h-4 text-sky-600 shrink-0" />
                    <span>No Quick Checks Configured Yet</span>
                  </div>
                  <span className="px-2.5 py-0.5 rounded-full text-[11px] font-bold bg-white text-sky-700 border border-sky-200">
                    Lesson Review Mode
                  </span>
                </div>
                <p className="text-xs sm:text-sm text-slate-700 leading-relaxed">
                  No Quick Check quiz questions are configured for this concept yet. After reviewing the lesson and examples above, mark this concept as reviewed to continue to your practice tasks. No quiz pass or mastery CUI credit is awarded for unassessed concepts.
                </p>

                {errorMsg && (
                  <div className="bg-rose-50 border border-rose-200 text-rose-800 text-xs p-3 rounded-xl flex items-start gap-2">
                    <AlertCircle className="w-4 h-4 text-rose-600 shrink-0 mt-0.5" />
                    <span>{errorMsg}</span>
                  </div>
                )}

                <div className="flex flex-wrap items-center justify-between gap-3 pt-1">
                  {markedReviewed ? (
                    <span className="inline-flex items-center gap-1.5 text-xs font-bold text-sky-800 bg-white border border-sky-200 px-3 py-1.5 rounded-lg">
                      <Check className="w-4 h-4 text-sky-600" />
                      <span>Concept Lesson Reviewed (Ready to Continue)</span>
                    </span>
                  ) : (
                    <button
                      type="button"
                      disabled={markingReviewed}
                      onClick={handleCompleteNoQuickCheck}
                      className="px-4 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-700 disabled:opacity-50 text-white text-xs font-bold transition shadow-xs inline-flex items-center gap-1.5 cursor-pointer"
                    >
                      <Check className="w-3.5 h-3.5" />
                      <span>{markingReviewed ? "Saving Review..." : "Mark Concept Reviewed & Continue"}</span>
                    </button>
                  )}
                </div>
              </div>
            </section>
          )}

          {/* ================================================================ */}
          {/* 1-CLICK COMPREHENSION FEEDBACK PULSE                             */}
          {/* ================================================================ */}
          <UnderstandingPulse
            conceptId={concept.id}
            conceptTitle={concept.title}
            currentTier={selectedTier}
            onTierChangeRequested={(tier) => setSelectedTier(tier)}
          />

        </div>

        {/* Modal Footer */}
        <div className="px-5 sm:px-7 py-4 border-t border-slate-200 bg-white flex flex-wrap items-center justify-between gap-3">
          <div className="text-xs text-slate-500">
            {hasPassed ? (
              <span className="text-emerald-700 font-bold flex items-center gap-1.5">
                <Check className="w-4 h-4 text-emerald-600" />
                <span>Concept Drill Completed</span>
              </span>
            ) : !hasQuickChecks && markedReviewed ? (
              <span className="text-sky-700 font-bold flex items-center gap-1.5">
                <Check className="w-4 h-4 text-sky-600" />
                <span>Concept Lesson Reviewed (No Quick Checks Configured)</span>
              </span>
            ) : !hasQuickChecks ? (
              <span>No Quick Checks configured — mark the lesson reviewed to continue.</span>
            ) : (
              <span>Pass the Quick Check drill above to complete this concept.</span>
            )}
          </div>
          <div className="flex items-center gap-2">
            {!hasQuickChecks && !markedReviewed && (
              <button
                type="button"
                disabled={markingReviewed}
                onClick={handleCompleteNoQuickCheck}
                className="px-4 py-2 text-xs font-bold rounded-xl bg-indigo-600 hover:bg-indigo-700 disabled:opacity-50 text-white transition shadow-xs cursor-pointer"
              >
                {markingReviewed ? "Saving..." : "Mark Reviewed & Continue"}
              </button>
            )}
            <button
              type="button"
              onClick={onClose}
              className="px-5 py-2 text-xs font-bold rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-700 transition border border-slate-200 cursor-pointer"
            >
              Close Lesson
            </button>
          </div>
        </div>

      </div>
    </div>
  );
}
