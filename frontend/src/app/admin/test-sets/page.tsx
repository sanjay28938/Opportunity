"use client";

import { useEffect, useState, useCallback } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { authApi, testSetAdminApi } from "@/lib/api";
import { isAuthenticated } from "@/lib/auth";
import { User, TestSetAdmin, TestSetDetailAdmin, TestSetQuestionAdmin } from "@/types";
import AdminNav from "@/components/AdminNav";
import {
  Rocket,
  CheckCircle2,
  AlertCircle,
  Clock,
  Check,
  X,
  Filter,
  Layers,
  Sparkles,
  HelpCircle,
  FileText,
  RotateCcw,
  ShieldCheck,
  AlertTriangle,
  ArrowRight,
} from "lucide-react";

export default function AdminTestSetsPage() {
  const router = useRouter();
  const [currentUser, setCurrentUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);
  const [testSets, setTestSets] = useState<TestSetAdmin[]>([]);
  const [selectedSetId, setSelectedSetId] = useState<number | null>(null);
  const [setDetail, setSetDetail] = useState<TestSetDetailAdmin | null>(null);
  const [detailLoading, setDetailLoading] = useState(false);
  const [actionLoading, setActionLoading] = useState(false);
  const [message, setMessage] = useState<{ type: "success" | "error"; text: string } | null>(null);

  // Filter state for questions
  const [difficultyFilter, setDifficultyFilter] = useState<string>("all");
  const [statusFilter, setStatusFilter] = useState<string>("all");

  // In-app Modal States replacing native confirm() and prompt()
  const [showActivateModal, setShowActivateModal] = useState(false);
  const [rejectingQuestion, setRejectingQuestion] = useState<TestSetQuestionAdmin | null>(null);
  const [rejectionNote, setRejectionNote] = useState("Needs SME review");

  const checkAuthAndLoad = useCallback(async () => {
    if (!isAuthenticated()) {
      router.push("/login");
      return;
    }

    try {
      setLoading(true);
      const user = await authApi.getMe();
      if (user.role !== "head_admin") {
        router.push("/dashboard");
        return;
      }
      setCurrentUser(user);

      const sets = await testSetAdminApi.listSets();
      setTestSets(sets);
      if (sets.length > 0) {
        setSelectedSetId(sets[0].id);
      }
    } catch (err: any) {
      // Error surfaced via UI state; not console-logged (M-SEC-15/P-SEC-21).
      setMessage({ type: "error", text: err.message || "Failed to load test sets." });
    } finally {
      setLoading(false);
    }
  }, [router]);

  useEffect(() => {
    checkAuthAndLoad();
  }, [checkAuthAndLoad]);

  const loadSetDetail = useCallback(async (setId: number) => {
    try {
      setDetailLoading(true);
      const detail = await testSetAdminApi.getSet(setId);
      setSetDetail(detail);
    } catch (err: any) {
      // Error surfaced via UI state; not console-logged (M-SEC-15/P-SEC-21).
      setMessage({ type: "error", text: err.message || "Failed to load set details." });
    } finally {
      setDetailLoading(false);
    }
  }, []);

  useEffect(() => {
    if (selectedSetId) {
      loadSetDetail(selectedSetId);
    }
  }, [selectedSetId, loadSetDetail]);

  const handleActivateSet = async () => {
    if (!selectedSetId) return;

    try {
      setActionLoading(true);
      setMessage(null);
      await testSetAdminApi.activateSet(selectedSetId);
      setMessage({ type: "success", text: "Test set activated successfully! It is now the live baseline assessment." });
      setShowActivateModal(false);
      // Refresh list & detail
      const sets = await testSetAdminApi.listSets();
      setTestSets(sets);
      await loadSetDetail(selectedSetId);
    } catch (err: any) {
      // Error surfaced via UI state; not console-logged (M-SEC-15/P-SEC-21).
      setMessage({ type: "error", text: err.message || "Failed to activate test set." });
    } finally {
      setActionLoading(false);
    }
  };

  const handleApproveQuestion = async (qId: number) => {
    try {
      setActionLoading(true);
      setMessage(null);
      await testSetAdminApi.approveQuestion(qId, "Approved by Head Admin reviewer");
      setMessage({ type: "success", text: "Question approved successfully." });
      if (selectedSetId) {
        await loadSetDetail(selectedSetId);
        const sets = await testSetAdminApi.listSets();
        setTestSets(sets);
      }
    } catch (err: any) {
      // Error surfaced via UI state; not console-logged (M-SEC-15/P-SEC-21).
      setMessage({ type: "error", text: err.message || "Failed to approve question." });
    } finally {
      setActionLoading(false);
    }
  };

  const handleConfirmReject = async () => {
    if (!rejectingQuestion) return;

    try {
      setActionLoading(true);
      setMessage(null);
      await testSetAdminApi.rejectQuestion(rejectingQuestion.question_id, rejectionNote.trim() || "Needs SME review");
      setMessage({ type: "success", text: `Question #${rejectingQuestion.position} returned to draft status.` });
      setRejectingQuestion(null);
      setRejectionNote("Needs SME review");
      if (selectedSetId) {
        await loadSetDetail(selectedSetId);
        const sets = await testSetAdminApi.listSets();
        setTestSets(sets);
      }
    } catch (err: any) {
      // Error surfaced via UI state; not console-logged (M-SEC-15/P-SEC-21).
      setMessage({ type: "error", text: err.message || "Failed to reject question." });
    } finally {
      setActionLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-slate-50/50">
        <AdminNav />
        <div className="min-h-[70vh] flex items-center justify-center text-slate-500">
          <div className="text-center">
            <div className="w-10 h-10 border-4 border-indigo-600 border-t-transparent rounded-full animate-spin mx-auto mb-3"></div>
            <p className="text-sm font-semibold text-slate-700">Loading Question Bank Console...</p>
          </div>
        </div>
      </div>
    );
  }

  const filteredQuestions = (setDetail?.questions || []).filter((q) => {
    if (difficultyFilter !== "all" && q.difficulty.toLowerCase() !== difficultyFilter) return false;
    if (statusFilter !== "all" && q.status.toLowerCase() !== statusFilter) return false;
    return true;
  });

  const matrix = setDetail?.composition_grid || {
    basic: { concept_mcq: 0, output_prediction: 0, spot_the_error: 0, complete_the_code: 0 },
    intermediate: { concept_mcq: 0, output_prediction: 0, spot_the_error: 0, complete_the_code: 0 },
    advanced: { concept_mcq: 0, output_prediction: 0, spot_the_error: 0, complete_the_code: 0 },
  };

  const targets = {
    basic: { concept_mcq: 4, output_prediction: 3, spot_the_error: 2, complete_the_code: 1, total: 10 },
    intermediate: { concept_mcq: 3, output_prediction: 3, spot_the_error: 2, complete_the_code: 2, total: 10 },
    advanced: { concept_mcq: 3, output_prediction: 4, spot_the_error: 1, complete_the_code: 2, total: 10 },
  };

  return (
    <div className="min-h-screen bg-slate-50/50 pb-16">
      <AdminNav />

      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-8">
        {/* Breadcrumb & Header */}
        <div className="mb-6 flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div>
            <div className="flex items-center gap-2 text-xs text-slate-500 mb-1">
              <Link href="/admin" className="hover:text-indigo-600 transition-colors">
                Admin
              </Link>
              <span>/</span>
              <span className="font-semibold text-slate-700">Question Bank & Test Sets</span>
            </div>
            <h1 className="text-2xl font-bold tracking-tight text-slate-900">
              Fixed 30-Question Baseline Test Sets
            </h1>
            <p className="text-sm text-slate-500 mt-0.5">
              Review domain assessment sets, evaluate composition matrices, and verify SME approvals.
            </p>
          </div>

          <div className="flex items-center gap-3">
            <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-semibold bg-indigo-50 text-indigo-700 border border-indigo-200/60">
              <ShieldCheck className="w-3.5 h-3.5 text-indigo-600" />
              Head Admin Access
            </span>
          </div>
        </div>

        {/* In-App Feedback Banner */}
        {message && (
          <div
            className={`mb-6 p-4 rounded-2xl border text-sm flex items-center justify-between shadow-sm animate-in fade-in duration-200 ${
              message.type === "success"
                ? "bg-emerald-50 border-emerald-200 text-emerald-800"
                : "bg-rose-50 border-rose-200 text-rose-800"
            }`}
          >
            <div className="flex items-center gap-3">
              {message.type === "success" ? (
                <CheckCircle2 className="w-5 h-5 text-emerald-600 shrink-0" />
              ) : (
                <AlertCircle className="w-5 h-5 text-rose-600 shrink-0" />
              )}
              <span className="font-medium">{message.text}</span>
            </div>
            <button
              onClick={() => setMessage(null)}
              className="p-1 text-slate-400 hover:text-slate-600 rounded-lg hover:bg-slate-100/50 transition-colors"
              aria-label="Dismiss message"
            >
              <X className="w-4 h-4" />
            </button>
          </div>
        )}

        {/* Domain Test Sets Selector Tabs */}
        <div className="mb-8">
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3.5">
            {testSets.map((ts) => {
              const isSelected = selectedSetId === ts.id;
              return (
                <button
                  key={ts.id}
                  type="button"
                  onClick={() => setSelectedSetId(ts.id)}
                  className={`p-4 rounded-2xl border text-left transition-all ${
                    isSelected
                      ? "border-indigo-600 bg-white shadow-sm ring-2 ring-indigo-600/20"
                      : "border-slate-200/80 bg-white hover:border-slate-300 hover:bg-slate-50/50 shadow-sm"
                  }`}
                >
                  <div className="flex items-center justify-between mb-2">
                    <span className="inline-flex items-center gap-1 text-xs font-bold text-indigo-600">
                      <Layers className="w-3.5 h-3.5" />
                      v{ts.version}
                    </span>
                    <span
                      className={`px-2 py-0.5 rounded-full text-[10px] font-bold uppercase tracking-wider ${
                        ts.status === "active"
                          ? "bg-emerald-50 text-emerald-700 border border-emerald-200"
                          : ts.status === "draft"
                          ? "bg-amber-50 text-amber-700 border border-amber-200"
                          : "bg-slate-100 text-slate-600 border border-slate-200"
                      }`}
                    >
                      {ts.status}
                    </span>
                  </div>
                  <div className="font-bold text-slate-900 text-sm mb-1">{ts.domain_name}</div>
                  <div className="text-xs text-slate-500 flex items-center justify-between">
                    <span>{ts.total_questions} Questions</span>
                    <span className={ts.all_approved ? "text-emerald-600 font-semibold" : "text-amber-600 font-medium"}>
                      {ts.all_approved ? "All Approved" : "Has Drafts"}
                    </span>
                  </div>
                </button>
              );
            })}
          </div>
        </div>

        {detailLoading ? (
          <div className="py-16 text-center text-slate-500 bg-white rounded-3xl border border-slate-200/80 shadow-sm">
            <div className="w-8 h-8 border-3 border-indigo-600 border-t-transparent rounded-full animate-spin mx-auto mb-3"></div>
            <p className="text-xs font-medium text-slate-600">Loading test set details...</p>
          </div>
        ) : setDetail ? (
          <>
            {/* Test Set Status & Activation Bar */}
            <div className="bg-white rounded-3xl border border-slate-200/80 shadow-sm p-6 mb-8 flex flex-col md:flex-row items-start md:items-center justify-between gap-6">
              <div>
                <div className="flex flex-wrap items-center gap-3 mb-2">
                  <h2 className="text-xl font-bold text-slate-900">{setDetail.name}</h2>
                  <span
                    className={`px-2.5 py-0.5 rounded-full text-xs font-bold uppercase tracking-wide ${
                      setDetail.status === "active"
                        ? "bg-emerald-50 text-emerald-700 border border-emerald-200"
                        : "bg-amber-50 text-amber-700 border border-amber-200"
                    }`}
                  >
                    {setDetail.status}
                  </span>
                </div>
                <div className="flex flex-wrap items-center gap-x-4 gap-y-1 text-xs text-slate-500">
                  <span>
                    Domain: <strong className="text-slate-800">{setDetail.domain_name}</strong>
                  </span>
                  <span className="text-slate-300">•</span>
                  <span>
                    Composition:{" "}
                    {setDetail.is_valid_composition ? (
                      <span className="text-emerald-700 font-semibold inline-flex items-center gap-1">
                        <CheckCircle2 className="w-3.5 h-3.5" />
                        Valid 30-Question Grid
                      </span>
                    ) : (
                      <span className="text-rose-700 font-semibold inline-flex items-center gap-1">
                        <AlertCircle className="w-3.5 h-3.5" />
                        Invalid Grid
                      </span>
                    )}
                  </span>
                  <span className="text-slate-300">•</span>
                  <span>
                    Approvals:{" "}
                    {setDetail.all_approved ? (
                      <span className="text-emerald-700 font-semibold inline-flex items-center gap-1">
                        <CheckCircle2 className="w-3.5 h-3.5" />
                        100% Approved
                      </span>
                    ) : (
                      <span className="text-amber-700 font-semibold inline-flex items-center gap-1">
                        <Clock className="w-3.5 h-3.5" />
                        Requires Human SME Review
                      </span>
                    )}
                  </span>
                </div>
              </div>

              {setDetail.status !== "active" && (
                <button
                  type="button"
                  onClick={() => setShowActivateModal(true)}
                  disabled={!setDetail.can_activate || actionLoading}
                  className={`px-5 py-2.5 rounded-xl font-semibold text-xs transition-all flex items-center gap-2 shrink-0 ${
                    setDetail.can_activate && !actionLoading
                      ? "bg-emerald-600 hover:bg-emerald-700 text-white shadow-sm shadow-emerald-600/20"
                      : "bg-slate-100 text-slate-400 border border-slate-200 cursor-not-allowed"
                  }`}
                >
                  <Rocket className="w-4 h-4" />
                  <span>Activate Set for Students</span>
                </button>
              )}
            </div>

            {/* 3x4 Matrix Composition Grid */}
            <div className="bg-white rounded-3xl border border-slate-200/80 shadow-sm p-6 mb-8">
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 mb-4 pb-3 border-b border-slate-100">
                <h3 className="text-sm font-bold text-slate-900 tracking-tight flex items-center gap-2">
                  <Sparkles className="w-4 h-4 text-indigo-600" />
                  Required 30-Question Matrix Composition
                </h3>
                <span className="text-xs text-slate-500 font-medium">
                  10 Basic (4/3/2/1) • 10 Intermediate (3/3/2/2) • 10 Advanced (3/4/1/2)
                </span>
              </div>

              <div className="overflow-x-auto">
                <table className="w-full text-xs text-left border-collapse">
                  <thead>
                    <tr className="bg-slate-50 text-slate-700 font-semibold border-b border-slate-200">
                      <th className="py-3 px-4 rounded-l-xl">Difficulty</th>
                      <th className="py-3 px-4">Concept MCQ</th>
                      <th className="py-3 px-4">Output Prediction</th>
                      <th className="py-3 px-4">Spot the Error</th>
                      <th className="py-3 px-4">Complete Code</th>
                      <th className="py-3 px-4 font-bold text-slate-900 rounded-r-xl">Tier Total</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100 text-slate-700">
                    {/* Basic */}
                    <tr className="hover:bg-slate-50/50 transition-colors">
                      <td className="py-3.5 px-4 font-bold text-emerald-700">Basic</td>
                      <td className="py-3.5 px-4">
                        <span
                          className={`inline-flex items-center px-2 py-0.5 rounded-md font-semibold text-xs ${
                            matrix.basic.concept_mcq === targets.basic.concept_mcq
                              ? "bg-emerald-50 text-emerald-800 border border-emerald-200"
                              : "bg-rose-50 text-rose-800 border border-rose-200"
                          }`}
                        >
                          {matrix.basic.concept_mcq} / {targets.basic.concept_mcq}
                        </span>
                      </td>
                      <td className="py-3.5 px-4">
                        <span
                          className={`inline-flex items-center px-2 py-0.5 rounded-md font-semibold text-xs ${
                            matrix.basic.output_prediction === targets.basic.output_prediction
                              ? "bg-emerald-50 text-emerald-800 border border-emerald-200"
                              : "bg-rose-50 text-rose-800 border border-rose-200"
                          }`}
                        >
                          {matrix.basic.output_prediction} / {targets.basic.output_prediction}
                        </span>
                      </td>
                      <td className="py-3.5 px-4">
                        <span
                          className={`inline-flex items-center px-2 py-0.5 rounded-md font-semibold text-xs ${
                            matrix.basic.spot_the_error === targets.basic.spot_the_error
                              ? "bg-emerald-50 text-emerald-800 border border-emerald-200"
                              : "bg-rose-50 text-rose-800 border border-rose-200"
                          }`}
                        >
                          {matrix.basic.spot_the_error} / {targets.basic.spot_the_error}
                        </span>
                      </td>
                      <td className="py-3.5 px-4">
                        <span
                          className={`inline-flex items-center px-2 py-0.5 rounded-md font-semibold text-xs ${
                            matrix.basic.complete_the_code === targets.basic.complete_the_code
                              ? "bg-emerald-50 text-emerald-800 border border-emerald-200"
                              : "bg-rose-50 text-rose-800 border border-rose-200"
                          }`}
                        >
                          {matrix.basic.complete_the_code} / {targets.basic.complete_the_code}
                        </span>
                      </td>
                      <td className="py-3.5 px-4 font-bold text-slate-900">
                        {Object.values(matrix.basic).reduce((a, b) => a + b, 0)} / 10
                      </td>
                    </tr>

                    {/* Intermediate */}
                    <tr className="hover:bg-slate-50/50 transition-colors">
                      <td className="py-3.5 px-4 font-bold text-sky-700">Intermediate</td>
                      <td className="py-3.5 px-4">
                        <span
                          className={`inline-flex items-center px-2 py-0.5 rounded-md font-semibold text-xs ${
                            matrix.intermediate.concept_mcq === targets.intermediate.concept_mcq
                              ? "bg-emerald-50 text-emerald-800 border border-emerald-200"
                              : "bg-rose-50 text-rose-800 border border-rose-200"
                          }`}
                        >
                          {matrix.intermediate.concept_mcq} / {targets.intermediate.concept_mcq}
                        </span>
                      </td>
                      <td className="py-3.5 px-4">
                        <span
                          className={`inline-flex items-center px-2 py-0.5 rounded-md font-semibold text-xs ${
                            matrix.intermediate.output_prediction === targets.intermediate.output_prediction
                              ? "bg-emerald-50 text-emerald-800 border border-emerald-200"
                              : "bg-rose-50 text-rose-800 border border-rose-200"
                          }`}
                        >
                          {matrix.intermediate.output_prediction} / {targets.intermediate.output_prediction}
                        </span>
                      </td>
                      <td className="py-3.5 px-4">
                        <span
                          className={`inline-flex items-center px-2 py-0.5 rounded-md font-semibold text-xs ${
                            matrix.intermediate.spot_the_error === targets.intermediate.spot_the_error
                              ? "bg-emerald-50 text-emerald-800 border border-emerald-200"
                              : "bg-rose-50 text-rose-800 border border-rose-200"
                          }`}
                        >
                          {matrix.intermediate.spot_the_error} / {targets.intermediate.spot_the_error}
                        </span>
                      </td>
                      <td className="py-3.5 px-4">
                        <span
                          className={`inline-flex items-center px-2 py-0.5 rounded-md font-semibold text-xs ${
                            matrix.intermediate.complete_the_code === targets.intermediate.complete_the_code
                              ? "bg-emerald-50 text-emerald-800 border border-emerald-200"
                              : "bg-rose-50 text-rose-800 border border-rose-200"
                          }`}
                        >
                          {matrix.intermediate.complete_the_code} / {targets.intermediate.complete_the_code}
                        </span>
                      </td>
                      <td className="py-3.5 px-4 font-bold text-slate-900">
                        {Object.values(matrix.intermediate).reduce((a, b) => a + b, 0)} / 10
                      </td>
                    </tr>

                    {/* Advanced */}
                    <tr className="hover:bg-slate-50/50 transition-colors">
                      <td className="py-3.5 px-4 font-bold text-violet-700">Advanced</td>
                      <td className="py-3.5 px-4">
                        <span
                          className={`inline-flex items-center px-2 py-0.5 rounded-md font-semibold text-xs ${
                            matrix.advanced.concept_mcq === targets.advanced.concept_mcq
                              ? "bg-emerald-50 text-emerald-800 border border-emerald-200"
                              : "bg-rose-50 text-rose-800 border border-rose-200"
                          }`}
                        >
                          {matrix.advanced.concept_mcq} / {targets.advanced.concept_mcq}
                        </span>
                      </td>
                      <td className="py-3.5 px-4">
                        <span
                          className={`inline-flex items-center px-2 py-0.5 rounded-md font-semibold text-xs ${
                            matrix.advanced.output_prediction === targets.advanced.output_prediction
                              ? "bg-emerald-50 text-emerald-800 border border-emerald-200"
                              : "bg-rose-50 text-rose-800 border border-rose-200"
                          }`}
                        >
                          {matrix.advanced.output_prediction} / {targets.advanced.output_prediction}
                        </span>
                      </td>
                      <td className="py-3.5 px-4">
                        <span
                          className={`inline-flex items-center px-2 py-0.5 rounded-md font-semibold text-xs ${
                            matrix.advanced.spot_the_error === targets.advanced.spot_the_error
                              ? "bg-emerald-50 text-emerald-800 border border-emerald-200"
                              : "bg-rose-50 text-rose-800 border border-rose-200"
                          }`}
                        >
                          {matrix.advanced.spot_the_error} / {targets.advanced.spot_the_error}
                        </span>
                      </td>
                      <td className="py-3.5 px-4">
                        <span
                          className={`inline-flex items-center px-2 py-0.5 rounded-md font-semibold text-xs ${
                            matrix.advanced.complete_the_code === targets.advanced.complete_the_code
                              ? "bg-emerald-50 text-emerald-800 border border-emerald-200"
                              : "bg-rose-50 text-rose-800 border border-rose-200"
                          }`}
                        >
                          {matrix.advanced.complete_the_code} / {targets.advanced.complete_the_code}
                        </span>
                      </td>
                      <td className="py-3.5 px-4 font-bold text-slate-900">
                        {Object.values(matrix.advanced).reduce((a, b) => a + b, 0)} / 10
                      </td>
                    </tr>
                  </tbody>
                </table>
              </div>
            </div>

            {/* Question Reviewer Table */}
            <div className="bg-white rounded-3xl border border-slate-200/80 shadow-sm p-6">
              <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 mb-6 pb-4 border-b border-slate-100">
                <div className="flex items-center gap-2">
                  <h3 className="text-base font-bold text-slate-900">
                    Questions Review & SME Approvals
                  </h3>
                  <span className="px-2.5 py-0.5 rounded-full text-xs font-semibold bg-slate-100 text-slate-600">
                    {setDetail.questions.length} Total
                  </span>
                </div>

                {/* Filter controls */}
                <div className="flex flex-wrap items-center gap-2">
                  <div className="flex items-center gap-1.5 px-2.5 py-1 rounded-xl border border-slate-200 bg-slate-50/50">
                    <Filter className="w-3.5 h-3.5 text-slate-400" />
                    <select
                      value={difficultyFilter}
                      onChange={(e) => setDifficultyFilter(e.target.value)}
                      className="bg-transparent text-xs font-medium text-slate-700 outline-none cursor-pointer"
                    >
                      <option value="all">All Difficulties</option>
                      <option value="basic">Basic</option>
                      <option value="intermediate">Intermediate</option>
                      <option value="advanced">Advanced</option>
                    </select>
                  </div>

                  <select
                    value={statusFilter}
                    onChange={(e) => setStatusFilter(e.target.value)}
                    className="px-3 py-1.5 rounded-xl border border-slate-200 text-xs font-medium text-slate-700 bg-white shadow-sm outline-none cursor-pointer"
                  >
                    <option value="all">All Statuses</option>
                    <option value="draft">Drafts Only</option>
                    <option value="approved">Approved Only</option>
                  </select>
                </div>
              </div>

              {/* Questions List */}
              <div className="space-y-4">
                {filteredQuestions.length === 0 ? (
                  <div className="py-12 text-center text-slate-400">
                    <HelpCircle className="w-8 h-8 mx-auto mb-2 opacity-50" />
                    <p className="text-sm font-medium">No questions match the selected filter criteria.</p>
                  </div>
                ) : (
                  filteredQuestions.map((q: TestSetQuestionAdmin) => (
                    <div
                      key={q.id}
                      className="p-5 rounded-2xl border border-slate-200/90 hover:border-indigo-200 bg-slate-50/30 hover:bg-white transition-all shadow-sm"
                    >
                      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3 mb-3">
                        <div className="flex flex-wrap items-center gap-2">
                          <span className="w-6 h-6 rounded-lg bg-slate-200 text-slate-700 flex items-center justify-center font-bold text-xs shrink-0">
                            #{q.position}
                          </span>
                          <span className="px-2 py-0.5 rounded-md bg-slate-100 text-slate-700 text-[10px] font-bold uppercase tracking-wider">
                            {q.difficulty}
                          </span>
                          <span className="px-2.5 py-0.5 rounded-md bg-indigo-50 text-indigo-700 text-[10px] font-semibold border border-indigo-100">
                            {q.pattern.replace(/_/g, " ")}
                          </span>
                        </div>

                        <div className="flex items-center gap-2 self-end sm:self-center">
                          <span
                            className={`px-2.5 py-0.5 rounded-full text-xs font-bold ${
                              q.status === "approved"
                                ? "bg-emerald-50 text-emerald-700 border border-emerald-200"
                                : "bg-amber-50 text-amber-700 border border-amber-200"
                            }`}
                          >
                            {q.status}
                          </span>

                          {q.status === "draft" ? (
                            <button
                              type="button"
                              onClick={() => handleApproveQuestion(q.question_id)}
                              disabled={actionLoading}
                              className="px-3 py-1 bg-emerald-600 hover:bg-emerald-700 text-white rounded-lg text-xs font-semibold shadow-sm transition-colors flex items-center gap-1"
                            >
                              <Check className="w-3.5 h-3.5" />
                              Approve
                            </button>
                          ) : (
                            <button
                              type="button"
                              onClick={() => {
                                setRejectingQuestion(q);
                                setRejectionNote(q.reviewer_note || "Needs SME review");
                              }}
                              disabled={actionLoading}
                              className="px-3 py-1 bg-rose-50 hover:bg-rose-100 text-rose-700 border border-rose-200 rounded-lg text-xs font-semibold transition-colors flex items-center gap-1"
                            >
                              <RotateCcw className="w-3.5 h-3.5" />
                              Revoke to Draft
                            </button>
                          )}
                        </div>
                      </div>

                      {/* Question Text */}
                      <div className="text-sm font-semibold text-slate-900 mb-3 whitespace-pre-wrap leading-relaxed">
                        {q.question_text}
                      </div>

                      {/* Options */}
                      <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 text-xs mb-3">
                        {q.options.map((opt, idx) => {
                          const isCorrect = opt === q.correct_answer;
                          return (
                            <div
                              key={idx}
                              className={`p-2.5 rounded-xl border flex items-center gap-2.5 transition-colors ${
                                isCorrect
                                  ? "bg-emerald-50/80 border-emerald-300 text-emerald-900 font-semibold"
                                  : "bg-white border-slate-200/80 text-slate-700"
                              }`}
                            >
                              <span
                                className={`w-5 h-5 rounded-md flex items-center justify-center font-bold text-[10px] shrink-0 ${
                                  isCorrect ? "bg-emerald-600 text-white" : "bg-slate-100 text-slate-500 border border-slate-200"
                                }`}
                              >
                                {String.fromCharCode(65 + idx)}
                              </span>
                              <span className="truncate">{opt}</span>
                              {isCorrect && (
                                <span className="ml-auto inline-flex items-center gap-1 text-emerald-700 text-[11px] font-bold shrink-0">
                                  <Check className="w-3.5 h-3.5" />
                                  Correct
                                </span>
                              )}
                            </div>
                          );
                        })}
                      </div>

                      {/* Explanation & Reviewer Note */}
                      <div className="text-xs text-slate-500 bg-white p-3.5 rounded-xl border border-slate-200/70 flex flex-col gap-1.5">
                        <div className="flex items-start gap-1.5">
                          <FileText className="w-3.5 h-3.5 text-slate-400 mt-0.5 shrink-0" />
                          <div>
                            <strong className="text-slate-700">Explanation:</strong> {q.explanation || "N/A"}
                          </div>
                        </div>
                        {q.reviewer_note && (
                          <div className="text-indigo-600 flex items-start gap-1.5 pt-1 border-t border-slate-100">
                            <AlertCircle className="w-3.5 h-3.5 mt-0.5 shrink-0" />
                            <div>
                              <strong className="text-indigo-700">Reviewer Note:</strong> {q.reviewer_note}
                            </div>
                          </div>
                        )}
                      </div>
                    </div>
                  ))
                )}
              </div>
            </div>
          </>
        ) : null}
      </section>

      {/* In-App Confirmation Modal: Activate Set */}
      {showActivateModal && setDetail && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/40 backdrop-blur-sm animate-in fade-in duration-200">
          <div className="bg-white rounded-3xl border border-slate-200 shadow-xl max-w-md w-full p-6">
            <div className="w-12 h-12 rounded-2xl bg-emerald-50 text-emerald-600 flex items-center justify-center mx-auto mb-4 border border-emerald-100">
              <Rocket className="w-6 h-6" />
            </div>
            <h3 className="text-lg font-bold text-slate-900 text-center mb-2">
              Activate Test Set?
            </h3>
            <p className="text-sm text-slate-600 text-center mb-6 leading-relaxed">
              Are you sure you want to activate <strong className="text-slate-800">{setDetail.name}</strong>?
              This will become the live starting assessment for all students taking the diagnostic test in the <strong className="text-slate-800">{setDetail.domain_name}</strong> domain.
            </p>
            <div className="flex items-center gap-3">
              <button
                type="button"
                onClick={() => setShowActivateModal(false)}
                disabled={actionLoading}
                className="flex-1 px-4 py-2.5 rounded-xl border border-slate-200 text-slate-700 font-semibold text-xs hover:bg-slate-50 transition-colors"
              >
                Cancel
              </button>
              <button
                type="button"
                onClick={handleActivateSet}
                disabled={actionLoading}
                className="flex-1 px-4 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-semibold text-xs shadow-sm transition-colors flex items-center justify-center gap-2"
              >
                {actionLoading ? (
                  <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                ) : (
                  <>
                    <Rocket className="w-4 h-4" />
                    <span>Confirm Activation</span>
                  </>
                )}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* In-App Dialog Modal: Revoke Question to Draft with Note */}
      {rejectingQuestion && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/40 backdrop-blur-sm animate-in fade-in duration-200">
          <div className="bg-white rounded-3xl border border-slate-200 shadow-xl max-w-lg w-full p-6">
            <div className="flex items-center justify-between pb-4 border-b border-slate-100 mb-4">
              <div className="flex items-center gap-2">
                <div className="w-9 h-9 rounded-xl bg-rose-50 text-rose-600 flex items-center justify-center border border-rose-100">
                  <AlertTriangle className="w-4 h-4" />
                </div>
                <div>
                  <h3 className="text-sm font-bold text-slate-900">
                    Revoke Question #{rejectingQuestion.position} to Draft
                  </h3>
                  <p className="text-xs text-slate-500">Provide reviewer feedback for the author</p>
                </div>
              </div>
              <button
                onClick={() => setRejectingQuestion(null)}
                className="p-1 text-slate-400 hover:text-slate-600 rounded-lg hover:bg-slate-100 transition-colors"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            <div className="mb-4">
              <label className="block text-xs font-semibold text-slate-700 mb-1.5">
                Revision Feedback Note:
              </label>
              <textarea
                value={rejectionNote}
                onChange={(e) => setRejectionNote(e.target.value)}
                placeholder="Explain what requires correction (e.g., SME review, option ambiguity, typo)..."
                rows={4}
                className="w-full px-3.5 py-2.5 rounded-xl border border-slate-200 text-xs text-slate-800 placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-rose-500/20 focus:border-rose-500 transition-all resize-none"
              />
            </div>

            <div className="flex items-center justify-end gap-3">
              <button
                type="button"
                onClick={() => setRejectingQuestion(null)}
                disabled={actionLoading}
                className="px-4 py-2 rounded-xl border border-slate-200 text-slate-700 font-semibold text-xs hover:bg-slate-50 transition-colors"
              >
                Cancel
              </button>
              <button
                type="button"
                onClick={handleConfirmReject}
                disabled={actionLoading || !rejectionNote.trim()}
                className="px-4 py-2 rounded-xl bg-rose-600 hover:bg-rose-700 text-white font-semibold text-xs shadow-sm transition-colors flex items-center gap-2 disabled:opacity-50"
              >
                {actionLoading ? (
                  <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                ) : (
                  <>
                    <RotateCcw className="w-3.5 h-3.5" />
                    <span>Revoke to Draft</span>
                  </>
                )}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
