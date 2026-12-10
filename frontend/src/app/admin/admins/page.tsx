"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { adminApi } from "@/lib/api";
import { getUser } from "@/lib/auth";
import { College, CollegeAdminDetail } from "@/types";
import AdminNav from "@/components/AdminNav";
import {
  UserPlus,
  KeyRound,
  Search,
  Building2,
  AlertTriangle,
  CheckCircle2,
  ChevronLeft,
  ChevronRight,
  X,
  Copy,
  Check,
  AlertCircle,
  ShieldAlert,
} from "lucide-react";

export default function AdminUsersPage() {
  const router = useRouter();
  const [admins, setAdmins] = useState<CollegeAdminDetail[]>([]);
  const [colleges, setColleges] = useState<College[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [successMsg, setSuccessMsg] = useState<string | null>(null);

  // Pagination & Search
  const [page, setPage] = useState(1);
  const [pageSize] = useState(15);
  const [total, setTotal] = useState(0);
  const [search, setSearch] = useState("");
  const [collegeFilter, setCollegeFilter] = useState<string>("all");

  // In-app Confirmation Modal State (replaces native window.confirm)
  const [pendingConfirm, setPendingConfirm] = useState<{
    type: "reset_password" | "toggle_status";
    admin: CollegeAdminDetail;
    title: string;
    description: string;
    confirmLabel: string;
    isDestructive?: boolean;
  } | null>(null);

  // Reset Password Modal (One-Time Temporary Password Display)
  const [resetModalData, setResetModalData] = useState<{
    email: string;
    tempPassword: string;
  } | null>(null);
  const [copiedResetPass, setCopiedResetPass] = useState(false);

  // Provision Admin Modal
  const [showAddAdmin, setShowAddAdmin] = useState(false);
  const [selectedCollegeId, setSelectedCollegeId] = useState<number | "">("");
  const [adminEmail, setAdminEmail] = useState("");
  const [adminFullName, setAdminFullName] = useState("");
  const [creatingAdmin, setCreatingAdmin] = useState(false);
  const [newlyCreatedAdmin, setNewlyCreatedAdmin] = useState<{
    email: string;
    tempPassword: string;
    fullName: string;
  } | null>(null);
  const [copiedNewPass, setCopiedNewPass] = useState(false);

  useEffect(() => {
    const user = getUser();
    if (!user) {
      router.push("/login");
      return;
    }
    if (user.role !== "head_admin") {
      setError("Access Restricted: This view is strictly reserved for Head Administrators.");
      setLoading(false);
      return;
    }
    loadData();
  }, [router, page, collegeFilter]);

  const loadData = async () => {
    try {
      setLoading(true);
      setError(null);
      const [adminsRes, collegesRes] = await Promise.all([
        adminApi.listAllAdmins({
          page,
          page_size: pageSize,
          college_id: collegeFilter !== "all" ? Number(collegeFilter) : undefined,
          search: search.trim() || undefined,
        }),
        adminApi.listColleges(),
      ]);
      setAdmins(adminsRes.items);
      setTotal(adminsRes.total);
      setColleges(collegesRes);
    } catch (err: any) {
      setError(err.message || "Failed to load college administrators");
    } finally {
      setLoading(false);
    }
  };

  const handleSearchSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    setPage(1);
    loadData();
  };

  const handlePromptResetPassword = (admin: CollegeAdminDetail) => {
    setPendingConfirm({
      type: "reset_password",
      admin,
      title: "Reset Administrator Password?",
      description: `Generate a new one-time temporary password for "${admin.full_name}" (${admin.email}). They will be forced to choose a new password upon first login.`,
      confirmLabel: "Generate Temporary Password",
      isDestructive: false,
    });
  };

  const handlePromptToggleStatus = (admin: CollegeAdminDetail) => {
    const newActive = !admin.is_active;
    setPendingConfirm({
      type: "toggle_status",
      admin,
      title: newActive ? "Reactivate Administrator Account?" : "Deactivate Administrator Account?",
      description: newActive
        ? `Reactivate portal access for "${admin.full_name}" (${admin.email}).`
        : `Deactivate account for "${admin.full_name}" (${admin.email}). The administrator will be immediately blocked from signing in.`,
      confirmLabel: newActive ? "Reactivate Account" : "Deactivate Account",
      isDestructive: !newActive,
    });
  };

  const handleExecuteConfirmedAction = async () => {
    if (!pendingConfirm) return;
    const { type, admin } = pendingConfirm;
    setPendingConfirm(null);

    if (type === "reset_password") {
      try {
        setError(null);
        const res = await adminApi.resetAdminPassword(admin.id);
        setResetModalData({
          email: res.email,
          tempPassword: res.temporary_password,
        });
        setCopiedResetPass(false);
        await loadData();
      } catch (err: any) {
        setError(err.message || "Failed to reset administrator password");
      }
    } else if (type === "toggle_status") {
      const newActive = !admin.is_active;
      try {
        setError(null);
        await adminApi.toggleAdminStatus(admin.id, newActive);
        setSuccessMsg(`Administrator account ${newActive ? "reactivated" : "deactivated"} successfully.`);
        await loadData();
      } catch (err: any) {
        setError(err.message || "Failed to toggle administrator status");
      }
    }
  };

  const handleCreateAdmin = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedCollegeId) return;

    try {
      setCreatingAdmin(true);
      setError(null);
      const res = await adminApi.createCollegeAdmin(Number(selectedCollegeId), {
        email: adminEmail.trim(),
        full_name: adminFullName.trim(),
      });
      setNewlyCreatedAdmin({
        email: res.email,
        tempPassword: res.temporary_password || "",
        fullName: res.full_name,
      });
      setCopiedNewPass(false);
      setAdminEmail("");
      setAdminFullName("");
      setSelectedCollegeId("");
      await loadData();
    } catch (err: any) {
      setError(err.message || "Failed to create administrator");
    } finally {
      setCreatingAdmin(false);
    }
  };

  const handleCopyPassword = (pass: string, isReset: boolean) => {
    navigator.clipboard.writeText(pass);
    if (isReset) {
      setCopiedResetPass(true);
      setTimeout(() => setCopiedResetPass(false), 2000);
    } else {
      setCopiedNewPass(true);
      setTimeout(() => setCopiedNewPass(false), 2000);
    }
  };

  const totalPages = Math.ceil(total / pageSize) || 1;

  return (
    <div className="max-w-7xl mx-auto py-8 px-4 sm:px-6">
      <AdminNav />

      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 mb-6">
        <div>
          <span className="inline-block px-2.5 py-0.5 rounded-full text-xs font-semibold bg-indigo-50 text-indigo-700 uppercase tracking-wider mb-1">
            Head Admin Console
          </span>
          <h1 className="text-2xl font-bold text-slate-900">College Administrators</h1>
          <p className="text-sm text-slate-500 mt-1">
            Provision campus coordinators, reset credentials with temporary passwords, and manage account access.
          </p>
        </div>
        <div>
          <button
            onClick={() => {
              setShowAddAdmin(true);
              setNewlyCreatedAdmin(null);
            }}
            className="inline-flex items-center gap-2 px-4 py-2 bg-indigo-600 hover:bg-indigo-700 text-white rounded-xl text-sm font-semibold transition shadow-xs"
          >
            <UserPlus className="w-4 h-4" />
            <span>Provision College Admin</span>
          </button>
        </div>
      </div>

      {/* Notifications */}
      {error && (
        <div className="mb-6 p-4 bg-rose-50 border border-rose-200 text-rose-700 text-sm rounded-2xl flex items-center justify-between">
          <div className="flex items-center gap-2">
            <AlertCircle className="w-4 h-4 text-rose-600 shrink-0" />
            <span>{error}</span>
          </div>
          <button onClick={() => setError(null)} className="text-xs font-bold underline">Dismiss</button>
        </div>
      )}
      {successMsg && (
        <div className="mb-6 p-4 bg-emerald-50 border border-emerald-200 text-emerald-800 text-sm rounded-2xl flex items-center justify-between">
          <div className="flex items-center gap-2">
            <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" />
            <span>{successMsg}</span>
          </div>
          <button onClick={() => setSuccessMsg(null)} className="text-xs font-bold underline">Dismiss</button>
        </div>
      )}

      {/* Filters & Search */}
      <div className="bg-white p-4 rounded-2xl border border-slate-200/80 shadow-xs mb-6 flex flex-col sm:flex-row items-center justify-between gap-3">
        <form onSubmit={handleSearchSubmit} className="flex items-center gap-2 w-full sm:w-auto flex-1">
          <div className="relative w-full sm:max-w-md">
            <Search className="w-4 h-4 text-slate-400 absolute left-3 top-2.5" />
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search by administrator name or email..."
              className="w-full pl-9 pr-3.5 py-2 text-xs rounded-xl border border-slate-300 focus:outline-none focus:ring-2 focus:ring-indigo-500 bg-white"
            />
          </div>
          <button
            type="submit"
            className="px-4 py-2 bg-indigo-600 hover:bg-indigo-700 text-white text-xs font-semibold rounded-xl transition"
          >
            Search
          </button>
          {search && (
            <button
              type="button"
              onClick={() => { setSearch(""); setPage(1); loadData(); }}
              className="text-xs text-slate-500 hover:underline px-1"
            >
              Clear
            </button>
          )}
        </form>

        <div className="flex items-center gap-2 self-end sm:self-auto">
          <label className="text-xs text-slate-500 font-medium">Institution:</label>
          <select
            value={collegeFilter}
            onChange={(e) => { setCollegeFilter(e.target.value); setPage(1); }}
            className="text-xs px-3 py-2 rounded-xl border border-slate-300 bg-white focus:outline-none focus:ring-2 focus:ring-indigo-500 max-w-[200px]"
          >
            <option value="all">All Institutions</option>
            {colleges.map((c) => (
              <option key={c.id} value={c.id}>
                {c.name}
              </option>
            ))}
          </select>
        </div>
      </div>

      {/* Admins Table */}
      <div className="bg-white rounded-2xl shadow-xs border border-slate-200/80 overflow-hidden">
        <div className="px-6 py-4 border-b border-slate-100 flex items-center justify-between">
          <h2 className="text-sm font-bold text-slate-900">
            Administrators ({total})
          </h2>
          <span className="text-xs text-slate-400">
            Page {page} of {totalPages}
          </span>
        </div>

        {loading ? (
          <div className="py-16 text-center">
            <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-indigo-600 mx-auto mb-2" />
            <p className="text-xs text-slate-500">Loading administrators...</p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse text-xs">
              <thead>
                <tr className="bg-slate-50 text-slate-500 font-semibold uppercase tracking-wider border-b border-slate-200">
                  <th className="py-3 px-6">Administrator</th>
                  <th className="py-3 px-6">Assigned College</th>
                  <th className="py-3 px-6">Account Status</th>
                  <th className="py-3 px-6">Password State</th>
                  <th className="py-3 px-6 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {admins.length === 0 ? (
                  <tr>
                    <td colSpan={5} className="py-12 text-center text-slate-400">
                      No college administrators found.
                    </td>
                  </tr>
                ) : (
                  admins.map((admin) => (
                    <tr key={admin.id} className="hover:bg-slate-50/70 transition">
                      <td className="py-4 px-6 font-semibold text-slate-900">
                        <div>{admin.full_name}</div>
                        <div className="text-[11px] text-slate-500 font-normal">{admin.email}</div>
                      </td>
                      <td className="py-4 px-6 text-slate-700">
                        {admin.college_name || (
                          <span className="text-slate-400 italic">Unassigned</span>
                        )}
                      </td>
                      <td className="py-4 px-6">
                        <span
                          className={`inline-flex items-center px-2 py-0.5 rounded-full text-[10px] font-bold uppercase tracking-wider ${
                            admin.is_active
                              ? "bg-emerald-50 text-emerald-700 border border-emerald-200"
                              : "bg-rose-50 text-rose-700 border border-rose-200"
                          }`}
                        >
                          {admin.is_active ? "Active" : "Deactivated"}
                        </span>
                      </td>
                      <td className="py-4 px-6">
                        {admin.must_change_password ? (
                          <span className="inline-flex items-center gap-1 text-[11px] text-amber-800 bg-amber-50 px-2 py-0.5 rounded border border-amber-200 font-medium">
                            <AlertTriangle className="w-3 h-3 text-amber-600" />
                            <span>Change Required</span>
                          </span>
                        ) : (
                          <span className="inline-flex items-center gap-1 text-[11px] text-slate-600 bg-slate-50 px-2 py-0.5 rounded border border-slate-200">
                            <CheckCircle2 className="w-3 h-3 text-emerald-600" />
                            <span>Set</span>
                          </span>
                        )}
                      </td>
                      <td className="py-4 px-6 text-right">
                        <div className="flex items-center justify-end gap-2">
                          <button
                            onClick={() => handlePromptResetPassword(admin)}
                            className="px-2.5 py-1 text-amber-800 hover:bg-amber-50 border border-amber-200 rounded-lg font-medium transition inline-flex items-center gap-1"
                          >
                            <KeyRound className="w-3 h-3 text-amber-700" />
                            <span>Reset Password</span>
                          </button>
                          <button
                            onClick={() => handlePromptToggleStatus(admin)}
                            className={`px-2.5 py-1 rounded-lg font-medium transition border ${
                              admin.is_active
                                ? "text-rose-700 hover:bg-rose-50 border-rose-200"
                                : "text-emerald-700 hover:bg-emerald-50 border-emerald-200"
                            }`}
                          >
                            {admin.is_active ? "Deactivate" : "Reactivate"}
                          </button>
                        </div>
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        )}

        {total > pageSize && (
          <div className="p-4 border-t border-slate-100 flex items-center justify-between text-xs text-slate-600">
            <span>
              Showing {(page - 1) * pageSize + 1} to {Math.min(page * pageSize, total)} of {total} administrators
            </span>
            <div className="flex items-center gap-2">
              <button
                disabled={page <= 1}
                onClick={() => setPage((p) => Math.max(1, p - 1))}
                className="px-3 py-1.5 rounded-lg border border-slate-200 disabled:opacity-40 hover:bg-slate-50 transition inline-flex items-center gap-1"
              >
                <ChevronLeft className="w-3.5 h-3.5" />
                <span>Previous</span>
              </button>
              <button
                disabled={page >= totalPages}
                onClick={() => setPage((p) => Math.min(totalPages, p + 1))}
                className="px-3 py-1.5 rounded-lg border border-slate-200 disabled:opacity-40 hover:bg-slate-50 transition inline-flex items-center gap-1"
              >
                <span>Next</span>
                <ChevronRight className="w-3.5 h-3.5" />
              </button>
            </div>
          </div>
        )}
      </div>

      {/* Confirmation Modal (Replaces browser confirm) */}
      {pendingConfirm && (
        <div className="fixed inset-0 z-50 bg-slate-900/40 backdrop-blur-xs flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl max-w-md w-full p-6 shadow-2xl border border-slate-200 animate-in fade-in space-y-4">
            <div className="flex items-start justify-between">
              <div className="flex items-center gap-2">
                <div className={`w-9 h-9 rounded-full flex items-center justify-center ${pendingConfirm.isDestructive ? "bg-rose-100 text-rose-600" : "bg-amber-100 text-amber-600"}`}>
                  {pendingConfirm.isDestructive ? <ShieldAlert className="w-5 h-5" /> : <KeyRound className="w-5 h-5" />}
                </div>
                <h3 className="text-base font-bold text-slate-900">{pendingConfirm.title}</h3>
              </div>
              <button
                onClick={() => setPendingConfirm(null)}
                className="w-8 h-8 rounded-full bg-slate-100 hover:bg-slate-200 text-slate-500 flex items-center justify-center transition"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            <p className="text-xs text-slate-600 leading-relaxed">
              {pendingConfirm.description}
            </p>

            <div className="flex items-center justify-end gap-2 pt-2 border-t border-slate-100">
              <button
                onClick={() => setPendingConfirm(null)}
                className="px-4 py-2 text-xs font-semibold text-slate-600 hover:text-slate-800"
              >
                Cancel
              </button>
              <button
                onClick={handleExecuteConfirmedAction}
                className={`px-4 py-2 text-xs font-bold text-white rounded-xl transition ${
                  pendingConfirm.isDestructive
                    ? "bg-rose-600 hover:bg-rose-700"
                    : "bg-indigo-600 hover:bg-indigo-700"
                }`}
              >
                {pendingConfirm.confirmLabel}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Password Reset Modal (One-Time Temporary Password Display) */}
      {resetModalData && (
        <div className="fixed inset-0 z-50 bg-slate-900/40 backdrop-blur-xs flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl max-w-md w-full p-6 shadow-2xl border border-slate-200 animate-in fade-in">
            <div className="w-10 h-10 rounded-full bg-amber-50 text-amber-700 border border-amber-200 flex items-center justify-center mb-3">
              <KeyRound className="w-5 h-5" />
            </div>
            <h3 className="text-base font-bold text-slate-900 mb-1">
              Temporary Password Generated
            </h3>
            <p className="text-xs text-slate-500 mb-4">
              A new one-time temporary password was created for <strong>{resetModalData.email}</strong>.
            </p>

            <div className="p-4 bg-slate-50 border border-slate-200 rounded-2xl space-y-2 mb-4">
              <span className="text-[10px] text-slate-500 font-bold uppercase block">
                One-Time Temporary Password:
              </span>
              <div className="flex items-center gap-2">
                <span className="font-mono text-base font-bold text-slate-900 select-all block bg-white p-2.5 rounded-xl border border-slate-300 flex-1">
                  {resetModalData.tempPassword}
                </span>
                <button
                  type="button"
                  onClick={() => handleCopyPassword(resetModalData.tempPassword, true)}
                  className="px-3 py-2.5 bg-indigo-50 hover:bg-indigo-100 text-indigo-700 rounded-xl border border-indigo-200 text-xs font-semibold flex items-center gap-1 transition"
                >
                  {copiedResetPass ? <Check className="w-4 h-4 text-emerald-600" /> : <Copy className="w-4 h-4" />}
                  <span>{copiedResetPass ? "Copied" : "Copy"}</span>
                </button>
              </div>
              <div className="flex items-start gap-1.5 text-[11px] text-amber-800 leading-relaxed pt-2">
                <AlertTriangle className="w-3.5 h-3.5 text-amber-600 shrink-0 mt-0.5" />
                <p>
                  Securely copy and deliver this password to the administrator. It will not be shown again, and they will be forced to change it immediately upon login.
                </p>
              </div>
            </div>

            <button
              onClick={() => setResetModalData(null)}
              className="w-full py-2.5 bg-indigo-600 hover:bg-indigo-700 text-white text-xs font-bold rounded-xl transition"
            >
              I Have Securely Copied This Password
            </button>
          </div>
        </div>
      )}

      {/* Provision Admin Modal */}
      {showAddAdmin && (
        <div className="fixed inset-0 z-50 bg-slate-900/40 backdrop-blur-xs flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl max-w-md w-full p-6 shadow-2xl border border-slate-200 animate-in fade-in">
            <div className="flex items-start justify-between pb-3 border-b border-slate-100 mb-4">
              <div>
                <h3 className="text-base font-bold text-slate-900">
                  Provision College Administrator
                </h3>
                <p className="text-xs text-slate-500 mt-0.5">
                  Assign an administrative account to an active institution.
                </p>
              </div>
              <button
                onClick={() => setShowAddAdmin(false)}
                className="w-8 h-8 rounded-full bg-slate-100 hover:bg-slate-200 text-slate-500 flex items-center justify-center transition"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            {newlyCreatedAdmin ? (
              <div className="space-y-4">
                <div className="p-4 bg-emerald-50 border border-emerald-200 rounded-2xl space-y-2">
                  <div className="flex items-center gap-1.5 text-xs font-bold text-emerald-800">
                    <CheckCircle2 className="w-4 h-4 text-emerald-600" />
                    <span>Administrator Account Created</span>
                  </div>
                  <div className="text-xs text-slate-700 space-y-1 pt-1">
                    <p><strong>Name:</strong> {newlyCreatedAdmin.fullName}</p>
                    <p><strong>Email:</strong> {newlyCreatedAdmin.email}</p>
                    <div className="mt-3 p-3 bg-white rounded-xl border border-emerald-300">
                      <span className="text-[10px] text-slate-500 font-bold uppercase block mb-1">
                        One-Time Temporary Password:
                      </span>
                      <div className="flex items-center gap-2">
                        <span className="font-mono text-base font-bold text-emerald-900 select-all flex-1">
                          {newlyCreatedAdmin.tempPassword}
                        </span>
                        <button
                          type="button"
                          onClick={() => handleCopyPassword(newlyCreatedAdmin.tempPassword, false)}
                          className="px-2.5 py-1 bg-emerald-100 hover:bg-emerald-200 text-emerald-800 rounded-lg text-xs font-semibold flex items-center gap-1 transition"
                        >
                          {copiedNewPass ? <Check className="w-3.5 h-3.5 text-emerald-600" /> : <Copy className="w-3.5 h-3.5" />}
                          <span>{copiedNewPass ? "Copied" : "Copy"}</span>
                        </button>
                      </div>
                    </div>
                    <div className="flex items-start gap-1.5 text-[11px] text-amber-800 mt-2">
                      <AlertTriangle className="w-3.5 h-3.5 text-amber-600 shrink-0 mt-0.5" />
                      <p>Copy this password now. It will not be shown again.</p>
                    </div>
                  </div>
                </div>
                <button
                  type="button"
                  onClick={() => setShowAddAdmin(false)}
                  className="w-full py-2.5 bg-indigo-600 hover:bg-indigo-700 text-white text-xs font-bold rounded-xl transition"
                >
                  Done
                </button>
              </div>
            ) : (
              <form onSubmit={handleCreateAdmin} className="space-y-4">
                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">Select Institution</label>
                  <select
                    required
                    value={selectedCollegeId}
                    onChange={(e) => setSelectedCollegeId(e.target.value ? Number(e.target.value) : "")}
                    className="w-full px-3 py-2 border border-slate-300 rounded-xl text-xs focus:ring-2 focus:ring-indigo-500 focus:outline-none bg-white"
                  >
                    <option value="">-- Choose Partner College --</option>
                    {colleges.map((c) => (
                      <option key={c.id} value={c.id}>
                        {c.name} ({c.city})
                      </option>
                    ))}
                  </select>
                </div>
                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">Full Name</label>
                  <input
                    type="text"
                    required
                    value={adminFullName}
                    onChange={(e) => setAdminFullName(e.target.value)}
                    placeholder="e.g. Dr. Rajesh Kumar"
                    className="w-full px-3 py-2 border border-slate-300 rounded-xl text-xs focus:ring-2 focus:ring-indigo-500 focus:outline-none"
                  />
                </div>
                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">Official Email Address</label>
                  <input
                    type="email"
                    required
                    value={adminEmail}
                    onChange={(e) => setAdminEmail(e.target.value)}
                    placeholder="admin@college.edu"
                    className="w-full px-3 py-2 border border-slate-300 rounded-xl text-xs focus:ring-2 focus:ring-indigo-500 focus:outline-none"
                  />
                </div>
                <div className="flex items-center justify-end gap-3 pt-3 border-t border-slate-100">
                  <button
                    type="button"
                    onClick={() => setShowAddAdmin(false)}
                    className="px-4 py-2 text-xs font-medium text-slate-600 hover:text-slate-800"
                  >
                    Cancel
                  </button>
                  <button
                    type="submit"
                    disabled={creatingAdmin || !selectedCollegeId}
                    className="px-4 py-2 bg-indigo-600 hover:bg-indigo-700 disabled:opacity-50 text-white rounded-xl text-xs font-semibold transition"
                  >
                    {creatingAdmin ? "Provisioning..." : "Generate Account"}
                  </button>
                </div>
              </form>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
