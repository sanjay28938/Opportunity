"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { recruitmentApi } from "@/lib/api";
import { getUser } from "@/lib/auth";
import { sanitizeExternalUrl } from "@/lib/safeUrl";
import Card from "@/components/ui/Card";
import Button from "@/components/ui/Button";
import AlertBanner from "@/components/ui/AlertBanner";
import {
  Building2,
  CheckCircle2,
  XCircle,
  Clock,
  ShieldCheck,
  ChevronLeft,
  Mail,
  Phone,
  Globe,
  Briefcase,
  Search,
} from "lucide-react";

export default function AdminHRApprovalsPage() {
  const router = useRouter();
  const [requests, setRequests] = useState<any[]>([]);
  const [filter, setFilter] = useState<string>("all");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [successMsg, setSuccessMsg] = useState<string | null>(null);

  // Approval modal state
  const [actionReq, setActionReq] = useState<any>(null);
  const [actionType, setActionType] = useState<"approve" | "reject">("approve");
  const [adminNotes, setAdminNotes] = useState("");
  const [processing, setProcessing] = useState(false);

  const loadRequests = async (statusFilter?: string) => {
    try {
      setLoading(true);
      const res = await recruitmentApi.getHRRequests(statusFilter === "all" ? undefined : statusFilter);
      setRequests(res);
    } catch (err: any) {
      setError(err.message || "Failed to load HR access requests.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    const user = getUser();
    if (!user || user.role !== "head_admin") {
      router.push("/dashboard");
      return;
    }
    loadRequests();
  }, [router]);

  const handleFilterChange = (newFilter: string) => {
    setFilter(newFilter);
    loadRequests(newFilter);
  };

  const handleOpenAction = (req: any, type: "approve" | "reject") => {
    setActionReq(req);
    setActionType(type);
    setAdminNotes(type === "approve" ? "Verified official employer identity." : "Could not verify company domain.");
  };

  const handleConfirmAction = async () => {
    if (!actionReq) return;
    try {
      setProcessing(true);
      setError(null);
      if (actionType === "approve") {
        await recruitmentApi.approveHRRequest(actionReq.id, adminNotes);
        setSuccessMsg(`Approved HR access for ${actionReq.company_name}. User promoted to Recruiter role.`);
      } else {
        await recruitmentApi.rejectHRRequest(actionReq.id, adminNotes);
        setSuccessMsg(`Rejected HR access request for ${actionReq.company_name}.`);
      }
      setActionReq(null);
      loadRequests(filter);
    } catch (err: any) {
      setError(err.message || "Action failed.");
    } finally {
      setProcessing(false);
    }
  };

  return (
    <div className="max-w-6xl mx-auto my-8 px-4 space-y-6">
      <Link
        href="/admin"
        className="inline-flex items-center gap-1.5 text-xs font-bold text-slate-500 hover:text-indigo-600 transition-colors"
      >
        <ChevronLeft className="w-4 h-4" />
        <span>Back to Admin Panel</span>
      </Link>

      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-slate-200">
        <div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight">
            Corporate HR &amp; Recruiter Approvals
          </h1>
          <p className="text-sm text-slate-500 mt-1">
            Review corporate employer credentials and grant access to student talent discovery.
          </p>
        </div>

        {/* Filter Pills */}
        <div className="flex items-center bg-slate-100 p-1 rounded-xl text-xs font-semibold">
          {["all", "pending", "approved", "rejected"].map((st) => (
            <button
              key={st}
              onClick={() => handleFilterChange(st)}
              className={`px-3 py-1.5 rounded-lg capitalize transition-all ${
                filter === st
                  ? "bg-white text-indigo-600 shadow-2xs font-bold"
                  : "text-slate-600 hover:text-slate-900"
              }`}
            >
              {st}
            </button>
          ))}
        </div>
      </div>

      {error && <AlertBanner variant="error" onDismiss={() => setError(null)}>{error}</AlertBanner>}
      {successMsg && <AlertBanner variant="success" onDismiss={() => setSuccessMsg(null)}>{successMsg}</AlertBanner>}

      {loading ? (
        <div className="space-y-4">
          {[1, 2, 3].map((i) => (
            <div key={i} className="h-28 bg-slate-100 rounded-xl animate-pulse"></div>
          ))}
        </div>
      ) : requests.length === 0 ? (
        <Card className="text-center py-12 border-dashed border-2 border-slate-200">
          <Building2 className="w-10 h-10 text-slate-300 mx-auto mb-2" />
          <p className="text-sm font-bold text-slate-800">No HR access requests matching filter.</p>
        </Card>
      ) : (
        <div className="space-y-4">
          {requests.map((req) => (
            <Card key={req.id} className="border-slate-200 hover:border-slate-300 transition-all p-5">
              <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
                <div className="space-y-1.5">
                  <div className="flex items-center gap-2">
                    <span className="font-extrabold text-base text-slate-900">{req.company_name}</span>
                    {req.status === "approved" ? (
                      <span className="px-2 py-0.5 rounded-full text-[11px] font-bold bg-emerald-50 text-emerald-700 border border-emerald-200 flex items-center gap-1">
                        <CheckCircle2 className="w-3 h-3" />
                        <span>Approved</span>
                      </span>
                    ) : req.status === "rejected" ? (
                      <span className="px-2 py-0.5 rounded-full text-[11px] font-bold bg-rose-50 text-rose-700 border border-rose-200 flex items-center gap-1">
                        <XCircle className="w-3 h-3" />
                        <span>Rejected</span>
                      </span>
                    ) : (
                      <span className="px-2 py-0.5 rounded-full text-[11px] font-bold bg-amber-50 text-amber-700 border border-amber-200 flex items-center gap-1">
                        <Clock className="w-3 h-3" />
                        <span>Pending Review</span>
                      </span>
                    )}
                  </div>

                  <p className="text-xs text-slate-600">
                    Recruiter: <strong className="text-slate-900">{req.hr_name}</strong> • Official Email:{" "}
                    <strong className="text-slate-900">{req.official_email}</strong>
                  </p>

                  <div className="flex flex-wrap items-center gap-3 text-xs text-slate-500 pt-1">
                    {req.company_website && (() => {
                      const safeWebsite = sanitizeExternalUrl(req.company_website);
                      return safeWebsite ? (
                        <a
                          href={safeWebsite}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="text-indigo-600 hover:underline flex items-center gap-1"
                        >
                          <Globe className="w-3 h-3" />
                          <span>{req.company_website}</span>
                        </a>
                      ) : (
                        <span className="text-slate-500 flex items-center gap-1">
                          <Globe className="w-3 h-3" />
                          <span>{req.company_website} (invalid link blocked)</span>
                        </span>
                      );
                    })()}
                    {req.contact_phone && (
                      <span className="flex items-center gap-1">
                        <Phone className="w-3 h-3" />
                        <span>{req.contact_phone}</span>
                      </span>
                    )}
                    {req.industry && (
                      <span className="flex items-center gap-1">
                        <Briefcase className="w-3 h-3" />
                        <span>{req.industry}</span>
                      </span>
                    )}
                    <span className="text-slate-400">
                      Submitted: {new Date(req.created_at).toLocaleDateString()}
                    </span>
                  </div>

                  {req.admin_notes && (
                    <p className="text-[11px] italic text-slate-500 pt-1">
                      Admin Notes: {req.admin_notes}
                    </p>
                  )}
                </div>

                {req.status === "pending" && (
                  <div className="flex items-center gap-2 shrink-0">
                    <Button
                      variant="primary"
                      size="sm"
                      onClick={() => handleOpenAction(req, "approve")}
                      className="bg-emerald-600 hover:bg-emerald-700 text-white"
                    >
                      Approve Access
                    </Button>
                    <Button
                      variant="outline"
                      size="sm"
                      onClick={() => handleOpenAction(req, "reject")}
                      className="text-rose-600 border-rose-200 hover:bg-rose-50"
                    >
                      Reject
                    </Button>
                  </div>
                )}
              </div>
            </Card>
          ))}
        </div>
      )}

      {/* CONFIRMATION MODAL */}
      {actionReq && (
        <div className="fixed inset-0 z-50 bg-black/40 flex items-center justify-center p-4">
          <Card className="max-w-md w-full space-y-4" padding="lg">
            <h2 className="text-lg font-bold text-slate-900">
              {actionType === "approve" ? "Approve Corporate Recruiter" : "Reject Access Request"}
            </h2>
            <p className="text-xs text-slate-600">
              {actionType === "approve"
                ? `Granting access to ${actionReq.hr_name} (${actionReq.company_name}) will activate their recruiter dashboard and authorize them to view matching students.`
                : `Rejecting this request will prevent ${actionReq.hr_name} from posting recruitment requests.`}
            </p>

            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">
                Admin Notes (visible in log &amp; user notice)
              </label>
              <textarea
                rows={2}
                value={adminNotes}
                onChange={(e) => setAdminNotes(e.target.value)}
                className="w-full text-xs rounded-xl border border-slate-300 p-2.5 text-slate-800"
              />
            </div>

            <div className="flex justify-end gap-2 pt-2">
              <Button variant="ghost" size="sm" onClick={() => setActionReq(null)}>
                Cancel
              </Button>
              <Button
                variant="primary"
                size="sm"
                isLoading={processing}
                onClick={handleConfirmAction}
                className={actionType === "reject" ? "bg-rose-600 hover:bg-rose-700 text-white" : ""}
              >
                {actionType === "approve" ? "Confirm Approval" : "Confirm Rejection"}
              </Button>
            </div>
          </Card>
        </div>
      )}
    </div>
  );
}
