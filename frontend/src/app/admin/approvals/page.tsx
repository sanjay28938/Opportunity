"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { cohortApi } from "@/lib/api";
import { getUser } from "@/lib/auth";
import { CohortRequestItem } from "@/types";
import AdminNav from "@/components/AdminNav";

export default function AdminApprovalsPage() {
  const router = useRouter();
  const [requests, setRequests] = useState<CohortRequestItem[]>([]);
  const [statusFilter, setStatusFilter] = useState<string>("requested");
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  // Approve modal state
  const [approveModalOpen, setApproveModalOpen] = useState<boolean>(false);
  const [selectedRequest, setSelectedRequest] = useState<CohortRequestItem | null>(null);
  const [adjustedStartDate, setAdjustedStartDate] = useState<string>("");
  const [approvalNote, setApprovalNote] = useState<string>("");
  const [submittingApprove, setSubmittingApprove] = useState<boolean>(false);

  // Reject modal state
  const [rejectModalOpen, setRejectModalOpen] = useState<boolean>(false);
  const [rejectionReason, setRejectionReason] = useState<string>("");
  const [submittingReject, setSubmittingReject] = useState<boolean>(false);

  // Toast
  const [toastMessage, setToastMessage] = useState<string | null>(null);

  useEffect(() => {
    const user = getUser();
    if (!user) {
      router.push("/login");
      return;
    }
    if (user.role !== "head_admin") {
      setError("Access Restricted: This approval queue is strictly reserved for Head Administrators.");
      setLoading(false);
      return;
    }
    loadRequests();
  }, [router, statusFilter]);

  const showToast = (msg: string) => {
    setToastMessage(msg);
    setTimeout(() => setToastMessage(null), 3500);
  };

  const loadRequests = async () => {
    try {
      setLoading(true);
      setError(null);
      const data = await cohortApi.listAllApprovalRequests(
        statusFilter === "all" ? undefined : statusFilter
      );
      setRequests(data);
    } catch (err: any) {
      setError(err.message || "Failed to load approval requests.");
    } finally {
      setLoading(false);
    }
  };

  const handleOpenApproveModal = (req: CohortRequestItem) => {
    setSelectedRequest(req);
    setAdjustedStartDate(new Date(req.proposed_start_date).toISOString().slice(0, 16));
    setApprovalNote("");
    setApproveModalOpen(true);
  };

  const handleOpenRejectModal = (req: CohortRequestItem) => {
    setSelectedRequest(req);
    setRejectionReason("");
    setRejectModalOpen(true);
  };

  const handleConfirmApprove = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedRequest) return;
    try {
      setSubmittingApprove(true);
      await cohortApi.approveRequest(selectedRequest.id, {
        approved_start_date: adjustedStartDate ? new Date(adjustedStartDate).toISOString() : undefined,
        note: approvalNote || undefined,
      });
      setApproveModalOpen(false);
      showToast("Cohort program approved! Checkpoint calendar generated and college admin notified.");
      await loadRequests();
    } catch (err: any) {
      alert(err.message || "Failed to approve request.");
    } finally {
      setSubmittingApprove(false);
    }
  };

  const handleConfirmReject = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedRequest || !rejectionReason.trim()) {
      alert("A mandatory reason note of at least 3 characters is required to reject.");
      return;
    }
    try {
      setSubmittingReject(true);
      await cohortApi.rejectRequest(selectedRequest.id, rejectionReason.trim());
      setRejectModalOpen(false);
      showToast("Cohort request rejected. College admin notified.");
      await loadRequests();
    } catch (err: any) {
      alert(err.message || "Failed to reject request.");
    } finally {
      setSubmittingReject(false);
    }
  };

  return (
    <div className="max-w-7xl mx-auto py-8 px-4 sm:px-6 space-y-8">
      <AdminNav />

      {/* Toast Notification */}
      {toastMessage && (
        <div className="fixed bottom-6 right-6 z-50 bg-slate-900 text-white px-5 py-3 rounded-2xl shadow-xl flex items-center gap-3 text-xs font-semibold animate-bounce">
          <span>🔔</span>
          <span>{toastMessage}</span>
        </div>
      )}

      {error && (
        <div className="p-4 bg-rose-50 border border-rose-200 text-rose-700 text-xs rounded-2xl">
          {error}
        </div>
      )}

      {/* Header Banner */}
      <div className="bg-white rounded-3xl p-6 sm:p-8 shadow-sm border border-slate-200">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <div className="flex items-center gap-2 mb-2">
              <span className="px-3 py-0.5 rounded-full text-xs font-bold bg-indigo-50 text-indigo-700 uppercase tracking-wider border border-indigo-200">
                📋 Head Admin Governance
              </span>
            </div>
            <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight">
              Program Start Approval Queue
            </h1>
            <p className="text-xs text-slate-500 mt-1">
              Review institutional requests to launch cohort curriculum tracks. Verify cohort sizes, starting-level distributions, adjust start dates, and generate 20-day milestone calendars.
            </p>
          </div>
        </div>

        {/* Filter Tabs */}
        <div className="flex items-center gap-2 mt-6 pt-6 border-t border-slate-100 flex-wrap">
          {[
            { key: "requested", label: "Pending Review" },
            { key: "approved", label: "Approved Programs" },
            { key: "rejected", label: "Rejected Requests" },
            { key: "all", label: "All Submissions" },
          ].map((tab) => (
            <button
              key={tab.key}
              onClick={() => setStatusFilter(tab.key)}
              className={`px-3.5 py-1.5 rounded-xl text-xs font-bold transition ${
                statusFilter === tab.key
                  ? "bg-indigo-600 text-white shadow-2xs"
                  : "bg-slate-100 text-slate-600 hover:bg-slate-200"
              }`}
            >
              {tab.label}
            </button>
          ))}
        </div>
      </div>

      {/* Table Card */}
      <div className="bg-white rounded-3xl shadow-sm border border-slate-200 overflow-hidden">
        <div className="p-6 border-b border-slate-200">
          <h2 className="text-lg font-bold text-slate-900">
            Cohort Requests ({requests.length})
          </h2>
          <p className="text-xs text-slate-500 mt-0.5">
            Showing requests matching status: <span className="font-mono font-bold uppercase">{statusFilter}</span>
          </p>
        </div>

        {loading ? (
          <div className="py-16 flex items-center justify-center">
            <div className="w-8 h-8 border-4 border-indigo-200 border-t-indigo-600 rounded-full animate-spin" />
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse text-xs">
              <thead>
                <tr className="bg-slate-50 text-slate-500 font-bold uppercase tracking-wider border-b border-slate-200">
                  <th className="py-3.5 px-6">College / Institution</th>
                  <th className="py-3.5 px-6">Track &amp; Duration</th>
                  <th className="py-3.5 px-6 text-center">Cohort Size</th>
                  <th className="py-3.5 px-6">Starting-Level Breakdown</th>
                  <th className="py-3.5 px-6">Proposed Start Date</th>
                  <th className="py-3.5 px-6 text-center">Status</th>
                  <th className="py-3.5 px-6 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {requests.length === 0 ? (
                  <tr>
                    <td colSpan={7} className="py-12 text-center text-slate-400 italic">
                      No cohort requests found in this view.
                    </td>
                  </tr>
                ) : (
                  requests.map((r) => (
                    <tr key={r.id} className="hover:bg-slate-50/70 transition-colors">
                      {/* College */}
                      <td className="py-4 px-6">
                        <div className="font-bold text-slate-900 text-xs">{r.college_name || `College #${r.college_id}`}</div>
                        <span className="text-[10px] text-slate-400">ID #{r.id}</span>
                      </td>

                      {/* Track */}
                      <td className="py-4 px-6">
                        <div className="font-semibold text-slate-800">{r.domain_name || `Domain #${r.domain_id}`}</div>
                        <span className="text-[10px] text-slate-400">{r.duration_months} Months Track</span>
                      </td>

                      {/* Cohort Size */}
                      <td className="py-4 px-6 text-center">
                        <span className="font-mono text-sm font-black text-indigo-700 bg-indigo-50 px-2 py-0.5 rounded-lg border border-indigo-200">
                          {r.student_count}
                        </span>
                        <div className="text-[10px] text-slate-400 mt-0.5">Students</div>
                      </td>

                      {/* Starting Level Breakdown */}
                      <td className="py-4 px-6">
                        <div className="flex items-center gap-1.5 flex-wrap">
                          <span className="px-2 py-0.5 rounded bg-amber-50 text-amber-800 text-[10px] font-bold">
                            🐣 Beg: {r.starting_level_distribution?.beginner || 0}
                          </span>
                          <span className="px-2 py-0.5 rounded bg-blue-50 text-blue-800 text-[10px] font-bold">
                            ⚡ Int: {r.starting_level_distribution?.intermediate || 0}
                          </span>
                          <span className="px-2 py-0.5 rounded bg-purple-50 text-purple-800 text-[10px] font-bold">
                            🚀 Adv: {r.starting_level_distribution?.advanced || 0}
                          </span>
                        </div>
                      </td>

                      {/* Proposed Date */}
                      <td className="py-4 px-6">
                        <div className="font-mono font-bold text-slate-800">
                          {new Date(r.proposed_start_date).toLocaleDateString()}
                        </div>
                        {r.approved_start_date && (
                          <div className="text-[10px] text-emerald-600 font-semibold">
                            Approved: {new Date(r.approved_start_date).toLocaleDateString()}
                          </div>
                        )}
                        {r.note && (
                          <div className="text-[10px] text-slate-400 mt-0.5 italic max-w-xs truncate" title={r.note}>
                            Note: {r.note}
                          </div>
                        )}
                      </td>

                      {/* Status */}
                      <td className="py-4 px-6 text-center">
                        <span className={`inline-block px-2.5 py-0.5 rounded-full text-[10px] uppercase font-bold border ${
                          r.status === "approved"
                            ? "bg-emerald-50 text-emerald-700 border-emerald-300"
                            : r.status === "rejected"
                            ? "bg-rose-50 text-rose-700 border-rose-300"
                            : "bg-amber-50 text-amber-700 border-amber-300"
                        }`}>
                          {r.status}
                        </span>
                      </td>

                      {/* Actions */}
                      <td className="py-4 px-6 text-right space-x-2">
                        {r.status === "requested" ? (
                          <>
                            <button
                              onClick={() => handleOpenApproveModal(r)}
                              className="px-3 py-1.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-xs transition shadow-2xs"
                            >
                              Approve
                            </button>
                            <button
                              onClick={() => handleOpenRejectModal(r)}
                              className="px-3 py-1.5 rounded-xl bg-rose-50 hover:bg-rose-100 text-rose-700 border border-rose-200 font-bold text-xs transition"
                            >
                              Reject
                            </button>
                          </>
                        ) : (
                          <span className="text-[11px] text-slate-400 italic">Resolved</span>
                        )}
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* ========================================================
          MODAL: APPROVE COHORT REQUEST
          ======================================================== */}
      {approveModalOpen && selectedRequest && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/60 backdrop-blur-xs">
          <div className="bg-white w-full max-w-lg rounded-3xl p-6 sm:p-8 shadow-2xl border border-slate-100 space-y-6">
            <div className="flex items-start justify-between pb-3 border-b border-slate-100">
              <div>
                <span className="text-xs font-bold text-emerald-600 uppercase tracking-wider">
                  Program Approval
                </span>
                <h3 className="text-xl font-black text-slate-900 mt-1">
                  Approve Cohort Launch
                </h3>
                <p className="text-xs text-slate-500">
                  {selectedRequest.college_name} • {selectedRequest.domain_name} ({selectedRequest.duration_months} Months)
                </p>
              </div>
              <button
                onClick={() => setApproveModalOpen(false)}
                className="w-8 h-8 rounded-full bg-slate-100 text-slate-500 font-bold flex items-center justify-center"
              >
                ✕
              </button>
            </div>

            <form onSubmit={handleConfirmApprove} className="space-y-4">
              <div>
                <label className="block text-xs font-bold uppercase tracking-wider text-slate-700 mb-1.5">
                  Confirm or Adjust Start Date *
                </label>
                <input
                  type="datetime-local"
                  required
                  value={adjustedStartDate}
                  onChange={(e) => setAdjustedStartDate(e.target.value)}
                  className="w-full px-3.5 py-2.5 text-xs border border-slate-200 rounded-xl focus:ring-2 focus:ring-indigo-500 outline-none"
                />
                <p className="text-[11px] text-slate-400 mt-1">
                  A checkpoint will automatically be created every 20 days ({selectedRequest.duration_months === 3 ? "4 checkpoints" : "9 checkpoints"}).
                </p>
              </div>

              <div>
                <label className="block text-xs font-bold uppercase tracking-wider text-slate-700 mb-1.5">
                  Administrative Note to College (Optional)
                </label>
                <textarea
                  rows={3}
                  value={approvalNote}
                  onChange={(e) => setApprovalNote(e.target.value)}
                  placeholder="e.g. Schedule approved. Please ensure lab availability on scheduled checkpoint dates."
                  className="w-full px-3.5 py-2.5 text-xs border border-slate-200 rounded-xl focus:ring-2 focus:ring-indigo-500 outline-none"
                />
              </div>

              <div className="pt-2 flex items-center justify-end gap-3">
                <button
                  type="button"
                  onClick={() => setApproveModalOpen(false)}
                  className="px-4 py-2 rounded-xl text-xs font-bold text-slate-600 hover:bg-slate-100"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={submittingApprove}
                  className="px-5 py-2 rounded-xl bg-emerald-600 hover:bg-emerald-700 disabled:opacity-50 text-white text-xs font-bold transition shadow-2xs"
                >
                  {submittingApprove ? "Approving..." : "Confirm & Launch Calendar"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* ========================================================
          MODAL: REJECT COHORT REQUEST WITH MANDATORY REASON
          ======================================================== */}
      {rejectModalOpen && selectedRequest && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/60 backdrop-blur-xs">
          <div className="bg-white w-full max-w-lg rounded-3xl p-6 sm:p-8 shadow-2xl border border-slate-100 space-y-6">
            <div className="flex items-start justify-between pb-3 border-b border-slate-100">
              <div>
                <span className="text-xs font-bold text-rose-600 uppercase tracking-wider">
                  Rejection Notice
                </span>
                <h3 className="text-xl font-black text-slate-900 mt-1">
                  Reject Cohort Request
                </h3>
                <p className="text-xs text-slate-500">
                  {selectedRequest.college_name} • {selectedRequest.domain_name}
                </p>
              </div>
              <button
                onClick={() => setRejectModalOpen(false)}
                className="w-8 h-8 rounded-full bg-slate-100 text-slate-500 font-bold flex items-center justify-center"
              >
                ✕
              </button>
            </div>

            <form onSubmit={handleConfirmReject} className="space-y-4">
              <div>
                <label className="block text-xs font-bold uppercase tracking-wider text-slate-700 mb-1.5">
                  Mandatory Rejection Note *
                </label>
                <textarea
                  rows={4}
                  required
                  minLength={3}
                  value={rejectionReason}
                  onChange={(e) => setRejectionReason(e.target.value)}
                  placeholder="e.g. Schedule conflicts with state board examinations. Please resubmit with a start date after the holidays."
                  className="w-full px-3.5 py-2.5 text-xs border border-slate-200 rounded-xl focus:ring-2 focus:ring-rose-500 outline-none"
                />
                <p className="text-[11px] text-slate-400 mt-1">
                  This note will be delivered directly to the college administrator via an in-app alert.
                </p>
              </div>

              <div className="pt-2 flex items-center justify-end gap-3">
                <button
                  type="button"
                  onClick={() => setRejectModalOpen(false)}
                  className="px-4 py-2 rounded-xl text-xs font-bold text-slate-600 hover:bg-slate-100"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={submittingReject}
                  className="px-5 py-2 rounded-xl bg-rose-600 hover:bg-rose-700 disabled:opacity-50 text-white text-xs font-bold transition shadow-2xs"
                >
                  {submittingReject ? "Rejecting..." : "Confirm Rejection"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
