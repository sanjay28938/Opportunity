"use client";

import { useEffect, useState, useCallback } from "react";
import { useRouter } from "next/navigation";
import { cohortApi } from "@/lib/api";
import { getUser } from "@/lib/auth";
import { CohortRequestItem, PendingCheckpointApprovalItem } from "@/types";
import AdminNav from "@/components/AdminNav";
import {
  Users,
  Target,
  ClipboardCheck,
  CheckCircle2,
  XCircle,
  Clock,
  RefreshCw,
  AlertCircle,
  Calendar,
  Building2,
  Bell,
  X,
  Check,
  Flag,
} from "lucide-react";

export default function AdminApprovalsPage() {
  const router = useRouter();
  const [activeSection, setActiveSection] = useState<"cohorts" | "milestones">("cohorts");
  const [requests, setRequests] = useState<CohortRequestItem[]>([]);
  const [statusFilter, setStatusFilter] = useState<string>("requested");
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  // Milestone requests state
  const [milestoneApprovals, setMilestoneApprovals] = useState<PendingCheckpointApprovalItem[]>([]);
  const [loadingMilestones, setLoadingMilestones] = useState<boolean>(false);
  const [selectedMilestone, setSelectedMilestone] = useState<PendingCheckpointApprovalItem | null>(null);
  const [approveMilestoneModalOpen, setApproveMilestoneModalOpen] = useState<boolean>(false);
  const [milestoneApprovalNote, setMilestoneApprovalNote] = useState<string>("");
  const [rejectMilestoneModalOpen, setRejectMilestoneModalOpen] = useState<boolean>(false);
  const [milestoneRejectionReason, setMilestoneRejectionReason] = useState<string>("");
  const [submittingMilestoneAction, setSubmittingMilestoneAction] = useState<boolean>(false);

  // Approve cohort modal state
  const [approveModalOpen, setApproveModalOpen] = useState<boolean>(false);
  const [selectedRequest, setSelectedRequest] = useState<CohortRequestItem | null>(null);
  const [adjustedStartDate, setAdjustedStartDate] = useState<string>("");
  const [approvalNote, setApprovalNote] = useState<string>("");
  const [submittingApprove, setSubmittingApprove] = useState<boolean>(false);

  // Reject cohort modal state
  const [rejectModalOpen, setRejectModalOpen] = useState<boolean>(false);
  const [rejectionReason, setRejectionReason] = useState<string>("");
  const [submittingReject, setSubmittingReject] = useState<boolean>(false);

  // Toast
  const [toastMessage, setToastMessage] = useState<string | null>(null);

  const showToast = (msg: string) => {
    setToastMessage(msg);
    setTimeout(() => setToastMessage(null), 3500);
  };

  const loadRequests = useCallback(async () => {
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
  }, [statusFilter]);

  const loadMilestoneApprovals = useCallback(async () => {
    try {
      setLoadingMilestones(true);
      const data = await cohortApi.listPendingCheckpointApprovals();
      setMilestoneApprovals(data);
    } catch (err: any) {
      showToast(err.message || "Failed to load milestone approvals.");
    } finally {
      setLoadingMilestones(false);
    }
  }, []);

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
    if (activeSection === "cohorts") {
      loadRequests();
    } else {
      loadMilestoneApprovals();
    }
  }, [router, activeSection, loadRequests, loadMilestoneApprovals]);

  // Cohort approval handlers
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
      setError(err.message || "Failed to approve request.");
    } finally {
      setSubmittingApprove(false);
    }
  };

  const handleConfirmReject = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedRequest || !rejectionReason.trim()) {
      setError("A mandatory reason note of at least 3 characters is required to reject.");
      return;
    }
    try {
      setSubmittingReject(true);
      await cohortApi.rejectRequest(selectedRequest.id, rejectionReason.trim());
      setRejectModalOpen(false);
      showToast("Cohort request rejected. College admin notified.");
      await loadRequests();
    } catch (err: any) {
      setError(err.message || "Failed to reject request.");
    } finally {
      setSubmittingReject(false);
    }
  };

  // Milestone checkpoint approval handlers
  const handleOpenMilestoneApprove = (item: PendingCheckpointApprovalItem) => {
    setSelectedMilestone(item);
    setMilestoneApprovalNote("");
    setApproveMilestoneModalOpen(true);
  };

  const handleOpenMilestoneReject = (item: PendingCheckpointApprovalItem) => {
    setSelectedMilestone(item);
    setMilestoneRejectionReason("");
    setRejectMilestoneModalOpen(true);
  };

  const handleConfirmMilestoneApprove = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedMilestone) return;
    try {
      setSubmittingMilestoneAction(true);
      await cohortApi.approveCheckpoint(selectedMilestone.id, milestoneApprovalNote || undefined);
      setApproveMilestoneModalOpen(false);
      showToast(`Milestone Checkpoint ${selectedMilestone.checkpoint_index} approved! College Admin can now schedule exam.`);
      await loadMilestoneApprovals();
    } catch (err: any) {
      setError(err.message || "Failed to approve milestone exam request.");
    } finally {
      setSubmittingMilestoneAction(false);
    }
  };

  const handleConfirmMilestoneReject = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedMilestone || !milestoneRejectionReason.trim()) {
      setError("A mandatory rejection note is required.");
      return;
    }
    try {
      setSubmittingMilestoneAction(true);
      await cohortApi.rejectCheckpoint(selectedMilestone.id, milestoneRejectionReason.trim());
      setRejectMilestoneModalOpen(false);
      showToast(`Milestone Checkpoint ${selectedMilestone.checkpoint_index} rejected. College notified.`);
      await loadMilestoneApprovals();
    } catch (err: any) {
      setError(err.message || "Failed to reject milestone exam request.");
    } finally {
      setSubmittingMilestoneAction(false);
    }
  };

  return (
    <div className="max-w-7xl mx-auto py-8 px-4 sm:px-6 space-y-8">
      <AdminNav />

      {/* Toast Notification */}
      {toastMessage && (
        <div className="fixed bottom-6 right-6 z-50 bg-white text-slate-900 border border-slate-200 px-5 py-3 rounded-2xl shadow-lg flex items-center gap-3 text-xs font-semibold animate-in slide-in-from-bottom">
          <Bell className="w-4 h-4 text-emerald-600" />
          <span>{toastMessage}</span>
        </div>
      )}

      {error && (
        <div className="p-4 bg-rose-50 border border-rose-200 text-rose-700 text-xs rounded-2xl flex items-center justify-between">
          <div className="flex items-center gap-2">
            <AlertCircle className="w-4 h-4 text-rose-600 shrink-0" />
            <span>{error}</span>
          </div>
          <button onClick={() => setError(null)} className="text-xs font-bold underline">Dismiss</button>
        </div>
      )}

      {/* Header Banner */}
      <div className="bg-white rounded-3xl p-6 sm:p-8 shadow-xs border border-slate-200/80">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <div className="flex items-center gap-2 mb-2">
              <span className="px-3 py-0.5 rounded-full text-xs font-bold bg-indigo-50 text-indigo-700 uppercase tracking-wider border border-indigo-200 inline-flex items-center gap-1.5">
                <ClipboardCheck className="w-3.5 h-3.5 text-indigo-600" />
                <span>Head Admin Governance</span>
              </span>
            </div>
            <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight">
              Institutional Approval Queue
            </h1>
            <p className="text-xs text-slate-500 mt-1">
              Review and authorize institutional cohort launches and milestone exam scheduling requests from affiliated colleges.
            </p>
          </div>
        </div>

        {/* Top-Level Section Tabs */}
        <div className="flex items-center gap-3 mt-6 pt-6 border-t border-slate-100">
          <button
            onClick={() => setActiveSection("cohorts")}
            className={`px-4 py-2 rounded-xl text-xs font-bold transition flex items-center gap-2 ${
              activeSection === "cohorts"
                ? "bg-indigo-600 text-white shadow-xs"
                : "bg-slate-100 text-slate-600 hover:bg-slate-200"
            }`}
          >
            <Users className="w-3.5 h-3.5" />
            <span>Cohort Launch Requests</span>
            <span className={`px-1.5 py-0.5 rounded-full text-[10px] ${activeSection === "cohorts" ? "bg-indigo-700 text-white" : "bg-slate-200 text-slate-700"}`}>
              {requests.length}
            </span>
          </button>

          <button
            onClick={() => {
              setActiveSection("milestones");
              loadMilestoneApprovals();
            }}
            className={`px-4 py-2 rounded-xl text-xs font-bold transition flex items-center gap-2 ${
              activeSection === "milestones"
                ? "bg-indigo-600 text-white shadow-xs"
                : "bg-slate-100 text-slate-600 hover:bg-slate-200"
            }`}
          >
            <Target className="w-3.5 h-3.5" />
            <span>Milestone Exam Requests</span>
            {milestoneApprovals.length > 0 && (
              <span className="px-2 py-0.5 rounded-full text-[10px] font-black bg-rose-500 text-white">
                {milestoneApprovals.length}
              </span>
            )}
          </button>
        </div>

        {/* Subfilter Tabs for Cohorts */}
        {activeSection === "cohorts" && (
          <div className="flex items-center gap-2 mt-4 pt-4 border-t border-slate-100 flex-wrap">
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
        )}
      </div>

      {/* ========================================================
          SECTION 1: COHORT REQUESTS TABLE
          ======================================================== */}
      {activeSection === "cohorts" && (
        <div className="bg-white rounded-3xl shadow-xs border border-slate-200/80 overflow-hidden">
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
                        <td className="py-4 px-6">
                          <div className="font-bold text-slate-900 text-xs">{r.college_name || `College #${r.college_id}`}</div>
                          <span className="text-[10px] text-slate-400">ID #{r.id}</span>
                        </td>
                        <td className="py-4 px-6">
                          <div className="font-semibold text-slate-800">{r.domain_name || `Domain #${r.domain_id}`}</div>
                          <span className="text-[10px] text-slate-400">{r.duration_months} Months Track</span>
                        </td>
                        <td className="py-4 px-6 text-center">
                          <span className="font-mono text-sm font-black text-indigo-700 bg-indigo-50 px-2 py-0.5 rounded-lg border border-indigo-200">
                            {r.student_count}
                          </span>
                          <div className="text-[10px] text-slate-400 mt-0.5">Students</div>
                        </td>
                        <td className="py-4 px-6">
                          <div className="flex items-center gap-1.5 flex-wrap">
                            <span className="px-2 py-0.5 rounded-md bg-amber-50 text-amber-800 text-[10px] font-bold border border-amber-200">
                              Beg: {r.starting_level_distribution?.beginner || 0}
                            </span>
                            <span className="px-2 py-0.5 rounded-md bg-sky-50 text-sky-800 text-[10px] font-bold border border-sky-200">
                              Int: {r.starting_level_distribution?.intermediate || 0}
                            </span>
                            <span className="px-2 py-0.5 rounded-md bg-emerald-50 text-emerald-800 text-[10px] font-bold border border-emerald-200">
                              Adv: {r.starting_level_distribution?.advanced || 0}
                            </span>
                          </div>
                        </td>
                        <td className="py-4 px-6">
                          <div className="font-mono text-slate-700 font-medium">
                            {new Date(r.proposed_start_date).toLocaleDateString(undefined, {
                              year: "numeric",
                              month: "short",
                              day: "numeric",
                            })}
                          </div>
                          {r.approved_start_date && (
                            <div className="text-[10px] text-emerald-600 font-semibold mt-0.5">
                              Approved: {new Date(r.approved_start_date).toLocaleDateString()}
                            </div>
                          )}
                        </td>
                        <td className="py-4 px-6 text-center">
                          <span
                            className={`inline-block px-2.5 py-1 rounded-full text-[10px] font-bold tracking-wide uppercase ${
                              r.status === "approved"
                                ? "bg-emerald-50 text-emerald-700 border border-emerald-200"
                                : r.status === "rejected"
                                ? "bg-rose-50 text-rose-700 border border-rose-200"
                                : "bg-amber-50 text-amber-700 border border-amber-200"
                            }`}
                          >
                            {r.status}
                          </span>
                        </td>
                        <td className="py-4 px-6 text-right">
                          {r.status === "requested" ? (
                            <div className="flex items-center justify-end gap-2">
                              <button
                                onClick={() => handleOpenApproveModal(r)}
                                className="px-3 py-1.5 bg-emerald-600 hover:bg-emerald-700 text-white font-bold rounded-xl transition shadow-2xs inline-flex items-center gap-1"
                              >
                                <Check className="w-3.5 h-3.5" />
                                <span>Review &amp; Approve</span>
                              </button>
                              <button
                                onClick={() => handleOpenRejectModal(r)}
                                className="px-2.5 py-1.5 bg-slate-100 hover:bg-rose-50 hover:text-rose-600 text-slate-600 font-bold rounded-xl transition inline-flex items-center gap-1"
                              >
                                <X className="w-3.5 h-3.5" />
                                <span>Reject</span>
                              </button>
                            </div>
                          ) : (
                            <span className="text-[11px] text-slate-400 italic">Completed</span>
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
      )}

      {/* ========================================================
          SECTION 2: MILESTONE EXAM APPROVAL REQUESTS
          ======================================================== */}
      {activeSection === "milestones" && (
        <div className="bg-white rounded-3xl shadow-xs border border-slate-200/80 overflow-hidden">
          <div className="p-6 border-b border-slate-200 flex flex-col sm:flex-row sm:items-center justify-between gap-2">
            <div>
              <h2 className="text-lg font-bold text-slate-900 flex items-center gap-2">
                <Target className="w-5 h-5 text-indigo-600" />
                <span>Pending Milestone Exam Requests ({milestoneApprovals.length})</span>
              </h2>
              <p className="text-xs text-slate-500 mt-0.5">
                Affiliated colleges requesting permission to open and schedule checkpoint milestone assessments.
              </p>
            </div>
            <button
              onClick={loadMilestoneApprovals}
              disabled={loadingMilestones}
              className="px-3.5 py-1.5 text-xs font-semibold text-slate-700 hover:text-slate-900 bg-slate-100 hover:bg-slate-200 rounded-xl transition self-start sm:self-auto inline-flex items-center gap-1.5"
            >
              <RefreshCw className="w-3.5 h-3.5 text-slate-500" />
              <span>Refresh List</span>
            </button>
          </div>

          {loadingMilestones ? (
            <div className="py-16 flex items-center justify-center">
              <div className="w-8 h-8 border-4 border-indigo-200 border-t-indigo-600 rounded-full animate-spin" />
            </div>
          ) : milestoneApprovals.length === 0 ? (
            <div className="p-12 text-center text-slate-400">
              <CheckCircle2 className="w-10 h-10 text-emerald-500 mx-auto" />
              <h3 className="text-sm font-bold text-slate-800 mt-3">Zero Pending Milestone Requests</h3>
              <p className="text-xs text-slate-500 max-w-sm mx-auto mt-1">
                All milestone exams requested by college administrators have been reviewed and approved.
              </p>
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-left border-collapse text-xs">
                <thead>
                  <tr className="bg-slate-50 text-slate-500 font-bold uppercase tracking-wider border-b border-slate-200">
                    <th className="py-3.5 px-6">College / Institution</th>
                    <th className="py-3.5 px-6">Domain Track</th>
                    <th className="py-3.5 px-6 text-center">Milestone Checkpoint</th>
                    <th className="py-3.5 px-6 text-center">Eligible Students</th>
                    <th className="py-3.5 px-6">College Request Note</th>
                    <th className="py-3.5 px-6">Requested At</th>
                    <th className="py-3.5 px-6 text-right">Review Action</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {milestoneApprovals.map((item) => (
                    <tr key={item.id} className="hover:bg-slate-50/70 transition-colors">
                      <td className="py-4 px-6">
                        <div className="font-bold text-slate-900 text-xs">{item.college_name || `College #${item.college_id}`}</div>
                        <span className="text-[10px] text-slate-400">Cohort #{item.cohort_request_id}</span>
                      </td>
                      <td className="py-4 px-6">
                        <div className="font-semibold text-slate-800">{item.domain_name || `Domain #${item.domain_id}`}</div>
                        <span className="text-[10px] text-slate-400">{item.duration_months} Months Program</span>
                      </td>
                      <td className="py-4 px-6 text-center">
                        <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg bg-indigo-50 text-indigo-700 font-bold border border-indigo-200 text-xs">
                          <Flag className="w-3 h-3 text-indigo-600" />
                          <span>Checkpoint {item.checkpoint_index} (Day {item.day_number})</span>
                        </span>
                      </td>
                      <td className="py-4 px-6 text-center">
                        <span className="font-mono text-xs font-bold text-slate-700 bg-slate-100 px-2 py-0.5 rounded">
                          {item.student_count}
                        </span>
                      </td>
                      <td className="py-4 px-6 max-w-xs">
                        <p className="text-slate-700 italic truncate" title={item.request_note || "No custom note"}>
                          &ldquo;{item.request_note || "College requested milestone opening"}&rdquo;
                        </p>
                      </td>
                      <td className="py-4 px-6 text-slate-500 font-mono text-[11px]">
                        {item.requested_at
                          ? new Date(item.requested_at).toLocaleDateString(undefined, {
                              month: "short",
                              day: "numeric",
                              hour: "2-digit",
                              minute: "2-digit",
                            })
                          : "Recently"}
                      </td>
                      <td className="py-4 px-6 text-right">
                        <div className="flex items-center justify-end gap-2">
                          <button
                            onClick={() => handleOpenMilestoneApprove(item)}
                            className="px-3 py-1.5 bg-emerald-600 hover:bg-emerald-700 text-white font-bold rounded-xl transition shadow-2xs flex items-center gap-1"
                          >
                            <Check className="w-3.5 h-3.5" />
                            <span>Approve Exam</span>
                          </button>
                          <button
                            onClick={() => handleOpenMilestoneReject(item)}
                            className="px-2.5 py-1.5 bg-slate-100 hover:bg-rose-50 hover:text-rose-600 text-slate-600 font-bold rounded-xl transition flex items-center gap-1"
                          >
                            <X className="w-3.5 h-3.5" />
                            <span>Reject</span>
                          </button>
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      )}

      {/* ========================================================
          MODAL: APPROVE MILESTONE REQUEST
          ======================================================== */}
      {approveMilestoneModalOpen && selectedMilestone && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/40 backdrop-blur-xs">
          <div className="bg-white w-full max-w-lg rounded-3xl p-6 sm:p-8 shadow-2xl border border-slate-200 space-y-6 animate-in fade-in">
            <div className="flex items-start justify-between pb-3 border-b border-slate-100">
              <div>
                <span className="text-xs font-bold text-emerald-600 uppercase tracking-wider">
                  Milestone Authorization
                </span>
                <h3 className="text-xl font-black text-slate-900 mt-1">
                  Approve Milestone Checkpoint {selectedMilestone.checkpoint_index}
                </h3>
                <p className="text-xs text-slate-500">
                  {selectedMilestone.college_name} • {selectedMilestone.domain_name}
                </p>
              </div>
              <button
                onClick={() => setApproveMilestoneModalOpen(false)}
                className="w-8 h-8 rounded-full bg-slate-100 text-slate-500 font-bold flex items-center justify-center hover:bg-slate-200 transition"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            <div className="bg-emerald-50 border border-emerald-200 rounded-2xl p-4 text-xs text-emerald-900 space-y-1">
              <p className="font-bold">What happens upon approval?</p>
              <p className="text-emerald-800">
                • College Admin unlocks the control to schedule the exact exam date &amp; time window for their {selectedMilestone.student_count} students.
              </p>
              <p className="text-emerald-800">
                • Students cannot see questions until the scheduled exam time begins.
              </p>
            </div>

            <form onSubmit={handleConfirmMilestoneApprove} className="space-y-4">
              <div>
                <label className="block text-xs font-bold uppercase tracking-wider text-slate-700 mb-1.5">
                  Approval Note / Instructions to College (Optional)
                </label>
                <textarea
                  rows={3}
                  value={milestoneApprovalNote}
                  onChange={(e) => setMilestoneApprovalNote(e.target.value)}
                  placeholder="e.g. Approved. Please ensure students are present and supervised in the computer lab."
                  className="w-full px-3.5 py-2.5 text-xs border border-slate-200 rounded-xl focus:ring-2 focus:ring-emerald-500 outline-none"
                />
              </div>

              <div className="pt-2 flex items-center justify-end gap-3">
                <button
                  type="button"
                  onClick={() => setApproveMilestoneModalOpen(false)}
                  className="px-4 py-2 rounded-xl text-xs font-bold text-slate-600 hover:bg-slate-100"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={submittingMilestoneAction}
                  className="px-5 py-2 rounded-xl bg-emerald-600 hover:bg-emerald-700 disabled:opacity-50 text-white text-xs font-bold transition shadow-2xs"
                >
                  {submittingMilestoneAction ? "Approving..." : "Confirm & Unlock for College"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* ========================================================
          MODAL: REJECT MILESTONE REQUEST
          ======================================================== */}
      {rejectMilestoneModalOpen && selectedMilestone && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/40 backdrop-blur-xs">
          <div className="bg-white w-full max-w-lg rounded-3xl p-6 sm:p-8 shadow-2xl border border-slate-200 space-y-6 animate-in fade-in">
            <div className="flex items-start justify-between pb-3 border-b border-slate-100">
              <div>
                <span className="text-xs font-bold text-rose-600 uppercase tracking-wider">
                  Rejection Notice
                </span>
                <h3 className="text-xl font-black text-slate-900 mt-1">
                  Reject Milestone Request
                </h3>
                <p className="text-xs text-slate-500">
                  Checkpoint {selectedMilestone.checkpoint_index} • {selectedMilestone.college_name}
                </p>
              </div>
              <button
                onClick={() => setRejectMilestoneModalOpen(false)}
                className="w-8 h-8 rounded-full bg-slate-100 text-slate-500 font-bold flex items-center justify-center hover:bg-slate-200 transition"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            <form onSubmit={handleConfirmMilestoneReject} className="space-y-4">
              <div>
                <label className="block text-xs font-bold uppercase tracking-wider text-slate-700 mb-1.5">
                  Mandatory Rejection Reason *
                </label>
                <textarea
                  rows={4}
                  required
                  minLength={3}
                  value={milestoneRejectionReason}
                  onChange={(e) => setMilestoneRejectionReason(e.target.value)}
                  placeholder="e.g. Students have not completed required syllabus concepts for this checkpoint."
                  className="w-full px-3.5 py-2.5 text-xs border border-slate-200 rounded-xl focus:ring-2 focus:ring-rose-500 outline-none"
                />
              </div>

              <div className="pt-2 flex items-center justify-end gap-3">
                <button
                  type="button"
                  onClick={() => setRejectMilestoneModalOpen(false)}
                  className="px-4 py-2 rounded-xl text-xs font-bold text-slate-600 hover:bg-slate-100"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={submittingMilestoneAction}
                  className="px-5 py-2 rounded-xl bg-rose-600 hover:bg-rose-700 disabled:opacity-50 text-white text-xs font-bold transition shadow-2xs"
                >
                  {submittingMilestoneAction ? "Rejecting..." : "Confirm Rejection"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* ========================================================
          MODAL: APPROVE COHORT REQUEST WITH OPTIONAL DATE ADJUSTMENT
          ======================================================== */}
      {approveModalOpen && selectedRequest && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/40 backdrop-blur-xs">
          <div className="bg-white w-full max-w-lg rounded-3xl p-6 sm:p-8 shadow-2xl border border-slate-200 space-y-6 animate-in fade-in">
            <div className="flex items-start justify-between pb-3 border-b border-slate-100">
              <div>
                <span className="text-xs font-bold text-emerald-600 uppercase tracking-wider">
                  Administrative Approval
                </span>
                <h3 className="text-xl font-black text-slate-900 mt-1">
                  Approve Cohort Launch
                </h3>
                <p className="text-xs text-slate-500">
                  {selectedRequest.college_name} • {selectedRequest.domain_name}
                </p>
              </div>
              <button
                onClick={() => setApproveModalOpen(false)}
                className="w-8 h-8 rounded-full bg-slate-100 text-slate-500 font-bold flex items-center justify-center hover:bg-slate-200 transition"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            <form onSubmit={handleConfirmApprove} className="space-y-4">
              <div>
                <label className="block text-xs font-bold uppercase tracking-wider text-slate-700 mb-1.5">
                  Approved Start Date &amp; Time
                </label>
                <input
                  type="datetime-local"
                  required
                  value={adjustedStartDate}
                  onChange={(e) => setAdjustedStartDate(e.target.value)}
                  className="w-full px-3.5 py-2.5 text-xs border border-slate-200 rounded-xl focus:ring-2 focus:ring-indigo-500 outline-none"
                />
                <p className="text-[11px] text-slate-400 mt-1">
                  Initial proposed date was {new Date(selectedRequest.proposed_start_date).toLocaleDateString()}.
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
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/40 backdrop-blur-xs">
          <div className="bg-white w-full max-w-lg rounded-3xl p-6 sm:p-8 shadow-2xl border border-slate-200 space-y-6 animate-in fade-in">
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
                className="w-8 h-8 rounded-full bg-slate-100 text-slate-500 font-bold flex items-center justify-center hover:bg-slate-200 transition"
              >
                <X className="w-4 h-4" />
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
