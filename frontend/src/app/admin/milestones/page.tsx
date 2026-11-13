"use client";

import { useEffect, useState, useCallback } from "react";
import { useRouter } from "next/navigation";
import { domainApi, milestoneAdminApi } from "@/lib/api";
import { getUser } from "@/lib/auth";
import { Domain, MilestoneExamResponse, MilestoneQuestionItem } from "@/types";
import AdminNav from "@/components/AdminNav";
import {
  Target,
  Sparkles,
  Save,
  Flag,
  Settings,
  Clock,
  FileQuestion,
  Plus,
  Edit2,
  Trash2,
  CheckCircle2,
  AlertCircle,
  X,
  Check,
  FolderOpen,
} from "lucide-react";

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
        <div className="bg-rose-50 border border-rose-200 rounded-2xl p-6 text-rose-700">
          <div className="flex items-center gap-2 mb-2 font-bold text-base">
            <AlertCircle className="w-5 h-5 text-rose-600" />
            <span>Access Error</span>
          </div>
          <p className="text-sm">{error}</p>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-7xl mx-auto px-4 py-6 text-slate-900 space-y-6">
      <AdminNav />

      {/* Toast Notification */}
      {toast && (
        <div
          className={`fixed top-4 right-4 z-50 px-4 py-3 rounded-2xl shadow-xl text-xs font-semibold flex items-center gap-2 animate-in slide-in-from-top ${
            toast.type === "success"
              ? "bg-emerald-600 text-white"
              : "bg-rose-600 text-white"
          }`}
        >
          {toast.type === "success" ? <CheckCircle2 className="w-4 h-4" /> : <AlertCircle className="w-4 h-4" />}
          <span>{toast.text}</span>
        </div>
      )}

      {/* Header Banner */}
      <div className="bg-white p-6 sm:p-8 rounded-3xl border border-slate-200/80 shadow-xs flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2 mb-1.5">
            <span className="w-2.5 h-2.5 rounded-full bg-indigo-600" />
            <span className="text-xs font-mono font-bold uppercase tracking-wider text-indigo-600">
              Head Admin Authority
            </span>
          </div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight">
            Milestone Exam Authoring
          </h1>
          <p className="text-sm text-slate-500 mt-1">
            Author and configure milestone exams for each engineering domain. Colleges must request approval before scheduling, and questions remain strictly locked for students until the scheduled start time.
          </p>
        </div>

        <div className="flex items-center gap-2.5">
          <button
            onClick={handleSeed}
            disabled={seeding || loadingExam}
            className="px-4 py-2.5 bg-slate-100 hover:bg-slate-200 text-slate-800 text-xs font-semibold rounded-xl transition flex items-center gap-2 disabled:opacity-50 border border-slate-200"
            title="Automatically pull verified questions from syllabus domain bank"
          >
            {seeding ? (
              <>
                <div className="w-3.5 h-3.5 border-2 border-indigo-600 border-t-transparent rounded-full animate-spin" />
                <span>Seeding Bank...</span>
              </>
            ) : (
              <>
                <Sparkles className="w-3.5 h-3.5 text-indigo-600" />
                <span>Seed from Domain Bank</span>
              </>
            )}
          </button>

          <button
            onClick={handleSaveExam}
            disabled={saving || loadingExam}
            className="px-4 py-2.5 bg-indigo-600 hover:bg-indigo-700 text-white text-xs font-bold rounded-xl shadow-xs transition flex items-center gap-2 disabled:opacity-50"
          >
            {saving ? (
              <>
                <div className="w-3.5 h-3.5 border-2 border-white border-t-transparent rounded-full animate-spin" />
                <span>Saving...</span>
              </>
            ) : (
              <>
                <Save className="w-3.5 h-3.5" />
                <span>Save Milestone Exam</span>
              </>
            )}
          </button>
        </div>
      </div>

      {/* Domain and Checkpoint Selectors */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {/* Domain dropdown */}
        <div className="bg-white border border-slate-200/80 rounded-2xl p-5 shadow-xs">
          <label className="block text-xs font-bold text-slate-500 uppercase tracking-wider mb-2">
            1. Select Engineering Domain
          </label>
          {loadingDomains ? (
            <div className="h-10 bg-slate-100 rounded-xl animate-pulse" />
          ) : (
            <select
              value={selectedDomainId || ""}
              onChange={(e) => setSelectedDomainId(Number(e.target.value))}
              className="w-full bg-white border border-slate-300 text-slate-900 rounded-xl px-3.5 py-2.5 text-xs focus:outline-none focus:ring-2 focus:ring-indigo-500 font-medium"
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
        <div className="md:col-span-2 bg-white border border-slate-200/80 rounded-2xl p-5 shadow-xs">
          <label className="block text-xs font-bold text-slate-500 uppercase tracking-wider mb-2">
            2. Select Checkpoint Milestone
          </label>
          <div className="flex flex-wrap items-center gap-2">
            {[1, 2, 3, 4, 5, 6].map((cpIdx) => {
              const isSel = selectedCheckpoint === cpIdx;
              return (
                <button
                  key={cpIdx}
                  onClick={() => setSelectedCheckpoint(cpIdx)}
                  className={`px-4 py-2 rounded-xl text-xs font-bold transition flex items-center gap-1.5 ${
                    isSel
                      ? "bg-indigo-600 text-white shadow-2xs"
                      : "bg-slate-100 text-slate-700 hover:bg-slate-200"
                  }`}
                >
                  <Flag className="w-3 h-3" />
                  <span>Checkpoint {cpIdx}</span>
                </button>
              );
            })}
          </div>
        </div>
      </div>

      {/* Main Authoring Panel */}
      {loadingExam ? (
        <div className="bg-white border border-slate-200/80 rounded-3xl p-16 text-center shadow-xs">
          <div className="w-8 h-8 border-3 border-indigo-200 border-t-indigo-600 rounded-full animate-spin mx-auto mb-3" />
          <p className="text-xs font-semibold text-slate-500">Loading milestone exam configuration...</p>
        </div>
      ) : (
        <div className="space-y-6">
          {/* Exam Details & Timing Configuration */}
          <div className="bg-white border border-slate-200/80 rounded-3xl p-6 shadow-xs space-y-4">
            <h2 className="text-base font-bold text-slate-900 flex items-center gap-2 pb-3 border-b border-slate-100">
              <Settings className="w-4 h-4 text-indigo-600" />
              <span>Exam Specifications &amp; Time Allocation</span>
            </h2>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div className="md:col-span-2">
                <label className="block text-xs font-semibold text-slate-700 mb-1">Exam Title</label>
                <input
                  type="text"
                  value={title}
                  onChange={(e) => setTitle(e.target.value)}
                  placeholder="e.g., Full Stack Web Development - Checkpoint 1 Milestone Exam"
                  className="w-full bg-white border border-slate-300 text-slate-900 rounded-xl px-3.5 py-2.5 text-xs focus:outline-none focus:ring-2 focus:ring-indigo-500 font-medium"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1 flex items-center gap-1">
                  <Clock className="w-3.5 h-3.5 text-indigo-600" />
                  <span>Exam Time Limit (Minutes)</span>
                </label>
                <input
                  type="number"
                  min="5"
                  max="300"
                  step="5"
                  value={timeLimitMinutes}
                  onChange={(e) => setTimeLimitMinutes(Number(e.target.value))}
                  className="w-full bg-white border border-slate-300 text-indigo-700 font-mono font-bold rounded-xl px-3.5 py-2.5 text-xs focus:outline-none focus:ring-2 focus:ring-indigo-500"
                />
                <p className="text-[11px] text-slate-400 mt-1">Duration students receive once test unlocks.</p>
              </div>

              <div className="md:col-span-2">
                <label className="block text-xs font-semibold text-slate-700 mb-1">Description / Syllabus Scope</label>
                <input
                  type="text"
                  value={description}
                  onChange={(e) => setDescription(e.target.value)}
                  placeholder="Brief summary of concepts covered in this milestone"
                  className="w-full bg-white border border-slate-300 text-slate-900 rounded-xl px-3.5 py-2.5 text-xs focus:outline-none focus:ring-2 focus:ring-indigo-500"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1 flex items-center gap-1">
                  <Target className="w-3.5 h-3.5 text-amber-600" />
                  <span>Minimum Passing Score (%)</span>
                </label>
                <input
                  type="number"
                  min="10"
                  max="100"
                  value={passingPercentage}
                  onChange={(e) => setPassingPercentage(Number(e.target.value))}
                  className="w-full bg-white border border-slate-300 text-amber-700 font-mono font-bold rounded-xl px-3.5 py-2.5 text-xs focus:outline-none focus:ring-2 focus:ring-indigo-500"
                />
                <p className="text-[11px] text-slate-400 mt-1">Score required to unlock milestone badge.</p>
              </div>
            </div>

            <div className="pt-3 border-t border-slate-100 flex items-center justify-between">
              <label className="flex items-center gap-2 cursor-pointer">
                <input
                  type="checkbox"
                  checked={isActive}
                  onChange={(e) => setIsActive(e.target.checked)}
                  className="w-4 h-4 rounded text-indigo-600 focus:ring-indigo-500 border-slate-300"
                />
                <span className="text-xs font-semibold text-slate-700">Exam is active and ready for college cohorts</span>
              </label>

              <div className="text-xs text-slate-500 font-mono">
                {questions.length} Question{questions.length !== 1 ? "s" : ""} Configured
              </div>
            </div>
          </div>

          {/* Question Bank Header */}
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
            <div>
              <h2 className="text-lg font-bold text-slate-900 flex items-center gap-2">
                <FileQuestion className="w-5 h-5 text-indigo-600" />
                <span>Configured Question Bank ({questions.length})</span>
              </h2>
              <p className="text-xs text-slate-500 mt-0.5">
                Questions are served exclusively to students during this milestone exam and remain sealed until the scheduled exam window begins.
              </p>
            </div>

            <button
              onClick={openAddQuestion}
              className="px-4 py-2 bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-bold rounded-xl shadow-xs transition flex items-center gap-1.5 self-start sm:self-auto"
            >
              <Plus className="w-3.5 h-3.5" />
              <span>Add Custom Question</span>
            </button>
          </div>

          {/* Question List */}
          {questions.length === 0 ? (
            <div className="bg-white border border-dashed border-slate-200 rounded-3xl p-12 text-center shadow-xs">
              <FolderOpen className="w-10 h-10 text-slate-400 mx-auto" />
              <h3 className="text-sm font-bold text-slate-800 mt-3">No Questions Configured Yet</h3>
              <p className="text-xs text-slate-500 max-w-md mx-auto mt-1 mb-4">
                Click <strong>"Seed from Domain Bank"</strong> above to auto-load questions from this domain&apos;s question bank, or add custom questions manually.
              </p>
              <div className="flex items-center justify-center gap-3">
                <button
                  onClick={handleSeed}
                  disabled={seeding}
                  className="px-4 py-2 bg-indigo-600 hover:bg-indigo-700 text-white text-xs font-bold rounded-xl transition flex items-center gap-1.5 shadow-xs"
                >
                  <Sparkles className="w-3.5 h-3.5" />
                  <span>Seed from Domain Bank</span>
                </button>
                <button
                  onClick={openAddQuestion}
                  className="px-4 py-2 bg-slate-100 hover:bg-slate-200 text-slate-800 border border-slate-200 text-xs font-bold rounded-xl transition flex items-center gap-1.5"
                >
                  <Plus className="w-3.5 h-3.5" />
                  <span>Add Question</span>
                </button>
              </div>
            </div>
          ) : (
            <div className="space-y-3">
              {questions.map((q, idx) => (
                <div
                  key={q.id || idx}
                  className="bg-white border border-slate-200/80 hover:border-slate-300 rounded-2xl p-5 shadow-xs transition space-y-3"
                >
                  <div className="flex items-start justify-between gap-4">
                    <div className="flex items-start gap-3">
                      <span className="w-6 h-6 rounded-lg bg-indigo-50 text-indigo-700 font-mono text-xs font-bold flex items-center justify-center shrink-0 mt-0.5 border border-indigo-200">
                        {idx + 1}
                      </span>
                      <div>
                        <p className="text-sm font-semibold text-slate-900">{q.question_text}</p>
                        {q.concept && (
                          <span className="inline-block mt-1.5 text-[11px] font-mono text-indigo-700 bg-indigo-50 border border-indigo-200 px-2.5 py-0.5 rounded-md font-medium">
                            Concept: {q.concept}
                          </span>
                        )}
                      </div>
                    </div>

                    <div className="flex items-center gap-1.5 shrink-0">
                      <button
                        onClick={() => openEditQuestion(idx)}
                        className="px-2.5 py-1 text-xs font-semibold text-slate-700 hover:bg-slate-100 rounded-lg transition border border-slate-200 inline-flex items-center gap-1"
                      >
                        <Edit2 className="w-3 h-3 text-slate-500" />
                        <span>Edit</span>
                      </button>
                      <button
                        onClick={() => handleDeleteQuestion(idx)}
                        className="px-2.5 py-1 text-xs font-semibold text-rose-700 hover:bg-rose-50 rounded-lg transition border border-rose-200 inline-flex items-center gap-1"
                      >
                        <Trash2 className="w-3 h-3 text-rose-600" />
                        <span>Delete</span>
                      </button>
                    </div>
                  </div>

                  {/* Options grid */}
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 pt-2 border-t border-slate-100">
                    {q.options.map((opt, oIdx) => {
                      const isCorrect = oIdx === q.correct_index;
                      const letter = ["A", "B", "C", "D"][oIdx] || `${oIdx + 1}`;
                      return (
                        <div
                          key={oIdx}
                          className={`text-xs px-3 py-2.5 rounded-xl flex items-center gap-2 border ${
                            isCorrect
                              ? "bg-emerald-50 border-emerald-300 text-emerald-900 font-semibold"
                              : "bg-slate-50 text-slate-700 border-slate-200"
                          }`}
                        >
                          <span
                            className={`w-5 h-5 rounded-md font-mono text-[10px] font-bold flex items-center justify-center shrink-0 ${
                              isCorrect ? "bg-emerald-600 text-white" : "bg-slate-200 text-slate-700"
                            }`}
                          >
                            {letter}
                          </span>
                          <span className="truncate">{opt}</span>
                          {isCorrect && (
                            <span className="ml-auto text-[10px] font-bold text-emerald-700 inline-flex items-center gap-0.5">
                              <Check className="w-3 h-3" />
                              <span>Correct</span>
                            </span>
                          )}
                        </div>
                      );
                    })}
                  </div>

                  {q.explanation && (
                    <div className="text-xs text-slate-600 bg-slate-50 p-3 rounded-xl border border-slate-200">
                      <span className="text-slate-800 font-bold">Explanation: </span>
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
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/40 backdrop-blur-xs p-4 overflow-y-auto">
          <div className="bg-white border border-slate-200 rounded-3xl w-full max-w-2xl p-6 sm:p-8 shadow-2xl space-y-4 my-8 animate-in fade-in">
            <div className="flex items-center justify-between pb-3 border-b border-slate-100">
              <h3 className="text-base font-bold text-slate-900 flex items-center gap-2">
                {editingQuestionIdx !== null ? (
                  <>
                    <Edit2 className="w-4 h-4 text-indigo-600" />
                    <span>Edit Question</span>
                  </>
                ) : (
                  <>
                    <Plus className="w-4 h-4 text-emerald-600" />
                    <span>Add Custom Question</span>
                  </>
                )}
              </h3>
              <button
                onClick={() => setQuestionModalOpen(false)}
                className="w-8 h-8 rounded-full bg-slate-100 hover:bg-slate-200 text-slate-500 font-bold flex items-center justify-center transition"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Question Statement</label>
              <textarea
                rows={3}
                value={qText}
                onChange={(e) => setQText(e.target.value)}
                placeholder="Type the full question statement..."
                className="w-full bg-white border border-slate-300 text-slate-900 rounded-xl px-3.5 py-2.5 text-xs focus:outline-none focus:ring-2 focus:ring-indigo-500"
              />
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-2">
                Options &amp; Correct Answer Selection (Choose radio for correct option)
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
                        className="w-4 h-4 text-emerald-600 focus:ring-emerald-500 border-slate-300"
                      />
                      <span className="w-5 h-5 rounded-md font-mono text-xs font-bold bg-slate-100 text-slate-700 flex items-center justify-center border border-slate-200">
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
                      className={`w-full bg-white border text-slate-900 rounded-xl px-3 py-2 text-xs focus:outline-none focus:ring-2 focus:ring-indigo-500 ${
                        qCorrectIdx === optIdx ? "border-emerald-500 ring-1 ring-emerald-500/30" : "border-slate-300"
                      }`}
                    />
                  </div>
                ))}
              </div>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Concept Tag</label>
                <input
                  type="text"
                  value={qConcept}
                  onChange={(e) => setQConcept(e.target.value)}
                  placeholder="e.g. Asynchronous JavaScript, SQL Joins"
                  className="w-full bg-white border border-slate-300 text-slate-900 rounded-xl px-3 py-2 text-xs focus:outline-none focus:ring-2 focus:ring-indigo-500"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Explanation (Optional)</label>
                <input
                  type="text"
                  value={qExplanation}
                  onChange={(e) => setQExplanation(e.target.value)}
                  placeholder="Rationale shown after submission"
                  className="w-full bg-white border border-slate-300 text-slate-900 rounded-xl px-3 py-2 text-xs focus:outline-none focus:ring-2 focus:ring-indigo-500"
                />
              </div>
            </div>

            <div className="flex items-center justify-end gap-2 pt-4 border-t border-slate-100">
              <button
                onClick={() => setQuestionModalOpen(false)}
                className="px-4 py-2 bg-slate-100 hover:bg-slate-200 text-slate-700 text-xs font-semibold rounded-xl transition"
              >
                Cancel
              </button>
              <button
                onClick={handleSaveQuestion}
                className="px-4 py-2 bg-indigo-600 hover:bg-indigo-700 text-white text-xs font-bold rounded-xl transition shadow-xs"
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
