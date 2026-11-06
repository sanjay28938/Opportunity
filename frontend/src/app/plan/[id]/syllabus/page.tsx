"use client";

import { useEffect, useState, useCallback } from "react";
import { useParams, useRouter } from "next/navigation";
import Link from "next/link";
import { planApi } from "@/lib/api";
import { isAuthenticated } from "@/lib/auth";
import { PlanResponse, PlanStepResponse } from "@/types";
import { getConceptDetails, ConceptDetail } from "@/lib/syllabusConcepts";
import Concept3DViewer from "@/components/Concept3DViewer";

export default function DomainSyllabusPage() {
  const router = useRouter();
  const params = useParams();
  const planId = Number(params?.id);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [plan, setPlan] = useState<PlanResponse | null>(null);

  // Concept 3D Studio Modal State
  const [selectedConcept, setSelectedConcept] = useState<ConceptDetail | null>(null);
  const [activeTab, setActiveTab] = useState<"3d" | "theory" | "code" | "specs">("3d");
  const [selectedLayerIndex, setSelectedLayerIndex] = useState<number>(0);
  const [copiedCodeIndex, setCopiedCodeIndex] = useState<number | null>(null);

  const loadPlan = useCallback(async () => {
    if (!isAuthenticated()) {
      router.push("/login");
      return;
    }

    if (isNaN(planId)) {
      setError("Invalid plan ID.");
      setLoading(false);
      return;
    }

    try {
      setLoading(true);
      setError(null);
      const data = await planApi.getPlan(planId);
      setPlan(data);
    } catch (err: any) {
      if (err.status === 401) {
        router.push("/login");
        return;
      }
      setError(err.message || "Failed to load syllabus.");
    } finally {
      setLoading(false);
    }
  }, [planId, router]);

  useEffect(() => {
    loadPlan();
  }, [loadPlan]);

  const handlePrint = () => {
    window.print();
  };

  const handleOpenConcept = (topicTitle: string) => {
    const concept = getConceptDetails(topicTitle, plan?.target_role);
    setSelectedConcept(concept);
    setActiveTab("3d");
    setSelectedLayerIndex(0);
  };

  const handleCopyCode = (codeText: string, idx: number) => {
    navigator.clipboard.writeText(codeText);
    setCopiedCodeIndex(idx);
    setTimeout(() => setCopiedCodeIndex(null), 2000);
  };

  if (loading) {
    return (
      <div className="max-w-4xl mx-auto py-24 text-center">
        <div className="w-12 h-12 border-4 border-indigo-200 border-t-indigo-600 rounded-full animate-spin mx-auto mb-4" />
        <h2 className="text-lg font-bold text-slate-800">Loading Full Domain Syllabus...</h2>
        <p className="text-sm text-slate-500 mt-1">Organizing curriculum phases, concepts, and 3D architectural models...</p>
      </div>
    );
  }

  if (error || !plan) {
    return (
      <div className="max-w-xl mx-auto my-12 bg-white p-8 rounded-2xl border border-slate-200 text-center shadow-sm">
        <div className="w-12 h-12 bg-rose-50 text-rose-600 rounded-full flex items-center justify-center mx-auto mb-4 text-xl">
          ⚠️
        </div>
        <h2 className="text-xl font-bold text-slate-900 mb-2">Syllabus Unavailable</h2>
        <p className="text-sm text-slate-600 mb-6">{error || "Could not load syllabus data."}</p>
        <Link
          href="/dashboard"
          className="px-5 py-2.5 rounded-lg bg-indigo-600 text-white font-medium hover:bg-indigo-700 transition-colors inline-block text-sm"
        >
          &larr; Back to Dashboard
        </Link>
      </div>
    );
  }

  // Group steps by Phase
  const phaseGroups: { phaseName: string; steps: PlanStepResponse[] }[] = [];
  const map = new Map<string, PlanStepResponse[]>();
  for (const s of plan.steps) {
    const list = map.get(s.phase_name) || [];
    list.push(s);
    map.set(s.phase_name, list);
  }
  for (const [phaseName, steps] of Array.from(map.entries())) {
    phaseGroups.push({ phaseName, steps });
  }

  const durationMonths = plan.duration_months || plan.result_json?.duration_months || 5;

  return (
    <div className="max-w-5xl mx-auto pb-20 px-4 sm:px-6 space-y-8">
      {/* Top Breadcrumb & Print Button */}
      <div className="flex items-center justify-between gap-4 print:hidden">
        <div className="flex items-center gap-3">
          <Link
            href={`/plan/${planId}`}
            className="text-sm font-semibold text-slate-500 hover:text-indigo-600 transition inline-flex items-center gap-1.5"
          >
            &larr; Back to Learning Phases
          </Link>
          <span className="text-slate-300">•</span>
          <Link
            href="/dashboard"
            className="text-sm font-semibold text-slate-500 hover:text-indigo-600 transition"
          >
            Dashboard
          </Link>
        </div>

        <button
          onClick={handlePrint}
          className="px-4 py-2 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-700 text-xs font-bold transition flex items-center gap-1.5 border border-slate-200 shadow-2xs"
        >
          <span>🖨️</span>
          <span>Print / Save PDF</span>
        </button>
      </div>

      {/* Syllabus Header Card */}
      <div className="bg-white rounded-3xl border border-slate-200 p-6 sm:p-8 shadow-sm">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-6">
          <div className="space-y-2">
            <div className="flex items-center gap-2 flex-wrap">
              <span className="px-3 py-0.5 rounded-full text-xs font-bold uppercase tracking-wider bg-indigo-50 text-indigo-700 border border-indigo-200">
                {plan.target_role}
              </span>
              <span className="px-3 py-0.5 rounded-full text-xs font-bold uppercase tracking-wider bg-purple-50 text-purple-700 border border-purple-200">
                📅 {durationMonths} Months Curriculum
              </span>
              <span className="px-3 py-0.5 rounded-full text-xs font-bold uppercase tracking-wider bg-emerald-50 text-emerald-800 border border-emerald-300">
                {plan.roadmap_pattern === "pattern_1" ? "Pattern 1 (Mastery Track)" : "Pattern 2 (Foundation Track)"}
              </span>
              <span className="px-3 py-0.5 rounded-full text-xs font-bold uppercase tracking-wider bg-amber-50 text-amber-800 border border-amber-300">
                ✨ Interactive 3D Models Enabled
              </span>
            </div>
            <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight">
              Official Curriculum &amp; Concept Syllabus
            </h1>
            <p className="text-xs sm:text-sm text-slate-600 max-w-2xl leading-relaxed">
              Explore your week-by-week topic syllabus with <strong>interactive 3D architecture models</strong>, comprehensive technical theory, and production-grade code programs.
            </p>
          </div>

          <div className="shrink-0 p-4 bg-slate-50 rounded-2xl border border-slate-100 text-center sm:text-right">
            <span className="block text-2xl font-black text-indigo-600">
              {plan.steps.length}
            </span>
            <span className="text-[11px] font-bold text-slate-500 uppercase tracking-wider">
              Total Day Lessons
            </span>
          </div>
        </div>
      </div>

      {/* ========================================================
          PHASE-BY-PHASE SYLLABUS BREAKDOWN
          ======================================================== */}
      <div className="space-y-6">
        {phaseGroups.map((group, pIdx) => {
          const checkpoint = plan.checkpoint_schedule?.find(
            (cp) => cp.checkpoint_index === pIdx + 1
          );

          return (
            <div
              key={pIdx}
              className="bg-white rounded-3xl border border-slate-200 shadow-sm overflow-hidden"
            >
              {/* Phase Header */}
              <div className="bg-slate-50/80 p-6 border-b border-slate-200 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
                <div className="flex items-center gap-3">
                  <span className="w-9 h-9 rounded-xl bg-indigo-600 text-white font-black text-sm flex items-center justify-center shrink-0 shadow-2xs">
                    P{pIdx + 1}
                  </span>
                  <div>
                    <span className="text-[10px] font-bold uppercase tracking-wider text-indigo-600 block">
                      Curriculum Phase {pIdx + 1}
                    </span>
                    <h2 className="text-lg font-bold text-slate-900">
                      {group.phaseName}
                    </h2>
                  </div>
                </div>

                {checkpoint && (
                  <div className="flex items-center gap-2 bg-white px-3 py-1.5 rounded-xl border border-slate-200 text-xs">
                    <span className="text-amber-500">⏱️</span>
                    <span className="font-semibold text-slate-700">
                      Checkpoint {checkpoint.checkpoint_index}: Day {checkpoint.day_number}
                    </span>
                  </div>
                )}
              </div>

              {/* Day Steps Roster */}
              <div className="divide-y divide-slate-100">
                {group.steps.map((step, sIdx) => {
                  const topics = step.key_topics || [];
                  const tasks = step.practice_tasks || [];

                  return (
                    <div key={step.id} className="p-6 hover:bg-slate-50/40 transition">
                      <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-3 mb-3">
                        <div className="flex items-center gap-2.5">
                          <span className="text-xs font-bold text-slate-400">
                            Day {sIdx + 1}:
                          </span>
                          <h3 className="text-sm sm:text-base font-bold text-slate-900">
                            {step.title}
                          </h3>
                        </div>

                        <div className="flex items-center gap-2 shrink-0 flex-wrap">
                          {/* 3D Concept Model Button */}
                          <button
                            onClick={() => handleOpenConcept(topics[0] || step.title)}
                            className="print:hidden text-xs font-bold text-purple-700 hover:text-purple-900 bg-purple-50 hover:bg-purple-100 px-3 py-1 rounded-lg transition border border-purple-200 flex items-center gap-1.5 shadow-2xs"
                          >
                            <span>🎮</span>
                            <span>3D Model &amp; Theory &rarr;</span>
                          </button>

                          <span className="text-[11px] font-semibold uppercase px-2 py-0.5 rounded-md bg-slate-100 text-slate-600">
                            {step.step_type}
                          </span>
                          <span className="text-[11px] font-medium text-slate-500 bg-slate-50 px-2 py-0.5 rounded-md border border-slate-100">
                            ~{step.estimated_hours}h
                          </span>

                          {/* Original Daily Drill Link (Completely Untouched) */}
                          <Link
                            href={`/plan/${planId}/day/${step.id}`}
                            className="print:hidden text-xs font-bold text-indigo-600 hover:text-indigo-800 bg-indigo-50 hover:bg-indigo-100 px-3 py-1 rounded-lg transition"
                          >
                            Open Drill &rarr;
                          </Link>
                        </div>
                      </div>

                      <p className="text-xs text-slate-600 mb-4 leading-relaxed">
                        {step.description}
                      </p>

                      {/* Key Topics List with Clickable 3D Exploration */}
                      {topics.length > 0 && (
                        <div className="mb-3">
                          <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider block mb-1.5">
                            Core Topics (Click to Explore in 3D):
                          </span>
                          <div className="flex flex-wrap gap-1.5">
                            {topics.map((t, tIdx) => (
                              <button
                                key={tIdx}
                                onClick={() => handleOpenConcept(t)}
                                className="px-2.5 py-1 rounded-md text-xs font-medium bg-slate-50 hover:bg-purple-50 text-slate-700 hover:text-purple-700 border border-slate-200 hover:border-purple-300 transition flex items-center gap-1 shadow-2xs group"
                              >
                                <span className="group-hover:scale-125 transition-transform">🔬</span>
                                <span>{t}</span>
                              </button>
                            ))}
                          </div>
                        </div>
                      )}

                      {/* Practice Tasks */}
                      {tasks.length > 0 && (
                        <div className="pt-2">
                          <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider block mb-1">
                            Hands-On Practice Exercises:
                          </span>
                          <ul className="space-y-1 text-xs text-slate-600">
                            {tasks.map((task, tIdx) => (
                              <li key={tIdx} className="flex items-start gap-1.5">
                                <span className="text-indigo-500 font-bold">•</span>
                                <span>{task}</span>
                              </li>
                            ))}
                          </ul>
                        </div>
                      )}
                    </div>
                  );
                })}
              </div>
            </div>
          );
        })}
      </div>

      {/* ========================================================
          CONCEPT 3D STUDIO & KNOWLEDGE EXPLORER MODAL
          ======================================================== */}
      {selectedConcept && (
        <div className="fixed inset-0 z-50 bg-slate-950/75 backdrop-blur-md flex items-center justify-center p-3 sm:p-6 overflow-hidden">
          <div className="bg-slate-900 border border-slate-800 text-slate-100 max-w-5xl w-full max-h-[92vh] rounded-3xl shadow-2xl flex flex-col overflow-hidden animate-in fade-in duration-200">
            {/* Modal Header */}
            <div className="p-6 border-b border-slate-800 flex items-start justify-between gap-4 shrink-0 bg-slate-950/60">
              <div className="space-y-1">
                <div className="flex items-center gap-2 flex-wrap">
                  <span className="px-2.5 py-0.5 rounded-full text-[10px] font-bold uppercase tracking-wider bg-purple-500/20 text-purple-300 border border-purple-500/30">
                    🎮 3D Concept Visualizer
                  </span>
                  <span className="px-2.5 py-0.5 rounded-full text-[10px] font-bold uppercase tracking-wider bg-indigo-500/20 text-indigo-300 border border-indigo-500/30">
                    {selectedConcept.domain}
                  </span>
                </div>
                <h2 className="text-xl sm:text-2xl font-black text-white tracking-tight">
                  {selectedConcept.title}
                </h2>
                <p className="text-xs text-slate-400 max-w-2xl">
                  {selectedConcept.summary}
                </p>
              </div>

              <button
                onClick={() => setSelectedConcept(null)}
                className="w-9 h-9 rounded-full bg-slate-800 hover:bg-slate-700 text-slate-300 hover:text-white font-bold flex items-center justify-center transition border border-slate-700 shrink-0"
              >
                ✕
              </button>
            </div>

            {/* Modal Tab Selector */}
            <div className="px-6 py-2.5 border-b border-slate-800 bg-slate-950/40 flex items-center gap-2 overflow-x-auto shrink-0">
              {[
                { id: "3d", label: "🎮 3D Architecture Model" },
                { id: "theory", label: "📖 Concept Theory & Mechanics" },
                { id: "code", label: "💻 Working Programs & Code" },
                { id: "specs", label: "📐 System Layer Specs" },
              ].map((tab) => (
                <button
                  key={tab.id}
                  onClick={() => setActiveTab(tab.id as any)}
                  className={`px-3.5 py-1.5 rounded-xl text-xs font-bold transition shrink-0 ${
                    activeTab === tab.id
                      ? "bg-indigo-600 text-white shadow-md shadow-indigo-600/30"
                      : "text-slate-400 hover:text-white hover:bg-slate-800"
                  }`}
                >
                  {tab.label}
                </button>
              ))}
            </div>

            {/* Modal Scrollable Body */}
            <div className="flex-1 overflow-y-auto p-6 space-y-6">
              {/* ========================================================
                  TAB 1: 3D INTERACTIVE ARCHITECTURE MODEL
                  ======================================================== */}
              {activeTab === "3d" && (
                <div className="space-y-6">
                  {/* 3D Canvas Visualizer */}
                  <Concept3DViewer
                    modelType={selectedConcept.modelType}
                    modelLabel={selectedConcept.modelLabel}
                    layers={selectedConcept.layers}
                    selectedLayerIndex={selectedLayerIndex}
                    onSelectLayer={(idx) => setSelectedLayerIndex(idx)}
                  />

                  {/* Selected Layer Inspector Card */}
                  {selectedConcept.layers[selectedLayerIndex] && (
                    <div className="p-5 rounded-2xl bg-slate-950 border border-slate-800 space-y-2">
                      <div className="flex items-center justify-between text-xs">
                        <span className="font-mono font-bold uppercase text-[10px] px-2 py-0.5 rounded bg-indigo-500/20 text-indigo-300 border border-indigo-500/30">
                          Active Layer {selectedLayerIndex + 1}
                        </span>
                        <span className="text-slate-400 text-[11px]">
                          Tech Stack: <strong className="text-slate-200">{selectedConcept.layers[selectedLayerIndex].technology}</strong>
                        </span>
                      </div>
                      <h4 className="text-base font-bold text-white">
                        {selectedConcept.layers[selectedLayerIndex].name}
                      </h4>
                      <p className="text-xs text-indigo-300 font-medium">
                        Role: {selectedConcept.layers[selectedLayerIndex].role}
                      </p>
                      <p className="text-xs text-slate-400 leading-relaxed pt-1">
                        {selectedConcept.layers[selectedLayerIndex].details}
                      </p>
                    </div>
                  )}

                  {/* Layer Quick Selection Grid */}
                  <div>
                    <span className="text-[10px] font-bold uppercase tracking-wider text-slate-400 block mb-2">
                      Click to highlight and inspect any layer in the 3D model:
                    </span>
                    <div className="grid grid-cols-2 sm:grid-cols-4 gap-2.5">
                      {selectedConcept.layers.map((l, lIdx) => (
                        <button
                          key={lIdx}
                          onClick={() => setSelectedLayerIndex(lIdx)}
                          className={`p-3 rounded-xl border text-left transition ${
                            selectedLayerIndex === lIdx
                              ? "bg-indigo-600/30 border-indigo-400 text-white"
                              : "bg-slate-950 border-slate-800 text-slate-400 hover:border-slate-700"
                          }`}
                        >
                          <span className="text-[9px] font-mono uppercase block text-slate-400 mb-0.5">
                            Layer {lIdx + 1}
                          </span>
                          <span className="text-xs font-bold block truncate text-slate-200">
                            {l.name}
                          </span>
                        </button>
                      ))}
                    </div>
                  </div>
                </div>
              )}

              {/* ========================================================
                  TAB 2: DEEP-DIVE THEORY & MECHANICS
                  ======================================================== */}
              {activeTab === "theory" && (
                <div className="space-y-6 text-sm">
                  {/* Overview */}
                  <div className="p-5 rounded-2xl bg-slate-950 border border-slate-800 space-y-2">
                    <h3 className="text-xs font-bold uppercase tracking-wider text-indigo-400">
                      Technical Overview
                    </h3>
                    <p className="text-xs sm:text-sm text-slate-300 leading-relaxed">
                      {selectedConcept.theory.overview}
                    </p>
                  </div>

                  {/* How It Works (Numbered) */}
                  <div className="p-5 rounded-2xl bg-slate-950 border border-slate-800 space-y-3">
                    <h3 className="text-xs font-bold uppercase tracking-wider text-purple-400">
                      How It Works Under the Hood
                    </h3>
                    <div className="space-y-2.5">
                      {selectedConcept.theory.howItWorks.map((step, idx) => (
                        <div key={idx} className="flex items-start gap-3 text-xs sm:text-sm text-slate-300">
                          <span className="w-5 h-5 rounded-full bg-purple-500/20 text-purple-300 font-bold text-[11px] flex items-center justify-center shrink-0 border border-purple-500/30">
                            {idx + 1}
                          </span>
                          <p className="leading-relaxed">{step}</p>
                        </div>
                      ))}
                    </div>
                  </div>

                  {/* Real-World Production Use Cases */}
                  <div className="p-5 rounded-2xl bg-slate-950 border border-slate-800 space-y-3">
                    <h3 className="text-xs font-bold uppercase tracking-wider text-emerald-400">
                      Real-World Production Scenarios
                    </h3>
                    <ul className="space-y-2 text-xs sm:text-sm text-slate-300">
                      {selectedConcept.theory.realWorldUseCases.map((uc, idx) => (
                        <li key={idx} className="flex items-start gap-2">
                          <span className="text-emerald-400 font-bold">✓</span>
                          <span>{uc}</span>
                        </li>
                      ))}
                    </ul>
                  </div>

                  {/* Campus Recruitment & Interview Tips */}
                  <div className="p-5 rounded-2xl bg-amber-500/10 border border-amber-500/30 space-y-3">
                    <h3 className="text-xs font-bold uppercase tracking-wider text-amber-300 flex items-center gap-2">
                      <span>💡</span>
                      <span>Campus Recruitment &amp; Technical Interview Tips</span>
                    </h3>
                    <ul className="space-y-2 text-xs sm:text-sm text-amber-100">
                      {selectedConcept.theory.interviewTips.map((tip, idx) => (
                        <li key={idx} className="flex items-start gap-2">
                          <span className="text-amber-400 font-bold">•</span>
                          <span>{tip}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                </div>
              )}

              {/* ========================================================
                  TAB 3: WORKING PROGRAMS & CODE
                  ======================================================== */}
              {activeTab === "code" && (
                <div className="space-y-6">
                  {selectedConcept.codeSnippets.map((snippet, sIdx) => (
                    <div key={sIdx} className="rounded-2xl bg-slate-950 border border-slate-800 overflow-hidden space-y-3">
                      {/* Code Header with Copy Button */}
                      <div className="p-4 bg-slate-900 border-b border-slate-800 flex items-center justify-between">
                        <div>
                          <span className="text-[10px] font-mono uppercase font-bold text-indigo-400 px-2 py-0.5 rounded bg-indigo-500/20 border border-indigo-500/30">
                            {snippet.language}
                          </span>
                          <h4 className="text-xs sm:text-sm font-bold text-white mt-1">
                            {snippet.title}
                          </h4>
                        </div>

                        <button
                          onClick={() => handleCopyCode(snippet.code, sIdx)}
                          className="px-3 py-1.5 rounded-xl bg-slate-800 hover:bg-slate-700 text-xs font-bold text-slate-200 transition border border-slate-700 flex items-center gap-1.5 shadow-2xs"
                        >
                          <span>{copiedCodeIndex === sIdx ? "✓" : "📋"}</span>
                          <span>{copiedCodeIndex === sIdx ? "Copied!" : "Copy Code"}</span>
                        </button>
                      </div>

                      {/* Code Block */}
                      <div className="p-4 overflow-x-auto">
                        <pre className="font-mono text-xs text-indigo-200 leading-relaxed">
                          <code>{snippet.code}</code>
                        </pre>
                      </div>

                      {/* Explanation & Console Output */}
                      <div className="p-4 bg-slate-900/60 border-t border-slate-800 text-xs space-y-2">
                        <p className="text-slate-400">
                          <strong className="text-slate-200">Logic Breakdown:</strong> {snippet.explanation}
                        </p>
                        {snippet.output && (
                          <div className="p-3 bg-black/70 rounded-xl border border-slate-800">
                            <span className="text-[10px] font-mono text-emerald-400 uppercase tracking-wider block mb-1">
                              Console Execution Output:
                            </span>
                            <pre className="font-mono text-xs text-emerald-300">
                              {snippet.output}
                            </pre>
                          </div>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              )}

              {/* ========================================================
                  TAB 4: SYSTEM LAYER SPECIFICATIONS
                  ======================================================== */}
              {activeTab === "specs" && (
                <div className="space-y-4">
                  <div className="rounded-2xl border border-slate-800 overflow-hidden bg-slate-950">
                    <table className="w-full text-left text-xs">
                      <thead className="bg-slate-900 text-slate-400 uppercase font-semibold border-b border-slate-800">
                        <tr>
                          <th className="py-3 px-4">Architecture Layer</th>
                          <th className="py-3 px-4">Design Role</th>
                          <th className="py-3 px-4">Core Technology</th>
                          <th className="py-3 px-4">Implementation Specs</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-slate-800/80">
                        {selectedConcept.layers.map((l, lIdx) => (
                          <tr key={lIdx} className="hover:bg-slate-900/40">
                            <td className="py-3.5 px-4 font-bold text-white whitespace-nowrap">
                              {l.name}
                            </td>
                            <td className="py-3.5 px-4 text-indigo-300 font-medium">
                              {l.role}
                            </td>
                            <td className="py-3.5 px-4 font-mono text-emerald-400 text-[11px]">
                              {l.technology}
                            </td>
                            <td className="py-3.5 px-4 text-slate-400">
                              {l.details}
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </div>
              )}
            </div>

            {/* Modal Footer */}
            <div className="p-4 bg-slate-950/80 border-t border-slate-800 flex items-center justify-between text-xs shrink-0">
              <span className="text-slate-500">
                OpportunityAI Interactive Concept Studio • Real-Time 3D Engine
              </span>
              <button
                onClick={() => setSelectedConcept(null)}
                className="px-5 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-white font-bold transition"
              >
                Close Studio
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
