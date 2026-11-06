"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { cohortApi, adminApi } from "@/lib/api";
import { getUser } from "@/lib/auth";
import {
  CohortGroupingsResponse,
  CohortGroupingItem,
  CohortRequestItem,
  CohortCheckpointItem,
} from "@/types";
import CollegeNav from "@/components/CollegeNav";

export default function CollegeCohortsPage() {
  const router = useRouter();
  const [groupings, setGroupings] = useState<CohortGroupingsResponse | null>(null);
  const [requests, setRequests] = useState<CohortRequestItem[]>([]);
  const [collegeName, setCollegeName] = useState<string>("My College");
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  // Request Program Start Modal state
  const [requestModalOpen, setRequestModalOpen] = useState<boolean>(false);
  const [selectedCohort, setSelectedCohort] = useState<CohortGroupingItem | null>(null);
  const [proposedDate, setProposedDate] = useState<string>("");
  const [requestNote, setRequestNote] = useState<string>("");
  const [submittingRequest, setSubmittingRequest] = useState<boolean>(false);

  // Reschedule Modal state
  const [rescheduleModalOpen, setRescheduleModalOpen] = useState<boolean>(false);
  const [selectedCheckpoint, setSelectedCheckpoint] = useState<CohortCheckpointItem | null>(null);
  const [newSchedDate, setNewSchedDate] = useState<string>("");
  const [rescheduleReason, setRescheduleReason] = useState<string>("");
  const [submittingReschedule, setSubmittingReschedule] = useState<boolean>(false);

  // Success toast
  const [toastMessage, setToastMessage] = useState<string | null>(null);

  useEffect(() => {
    const user = getUser();
    if (!user) {
      router.push("/login");
      return;
    }
    if (user.role !== "college_admin" && user.role !== "head_admin") {
      setError("Access Restricted: This console is reserved for College Administrators.");
      setLoading(false);
      return;
    }
    loadData();
  }, [router]);

  const showToast = (msg: string) => {
    setToastMessage(msg);
    setTimeout(() => setToastMessage(null), 3500);
  };

  const loadData = async () => {
    try {
      setLoading(true);
      setError(null);
      const [colData, groupData, reqData] = await Promise.all([
        adminApi.getMyCollege().catch(() => null),
        cohortApi.getCollegeCohortGroupings(),
        cohortApi.getMyCohortRequests(),
      ]);
      if (colData?.college) {
        setCollegeName(colData.college.name);
      }
      setGroupings(groupData);
      setRequests(reqData);
    } catch (err: any) {
      setError(err.message || "Failed to load cohorts.");
    } finally {
      setLoading(false);
    }
  };

  const handleOpenRequestModal = (cohort: CohortGroupingItem) => {
    setSelectedCohort(cohort);
    // default proposed date to 7 days in future
    const d = new Date();
    d.setDate(d.getDate() + 7);
    setProposedDate(d.toISOString().slice(0, 16));
    setRequestNote("");
    setRequestModalOpen(true);
  };

  const handleSubmitRequest = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedCohort || !proposedDate) return;
    try {
      setSubmittingRequest(true);
      await cohortApi.requestProgramStart({
        domain_id: selectedCohort.domain_id,
        duration_months: selectedCohort.duration_months,
        proposed_start_date: new Date(proposedDate).toISOString(),
        note: requestNote || undefined,
      });
      setRequestModalOpen(false);
      showToast("Program start request submitted successfully! Head Admin notified.");
      await loadData();
    } catch (err: any) {
      alert(err.message || "Failed to submit request.");
    } finally {
      setSubmittingRequest(false);
    }
  };

  const handleOpenRescheduleModal = (cp: CohortCheckpointItem) => {
    setSelectedCheckpoint(cp);
    setNewSchedDate(new Date(cp.scheduled_date).toISOString().slice(0, 16));
    setRescheduleReason("");
    setRescheduleModalOpen(true);
  };

  const handleSubmitReschedule = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedCheckpoint || !newSchedDate || !rescheduleReason.trim()) {
      alert("A mandatory reason of at least 3 characters is required to reschedule.");
      return;
    }
    try {
      setSubmittingReschedule(true);
      await cohortApi.rescheduleCheckpoint(selectedCheckpoint.id, {
        new_scheduled_date: new Date(newSchedDate).toISOString(),
        reason: rescheduleReason.trim(),
      });
      setRescheduleModalOpen(false);
      showToast("Checkpoint rescheduled successfully. Enrolled students notified.");
      await loadData();
    } catch (err: any) {
      alert(err.message || "Failed to reschedule checkpoint.");
    } finally {
      setSubmittingReschedule(false);
    }
  };

  const handleToggleMode = async (cp: CohortCheckpointItem) => {
    const nextMode = cp.mode === "open_window" ? "supervised" : "open_window";
    try {
      await cohortApi.setCheckpointMode(cp.id, nextMode);
      showToast(
        nextMode === "supervised"
          ? "Switched to Supervised Lab Mode. 6-digit session code generated."
          : "Switched to Open Window Mode."
      );
      await loadData();
    } catch (err: any) {
      alert(err.message || "Failed to change checkpoint mode.");
    }
  };

  const handleOpenEarly = async (cp: CohortCheckpointItem) => {
    if (!confirm(`Open Checkpoint #${cp.checkpoint_index} early for immediate student testing?`)) return;
    try {
      await cohortApi.openCheckpointEarly(cp.id);
      showToast(`Checkpoint #${cp.checkpoint_index} opened! Students alerted.`);
      await loadData();
    } catch (err: any) {
      alert(err.message || "Failed to open checkpoint.");
    }
  };

  const copySessionCode = (code: string) => {
    navigator.clipboard.writeText(code);
    showToast("Session code copied to clipboard!");
  };

  // Collect all checkpoints from approved requests
  const allCheckpoints = requests
    .filter((r) => r.status === "approved" || r.status === "active")
    .flatMap((r) =>
      r.checkpoints.map((cp) => ({
        ...cp,
        domain_name: r.domain_name,
        duration_months: r.duration_months,
      }))
    )
    .sort((a, b) => new Date(a.scheduled_date).getTime() - new Date(b.scheduled_date).getTime());

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[60vh]">
        <div className="w-10 h-10 border-4 border-indigo-200 border-t-indigo-600 rounded-full animate-spin" />
      </div>
    );
  }

  return (
    <div className="max-w-7xl mx-auto py-8 px-4 sm:px-6 space-y-8">
      <CollegeNav collegeName={collegeName} />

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
                👥 Cohorts &amp; 20-Day Test Calendar
              </span>
            </div>
            <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight">
              Cohort Management &amp; Test Schedules
            </h1>
            <p className="text-xs text-slate-500 mt-1">
              Group campus students by track, monitor cohort sizes (min. 5 students), request program starts, and manage invigilated lab session codes.
            </p>
          </div>
        </div>
      </div>

      {/* ========================================================
          SECTION 1: COHORT GROUPINGS & START ELIGIBILITY
          ======================================================== */}
      <div className="space-y-4">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-lg font-bold text-slate-900">
              Student Cohort Tracks ({groupings?.items.length || 0})
            </h2>
            <p className="text-xs text-slate-500">
              Configured minimum cohort threshold: <span className="font-bold text-slate-700">5 students</span>. Cohorts with fewer students show waiting status.
            </p>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {groupings?.items.map((cohort, idx) => (
            <div
              key={idx}
              className="bg-white rounded-2xl p-5 border border-slate-200 shadow-2xs space-y-4 flex flex-col justify-between"
            >
              <div>
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <span className="text-[10px] font-bold uppercase tracking-wider px-2 py-0.5 rounded-full bg-slate-100 text-slate-600">
                      {cohort.duration_months} Months Track
                    </span>
                    <h3 className="font-extrabold text-slate-900 text-sm mt-1.5">
                      {cohort.domain_name}
                    </h3>
                  </div>

                  {cohort.active_request_status ? (
                    <span className={`text-[10px] font-bold uppercase px-2 py-0.5 rounded-full border ${
                      cohort.active_request_status === "approved"
                        ? "bg-emerald-50 text-emerald-700 border-emerald-200"
                        : "bg-amber-50 text-amber-700 border-amber-200"
                    }`}>
                      {cohort.active_request_status}
                    </span>
                  ) : cohort.is_eligible ? (
                    <span className="text-[10px] font-bold uppercase px-2 py-0.5 rounded-full bg-emerald-50 text-emerald-700 border border-emerald-200">
                      ✓ Eligible (≥5)
                    </span>
                  ) : (
                    <span className="text-[10px] font-bold uppercase px-2 py-0.5 rounded-full bg-slate-100 text-slate-500 border border-slate-200">
                      Waiting for Students
                    </span>
                  )}
                </div>

                <div className="flex items-baseline gap-2 mt-3">
                  <span className="text-3xl font-black text-slate-900">{cohort.student_count}</span>
                  <span className="text-xs text-slate-400 font-medium">students enrolled</span>
                </div>

                {/* Starting Level Distribution */}
                <div className="mt-3 pt-3 border-t border-slate-100">
                  <span className="text-[10px] font-bold uppercase tracking-wider text-slate-400">
                    Starting-Level Breakdown:
                  </span>
                  <div className="flex items-center gap-2 mt-1.5 text-xs">
                    <span className="px-2 py-0.5 rounded bg-amber-50 text-amber-800 text-[11px] font-bold">
                      🐣 Beginner: {cohort.level_distribution.beginner}
                    </span>
                    <span className="px-2 py-0.5 rounded bg-blue-50 text-blue-800 text-[11px] font-bold">
                      ⚡ Inter: {cohort.level_distribution.intermediate}
                    </span>
                    <span className="px-2 py-0.5 rounded bg-purple-50 text-purple-800 text-[11px] font-bold">
                      🚀 Adv: {cohort.level_distribution.advanced}
                    </span>
                  </div>
                </div>
              </div>

              {/* Action Button */}
              <div className="pt-2">
                {cohort.active_request_status ? (
                  <button
                    disabled
                    className="w-full py-2 rounded-xl bg-slate-100 text-slate-400 font-bold text-xs cursor-not-allowed"
                  >
                    Program {cohort.active_request_status === "approved" ? "Active" : "Under Review"}
                  </button>
                ) : cohort.is_eligible ? (
                  <button
                    onClick={() => handleOpenRequestModal(cohort)}
                    className="w-full py-2 rounded-xl bg-indigo-600 hover:bg-indigo-700 text-white font-bold text-xs transition shadow-2xs"
                  >
                    Request Program Start &rarr;
                  </button>
                ) : (
                  <button
                    disabled
                    className="w-full py-2 rounded-xl bg-slate-100 text-slate-400 font-bold text-xs cursor-not-allowed"
                  >
                    Waiting for More Students ({5 - cohort.student_count} needed)
                  </button>
                )}
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* ========================================================
          SECTION 2: 20-DAY CHECKPOINT TEST CALENDAR
          ======================================================== */}
      <div className="bg-white rounded-3xl shadow-sm border border-slate-200 overflow-hidden">
        <div className="p-6 border-b border-slate-200">
          <h2 className="text-lg font-bold text-slate-900">
            20-Day Milestone Checkpoint Calendar ({allCheckpoints.length})
          </h2>
          <p className="text-xs text-slate-500 mt-0.5">
            Milestones generated automatically every 20 days upon program approval. Reschedule with reason, switch between open window and supervised lab mode, or open early.
          </p>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse text-xs">
            <thead>
              <tr className="bg-slate-50 text-slate-500 font-bold uppercase tracking-wider border-b border-slate-200">
                <th className="py-3.5 px-6">Milestone</th>
                <th className="py-3.5 px-6">Cohort Track</th>
                <th className="py-3.5 px-6">Scheduled Date</th>
                <th className="py-3.5 px-6 text-center">Status</th>
                <th className="py-3.5 px-6 text-center">Evaluation Mode</th>
                <th className="py-3.5 px-6">Supervised Session Code</th>
                <th className="py-3.5 px-6 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {allCheckpoints.length === 0 ? (
                <tr>
                  <td colSpan={7} className="py-12 text-center text-slate-400 italic">
                    No active milestone schedules yet. Request and approve a cohort program to generate the 20-day test calendar.
                  </td>
                </tr>
              ) : (
                allCheckpoints.map((cp) => (
                  <tr key={cp.id} className="hover:bg-slate-50/70 transition-colors">
                    {/* Milestone */}
                    <td className="py-4 px-6">
                      <div className="font-extrabold text-slate-900 flex items-center gap-1.5">
                        <span className="w-6 h-6 rounded-md bg-indigo-50 text-indigo-700 font-bold flex items-center justify-center text-[10px]">
                          CP{cp.checkpoint_index}
                        </span>
                        <span>Checkpoint #{cp.checkpoint_index}</span>
                      </div>
                      <span className="text-[10px] text-slate-400">Day {cp.day_number} Milestone</span>
                    </td>

                    {/* Track */}
                    <td className="py-4 px-6">
                      <div className="font-semibold text-slate-800">{cp.domain_name}</div>
                      <span className="text-[10px] text-slate-400">{cp.duration_months} Months Track</span>
                    </td>

                    {/* Scheduled Date */}
                    <td className="py-4 px-6">
                      <div className="font-mono font-bold text-slate-800">
                        {new Date(cp.scheduled_date).toLocaleDateString()}
                      </div>
                      {cp.reschedule_reason && (
                        <div className="text-[10px] text-amber-600 mt-0.5 truncate max-w-xs" title={cp.reschedule_reason}>
                          Rescheduled: {cp.reschedule_reason}
                        </div>
                      )}
                    </td>

                    {/* Status */}
                    <td className="py-4 px-6 text-center">
                      <span className={`inline-block px-2.5 py-0.5 rounded-full text-[10px] uppercase font-bold border ${
                        cp.status === "open"
                          ? "bg-emerald-50 text-emerald-700 border-emerald-300 animate-pulse"
                          : cp.status === "closed"
                          ? "bg-slate-100 text-slate-600 border-slate-200"
                          : "bg-blue-50 text-blue-700 border-blue-200"
                      }`}>
                        {cp.status}
                      </span>
                    </td>

                    {/* Mode Toggle */}
                    <td className="py-4 px-6 text-center">
                      <button
                        onClick={() => handleToggleMode(cp)}
                        className={`px-2.5 py-1 rounded-lg text-[10px] font-bold uppercase transition border ${
                          cp.mode === "supervised"
                            ? "bg-purple-50 text-purple-700 border-purple-200 hover:bg-purple-100"
                            : "bg-slate-100 text-slate-600 border-slate-200 hover:bg-slate-200"
                        }`}
                        title="Click to toggle between Open Window and Supervised Lab Mode"
                      >
                        {cp.mode === "supervised" ? "🔒 Supervised Lab" : "🌐 Open Window"}
                      </button>
                    </td>

                    {/* Session Code */}
                    <td className="py-4 px-6">
                      {cp.mode === "supervised" && cp.supervised_session_code ? (
                        <div className="flex items-center gap-1.5">
                          <span className="font-mono font-bold text-purple-700 bg-purple-50 px-2 py-0.5 rounded border border-purple-200 text-xs">
                            {cp.supervised_session_code}
                          </span>
                          <button
                            onClick={() => copySessionCode(cp.supervised_session_code!)}
                            className="text-slate-400 hover:text-slate-600 text-xs"
                            title="Copy Code"
                          >
                            📋
                          </button>
                        </div>
                      ) : (
                        <span className="text-slate-400 italic text-[11px]">N/A (Open Window)</span>
                      )}
                    </td>

                    {/* Actions */}
                    <td className="py-4 px-6 text-right space-x-2">
                      <button
                        onClick={() => handleOpenRescheduleModal(cp)}
                        className="px-2.5 py-1 rounded-lg bg-slate-100 hover:bg-slate-200 text-slate-700 font-bold text-[11px] transition"
                      >
                        Reschedule
                      </button>

                      {cp.status === "scheduled" && (
                        <button
                          onClick={() => handleOpenEarly(cp)}
                          className="px-2.5 py-1 rounded-lg bg-emerald-50 hover:bg-emerald-100 text-emerald-700 font-bold text-[11px] border border-emerald-200 transition"
                        >
                          Open Early
                        </button>
                      )}
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* ========================================================
          MODAL: REQUEST PROGRAM START
          ======================================================== */}
      {requestModalOpen && selectedCohort && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/60 backdrop-blur-xs">
          <div className="bg-white w-full max-w-lg rounded-3xl p-6 sm:p-8 shadow-2xl border border-slate-100 space-y-6">
            <div className="flex items-start justify-between pb-3 border-b border-slate-100">
              <div>
                <span className="text-xs font-bold text-indigo-600 uppercase tracking-wider">
                  Cohort Program Launch
                </span>
                <h3 className="text-xl font-black text-slate-900 mt-1">
                  Request Program Start
                </h3>
                <p className="text-xs text-slate-500">
                  {selectedCohort.domain_name} • {selectedCohort.duration_months} Months ({selectedCohort.student_count} Students)
                </p>
              </div>
              <button
                onClick={() => setRequestModalOpen(false)}
                className="w-8 h-8 rounded-full bg-slate-100 text-slate-500 font-bold flex items-center justify-center"
              >
                ✕
              </button>
            </div>

            <form onSubmit={handleSubmitRequest} className="space-y-4">
              <div>
                <label className="block text-xs font-bold uppercase tracking-wider text-slate-700 mb-1.5">
                  Proposed Start Date *
                </label>
                <input
                  type="datetime-local"
                  required
                  value={proposedDate}
                  onChange={(e) => setProposedDate(e.target.value)}
                  className="w-full px-3.5 py-2.5 text-xs border border-slate-200 rounded-xl focus:ring-2 focus:ring-indigo-500 outline-none"
                />
                <p className="text-[11px] text-slate-400 mt-1">
                  Once approved, 20-day milestone checkpoints will automatically be scheduled from this date.
                </p>
              </div>

              <div>
                <label className="block text-xs font-bold uppercase tracking-wider text-slate-700 mb-1.5">
                  Institutional Notes (Optional)
                </label>
                <textarea
                  rows={3}
                  value={requestNote}
                  onChange={(e) => setRequestNote(e.target.value)}
                  placeholder="e.g. Aligned with semester schedule, laboratory sessions confirmed on Fridays."
                  className="w-full px-3.5 py-2.5 text-xs border border-slate-200 rounded-xl focus:ring-2 focus:ring-indigo-500 outline-none"
                />
              </div>

              <div className="pt-2 flex items-center justify-end gap-3">
                <button
                  type="button"
                  onClick={() => setRequestModalOpen(false)}
                  className="px-4 py-2 rounded-xl text-xs font-bold text-slate-600 hover:bg-slate-100"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={submittingRequest}
                  className="px-5 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-700 disabled:opacity-50 text-white text-xs font-bold transition shadow-2xs"
                >
                  {submittingRequest ? "Submitting..." : "Submit to Head Admin"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* ========================================================
          MODAL: RESCHEDULE CHECKPOINT WITH MANDATORY REASON
          ======================================================== */}
      {rescheduleModalOpen && selectedCheckpoint && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/60 backdrop-blur-xs">
          <div className="bg-white w-full max-w-lg rounded-3xl p-6 sm:p-8 shadow-2xl border border-slate-100 space-y-6">
            <div className="flex items-start justify-between pb-3 border-b border-slate-100">
              <div>
                <span className="text-xs font-bold text-amber-600 uppercase tracking-wider">
                  Compliance Schedule Update
                </span>
                <h3 className="text-xl font-black text-slate-900 mt-1">
                  Reschedule Checkpoint #{selectedCheckpoint.checkpoint_index}
                </h3>
                <p className="text-xs text-slate-500">
                  Day {selectedCheckpoint.day_number} Milestone Checkpoint
                </p>
              </div>
              <button
                onClick={() => setRescheduleModalOpen(false)}
                className="w-8 h-8 rounded-full bg-slate-100 text-slate-500 font-bold flex items-center justify-center"
              >
                ✕
              </button>
            </div>

            <form onSubmit={handleSubmitReschedule} className="space-y-4">
              <div>
                <label className="block text-xs font-bold uppercase tracking-wider text-slate-700 mb-1.5">
                  New Scheduled Date &amp; Time *
                </label>
                <input
                  type="datetime-local"
                  required
                  value={newSchedDate}
                  onChange={(e) => setNewSchedDate(e.target.value)}
                  className="w-full px-3.5 py-2.5 text-xs border border-slate-200 rounded-xl focus:ring-2 focus:ring-indigo-500 outline-none"
                />
              </div>

              <div>
                <label className="block text-xs font-bold uppercase tracking-wider text-slate-700 mb-1.5">
                  Mandatory Reason for Postponement / Reschedule *
                </label>
                <textarea
                  rows={3}
                  required
                  minLength={3}
                  value={rescheduleReason}
                  onChange={(e) => setRescheduleReason(e.target.value)}
                  placeholder="e.g. University midterm examination conflict, campus power maintenance, or lab holiday."
                  className="w-full px-3.5 py-2.5 text-xs border border-slate-200 rounded-xl focus:ring-2 focus:ring-indigo-500 outline-none"
                />
                <p className="text-[11px] text-slate-400 mt-1">
                  This reason is permanently logged in the audit trail and broadcast to all enrolled students.
                </p>
              </div>

              <div className="pt-2 flex items-center justify-end gap-3">
                <button
                  type="button"
                  onClick={() => setRescheduleModalOpen(false)}
                  className="px-4 py-2 rounded-xl text-xs font-bold text-slate-600 hover:bg-slate-100"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={submittingReschedule}
                  className="px-5 py-2 rounded-xl bg-amber-600 hover:bg-amber-700 disabled:opacity-50 text-white text-xs font-bold transition shadow-2xs"
                >
                  {submittingReschedule ? "Updating..." : "Confirm Reschedule"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
