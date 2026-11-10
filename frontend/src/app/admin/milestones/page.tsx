"use client";

import { useEffect, useState, useCallback } from "react";
import { useRouter } from "next/navigation";
import { domainApi, milestoneAdminApi } from "@/lib/api";
import { getUser } from "@/lib/auth";
import { Domain, MilestoneExamResponse, MilestoneQuestionItem } from "@/types";
import AdminNav from "@/components/AdminNav";

export default function AdminMilestonesPage() {
  const router = useRouter();
  const [domains, setDomains] = useState<Domain[]>([]);
  const [selectedDomainId, setSelectedDomainId] = useState<number | null>(null);
  const [selectedCheckpoint, setSelectedCheckpoint] = useState<number>(1);
  const [loadingDomains, setLoadingDomains] = useState<boolean>(true);
  const [loadingExam, setLoadingExam] = useState<boolean>(false);
  const [saving, setSaving] = useState<boolean>(false);
  const [seeding, setSeeding] = useState<boolean>(false);
  const [toast, setToast] = useState<{ type: "success" | "error"; text: string } | null>(null);
  const [error, setError] = useState<string | null>(null);

  // Exam editor state
  const [examId, setExamId] = useState<number | null>(null);
  const [title, setTitle] = useState<string>("");
  const [description, setDescription] = useState<string>("");
  const [timeLimitMinutes, setTimeLimitMinutes] = useState<number>(45);
  const [passingPercentage, setPassingPercentage] = useState<number>(70);
  const [isActive, setIsActive] = useState<boolean>(true);
  const [questions, setQuestions] = useState<MilestoneQuestionItem[]>([]);

  // Question modal state (add or edit)
  const [questionModalOpen, setQuestionModalOpen] = useState<boolean>(false);
  const [editingQuestionIdx, setEditingQuestionIdx] = useState<number | null>(null);
  const [qText, setQText] = useState<string>("");
  const [qOptions, setQOptions] = useState<string[]>(["", "", "", ""]);
  const [qCorrectIdx, setQCorrectIdx] = useState<number>(0);
  const [qConcept, setQConcept] = useState<string>("");
  const [qExplanation, setQExplanation] = useState<string>("");

  const showToast = (text: string, type: "success" | "error" = "success") => {
    setToast({ text, type });
    setTimeout(() => setToast(null), 4000);
  };

  // Auth check & load domains
  useEffect(() => {
    const user = getUser();
    if (!user) {
      router.push("/login");
      return;
    }
    if (user.role !== "head_admin") {
      setError("Access Restricted: Milestone authoring is reserved for Head Administrators.");
      setLoadingDomains(false);
      return;
    }

    async function fetchDomains() {
      try {
        setLoadingDomains(true);
        const list = await domainApi.list();
        setDomains(list);
        if (list.length > 0) {
          setSelectedDomainId(list[0].id);
        }
      } catch (err: any) {
        setError(err.message || "Failed to load domains.");
      } finally {
        setLoadingDomains(false);
      }
    }
    fetchDomains();
  }, [router]);

  // Load milestone exam when domain or checkpoint changes
  const loadExam = useCallback(async () => {
    if (!selectedDomainId) return;
    try {
      setLoadingExam(true);
      const summaries = await milestoneAdminApi.listExams(selectedDomainId);
      const matching = summaries.find((s) => s.checkpoint_index === selectedCheckpoint);

      if (matching) {
        const full = await milestoneAdminApi.getExam(matching.id);
        setExamId(full.id);
        setTitle(full.title);
        setDescription(full.description || "");
        setTimeLimitMinutes(full.time_limit_minutes || 45);
        setPassingPercentage(full.passing_percentage || 70);
        setIsActive(full.is_active ?? true);
        setQuestions(full.questions || []);
      } else {
        // Defaults for an uncreated exam
        const selDom = domains.find((d) => d.id === selectedDomainId);
        setExamId(null);
        setTitle(`${selDom?.name || "Domain"} - Checkpoint ${selectedCheckpoint} Milestone Exam`);
        setDescription(`Comprehensive assessment for checkpoint ${selectedCheckpoint}`);
        setTimeLimitMinutes(45);
        setPassingPercentage(70);
        setIsActive(true);
        setQuestions([]);
      }
    } catch (err: any) {
      showToast(err.message || "Failed to load exam details.", "error");
    } finally {
      setLoadingExam(false);
    }
  }, [selectedDomainId, selectedCheckpoint, domains]);

  useEffect(() => {
    if (selectedDomainId) {
      loadExam();
    }
  }, [selectedDomainId, selectedCheckpoint, loadExam]);

  // Seed questions from syllabus domain bank
  const handleSeed = async () => {
    if (!selectedDomainId) return;
    try {
      setSeeding(true);
      const seeded = await milestoneAdminApi.seedExam(selectedDomainId, selectedCheckpoint);
      setExamId(seeded.id);
      setTitle(seeded.title);
      setDescription(seeded.description || "");
      setTimeLimitMinutes(seeded.time_limit_minutes);
      setPassingPercentage(seeded.passing_percentage);
      setIsActive(seeded.is_active);
      setQuestions(seeded.questions);
      showToast(`Successfully seeded ${seeded.questions.length} questions from syllabus bank!`);
    } catch (err: any) {
      showToast(err.message || "Failed to seed milestone exam.", "error");
    } finally {
      setSeeding(false);
    }
  };

  // Save / upsert exam
  const handleSaveExam = async () => {
    if (!selectedDomainId) return;
    if (!title.trim()) {
      showToast("Please provide an exam title.", "error");
      return;
    }
    if (questions.length === 0) {
      showToast("Please add at least 1 question or seed from the domain bank.", "error");
      return;
    }

    try {
      setSaving(true);
      const payload = {
        title: title.trim(),
        description: description.trim() || null,
        time_limit_minutes: Number(timeLimitMinutes) || 45,
        passing_percentage: Number(passingPercentage) || 70,
        questions,
        is_active: isActive,
      };

      const result = await milestoneAdminApi.upsertExam(selectedDomainId, selectedCheckpoint, payload);
      setExamId(result.id);
      showToast(`Milestone Exam saved successfully! Duration set to ${result.time_limit_minutes} mins.`);
    } catch (err: any) {
      showToast(err.message || "Failed to save milestone exam.", "error");
    } finally {
      setSaving(false);
    }
  };

  // Open modal to add new question
  const openAddQuestion = () => {
    setEditingQuestionIdx(null);
    setQText("");
    setQOptions(["", "", "", ""]);
    setQCorrectIdx(0);
    setQConcept("");
    setQExplanation("");
    setQuestionModalOpen(true);
  };

  // Open modal to edit existing question
  const openEditQuestion = (idx: number) => {
    const q = questions[idx];
    setEditingQuestionIdx(idx);
    setQText(q.question_text);
    setQOptions(q.options && q.options.length >= 4 ? [...q.options] : ["", "", "", ""]);
    setQCorrectIdx(q.correct_index ?? 0);
    setQConcept(q.concept || "");
    setQExplanation(q.explanation || "");
    setQuestionModalOpen(true);
  };

  // Save question modal
  const handleSaveQuestion = () => {
    if (!qText.trim()) {
      showToast("Question text is required.", "error");
      return;
    }
    const cleanOptions = qOptions.map((o) => o.trim());
    if (cleanOptions.some((o) => !o)) {
      showToast("All 4 options (A, B, C, D) must have text.", "error");
      return;
    }

    const newQ: MilestoneQuestionItem = {
      id: editingQuestionIdx !== null ? questions[editingQuestionIdx].id : `mq-${Date.now()}-${Math.random().toString(36).substring(2, 6)}`,
      question_text: qText.trim(),
      options: cleanOptions,
      correct_index: qCorrectIdx,
      explanation: qExplanation.trim(),
      concept: qConcept.trim() || "General",
    };

    if (editingQuestionIdx !== null) {
      const updated = [...questions];
      updated[editingQuestionIdx] = newQ;
      setQuestions(updated);
    } else {
      setQuestions([...questions, newQ]);
    }

    setQuestionModalOpen(false);
    showToast(editingQuestionIdx !== null ? "Question updated." : "Question added.");
  };

  // Delete question
  const handleDeleteQuestion = (idx: number) => {
    const updated = questions.filter((_, i) => i !== idx);
    setQuestions(updated);
    showToast("Question removed.");
  };

  if (error) {
    return (
      <div className="max-w-7xl mx-auto px-4 py-8">
        <AdminNav />
        <div className="bg-rose-950/40 border border-rose-800 rounded-xl p-6 text-rose-300">
          <h2 className="text-xl font-bold mb-2">Access Error</h2>
          <p>{error}</p>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-7xl mx-auto px-4 py-6 text-slate-100">
      <AdminNav />

      {/* Toast */}
      {toast && (
        <div
          className={`fixed top-4 right-4 z-50 px-4 py-3 rounded-lg shadow-xl text-sm font-semibold transition-all ${
            toast.type === "success"
              ? "bg-emerald-600 text-white border border-emerald-400"
              : "bg-rose-600 text-white border border-rose-400"
          }`}
        >
          {toast.text}
        </div>
      )}

      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between pb-6 border-b border-slate-800 gap-4">
        <div>
          <div className="flex items-center gap-2">
            <span className="text-2xl">🎯</span>
            <h1 className="text-2xl font-black text-white tracking-tight">Milestone Exam Authoring</h1>
            <span className="text-xs bg-indigo-500/20 text-indigo-300 border border-indigo-500/30 px-2 py-0.5 rounded font-mono font-medium">
              Head Admin Authority
            </span>
          </div>
          <p className="text-sm text-slate-400 mt-1">
            Author and configure milestone exams for each engineering domain. Colleges must request approval before scheduling, and questions remain strictly locked for students until the scheduled start time.
          </p>
        </div>

        <div className="flex items-center gap-2">
          <button
            onClick={handleSeed}
            disabled={seeding || loadingExam}
            className="px-3.5 py-2 bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 text-xs font-semibold rounded-lg transition flex items-center gap-1.5 disabled:opacity-50"
            title="Automatically pull verified questions from syllabus domain bank"
          >
            {seeding ? (
              <>
                <span className="w-3.5 h-3.5 border-2 border-indigo-400 border-t-transparent rounded-full animate-spin" />
                Seeding Bank...
              </>
            ) : (
              <>
                <span>⚡</span> Seed from Domain Bank
              </>
            )}
          </button>

          <button
            onClick={handleSaveExam}
            disabled={saving || loadingExam}
            className="px-4 py-2 bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-bold rounded-lg shadow-md transition flex items-center gap-1.5 disabled:opacity-50"
          >
            {saving ? (
              <>
                <span className="w-3.5 h-3.5 border-2 border-white border-t-transparent rounded-full animate-spin" />
                Saving...
              </>
            ) : (
              <>
                <span>💾</span> Save Milestone Exam
              </>
            )}
          </button>
        </div>
      </div>

      {/* Domain and Checkpoint Selectors */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4 my-6">
        {/* Domain dropdown */}
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-4">
          <label className="block text-xs font-bold text-slate-400 uppercase tracking-wider mb-2">
            1. Select Engineering Domain
          </label>
          {loadingDomains ? (
            <div className="h-10 bg-slate-800 rounded animate-pulse" />
          ) : (
            <select
              value={selectedDomainId || ""}
              onChange={(e) => setSelectedDomainId(Number(e.target.value))}
              className="w-full bg-slate-800 border border-slate-700 text-white rounded-lg px-3 py-2 text-sm focus:outline-none focus:border-indigo-500 font-medium"
            >
              {domains.map((d) => (
                <option key={d.id} value={d.id}>
                  {d.name}
                </option>
              ))}
            </select>
          )}
        </div>

        {/* Checkpoint selector tabs */}
        <div className="md:col-span-2 bg-slate-900 border border-slate-800 rounded-xl p-4">
          <label className="block text-xs font-bold text-slate-400 uppercase tracking-wider mb-2">
            2. Select Checkpoint Milestone
          </label>
          <div className="flex flex-wrap items-center gap-2">
            {[1, 2, 3, 4, 5, 6].map((cpIdx) => {
              const isSel = selectedCheckpoint === cpIdx;
              return (
                <button
                  key={cpIdx}
                  onClick={() => setSelectedCheckpoint(cpIdx)}
                  className={`px-4 py-2 rounded-lg text-xs font-bold transition flex items-center gap-2 ${
                    isSel
                      ? "bg-indigo-600 text-white shadow"
                      : "bg-slate-800 text-slate-300 hover:bg-slate-700 hover:text-white"
                  }`}
                >
                  <span>🚩</span> Checkpoint {cpIdx}
                </button>
              );
            })}
          </div>
        </div>
      </div>

      {/* Main Authoring Panel */}
      {loadingExam ? (
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-12 text-center">
          <div className="w-8 h-8 border-3 border-indigo-400 border-t-transparent rounded-full animate-spin mx-auto mb-3" />
          <p className="text-sm text-slate-400 font-medium">Loading milestone exam configuration...</p>
        </div>
      ) : (
        <div className="space-y-6">
          {/* Exam Details & Timing Configuration */}
          <div className="bg-slate-900 border border-slate-800 rounded-xl p-5">
            <h2 className="text-base font-bold text-white mb-4 flex items-center gap-2">
              <span>⚙️</span> Exam Specifications & Time Allocation
            </h2>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div className="md:col-span-2">
                <label className="block text-xs font-semibold text-slate-400 mb-1">Exam Title</label>
                <input
                  type="text"
                  value={title}
                  onChange={(e) => setTitle(e.target.value)}
                  placeholder="e.g., Full Stack Web Development - Checkpoint 1 Milestone Exam"
                  className="w-full bg-slate-800 border border-slate-700 text-white rounded-lg px-3 py-2 text-sm focus:outline-none focus:border-indigo-500 font-medium"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-400 mb-1">
                  ⏱️ Exam Time Limit (Minutes)
                </label>
                <input
                  type="number"
                  min="5"
                  max="300"
                  step="5"
                  value={timeLimitMinutes}
                  onChange={(e) => setTimeLimitMinutes(Number(e.target.value))}
                  className="w-full bg-slate-800 border border-slate-700 text-emerald-400 font-mono font-bold rounded-lg px-3 py-2 text-sm focus:outline-none focus:border-indigo-500"
                />
                <p className="text-[11px] text-slate-500 mt-1">Students will have exactly this duration once started.</p>
              </div>

              <div className="md:col-span-2">
                <label className="block text-xs font-semibold text-slate-400 mb-1">Description / Syllabus Scope</label>
                <input
                  type="text"
                  value={description}
                  onChange={(e) => setDescription(e.target.value)}
                  placeholder="Brief summary of concepts covered in this milestone"
                  className="w-full bg-slate-800 border border-slate-700 text-white rounded-lg px-3 py-2 text-sm focus:outline-none focus:border-indigo-500"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-400 mb-1">
                  🎯 Minimum Passing Score (%)
                </label>
                <input
                  type="number"
                  min="10"
                  max="100"
                  value={passingPercentage}
                  onChange={(e) => setPassingPercentage(Number(e.target.value))}
                  className="w-full bg-slate-800 border border-slate-700 text-amber-400 font-mono font-bold rounded-lg px-3 py-2 text-sm focus:outline-none focus:border-indigo-500"
                />
                <p className="text-[11px] text-slate-500 mt-1">Score required to unlock milestone badge.</p>
              </div>
            </div>

            <div className="mt-4 pt-4 border-t border-slate-800 flex items-center justify-between">
              <label className="flex items-center gap-2 cursor-pointer">
                <input
                  type="checkbox"
                  checked={isActive}
                  onChange={(e) => setIsActive(e.target.checked)}
                  className="w-4 h-4 rounded text-indigo-600 focus:ring-indigo-500 bg-slate-800 border-slate-700"
                />
                <span className="text-xs font-medium text-slate-300">Exam is active and ready for college cohorts</span>
              </label>

              <div className="text-xs text-slate-400 font-mono">
                {questions.length} Question{questions.length !== 1 ? "s" : ""} Configured
              </div>
            </div>
          </div>

          {/* Question Bank Header */}
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-lg font-black text-white flex items-center gap-2">
                <span>📝</span> Configured Question Bank ({questions.length})
              </h2>
              <p className="text-xs text-slate-400">
                These questions are served exclusively to students during this milestone exam. Students cannot view these questions until the college's scheduled date and time window unlocks.
              </p>
            </div>

            <button
              onClick={openAddQuestion}
              className="px-3.5 py-2 bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-bold rounded-lg shadow transition flex items-center gap-1.5"
            >
              <span>➕</span> Add Custom Question
            </button>
          </div>

          {/* Question List */}
          {questions.length === 0 ? (
            <div className="bg-slate-900 border border-dashed border-slate-800 rounded-xl p-12 text-center">
              <span className="text-4xl">📂</span>
              <h3 className="text-sm font-bold text-slate-300 mt-3">No Questions Configured Yet</h3>
              <p className="text-xs text-slate-500 max-w-md mx-auto mt-1 mb-4">
                Click <strong>"Seed from Domain Bank"</strong> above to auto-load questions from this domain's question bank, or add custom questions manually.
              </p>
              <div className="flex items-center justify-center gap-3">
                <button
                  onClick={handleSeed}
                  disabled={seeding}
                  className="px-4 py-2 bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-bold rounded-lg transition"
                >
                  ⚡ Seed from Domain Bank
                </button>
                <button
                  onClick={openAddQuestion}
                  className="px-4 py-2 bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 text-xs font-bold rounded-lg transition"
                >
                  ➕ Add Question
                </button>
              </div>
            </div>
          ) : (
            <div className="space-y-3">
              {questions.map((q, idx) => (
                <div
                  key={q.id || idx}
                  className="bg-slate-900 border border-slate-800 hover:border-slate-700 rounded-xl p-4 transition"
                >
                  <div className="flex items-start justify-between gap-4">
                    <div className="flex items-start gap-3">
                      <span className="w-6 h-6 rounded-full bg-slate-800 text-slate-300 font-mono text-xs font-bold flex items-center justify-center shrink-0 mt-0.5">
                        {idx + 1}
                      </span>
                      <div>
                        <p className="text-sm font-semibold text-slate-100">{q.question_text}</p>
                        {q.concept && (
                          <span className="inline-block mt-1 text-[11px] font-mono text-indigo-400 bg-indigo-950/60 border border-indigo-900 px-2 py-0.5 rounded">
                            Concept: {q.concept}
                          </span>
                        )}
                      </div>
                    </div>

                    <div className="flex items-center gap-1.5 shrink-0">
                      <button
                        onClick={() => openEditQuestion(idx)}
                        className="px-2.5 py-1 text-xs font-medium text-slate-300 hover:text-white bg-slate-800 hover:bg-slate-700 rounded transition"
                      >
                        ✏️ Edit
                      </button>
                      <button
                        onClick={() => handleDeleteQuestion(idx)}
                        className="px-2.5 py-1 text-xs font-medium text-rose-400 hover:text-rose-300 bg-rose-950/40 hover:bg-rose-900/60 rounded transition"
                      >
                        🗑️ Delete
                      </button>
                    </div>
                  </div>

                  {/* Options grid */}
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 mt-3 pt-3 border-t border-slate-800/80">
                    {q.options.map((opt, oIdx) => {
                      const isCorrect = oIdx === q.correct_index;
                      const letter = ["A", "B", "C", "D"][oIdx] || `${oIdx + 1}`;
                      return (
                        <div
                          key={oIdx}
                          className={`text-xs px-3 py-2 rounded-lg flex items-center gap-2 ${
                            isCorrect
                              ? "bg-emerald-950/60 border border-emerald-800 text-emerald-300 font-medium"
                              : "bg-slate-800/60 text-slate-400 border border-slate-800"
                          }`}
                        >
                          <span
                            className={`w-4 h-4 rounded font-mono text-[10px] font-bold flex items-center justify-center ${
                              isCorrect ? "bg-emerald-600 text-white" : "bg-slate-700 text-slate-300"
                            }`}
                          >
                            {letter}
                          </span>
                          <span className="truncate">{opt}</span>
                          {isCorrect && <span className="ml-auto text-[10px] font-bold text-emerald-400">✓ Correct</span>}
                        </div>
                      );
                    })}
                  </div>

                  {q.explanation && (
                    <div className="mt-2 text-xs text-slate-400 bg-slate-950/40 p-2 rounded border border-slate-800/60">
                      <span className="text-slate-500 font-semibold">Explanation: </span>
                      {q.explanation}
                    </div>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Add / Edit Question Modal */}
      {questionModalOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 backdrop-blur-xs p-4 overflow-y-auto">
          <div className="bg-slate-900 border border-slate-800 rounded-2xl w-full max-w-2xl p-6 shadow-2xl space-y-4 my-8">
            <div className="flex items-center justify-between pb-3 border-b border-slate-800">
              <h3 className="text-base font-bold text-white flex items-center gap-2">
                <span>{editingQuestionIdx !== null ? "✏️ Edit Question" : "➕ Add Custom Question"}</span>
              </h3>
              <button
                onClick={() => setQuestionModalOpen(false)}
                className="text-slate-400 hover:text-white text-lg font-bold"
              >
                ✕
              </button>
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-400 mb-1">Question Statement</label>
              <textarea
                rows={3}
                value={qText}
                onChange={(e) => setQText(e.target.value)}
                placeholder="Type the full question statement..."
                className="w-full bg-slate-800 border border-slate-700 text-white rounded-lg px-3 py-2 text-sm focus:outline-none focus:border-indigo-500"
              />
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-400 mb-2">
                Options & Correct Answer Selection (Choose radio for correct option)
              </label>
              <div className="space-y-2">
                {["A", "B", "C", "D"].map((letter, optIdx) => (
                  <div key={letter} className="flex items-center gap-2">
                    <label className="flex items-center gap-1.5 cursor-pointer shrink-0">
                      <input
                        type="radio"
                        name="correctOpt"
                        checked={qCorrectIdx === optIdx}
                        onChange={() => setQCorrectIdx(optIdx)}
                        className="w-4 h-4 text-emerald-500 focus:ring-emerald-400 bg-slate-800 border-slate-700"
                      />
                      <span className="w-5 h-5 rounded font-mono text-xs font-bold bg-slate-800 text-slate-300 flex items-center justify-center">
                        {letter}
                      </span>
                    </label>
                    <input
                      type="text"
                      value={qOptions[optIdx] || ""}
                      onChange={(e) => {
                        const copy = [...qOptions];
                        copy[optIdx] = e.target.value;
                        setQOptions(copy);
                      }}
                      placeholder={`Option ${letter} text`}
                      className={`w-full bg-slate-800 border text-white rounded-lg px-3 py-1.5 text-xs focus:outline-none ${
                        qCorrectIdx === optIdx ? "border-emerald-600 ring-1 ring-emerald-600/40" : "border-slate-700"
                      }`}
                    />
                  </div>
                ))}
              </div>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              <div>
                <label className="block text-xs font-semibold text-slate-400 mb-1">Concept Tag</label>
                <input
                  type="text"
                  value={qConcept}
                  onChange={(e) => setQConcept(e.target.value)}
                  placeholder="e.g. Asynchronous JavaScript, SQL Joins"
                  className="w-full bg-slate-800 border border-slate-700 text-white rounded-lg px-3 py-1.5 text-xs focus:outline-none focus:border-indigo-500"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-400 mb-1">Explanation (Optional)</label>
                <input
                  type="text"
                  value={qExplanation}
                  onChange={(e) => setQExplanation(e.target.value)}
                  placeholder="Rationale shown after submission"
                  className="w-full bg-slate-800 border border-slate-700 text-white rounded-lg px-3 py-1.5 text-xs focus:outline-none focus:border-indigo-500"
                />
              </div>
            </div>

            <div className="flex items-center justify-end gap-2 pt-4 border-t border-slate-800">
              <button
                onClick={() => setQuestionModalOpen(false)}
                className="px-4 py-2 bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs font-medium rounded-lg transition"
              >
                Cancel
              </button>
              <button
                onClick={handleSaveQuestion}
                className="px-4 py-2 bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-bold rounded-lg transition"
              >
                {editingQuestionIdx !== null ? "Save Changes" : "Add to Exam"}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
