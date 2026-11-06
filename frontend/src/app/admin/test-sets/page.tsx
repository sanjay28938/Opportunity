"use client";

import { useEffect, useState, useCallback } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { authApi, testSetAdminApi } from "@/lib/api";
import { isAuthenticated } from "@/lib/auth";
import { User, TestSetAdmin, TestSetDetailAdmin, TestSetQuestionAdmin } from "@/types";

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
      console.error("Failed to load admin test sets:", err);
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
      console.error("Failed to load test set details:", err);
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
    if (!confirm("Are you sure you want to activate this test set? It will become the live starting assessment for all students in this domain.")) {
      return;
    }

    try {
      setActionLoading(true);
      setMessage(null);
      await testSetAdminApi.activateSet(selectedSetId);
      setMessage({ type: "success", text: "Test set activated successfully!" });
      // Refresh list & detail
      const sets = await testSetAdminApi.listSets();
      setTestSets(sets);
      await loadSetDetail(selectedSetId);
    } catch (err: any) {
      console.error("Failed to activate set:", err);
      setMessage({ type: "error", text: err.message || "Failed to activate test set." });
    } finally {
      setActionLoading(false);
    }
  };

  const handleApproveQuestion = async (qId: number) => {
    try {
      setActionLoading(true);
      await testSetAdminApi.approveQuestion(qId, "Approved by Head Admin reviewer");
      if (selectedSetId) {
        await loadSetDetail(selectedSetId);
        const sets = await testSetAdminApi.listSets();
        setTestSets(sets);
      }
    } catch (err: any) {
      console.error("Failed to approve question:", err);
      setMessage({ type: "error", text: err.message || "Failed to approve question." });
    } finally {
      setActionLoading(false);
    }
  };

  const handleRejectQuestion = async (qId: number) => {
    const note = prompt("Enter revision feedback note for this question:", "Needs SME review");
    if (note === null) return;

    try {
      setActionLoading(true);
      await testSetAdminApi.rejectQuestion(qId, note);
      if (selectedSetId) {
        await loadSetDetail(selectedSetId);
        const sets = await testSetAdminApi.listSets();
        setTestSets(sets);
      }
    } catch (err: any) {
      console.error("Failed to reject question:", err);
      setMessage({ type: "error", text: err.message || "Failed to reject question." });
    } finally {
      setActionLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="min-h-[70vh] flex items-center justify-center text-slate-500">
        <div className="text-center">
          <div className="w-12 h-12 border-4 border-indigo-600 border-t-transparent rounded-full animate-spin mx-auto mb-4"></div>
          <p className="text-sm font-semibold text-slate-700">Loading Question Bank Console...</p>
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
    <div className="max-w-6xl mx-auto py-8 px-4">
      {/* Admin Nav Bar */}
      <div className="flex items-center justify-between mb-6 pb-4 border-b border-slate-200">
        <div className="flex items-center gap-3">
          <Link
            href="/admin/colleges"
            className="text-xs font-semibold text-slate-500 hover:text-indigo-600 flex items-center gap-1"
          >
            <span>&larr;</span>
            <span>Colleges Admin</span>
          </Link>
          <span className="text-slate-300">|</span>
          <span className="text-xs font-bold text-indigo-600 uppercase tracking-wider">
            Question Bank & Test Sets Management
          </span>
        </div>
        <div className="text-xs text-slate-500">
          Signed in as: <strong className="text-slate-800">{currentUser?.full_name}</strong> (Head Admin)
        </div>
      </div>

      {/* Alert Notification */}
      {message && (
        <div
          className={`mb-6 p-4 rounded-2xl border text-sm flex items-center justify-between ${
            message.type === "success"
              ? "bg-emerald-50 border-emerald-200 text-emerald-800"
              : "bg-rose-50 border-rose-200 text-rose-800"
          }`}
        >
          <span>{message.text}</span>
          <button onClick={() => setMessage(null)} className="font-bold px-2">
            &times;
          </button>
        </div>
      )}

      {/* Domain Test Sets Selector Tabs */}
      <div className="mb-8">
        <h1 className="text-2xl font-extrabold text-slate-900 tracking-tight mb-4">
          Fixed 30-Question Baseline Test Sets
        </h1>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
          {testSets.map((ts) => {
            const isSelected = selectedSetId === ts.id;
            return (
              <button
                key={ts.id}
                type="button"
                onClick={() => setSelectedSetId(ts.id)}
                className={`p-4 rounded-2xl border text-left transition-all ${
                  isSelected
                    ? "border-indigo-600 bg-indigo-50/50 shadow-sm ring-2 ring-indigo-600/20"
                    : "border-slate-200 bg-white hover:border-slate-300 hover:bg-slate-50/50"
                }`}
              >
                <div className="flex items-center justify-between mb-1.5">
                  <span className="text-xs font-bold text-indigo-600">v{ts.version}</span>
                  <span
                    className={`px-2 py-0.5 rounded-full text-[10px] font-bold uppercase ${
                      ts.status === "active"
                        ? "bg-emerald-100 text-emerald-800"
                        : ts.status === "draft"
                        ? "bg-amber-100 text-amber-800"
                        : "bg-slate-100 text-slate-600"
                    }`}
                  >
                    {ts.status}
                  </span>
                </div>
                <div className="font-bold text-slate-900 text-sm mb-1">{ts.domain_name}</div>
                <div className="text-xs text-slate-500">
                  {ts.total_questions} Questions &bull; {ts.all_approved ? "All Approved" : "Has Drafts"}
                </div>
              </button>
            );
          })}
        </div>
      </div>

      {detailLoading ? (
        <div className="py-12 text-center text-slate-500">
          <div className="w-8 h-8 border-3 border-indigo-600 border-t-transparent rounded-full animate-spin mx-auto mb-2"></div>
          <p className="text-xs">Loading test set details...</p>
        </div>
      ) : setDetail ? (
        <>
          {/* Test Set Status & Activation Bar */}
          <div className="bg-white rounded-3xl border border-slate-200/80 shadow-sm p-6 mb-8 flex flex-col md:flex-row items-start md:items-center justify-between gap-6">
            <div>
              <div className="flex items-center gap-3 mb-1">
                <h2 className="text-xl font-bold text-slate-900">{setDetail.name}</h2>
                <span
                  className={`px-2.5 py-0.5 rounded-full text-xs font-bold uppercase ${
                    setDetail.status === "active"
                      ? "bg-emerald-100 text-emerald-800"
                      : "bg-amber-100 text-amber-800"
                  }`}
                >
                  {setDetail.status}
                </span>
              </div>
              <p className="text-xs text-slate-500">
                Domain: <strong className="text-slate-800">{setDetail.domain_name}</strong> | Composition Status:{" "}
                {setDetail.is_valid_composition ? (
                  <span className="text-emerald-600 font-bold">Valid 30-Question Grid</span>
                ) : (
                  <span className="text-rose-600 font-bold">Invalid Grid</span>
                )}{" "}
                | Approvals:{" "}
                {setDetail.all_approved ? (
                  <span className="text-emerald-600 font-bold">100% Approved</span>
                ) : (
                  <span className="text-amber-600 font-bold">Requires Human SME Review</span>
                )}
              </p>
            </div>

            {setDetail.status !== "active" && (
              <button
                type="button"
                onClick={handleActivateSet}
                disabled={!setDetail.can_activate || actionLoading}
                className={`px-6 py-3 rounded-xl font-bold text-sm shadow-sm transition-all flex items-center gap-2 ${
                  setDetail.can_activate && !actionLoading
                    ? "bg-emerald-600 hover:bg-emerald-700 text-white shadow-emerald-100 hover:shadow"
                    : "bg-slate-200 text-slate-400 cursor-not-allowed"
                }`}
              >
                <span>🚀 Activate Set for Students</span>
              </button>
            )}
          </div>

          {/* 3x4 Matrix Composition Grid */}
          <div className="bg-white rounded-3xl border border-slate-200/80 shadow-sm p-6 mb-8">
            <h3 className="text-sm font-bold text-slate-900 uppercase tracking-wider mb-4 flex items-center justify-between">
              <span>Required 30-Question Matrix Composition</span>
              <span className="text-xs font-normal text-slate-500">
                10 Basic (4/3/2/1) &bull; 10 Intermediate (3/3/2/2) &bull; 10 Advanced (3/4/1/2)
              </span>
            </h3>

            <div className="overflow-x-auto">
              <table className="w-full text-xs text-left">
                <thead className="bg-slate-50 text-slate-600 font-bold border-b border-slate-200">
                  <tr>
                    <th className="py-2.5 px-3">Difficulty</th>
                    <th className="py-2.5 px-3">Concept MCQ</th>
                    <th className="py-2.5 px-3">Output Prediction</th>
                    <th className="py-2.5 px-3">Spot the Error</th>
                    <th className="py-2.5 px-3">Complete Code</th>
                    <th className="py-2.5 px-3 font-extrabold text-slate-900">Tier Total</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 font-medium">
                  {/* Basic */}
                  <tr>
                    <td className="py-3 px-3 font-bold text-emerald-700">Basic</td>
                    <td className="py-3 px-3">
                      <span className={`px-2 py-0.5 rounded font-bold ${matrix.basic.concept_mcq === targets.basic.concept_mcq ? "bg-emerald-100 text-emerald-800" : "bg-rose-100 text-rose-800"}`}>
                        {matrix.basic.concept_mcq} / {targets.basic.concept_mcq}
                      </span>
                    </td>
                    <td className="py-3 px-3">
                      <span className={`px-2 py-0.5 rounded font-bold ${matrix.basic.output_prediction === targets.basic.output_prediction ? "bg-emerald-100 text-emerald-800" : "bg-rose-100 text-rose-800"}`}>
                        {matrix.basic.output_prediction} / {targets.basic.output_prediction}
                      </span>
                    </td>
                    <td className="py-3 px-3">
                      <span className={`px-2 py-0.5 rounded font-bold ${matrix.basic.spot_the_error === targets.basic.spot_the_error ? "bg-emerald-100 text-emerald-800" : "bg-rose-100 text-rose-800"}`}>
                        {matrix.basic.spot_the_error} / {targets.basic.spot_the_error}
                      </span>
                    </td>
                    <td className="py-3 px-3">
                      <span className={`px-2 py-0.5 rounded font-bold ${matrix.basic.complete_the_code === targets.basic.complete_the_code ? "bg-emerald-100 text-emerald-800" : "bg-rose-100 text-rose-800"}`}>
                        {matrix.basic.complete_the_code} / {targets.basic.complete_the_code}
                      </span>
                    </td>
                    <td className="py-3 px-3 font-bold text-slate-900">
                      {Object.values(matrix.basic).reduce((a, b) => a + b, 0)} / 10
                    </td>
                  </tr>

                  {/* Intermediate */}
                  <tr>
                    <td className="py-3 px-3 font-bold text-sky-700">Intermediate</td>
                    <td className="py-3 px-3">
                      <span className={`px-2 py-0.5 rounded font-bold ${matrix.intermediate.concept_mcq === targets.intermediate.concept_mcq ? "bg-emerald-100 text-emerald-800" : "bg-rose-100 text-rose-800"}`}>
                        {matrix.intermediate.concept_mcq} / {targets.intermediate.concept_mcq}
                      </span>
                    </td>
                    <td className="py-3 px-3">
                      <span className={`px-2 py-0.5 rounded font-bold ${matrix.intermediate.output_prediction === targets.intermediate.output_prediction ? "bg-emerald-100 text-emerald-800" : "bg-rose-100 text-rose-800"}`}>
                        {matrix.intermediate.output_prediction} / {targets.intermediate.output_prediction}
                      </span>
                    </td>
                    <td className="py-3 px-3">
                      <span className={`px-2 py-0.5 rounded font-bold ${matrix.intermediate.spot_the_error === targets.intermediate.spot_the_error ? "bg-emerald-100 text-emerald-800" : "bg-rose-100 text-rose-800"}`}>
                        {matrix.intermediate.spot_the_error} / {targets.intermediate.spot_the_error}
                      </span>
                    </td>
                    <td className="py-3 px-3">
                      <span className={`px-2 py-0.5 rounded font-bold ${matrix.intermediate.complete_the_code === targets.intermediate.complete_the_code ? "bg-emerald-100 text-emerald-800" : "bg-rose-100 text-rose-800"}`}>
                        {matrix.intermediate.complete_the_code} / {targets.intermediate.complete_the_code}
                      </span>
                    </td>
                    <td className="py-3 px-3 font-bold text-slate-900">
                      {Object.values(matrix.intermediate).reduce((a, b) => a + b, 0)} / 10
                    </td>
                  </tr>

                  {/* Advanced */}
                  <tr>
                    <td className="py-3 px-3 font-bold text-violet-700">Advanced</td>
                    <td className="py-3 px-3">
                      <span className={`px-2 py-0.5 rounded font-bold ${matrix.advanced.concept_mcq === targets.advanced.concept_mcq ? "bg-emerald-100 text-emerald-800" : "bg-rose-100 text-rose-800"}`}>
                        {matrix.advanced.concept_mcq} / {targets.advanced.concept_mcq}
                      </span>
                    </td>
                    <td className="py-3 px-3">
                      <span className={`px-2 py-0.5 rounded font-bold ${matrix.advanced.output_prediction === targets.advanced.output_prediction ? "bg-emerald-100 text-emerald-800" : "bg-rose-100 text-rose-800"}`}>
                        {matrix.advanced.output_prediction} / {targets.advanced.output_prediction}
                      </span>
                    </td>
                    <td className="py-3 px-3">
                      <span className={`px-2 py-0.5 rounded font-bold ${matrix.advanced.spot_the_error === targets.advanced.spot_the_error ? "bg-emerald-100 text-emerald-800" : "bg-rose-100 text-rose-800"}`}>
                        {matrix.advanced.spot_the_error} / {targets.advanced.spot_the_error}
                      </span>
                    </td>
                    <td className="py-3 px-3">
                      <span className={`px-2 py-0.5 rounded font-bold ${matrix.advanced.complete_the_code === targets.advanced.complete_the_code ? "bg-emerald-100 text-emerald-800" : "bg-rose-100 text-rose-800"}`}>
                        {matrix.advanced.complete_the_code} / {targets.advanced.complete_the_code}
                      </span>
                    </td>
                    <td className="py-3 px-3 font-bold text-slate-900">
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
              <h3 className="text-base font-bold text-slate-900">
                Questions Review & SME Approvals ({setDetail.questions.length} Total)
              </h3>

              {/* Filter controls */}
              <div className="flex items-center gap-2">
                <select
                  value={difficultyFilter}
                  onChange={(e) => setDifficultyFilter(e.target.value)}
                  className="px-3 py-1.5 rounded-xl border border-slate-200 text-xs text-slate-700 bg-white"
                >
                  <option value="all">All Difficulties</option>
                  <option value="basic">Basic</option>
                  <option value="intermediate">Intermediate</option>
                  <option value="advanced">Advanced</option>
                </select>

                <select
                  value={statusFilter}
                  onChange={(e) => setStatusFilter(e.target.value)}
                  className="px-3 py-1.5 rounded-xl border border-slate-200 text-xs text-slate-700 bg-white"
                >
                  <option value="all">All Statuses</option>
                  <option value="draft">Drafts Only</option>
                  <option value="approved">Approved Only</option>
                </select>
              </div>
            </div>

            {/* Questions List */}
            <div className="space-y-4">
              {filteredQuestions.map((q: TestSetQuestionAdmin) => (
                <div
                  key={q.id}
                  className="p-5 rounded-2xl border border-slate-200 hover:border-slate-300 bg-slate-50/30 transition-all"
                >
                  <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-2 mb-3">
                    <div className="flex items-center gap-2">
                      <span className="w-6 h-6 rounded-md bg-slate-200 text-slate-700 flex items-center justify-center font-bold text-xs">
                        #{q.position}
                      </span>
                      <span className="px-2 py-0.5 rounded-full bg-slate-100 text-slate-700 text-[10px] font-bold uppercase">
                        {q.difficulty}
                      </span>
                      <span className="px-2 py-0.5 rounded-full bg-indigo-50 text-indigo-700 text-[10px] font-bold">
                        {q.pattern.replace(/_/g, " ")}
                      </span>
                    </div>

                    <div className="flex items-center gap-2">
                      <span
                        className={`px-2.5 py-0.5 rounded-full text-xs font-bold ${
                          q.status === "approved"
                            ? "bg-emerald-100 text-emerald-800"
                            : "bg-amber-100 text-amber-800"
                        }`}
                      >
                        {q.status}
                      </span>

                      {q.status === "draft" ? (
                        <button
                          type="button"
                          onClick={() => handleApproveQuestion(q.question_id)}
                          disabled={actionLoading}
                          className="px-3 py-1 bg-emerald-600 hover:bg-emerald-700 text-white rounded-lg text-xs font-semibold"
                        >
                          Approve
                        </button>
                      ) : (
                        <button
                          type="button"
                          onClick={() => handleRejectQuestion(q.question_id)}
                          disabled={actionLoading}
                          className="px-3 py-1 bg-rose-50 hover:bg-rose-100 text-rose-700 border border-rose-200 rounded-lg text-xs font-semibold"
                        >
                          Revoke to Draft
                        </button>
                      )}
                    </div>
                  </div>

                  {/* Question Text */}
                  <div className="text-sm font-semibold text-slate-900 mb-3 whitespace-pre-wrap">
                    {q.question_text}
                  </div>

                  {/* Options */}
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 text-xs mb-3">
                    {q.options.map((opt, idx) => {
                      const isCorrect = opt === q.correct_answer;
                      return (
                        <div
                          key={idx}
                          className={`p-2.5 rounded-xl border flex items-center gap-2 ${
                            isCorrect
                              ? "bg-emerald-50 border-emerald-300 text-emerald-900 font-semibold"
                              : "bg-white border-slate-200 text-slate-600"
                          }`}
                        >
                          <span
                            className={`w-5 h-5 rounded flex items-center justify-center font-bold text-[10px] ${
                              isCorrect ? "bg-emerald-600 text-white" : "bg-slate-100 text-slate-500"
                            }`}
                          >
                            {String.fromCharCode(65 + idx)}
                          </span>
                          <span>{opt}</span>
                          {isCorrect && <span className="ml-auto text-emerald-600 text-xs">✓ Correct</span>}
                        </div>
                      );
                    })}
                  </div>

                  {/* Explanation & Reviewer Note */}
                  <div className="text-xs text-slate-500 bg-white p-3 rounded-xl border border-slate-100 flex flex-col gap-1">
                    <div>
                      <strong className="text-slate-700">Explanation:</strong> {q.explanation || "N/A"}
                    </div>
                    {q.reviewer_note && (
                      <div className="text-indigo-600">
                        <strong>Reviewer Note:</strong> {q.reviewer_note}
                      </div>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </div>
        </>
      ) : null}
    </div>
  );
}
