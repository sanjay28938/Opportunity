"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { recruitmentApi } from "@/lib/api";
import { getUser } from "@/lib/auth";
import AdminNav from "@/components/AdminNav";
import Card from "@/components/ui/Card";
import Button from "@/components/ui/Button";
import AlertBanner from "@/components/ui/AlertBanner";
import {
  ShieldCheck,
  CheckCircle2,
  XCircle,
  Clock,
  GraduationCap,
  Briefcase,
  ChevronLeft,
  Users,
  Award,
  Trash2,
  AlertTriangle,
  Globe,
} from "lucide-react";

export default function AdminShortlistsPage() {
  const router = useRouter();
  const [shortlists, setShortlists] = useState<any[]>([]);
  const [filter, setFilter] = useState<string>("all");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [successMsg, setSuccessMsg] = useState<string | null>(null);

  // Review state
  const [userRole, setUserRole] = useState<string | null>(null);
  const [adminNotesMap, setAdminNotesMap] = useState<Record<number, string>>({});
  const [actionLoading, setActionLoading] = useState<number | null>(null);

  const loadShortlists = async (filterVal?: string) => {
    try {
      setLoading(true);
      const res = await recruitmentApi.getAdminShortlists(filterVal === "all" ? undefined : filterVal);
      setShortlists(res);
    } catch (err: any) {
      setError(err.message || "Failed to load candidate shortlists.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    const user = getUser();
    if (!user || (user.role !== "head_admin" && user.role !== "college_admin")) {
      router.push("/dashboard");
      return;
    }
    setUserRole(user.role);
    loadShortlists();
  }, [router]);

  const handleFilterChange = (newFilter: string) => {
    setFilter(newFilter);
    loadShortlists(newFilter);
  };

  const handleReviewShortlist = async (shortlistId: number, action: "approve" | "reject") => {
    try {
      setActionLoading(shortlistId);
      setError(null);
      const notes = adminNotesMap[shortlistId] || undefined;
      await recruitmentApi.reviewAdminShortlist(shortlistId, action, notes);
      setSuccessMsg(
        action === "approve"
          ? "Shortlist approved! Notifications dispatched to HR and shortlisted students."
          : "Shortlist marked as rejected."
      );
      loadShortlists(filter);
    } catch (err: any) {
      setError(err.message || "Failed to update shortlist status.");
    } finally {
      setActionLoading(null);
    }
  };

  const handleRemoveCandidate = async (shortlistId: number, studentId: number) => {
    try {
      await recruitmentApi.adminModifyCandidate(shortlistId, studentId, "remove");
      setSuccessMsg("Removed candidate from proposed shortlist.");
      loadShortlists(filter);
    } catch (err: any) {
      setError(err.message || "Failed to remove candidate.");
    }
  };

  return (
    <div className="space-y-6 min-w-0">
      {userRole === "head_admin" ? (
        <AdminNav />
      ) : (
        <Link
          href="/college/dashboard"
          className="inline-flex items-center gap-1.5 text-xs font-bold text-slate-500 hover:text-indigo-600 transition-colors"
        >
          <ChevronLeft className="w-4 h-4" />
          <span>Back to Campus Roster</span>
        </Link>
      )}

      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-slate-200">
        <div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight">
            Campus Placement Shortlists Review
          </h1>
          <p className="text-sm text-slate-500 mt-1">
            Review proposed candidate shortlists submitted by recruiters before releasing to candidates.
          </p>
        </div>

        {/* Filter Pills */}
        <div className="flex items-center bg-slate-100 p-1 rounded-xl text-xs font-semibold">
          {[
            { id: "all", label: "All" },
            { id: "pending_admin_approval", label: "Pending Review" },
            { id: "approved", label: "Approved" },
            { id: "rejected", label: "Rejected" },
          ].map((st) => (
            <button
              key={st.id}
              onClick={() => handleFilterChange(st.id)}
              className={`px-3 py-1.5 rounded-lg transition-all ${
                filter === st.id
                  ? "bg-white text-indigo-600 shadow-2xs font-bold"
                  : "text-slate-600 hover:text-slate-900"
              }`}
            >
              {st.label}
            </button>
          ))}
        </div>
      </div>

      {error && <AlertBanner variant="error" onDismiss={() => setError(null)}>{error}</AlertBanner>}
      {successMsg && <AlertBanner variant="success" onDismiss={() => setSuccessMsg(null)}>{successMsg}</AlertBanner>}

      {loading ? (
        <div className="space-y-4">
          {[1, 2].map((i) => (
            <div key={i} className="h-44 bg-slate-100 rounded-2xl animate-pulse"></div>
          ))}
        </div>
      ) : shortlists.length === 0 ? (
        <Card className="text-center py-12 border-dashed border-2 border-slate-200">
          <Users className="w-10 h-10 text-slate-300 mx-auto mb-2" />
          <p className="text-sm font-bold text-slate-800">No candidate shortlists matching filter.</p>
        </Card>
      ) : (
        <div className="space-y-6">
          {shortlists.map((sl) => (
            <Card key={sl.id} className="border-slate-200 space-y-4 p-5" padding="none">
              {/* Header */}
              <div className="flex flex-col md:flex-row md:items-center justify-between gap-3 pb-3 border-b border-slate-100">
                <div>
                  <div className="flex items-center gap-2 mb-1">
                    <span className="font-extrabold text-lg text-slate-900">{sl.job_title}</span>
                    <span className="text-xs text-slate-400">•</span>
                    <span className="text-xs font-bold text-slate-700">{sl.company_name}</span>

                    {sl.college_scope === "specific" ? (
                      <span className="px-2.5 py-0.5 rounded-full text-xs font-bold bg-amber-50 text-amber-800 border border-amber-200 flex items-center gap-1">
                        <GraduationCap className="w-3.5 h-3.5" />
                        <span>Campus Drive: {sl.target_college_name || "Specific Campus"}</span>
                      </span>
                    ) : (
                      <span className="px-2.5 py-0.5 rounded-full text-xs font-bold bg-emerald-50 text-emerald-800 border border-emerald-200 inline-flex items-center gap-1">
                        <Globe className="w-3.5 h-3.5" />
                        <span>All Partner Institutions</span>
                      </span>
                    )}
                  </div>
                  <p className="text-xs text-slate-500">
                    Submitted by Recruiter: <strong className="text-slate-800">{sl.submitted_by_hr_name}</strong> •{" "}
                    Date: {new Date(sl.submitted_at).toLocaleDateString()}
                  </p>
                </div>

                <div>
                  {sl.status === "approved" ? (
                    <span className="px-3 py-1 rounded-full text-xs font-bold bg-emerald-50 text-emerald-700 border border-emerald-200 flex items-center gap-1">
                      <CheckCircle2 className="w-4 h-4" />
                      <span>Approved by Admin</span>
                    </span>
                  ) : sl.status === "rejected" ? (
                    <span className="px-3 py-1 rounded-full text-xs font-bold bg-rose-50 text-rose-700 border border-rose-200 flex items-center gap-1">
                      <XCircle className="w-4 h-4" />
                      <span>Rejected</span>
                    </span>
                  ) : (
                    <span className="px-3 py-1 rounded-full text-xs font-bold bg-amber-50 text-amber-700 border border-amber-200 flex items-center gap-1">
                      <Clock className="w-4 h-4" />
                      <span>Pending Admin Approval</span>
                    </span>
                  )}
                </div>
              </div>

              {/* Candidates Table */}
              <div className="overflow-x-auto rounded-xl border border-slate-100">
                <table className="w-full text-left text-xs text-slate-600">
                  <thead className="bg-slate-50 text-slate-700 font-bold uppercase tracking-wider text-[10px]">
                    <tr>
                      <th className="py-2.5 px-4">Student</th>
                      <th className="py-2.5 px-4">Institution</th>
                      <th className="py-2.5 px-4">Match Score</th>
                      <th className="py-2.5 px-4">Evidence &amp; Matched Skills</th>
                      <th className="py-2.5 px-4">Status</th>
                      <th className="py-2.5 px-4 text-right">Admin Action</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100">
                    {sl.candidates?.map((c: any) => (
                      <tr key={c.id} className={`hover:bg-slate-50/50 ${c.status === "removed" ? "opacity-40" : ""}`}>
                        <td className="py-3 px-4">
                          <p className="font-bold text-slate-900">{c.student_name}</p>
                          <p className="text-[11px] text-slate-400">{c.student_email}</p>
                        </td>
                        <td className="py-3 px-4 font-medium text-slate-700">
                          {c.college_name || "Campus Partner"}
                        </td>
                        <td className="py-3 px-4">
                          <span className="px-2 py-0.5 rounded text-xs font-black bg-indigo-50 text-indigo-700 border border-indigo-200">
                            {c.match_score}%
                          </span>
                        </td>
                        <td className="py-3 px-4">
                          <div className="flex flex-wrap gap-1 max-w-sm">
                            {c.matched_skills?.slice(0, 3).map((s: string, idx: number) => (
                              <span key={idx} className="px-2 py-0.5 bg-slate-100 rounded text-[11px] font-medium text-slate-700">
                                {s}
                              </span>
                            ))}
                          </div>
                        </td>
                        <td className="py-3 px-4 capitalize font-semibold text-slate-700">
                          {c.status}
                        </td>
                        <td className="py-3 px-4 text-right">
                          {c.status !== "removed" && sl.status === "pending_admin_approval" && (
                            <button
                              type="button"
                              onClick={() => handleRemoveCandidate(sl.id, c.student_id)}
                              className="text-slate-400 hover:text-rose-600 transition-colors p-1"
                              title="Remove from proposed shortlist"
                            >
                              <Trash2 className="w-4 h-4" />
                            </button>
                          )}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>

              {/* Admin Approval Footer */}
              {sl.status === "pending_admin_approval" && (
                <div className="pt-3 border-t border-slate-100 flex flex-col md:flex-row items-center justify-between gap-3">
                  <input
                    type="text"
                    value={adminNotesMap[sl.id] || ""}
                    onChange={(e) => setAdminNotesMap({ ...adminNotesMap, [sl.id]: e.target.value })}
                    placeholder="Optional administrative notes to recruiter..."
                    className="text-xs rounded-xl border border-slate-300 px-3 py-2 text-slate-800 flex-1 w-full"
                  />
                  <div className="flex items-center gap-2 shrink-0">
                    <Button
                      variant="primary"
                      size="sm"
                      isLoading={actionLoading === sl.id}
                      onClick={() => handleReviewShortlist(sl.id, "approve")}
                      className="bg-emerald-600 hover:bg-emerald-700 text-white"
                      leftIcon={<CheckCircle2 className="w-4 h-4" />}
                    >
                      Approve &amp; Release Shortlist
                    </Button>
                    <Button
                      variant="outline"
                      size="sm"
                      isLoading={actionLoading === sl.id}
                      onClick={() => handleReviewShortlist(sl.id, "reject")}
                      className="text-rose-600 border-rose-200 hover:bg-rose-50"
                    >
                      Reject Shortlist
                    </Button>
                  </div>
                </div>
              )}
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}
