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

interface CheckpointWithTrack extends CohortCheckpointItem {
  domain_name?: string | null;
  duration_months?: number;
}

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

  // Request Checkpoint Approval Modal state (NEW)
  const [requestCpModalOpen, setRequestCpModalOpen] = useState<boolean>(false);
  const [selectedCpForApproval, setSelectedCpForApproval] = useState<CheckpointWithTrack | null>(null);
  const [cpRequestNote, setCpRequestNote] = useState<string>("");
  const [submittingCpRequest, setSubmittingCpRequest] = useState<boolean>(false);

  // Schedule Checkpoint Exam Modal state (NEW - Unlocked upon Head Admin Approval)
  const [scheduleCpModalOpen, setScheduleCpModalOpen] = useState<boolean>(false);
  const [selectedCpForSchedule, setSelectedCpForSchedule] = useState<CheckpointWithTrack | null>(null);
  const [schedDate, setSchedDate] = useState<string>("");
  const [schedMode, setSchedMode] = useState<"open_window" | "supervised">("open_window");
  const [schedWindowHours, setSchedWindowHours] = useState<number>(4);
  const [submittingCpSchedule, setSubmittingCpSchedule] = useState<boolean>(false);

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

  // Milestone Approval Request Handlers
  const handleOpenRequestCpModal = (cp: CheckpointWithTrack) => {
    setSelectedCpForApproval(cp);
    setCpRequestNote("");
    setRequestCpModalOpen(true);
  };

  const handleSubmitCpRequest = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedCpForApproval) return;
    try {
      setSubmittingCpRequest(true);
      await cohortApi.requestCheckpointApproval(selectedCpForApproval.id, cpRequestNote || undefined);
      setRequestCpModalOpen(false);
      showToast(`Milestone approval request sent to Head Admin for Checkpoint ${selectedCpForApproval.checkpoint_index}!`);
      await loadData();
    } catch (err: any) {
      alert(err.message || "Failed to submit checkpoint approval request.");
    } finally {
      setSubmittingCpRequest(false);
    }
  };

  // Milestone Scheduling Handlers (Available once approved)
  const handleOpenScheduleCpModal = (cp: CheckpointWithTrack) => {
    setSelectedCpForSchedule(cp);
    if (cp.scheduled_date) {
      setSchedDate(new Date(cp.scheduled_date).toISOString().slice(0, 16));
    } else {
      const now = new Date();
      now.setHours(now.getHours() + 24);
      setSchedDate(now.toISOString().slice(0, 16));
    }
    setSchedMode((cp.mode as "open_window" | "supervised") || "open_window");
    setSchedWindowHours(cp.window_duration_hours || 4);
    setScheduleCpModalOpen(true);
  };

  const handleSubmitCpSchedule = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedCpForSchedule || !schedDate) {
      alert("Please select a valid scheduled date and start time.");
      return;
    }
    try {
      setSubmittingCpSchedule(true);
      await cohortApi.scheduleCheckpoint(selectedCpForSchedule.id, {
        scheduled_date: new Date(schedDate).toISOString(),
        mode: schedMode,
        window_duration_hours: Number(schedWindowHours) || 4,
      });
      setScheduleCpModalOpen(false);
      showToast(
        `Checkpoint #${selectedCpForSchedule.checkpoint_index} scheduled! Questions remain locked for students until start time.`
      );
      await loadData();
    } catch (err: any) {
      alert(err.message || "Failed to schedule checkpoint.");
    } finally {
      setSubmittingCpSchedule(false);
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
  const allCheckpoints: CheckpointWithTrack[] = requests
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
                👥 Cohorts &amp; Milestone Exam Governance
              </span>
            </div>
            <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight">
              Cohort Management &amp; Milestone Schedules
            </h1>
            <p className="text-xs text-slate-500 mt-1">
              Group campus students by track, monitor cohort sizes, request milestone approvals from the Head Admin, and schedule invigilated lab exam dates. Student questions remain securely sealed until scheduled exam sessions begin.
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
                    <span
                      className={`text-[10px] font-bold uppercase px-2.5 py-0.5 rounded-full border ${
                        cohort.active_request_status === "approved"
                          ? "bg-emerald-50 text-emerald-700 border-emerald-200"
                          : cohort.active_request_status === "requested"
                          ? "bg-amber-50 text-amber-700 border-amber-200"
                          : "bg-slate-100 text-slate-600 border-slate-200"
                      }`}
                    >
                      {cohort.active_request_status}
                    </span>
                  ) : null}
                </div>

                <div className="mt-3 flex items-baseline gap-2">
                  <span className="text-2xl font-black text-indigo-700">
                    {cohort.student_count}
                  </span>
                  <span className="text-xs text-slate-500 font-medium">
                    enrolled student{cohort.student_count !== 1 ? "s" : ""}
                  </span>
                </div>

                {/* Level Distribution breakdown */}
                <div className="mt-3 pt-3 border-t border-slate-100 flex items-center justify-between text-[11px] text-slate-600">
                  <span title="Beginner Level">🐣 Beg: {cohort.level_distribution.beginner}</span>
                  <span title="Intermediate Level">⚡ Int: {cohort.level_distribution.intermediate}</span>
                  <span title="Advanced Level">🚀 Adv: {cohort.level_distribution.advanced}</span>
                </div>
              </div>

              <div>
                {cohort.active_request_status === "approved" ? (
                  <div className="w-full py-2 rounded-xl bg-emerald-50 text-emerald-700 font-bold text-xs text-center border border-emerald-200">
                    ✓ Track Approved &amp; Active
                  </div>
                ) : cohort.active_request_status === "requested" ? (
                  <div className="w-full py-2 rounded-xl bg-amber-50 text-amber-700 font-bold text-xs text-center border border-amber-200">
                    ⏳ Approval Pending Review
                  </div>
                ) : cohort.is_eligible ? (
                  <button
                    onClick={() => handleOpenRequestModal(cohort)}
                    className="w-full py-2 rounded-xl bg-indigo-600 hover:bg-indigo-700 text-white font-bold text-xs transition shadow-2xs"
                  >
                    🚀 Request Program Launch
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
          SECTION 2: 20-DAY CHECKPOINT TEST CALENDAR & MILESTONE EXAMS
          ======================================================== */}
      <div className="bg-white rounded-3xl shadow-sm border border-slate-200 overflow-hidden">
        <div className="p-6 border-b border-slate-200">
          <h2 className="text-lg font-bold text-slate-900 flex items-center gap-2">
            <span>🎯</span> Milestone Checkpoint Governance &amp; Test Calendar ({allCheckpoints.length})
          </h2>
          <p className="text-xs text-slate-500 mt-0.5">
            Milestones require Head Admin authorization. Once approved, the College Admin unlocks full scheduling control. Student exam questions are strictly sealed until the scheduled start time.
          </p>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse text-xs">
            <thead>
              <tr className="bg-slate-50 text-slate-500 font-bold uppercase tracking-wider border-b border-slate-200">
                <th className="py-3.5 px-6">Milestone</th>
                <th className="py-3.5 px-6">Cohort Track</th>
                <th className="py-3.5 px-6">Head Admin Approval</th>
                <th className="py-3.5 px-6">Scheduled Exam Window</th>
                <th className="py-3.5 px-6 text-center">Evaluation Mode</th>
                <th className="py-3.5 px-6">Supervised Lab Code</th>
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
                allCheckpoints.map((cp) => {
                  const isApproved = cp.approval_status === "approved";
                  const isRequested = cp.approval_status === "requested";
                  const isRejected = cp.approval_status === "rejected";

                  return (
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

                      {/* Head Admin Approval Status */}
                      <td className="py-4 px-6">
                        {isApproved ? (
                          <div>
                            <span className="inline-block px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-emerald-50 text-emerald-700 border border-emerald-200">
                              ✓ Approved by Head Admin
                            </span>
                            {cp.head_admin_approval_note && (
                              <p className="text-[10px] text-slate-500 mt-0.5 italic max-w-xs truncate" title={cp.head_admin_approval_note}>
                                &ldquo;{cp.head_admin_approval_note}&rdquo;
                              </p>
                            )}
                          </div>
                        ) : isRequested ? (
                          <div>
                            <span className="inline-block px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-amber-50 text-amber-700 border border-amber-200 animate-pulse">
                              ⏳ Awaiting Head Admin Approval
                            </span>
                            <div className="text-[10px] text-slate-400 mt-0.5">
                              Requested {cp.requested_at ? new Date(cp.requested_at).toLocaleDateString() : ""}
                            </div>
                          </div>
                        ) : isRejected ? (
                          <div>
                            <span className="inline-block px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-rose-50 text-rose-700 border border-rose-200">
                              ✕ Rejected
                            </span>
                            {cp.head_admin_approval_note && (
                              <p className="text-[10px] text-rose-600 mt-0.5 italic max-w-xs truncate" title={cp.head_admin_approval_note}>
                                Reason: {cp.head_admin_approval_note}
                              </p>
                            )}
                          </div>
                        ) : (
                          <div>
                            <span className="inline-block px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-slate-100 text-slate-600 border border-slate-200">
                              ⚠️ Not Requested Yet
                            </span>
                            <div className="text-[10px] text-slate-400 mt-0.5">Approval required before scheduling</div>
                          </div>
                        )}
                      </td>

                      {/* Scheduled Date */}
                      <td className="py-4 px-6">
                        <div className="font-mono font-bold text-slate-800">
                          {new Date(cp.scheduled_date).toLocaleDateString(undefined, {
                            month: "short",
                            day: "numeric",
                            year: "numeric",
                            hour: "2-digit",
                            minute: "2-digit",
                          })}
                        </div>
                        {cp.reschedule_reason && (
                          <div className="text-[10px] text-amber-600 mt-0.5 truncate max-w-xs" title={cp.reschedule_reason}>
                            Rescheduled: {cp.reschedule_reason}
                          </div>
                        )}
                        <span className={`inline-block mt-1 px-2 py-0.2 rounded text-[10px] font-bold ${
                          cp.status === "open"
                            ? "bg-emerald-100 text-emerald-800 animate-pulse"
                            : cp.status === "closed"
                            ? "bg-slate-100 text-slate-600"
                            : "bg-blue-50 text-blue-700"
                        }`}>
                          {cp.status.toUpperCase()}
                        </span>
                      </td>

                      {/* Mode Toggle */}
                      <td className="py-4 px-6 text-center">
                        <button
                          disabled={!isApproved}
                          onClick={() => handleToggleMode(cp)}
                          className={`px-2.5 py-1 rounded-lg text-[10px] font-bold uppercase transition border ${
                            !isApproved
                              ? "bg-slate-50 text-slate-400 border-slate-200 cursor-not-allowed opacity-60"
                              : cp.mode === "supervised"
                              ? "bg-purple-50 text-purple-700 border-purple-200 hover:bg-purple-100 cursor-pointer"
                              : "bg-slate-100 text-slate-600 border-slate-200 hover:bg-slate-200 cursor-pointer"
                          }`}
                          title={!isApproved ? "Unlock by getting Head Admin approval" : "Click to toggle between Open Window and Supervised Lab Mode"}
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
                      <td className="py-4 px-6 text-right">
                        {isApproved ? (
                          /* Approved: College Admin has control to schedule */
                          <div className="flex items-center justify-end gap-1.5">
                            <button
                              onClick={() => handleOpenScheduleCpModal(cp)}
                              className="px-2.5 py-1 rounded-lg bg-indigo-600 hover:bg-indigo-700 text-white font-bold text-[11px] transition shadow-2xs flex items-center gap-1"
                              title="Set exact exam date and time window"
                            >
                              <span>📅</span> Schedule Exam
                            </button>

                            <button
                              onClick={() => handleOpenRescheduleModal(cp)}
                              className="px-2 py-1 rounded-lg bg-slate-100 hover:bg-slate-200 text-slate-700 font-bold text-[11px] transition"
                            >
                              Reschedule
                            </button>

                            {cp.status === "scheduled" && (
                              <button
                                onClick={() => handleOpenEarly(cp)}
                                className="px-2 py-1 rounded-lg bg-emerald-50 hover:bg-emerald-100 text-emerald-700 font-bold text-[11px] border border-emerald-200 transition"
                              >
                                Open Early
                              </button>
                            )}
                          </div>
                        ) : isRequested ? (
                          /* Requested: Awaiting Head Admin */
                          <span className="text-[11px] text-amber-600 font-semibold italic">
                            ⏳ Under Head Admin Review
                          </span>
                        ) : (
                          /* Not requested or Rejected: Request button */
                          <button
                            onClick={() => handleOpenRequestCpModal(cp)}
                            className="px-3 py-1.5 rounded-xl bg-indigo-50 hover:bg-indigo-100 text-indigo-700 font-bold text-xs border border-indigo-200 transition flex items-center gap-1.5 ml-auto"
                          >
                            <span>📤</span> {isRejected ? "Re-request Approval" : "Request Milestone Exam"}
                          </button>
                        )}
                      </td>
                    </tr>
                  );
                })
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* ========================================================
          MODAL: REQUEST CHECKPOINT APPROVAL FROM HEAD ADMIN (NEW)
          ======================================================== */}
      {requestCpModalOpen && selectedCpForApproval && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/60 backdrop-blur-xs">
          <div className="bg-white w-full max-w-lg rounded-3xl p-6 sm:p-8 shadow-2xl border border-slate-100 space-y-6">
            <div className="flex items-start justify-between pb-3 border-b border-slate-100">
              <div>
                <span className="text-xs font-bold text-indigo-600 uppercase tracking-wider">
                  Milestone Exam Governance
                </span>
                <h3 className="text-xl font-black text-slate-900 mt-1">
                  Request Milestone Exam Approval
                </h3>
                <p className="text-xs text-slate-500">
                  Checkpoint #{selectedCpForApproval.checkpoint_index} • {selectedCpForApproval.domain_name} (Day {selectedCpForApproval.day_number})
                </p>
              </div>
              <button
                onClick={() => setRequestCpModalOpen(false)}
                className="w-8 h-8 rounded-full bg-slate-100 text-slate-500 font-bold flex items-center justify-center hover:bg-slate-200"
              >
                ✕
              </button>
            </div>

            <div className="bg-indigo-50 border border-indigo-200 rounded-2xl p-4 text-xs text-indigo-900 space-y-1">
              <p className="font-bold">Governance Policy:</p>
              <p className="text-indigo-800">
                • Head Admin must review and approve this milestone assessment request.
              </p>
              <p className="text-indigo-800">
                • Once approved, your College Admin console unlocks scheduling control.
              </p>
              <p className="text-indigo-800">
                • Student questions remain strictly sealed and confidential until your scheduled date and time session.
              </p>
            </div>

            <form onSubmit={handleSubmitCpRequest} className="space-y-4">
              <div>
                <label className="block text-xs font-bold uppercase tracking-wider text-slate-700 mb-1.5">
                  Request Note to Head Admin (Optional)
                </label>
                <textarea
                  rows={3}
                  value={cpRequestNote}
                  onChange={(e) => setCpRequestNote(e.target.value)}
                  placeholder="e.g. Students have completed syllabus week 4; ready for Checkpoint 1 exam in our campus lab."
                  className="w-full px-3.5 py-2.5 text-xs border border-slate-200 rounded-xl focus:ring-2 focus:ring-indigo-500 outline-none"
                />
              </div>

              <div className="pt-2 flex items-center justify-end gap-3">
                <button
                  type="button"
                  onClick={() => setRequestCpModalOpen(false)}
                  className="px-4 py-2 rounded-xl text-xs font-bold text-slate-600 hover:bg-slate-100"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={submittingCpRequest}
                  className="px-5 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-700 disabled:opacity-50 text-white text-xs font-bold transition shadow-2xs"
                >
                  {submittingCpRequest ? "Submitting..." : "Send Request to Head Admin"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* ========================================================
          MODAL: SCHEDULE CHECKPOINT EXAM (NEW - UNLOCKED AFTER APPROVAL)
          ======================================================== */}
      {scheduleCpModalOpen && selectedCpForSchedule && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/60 backdrop-blur-xs">
          <div className="bg-white w-full max-w-lg rounded-3xl p-6 sm:p-8 shadow-2xl border border-slate-100 space-y-6">
            <div className="flex items-start justify-between pb-3 border-b border-slate-100">
              <div>
                <span className="text-xs font-bold text-emerald-600 uppercase tracking-wider">
                  ✓ Head Admin Approved • Schedule Exam
                </span>
                <h3 className="text-xl font-black text-slate-900 mt-1">
                  Schedule Checkpoint #{selectedCpForSchedule.checkpoint_index} Exam
                </h3>
                <p className="text-xs text-slate-500">
                  {selectedCpForSchedule.domain_name} • Day {selectedCpForSchedule.day_number}
                </p>
              </div>
              <button
                onClick={() => setScheduleCpModalOpen(false)}
                className="w-8 h-8 rounded-full bg-slate-100 text-slate-500 font-bold flex items-center justify-center hover:bg-slate-200"
              >
                ✕
              </button>
            </div>

            <div className="bg-slate-50 border border-slate-200 rounded-2xl p-3.5 text-xs text-slate-600 space-y-1">
              <span className="font-bold text-slate-800">🔒 Student Lockout Guarantee:</span>
              <p>
                Students can only view questions and begin the exam when the scheduled date and start time arrives. Before that, an encrypted countdown lock is displayed with zero leaked questions.
              </p>
            </div>

            <form onSubmit={handleSubmitCpSchedule} className="space-y-4">
              <div>
                <label className="block text-xs font-bold uppercase tracking-wider text-slate-700 mb-1.5">
                  Scheduled Exam Date &amp; Start Time *
                </label>
                <input
                  type="datetime-local"
                  required
                  value={schedDate}
                  onChange={(e) => setSchedDate(e.target.value)}
                  className="w-full px-3.5 py-2.5 text-xs border border-slate-200 rounded-xl focus:ring-2 focus:ring-indigo-500 outline-none font-mono"
                />
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-xs font-bold uppercase tracking-wider text-slate-700 mb-1.5">
                    Evaluation Mode
                  </label>
                  <select
                    value={schedMode}
                    onChange={(e) => setSchedMode(e.target.value as "open_window" | "supervised")}
                    className="w-full px-3 py-2 text-xs border border-slate-200 rounded-xl focus:ring-2 focus:ring-indigo-500 outline-none"
                  >
                    <option value="open_window">🌐 Open Window (Remote/Self-paced)</option>
                    <option value="supervised">🔒 Supervised Lab (6-Digit Code)</option>
                  </select>
                </div>

                <div>
                  <label className="block text-xs font-bold uppercase tracking-wider text-slate-700 mb-1.5">
                    Exam Window (Hours)
                  </label>
                  <input
                    type="number"
                    min="1"
                    max="72"
                    value={schedWindowHours}
                    onChange={(e) => setSchedWindowHours(Number(e.target.value))}
                    className="w-full px-3 py-2 text-xs border border-slate-200 rounded-xl focus:ring-2 focus:ring-indigo-500 outline-none font-mono"
                  />
                </div>
              </div>

              <div className="pt-2 flex items-center justify-end gap-3">
                <button
                  type="button"
                  onClick={() => setScheduleCpModalOpen(false)}
                  className="px-4 py-2 rounded-xl text-xs font-bold text-slate-600 hover:bg-slate-100"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={submittingCpSchedule}
                  className="px-5 py-2 rounded-xl bg-emerald-600 hover:bg-emerald-700 disabled:opacity-50 text-white text-xs font-bold transition shadow-2xs"
                >
                  {submittingCpSchedule ? "Scheduling..." : "Confirm & Lock Exam Window"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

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
                className="w-8 h-8 rounded-full bg-slate-100 text-slate-500 font-bold flex items-center justify-center hover:bg-slate-200"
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
                className="w-8 h-8 rounded-full bg-slate-100 text-slate-500 font-bold flex items-center justify-center hover:bg-slate-200"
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
