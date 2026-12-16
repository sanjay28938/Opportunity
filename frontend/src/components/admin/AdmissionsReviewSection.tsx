"use client";

import { useCallback, useEffect, useState } from "react";
import { admissionApi } from "@/lib/api";
import { College, StudentApplicationItem } from "@/types";
import AlertBanner from "@/components/ui/AlertBanner";
import Button from "@/components/ui/Button";
import {
  ArrowLeftRight,
  Building2,
  CheckCircle2,
  Clock,
  RefreshCw,
  Search,
  ShieldAlert,
  UserCheck,
  X,
  XCircle,
} from "lucide-react";

export default function AdmissionsReviewSection({
  colleges,
  onAdmissionUpdated,
}: {
  colleges: College[];
  onAdmissionUpdated?: () => void;
}) {
  const [applications, setApplications] = useState<StudentApplicationItem[]>([]);
  const [counts, setCounts] = useState({
    pending_count: 0,
    approved_count: 0,
    rejected_count: 0,
    suspended_count: 0,
  });
  const [statusFilter, setStatusFilter] = useState<string>("PENDING_APPROVAL");
  const [searchInput, setSearchInput] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [successMsg, setSuccessMsg] = useState<string | null>(null);
  const [processingId, setProcessingId] = useState<number | null>(null);

  // Reason modal for reject / suspend
  const [reasonModal, setReasonModal] = useState<{
    mode: "reject" | "suspend";
    app: StudentApplicationItem;
  } | null>(null);
  const [reasonText, setReasonText] = useState("");

  // College transfer modal for approved students
  const [transferModal, setTransferModal] = useState<StudentApplicationItem | null>(null);
  const [transferCollegeId, setTransferCollegeId] = useState<string>("");
  const [transferReason, setTransferReason] = useState("");

  const loadApplications = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);
      const res = await admissionApi.listApplications({
        status: statusFilter,
        search: searchInput.trim() || undefined,
        page: 1,
        page_size: 50,
      });
      setApplications(res.items);
      setCounts({
        pending_count: res.pending_count,
        approved_count: res.approved_count,
        rejected_count: res.rejected_count,
        suspended_count: res.suspended_count,
      });
    } catch (err: any) {
      setError(err?.message || "Failed to load student admission applications.");
    } finally {
      setLoading(false);
    }
  }, [statusFilter, searchInput]);

  useEffect(() => {
    loadApplications();
  }, [loadApplications]);

  const handleApprove = async (app: StudentApplicationItem) => {
    try {
      setProcessingId(app.id);
      setError(null);
      setSuccessMsg(null);
      const updated = await admissionApi.approveApplication(app.id);
      setSuccessMsg(
        `Approved ${updated.full_name} and assigned verified institution ${updated.assigned_college_name || "college"}.`
      );
      await loadApplications();
      onAdmissionUpdated?.();
    } catch (err: any) {
      setError(err?.message || "Could not approve application. Campus code must map to an active college.");
    } finally {
      setProcessingId(null);
    }
  };

  const handleReactivate = async (app: StudentApplicationItem) => {
    try {
      setProcessingId(app.id);
      setError(null);
      setSuccessMsg(null);
      const updated = await admissionApi.reactivateApplication(app.id);
      setSuccessMsg(`Restored admission approval for ${updated.full_name}.`);
      await loadApplications();
      onAdmissionUpdated?.();
    } catch (err: any) {
      setError(err?.message || "Failed to reactivate student application.");
    } finally {
      setProcessingId(null);
    }
  };

  const handleConfirmReasonAction = async () => {
    if (!reasonModal) return;
    try {
      setProcessingId(reasonModal.app.id);
      setError(null);
      setSuccessMsg(null);
      if (reasonModal.mode === "reject") {
        await admissionApi.rejectApplication(reasonModal.app.id, reasonText.trim() || undefined);
        setSuccessMsg(`Declined admission application for ${reasonModal.app.full_name}.`);
      } else {
        await admissionApi.suspendApplication(reasonModal.app.id, reasonText.trim() || undefined);
        setSuccessMsg(`Suspended student access for ${reasonModal.app.full_name}.`);
      }
      setReasonModal(null);
      setReasonText("");
      await loadApplications();
      onAdmissionUpdated?.();
    } catch (err: any) {
      setError(err?.message || "Action failed.");
    } finally {
      setProcessingId(null);
    }
  };

  const handleConfirmTransfer = async () => {
    if (!transferModal) return;
    const cid = Number(transferCollegeId);
    if (!cid || !transferReason.trim()) {
      setError("Select a target college and provide a transfer reason.");
      return;
    }
    try {
      setProcessingId(transferModal.id);
      setError(null);
      setSuccessMsg(null);
      const res = await admissionApi.transferStudentCollege(transferModal.user_id, {
        target_college_id: cid,
        reason: transferReason.trim(),
      });
      setSuccessMsg(res.message);
      setTransferModal(null);
      setTransferCollegeId("");
      setTransferReason("");
      await loadApplications();
      onAdmissionUpdated?.();
    } catch (err: any) {
      setError(err?.message || "Failed to transfer student college.");
    } finally {
      setProcessingId(null);
    }
  };

  const statusPill = (status: string) => {
    switch (status) {
      case "APPROVED":
        return "bg-emerald-50 text-emerald-700 border-emerald-200";
      case "REJECTED":
        return "bg-rose-50 text-rose-700 border-rose-200";
      case "SUSPENDED":
        return "bg-rose-50 text-rose-800 border-rose-300";
      default:
        return "bg-amber-50 text-amber-800 border-amber-200";
    }
  };

  return (
    <div className="bg-white rounded-3xl border border-slate-200/80 shadow-xs p-6 space-y-5">
      <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4 pb-4 border-b border-slate-100">
        <div>
          <div className="flex items-center gap-2 mb-1">
            <UserCheck className="w-4 h-4 text-indigo-600" />
            <span className="text-xs font-mono font-bold uppercase tracking-wider text-indigo-600">
              Admission Governance
            </span>
          </div>
          <h2 className="text-lg font-bold text-slate-900">
            Student Admissions &amp; Verified College Transfers
          </h2>
          <p className="text-xs text-slate-500 mt-0.5">
            Verify student registration numbers and campus codes before granting access to onboarding, diagnostics, and college domains.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2 text-xs font-semibold">
          {[
            { key: "PENDING_APPROVAL", label: `Pending (${counts.pending_count})` },
            { key: "APPROVED", label: `Approved (${counts.approved_count})` },
            { key: "REJECTED", label: `Rejected (${counts.rejected_count})` },
            { key: "SUSPENDED", label: `Suspended (${counts.suspended_count})` },
            { key: "ALL", label: "All" },
          ].map((tab) => (
            <button
              key={tab.key}
              type="button"
              onClick={() => setStatusFilter(tab.key)}
              className={`px-3 py-1.5 rounded-xl border transition focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 ${
                statusFilter === tab.key
                  ? "bg-indigo-600 text-white border-indigo-600 shadow-2xs"
                  : "bg-slate-50 text-slate-600 border-slate-200 hover:bg-slate-100"
              }`}
            >
              {tab.label}
            </button>
          ))}
        </div>
      </div>

      {error && (
        <AlertBanner variant="error" onDismiss={() => setError(null)}>
          {error}
        </AlertBanner>
      )}

      {successMsg && (
        <AlertBanner variant="success" onDismiss={() => setSuccessMsg(null)}>
          {successMsg}
        </AlertBanner>
      )}

      {/* Search bar */}
      <form
        onSubmit={(e) => {
          e.preventDefault();
          loadApplications();
        }}
        className="flex flex-col sm:flex-row gap-3"
      >
        <div className="relative flex-1">
          <Search className="w-4 h-4 text-slate-400 absolute left-3.5 top-1/2 -translate-y-1/2" />
          <input
            type="text"
            value={searchInput}
            onChange={(e) => setSearchInput(e.target.value)}
            placeholder="Search by student name, email, university reg no., or campus code..."
            className="w-full pl-10 pr-4 py-2 rounded-xl border border-slate-200 bg-slate-50 text-sm text-slate-900 focus:bg-white focus:outline-none focus:ring-2 focus:ring-indigo-500/30"
          />
        </div>
        <Button type="submit" variant="secondary" size="md" leftIcon={<RefreshCw className="w-4 h-4" />}>
          Refresh List
        </Button>
      </form>

      {loading ? (
        <div className="py-10 text-center text-sm text-slate-500">
          Loading student admission queue...
        </div>
      ) : applications.length === 0 ? (
        <div className="py-10 px-4 rounded-2xl bg-slate-50 border border-slate-200/80 text-center">
          <Clock className="w-8 h-8 text-slate-400 mx-auto mb-2" />
          <p className="text-sm font-semibold text-slate-700">No applications in this filter.</p>
          <p className="text-xs text-slate-500 mt-0.5">
            New student registrations appear here automatically for campus-code verification.
          </p>
        </div>
      ) : (
        <div className="overflow-x-auto border border-slate-200/80 rounded-2xl">
          <table className="w-full text-left text-xs sm:text-sm">
            <thead className="bg-slate-50 text-slate-500 text-xs uppercase font-semibold border-b border-slate-200">
              <tr>
                <th className="py-3 px-4">Applicant &amp; Reg. No.</th>
                <th className="py-3 px-4">Submitted Campus Code</th>
                <th className="py-3 px-4">Backend College Mapping</th>
                <th className="py-3 px-4">Status</th>
                <th className="py-3 px-4 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {applications.map((app) => {
                const canApprove =
                  app.status === "PENDING_APPROVAL" && app.campus_code_status === "matched_active";
                const isBusy = processingId === app.id;

                return (
                  <tr key={app.id} className="hover:bg-slate-50/70 transition">
                    <td className="py-3.5 px-4">
                      <div className="font-bold text-slate-900">{app.full_name}</div>
                      <div className="text-xs text-slate-500">{app.email}</div>
                      <div className="text-[11px] font-mono text-slate-700 mt-0.5">
                        Reg: {app.university_registration_number}
                      </div>
                    </td>

                    <td className="py-3.5 px-4">
                      <span className="font-mono font-bold text-indigo-700 bg-indigo-50 px-2 py-0.5 rounded border border-indigo-100">
                        {app.submitted_college_code}
                      </span>
                      <div className="text-[11px] text-slate-500 mt-1 max-w-xs">
                        {app.validation_message}
                      </div>
                    </td>

                    <td className="py-3.5 px-4">
                      {app.assigned_college_name ? (
                        <div className="flex items-center gap-1.5 font-semibold text-emerald-800">
                          <Building2 className="w-3.5 h-3.5 text-emerald-600 shrink-0" />
                          <span>{app.assigned_college_name}</span>
                        </div>
                      ) : app.matched_college_name ? (
                        <div className="text-xs text-slate-700 font-medium">
                          Matches: {app.matched_college_name}
                        </div>
                      ) : (
                        <span className="text-xs text-rose-700 font-semibold">
                          Unmapped / Invalid Code
                        </span>
                      )}
                      {app.decision_reason && (
                        <div className="text-[11px] text-slate-500 mt-0.5">
                          Note: {app.decision_reason}
                        </div>
                      )}
                    </td>

                    <td className="py-3.5 px-4">
                      <span
                        className={`inline-block px-2.5 py-0.5 rounded-full text-[11px] font-mono font-bold border ${statusPill(
                          app.status
                        )}`}
                      >
                        {app.status}
                      </span>
                    </td>

                    <td className="py-3.5 px-4 text-right">
                      <div className="flex flex-wrap justify-end gap-1.5">
                        {app.status === "PENDING_APPROVAL" && (
                          <>
                            <Button
                              size="sm"
                              variant="primary"
                              disabled={!canApprove || isBusy}
                              isLoading={isBusy}
                              title={
                                canApprove
                                  ? "Approve application and assign college"
                                  : app.validation_message
                              }
                              onClick={() => handleApprove(app)}
                              leftIcon={<CheckCircle2 className="w-3.5 h-3.5" />}
                            >
                              Approve
                            </Button>
                            <Button
                              size="sm"
                              variant="danger"
                              disabled={isBusy}
                              onClick={() => {
                                setReasonModal({ mode: "reject", app });
                                setReasonText("");
                              }}
                              leftIcon={<XCircle className="w-3.5 h-3.5" />}
                            >
                              Reject
                            </Button>
                          </>
                        )}

                        {app.status === "APPROVED" && (
                          <>
                            <Button
                              size="sm"
                              variant="secondary"
                              disabled={isBusy}
                              onClick={() => {
                                setTransferModal(app);
                                setTransferCollegeId("");
                                setTransferReason("");
                              }}
                              leftIcon={<ArrowLeftRight className="w-3.5 h-3.5" />}
                            >
                              Transfer College
                            </Button>
                            <Button
                              size="sm"
                              variant="danger"
                              disabled={isBusy}
                              onClick={() => {
                                setReasonModal({ mode: "suspend", app });
                                setReasonText("");
                              }}
                              leftIcon={<ShieldAlert className="w-3.5 h-3.5" />}
                            >
                              Suspend
                            </Button>
                          </>
                        )}

                        {(app.status === "REJECTED" || app.status === "SUSPENDED") && (
                          <Button
                            size="sm"
                            variant="secondary"
                            disabled={app.campus_code_status !== "matched_active" || isBusy}
                            onClick={() => handleReactivate(app)}
                            leftIcon={<CheckCircle2 className="w-3.5 h-3.5" />}
                          >
                            Re-Approve
                          </Button>
                        )}
                      </div>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}

      {/* Reject / Suspend Modal */}
      {reasonModal && (
        <div className="fixed inset-0 z-50 bg-slate-900/40 backdrop-blur-xs flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl max-w-md w-full p-6 border border-slate-200 shadow-xl space-y-4">
            <div className="flex items-center justify-between">
              <h3 className="text-base font-bold text-slate-900">
                {reasonModal.mode === "reject" ? "Decline Application" : "Suspend Student Approval"}
              </h3>
              <button
                type="button"
                onClick={() => setReasonModal(null)}
                className="p-1 rounded-lg text-slate-400 hover:text-slate-700 hover:bg-slate-100"
              >
                <X className="w-4 h-4" />
              </button>
            </div>
            <p className="text-xs text-slate-600">
              Applicant: <span className="font-bold text-slate-900">{reasonModal.app.full_name}</span> (
              {reasonModal.app.university_registration_number})
            </p>
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">
                Optional Reason (recorded in audit log &amp; status screen)
              </label>
              <textarea
                rows={3}
                value={reasonText}
                onChange={(e) => setReasonText(e.target.value)}
                placeholder="Provide context for the student and institutional audit trail..."
                className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-sm text-slate-900 focus:bg-white focus:outline-none focus:ring-2 focus:ring-indigo-500/30"
              />
            </div>
            <div className="flex justify-end gap-2 pt-2">
              <Button variant="secondary" size="sm" onClick={() => setReasonModal(null)}>
                Cancel
              </Button>
              <Button
                variant="danger"
                size="sm"
                isLoading={processingId === reasonModal.app.id}
                onClick={handleConfirmReasonAction}
              >
                {reasonModal.mode === "reject" ? "Confirm Rejection" : "Confirm Suspension"}
              </Button>
            </div>
          </div>
        </div>
      )}

      {/* Transfer College Modal */}
      {transferModal && (
        <div className="fixed inset-0 z-50 bg-slate-900/40 backdrop-blur-xs flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl max-w-md w-full p-6 border border-slate-200 shadow-xl space-y-4">
            <div className="flex items-center justify-between">
              <h3 className="text-base font-bold text-slate-900">Transfer Verified College</h3>
              <button
                type="button"
                onClick={() => setTransferModal(null)}
                className="p-1 rounded-lg text-slate-400 hover:text-slate-700 hover:bg-slate-100"
              >
                <X className="w-4 h-4" />
              </button>
            </div>
            <p className="text-xs text-slate-600">
              Student: <span className="font-bold text-slate-900">{transferModal.full_name}</span>
              <br />
              Current College:{" "}
              <span className="font-semibold text-slate-800">
                {transferModal.assigned_college_name || "Unassigned"}
              </span>
            </p>
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">
                Destination Active College
              </label>
              <select
                value={transferCollegeId}
                onChange={(e) => setTransferCollegeId(e.target.value)}
                className="w-full rounded-xl border border-slate-200 bg-white px-3 py-2 text-sm text-slate-900 focus:outline-none focus:ring-2 focus:ring-indigo-500/30"
              >
                <option value="">Select destination college...</option>
                {colleges
                  .filter((c) => c.status === "active" && c.id !== transferModal.assigned_college_id)
                  .map((c) => (
                    <option key={c.id} value={c.id}>
                      {c.name} ({c.college_code})
                    </option>
                  ))}
              </select>
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">
                Transfer Reason (Required for Audit Log)
              </label>
              <input
                type="text"
                value={transferReason}
                onChange={(e) => setTransferReason(e.target.value)}
                placeholder="e.g. Official inter-campus transfer letter #2026-41"
                className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-sm text-slate-900 focus:bg-white focus:outline-none focus:ring-2 focus:ring-indigo-500/30"
              />
            </div>
            <div className="flex justify-end gap-2 pt-2">
              <Button variant="secondary" size="sm" onClick={() => setTransferModal(null)}>
                Cancel
              </Button>
              <Button
                variant="primary"
                size="sm"
                isLoading={processingId === transferModal.id}
                onClick={handleConfirmTransfer}
              >
                Confirm Transfer
              </Button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
