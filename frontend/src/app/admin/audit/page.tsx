"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { adminApi } from "@/lib/api";
import { getUser } from "@/lib/auth";
import { AuditLogItem, College } from "@/types";
import AdminNav from "@/components/AdminNav";
import {
  ShieldCheck,
  RefreshCw,
  Search,
  ArrowRight,
  ChevronLeft,
  ChevronRight,
  X,
  Copy,
  Check,
  AlertCircle,
  FileCode,
} from "lucide-react";

export default function AdminAuditPage() {
  const router = useRouter();
  const [logs, setLogs] = useState<AuditLogItem[]>([]);
  const [colleges, setColleges] = useState<College[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Filters & Pagination
  const [page, setPage] = useState(1);
  const [pageSize] = useState(25);
  const [total, setTotal] = useState(0);
  const [search, setSearch] = useState("");
  const [actionFilter, setActionFilter] = useState("all");
  const [collegeFilter, setCollegeFilter] = useState("all");

  // Selected Log Drawer / Modal
  const [selectedLog, setSelectedLog] = useState<AuditLogItem | null>(null);
  const [copiedJson, setCopiedJson] = useState(false);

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
  }, [router, page, actionFilter, collegeFilter]);

  const loadData = async () => {
    try {
      setLoading(true);
      setError(null);
      const [logsRes, collegesRes] = await Promise.all([
        adminApi.getAuditLogs({
          page,
          page_size: pageSize,
          action: actionFilter !== "all" ? actionFilter : undefined,
          college_id: collegeFilter !== "all" ? Number(collegeFilter) : undefined,
          search: search.trim() || undefined,
        }),
        adminApi.listColleges().catch(() => []),
      ]);
      setLogs(logsRes.items);
      setTotal(logsRes.total);
      setColleges(collegesRes);
    } catch (err: any) {
      setError(err.message || "Failed to load audit logs");
    } finally {
      setLoading(false);
    }
  };

  const handleSearchSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    setPage(1);
    loadData();
  };

  const handleCopyJson = () => {
    if (!selectedLog) return;
    navigator.clipboard.writeText(JSON.stringify(selectedLog.details_json, null, 2));
    setCopiedJson(true);
    setTimeout(() => setCopiedJson(false), 2000);
  };

  const getActionBadge = (action: string) => {
    switch (action) {
      case "admin_login":
        return "bg-slate-100 text-slate-800 border-slate-300";
      case "college_create":
      case "college_reactivate":
      case "college_admin_reactivate":
        return "bg-emerald-50 text-emerald-800 border-emerald-300";
      case "college_deactivate":
      case "college_admin_deactivate":
        return "bg-rose-50 text-rose-800 border-rose-300";
      case "college_code_regenerate":
      case "college_admin_reset_password":
      case "password_change":
        return "bg-amber-50 text-amber-800 border-amber-300";
      case "student_detail_view":
        return "bg-purple-50 text-purple-800 border-purple-300";
      default:
        return "bg-indigo-50 text-indigo-800 border-indigo-200";
    }
  };

  const totalPages = Math.ceil(total / pageSize) || 1;

  return (
    <div className="max-w-7xl mx-auto py-8 px-4 sm:px-6 space-y-6">
      <AdminNav />

      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 bg-white p-6 sm:p-8 rounded-3xl border border-slate-200/80 shadow-xs">
        <div>
          <div className="flex items-center gap-2 mb-1.5">
            <ShieldCheck className="w-4 h-4 text-indigo-600" />
            <span className="text-xs font-mono font-bold uppercase tracking-wider text-indigo-600">
              Head Admin Governance
            </span>
          </div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight">
            Security &amp; Administrative Audit Trail
          </h1>
          <p className="text-sm text-slate-500 mt-1">
            Immutable log recording admin logins, account operations, password resets, schedule changes, and student profile accesses.
          </p>
        </div>
        <div>
          <button
            onClick={() => { setPage(1); loadData(); }}
            className="px-4 py-2 bg-slate-100 hover:bg-slate-200 text-slate-700 text-xs font-semibold rounded-xl transition flex items-center gap-1.5 border border-slate-200"
          >
            <RefreshCw className="w-3.5 h-3.5 text-slate-500" />
            <span>Refresh Trail</span>
          </button>
        </div>
      </div>

      {error && (
        <div className="p-4 bg-rose-50 border border-rose-200 text-rose-700 text-sm rounded-2xl flex items-center justify-between">
          <div className="flex items-center gap-2">
            <AlertCircle className="w-4 h-4 text-rose-600 shrink-0" />
            <span>{error}</span>
          </div>
          <button onClick={() => setError(null)} className="text-xs font-bold underline">Dismiss</button>
        </div>
      )}

      {/* Filter and Search Bar */}
      <div className="bg-white p-4 rounded-2xl border border-slate-200/80 shadow-xs flex flex-col lg:flex-row items-center justify-between gap-3">
        <form onSubmit={handleSearchSubmit} className="flex items-center gap-2 w-full lg:w-auto flex-1">
          <div className="relative w-full lg:max-w-md">
            <Search className="w-4 h-4 text-slate-400 absolute left-3 top-2.5" />
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search by actor email or action name..."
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

        <div className="flex flex-wrap items-center gap-2 w-full lg:w-auto justify-end">
          <div className="flex items-center gap-1.5">
            <label className="text-xs text-slate-500 font-medium">Action:</label>
            <select
              value={actionFilter}
              onChange={(e) => { setActionFilter(e.target.value); setPage(1); }}
              className="text-xs px-3 py-2 rounded-xl border border-slate-300 bg-white focus:outline-none focus:ring-2 focus:ring-indigo-500"
            >
              <option value="all">All Actions</option>
              <option value="admin_login">Admin Logins</option>
              <option value="student_detail_view">Student Views</option>
              <option value="college_create">College Created</option>
              <option value="college_edit">College Edited</option>
              <option value="college_code_regenerate">Code Regenerated</option>
              <option value="college_deactivate">College Deactivated</option>
              <option value="college_reactivate">College Reactivated</option>
              <option value="college_admin_create">Admin Created</option>
              <option value="college_admin_reset_password">Password Reset</option>
              <option value="password_change">Password Changed</option>
            </select>
          </div>

          <div className="flex items-center gap-1.5">
            <label className="text-xs text-slate-500 font-medium">Institution:</label>
            <select
              value={collegeFilter}
              onChange={(e) => { setCollegeFilter(e.target.value); setPage(1); }}
              className="text-xs px-3 py-2 rounded-xl border border-slate-300 bg-white focus:outline-none focus:ring-2 focus:ring-indigo-500 max-w-[180px]"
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
      </div>

      {/* Audit Log Table */}
      <div className="bg-white rounded-2xl shadow-xs border border-slate-200/80 overflow-hidden">
        <div className="px-6 py-4 border-b border-slate-100 flex items-center justify-between">
          <h2 className="text-sm font-bold text-slate-900">
            Recorded Events ({total})
          </h2>
          <span className="text-xs text-slate-400">
            Page {page} of {totalPages}
          </span>
        </div>

        {loading ? (
          <div className="py-16 text-center">
            <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-indigo-600 mx-auto mb-2" />
            <p className="text-xs text-slate-500">Loading audit trail...</p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse text-xs">
              <thead>
                <tr className="bg-slate-50 text-slate-500 font-semibold uppercase tracking-wider border-b border-slate-200">
                  <th className="py-3 px-6">Timestamp</th>
                  <th className="py-3 px-6">Action</th>
                  <th className="py-3 px-6">Actor</th>
                  <th className="py-3 px-6">Role</th>
                  <th className="py-3 px-6">Target (ID / College)</th>
                  <th className="py-3 px-6 text-right">Details</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {logs.length === 0 ? (
                  <tr>
                    <td colSpan={6} className="py-12 text-center text-slate-400">
                      No audit log records found.
                    </td>
                  </tr>
                ) : (
                  logs.map((log) => (
                    <tr key={log.id} className="hover:bg-slate-50/70 transition">
                      <td className="py-4 px-6 text-slate-500 font-mono text-[11px] whitespace-nowrap">
                        {new Date(log.created_at).toLocaleString()}
                      </td>
                      <td className="py-4 px-6">
                        <span
                          className={`inline-block px-2.5 py-0.5 rounded-full text-[10px] font-bold uppercase tracking-wider border ${getActionBadge(
                            log.action
                          )}`}
                        >
                          {log.action.replace(/_/g, " ")}
                        </span>
                      </td>
                      <td className="py-4 px-6 text-slate-900 font-medium">
                        {log.actor_email || `User #${log.actor_user_id || "system"}`}
                      </td>
                      <td className="py-4 px-6">
                        <span className="px-2 py-0.5 rounded bg-slate-100 text-slate-700 font-mono text-[10px]">
                          {log.actor_role}
                        </span>
                      </td>
                      <td className="py-4 px-6 text-slate-600">
                        {log.target_college_id && (
                          <span className="inline-block mr-2 text-[11px]">
                            College #{log.target_college_id}
                          </span>
                        )}
                        {log.target_user_id && (
                          <span className="inline-block text-[11px] text-indigo-700 font-medium">
                            User #{log.target_user_id}
                          </span>
                        )}
                        {!log.target_college_id && !log.target_user_id && (
                          <span className="text-slate-400">-</span>
                        )}
                      </td>
                      <td className="py-4 px-6 text-right">
                        <button
                          onClick={() => { setSelectedLog(log); setCopiedJson(false); }}
                          className="px-2.5 py-1 text-slate-600 hover:text-indigo-600 hover:bg-slate-100 border border-slate-200 rounded-lg font-medium transition inline-flex items-center gap-1"
                        >
                          <span>Inspect Details</span>
                          <ArrowRight className="w-3 h-3" />
                        </button>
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
              Showing {(page - 1) * pageSize + 1} to {Math.min(page * pageSize, total)} of {total} records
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

      {/* Log Detail Drawer Modal (Universal Bright Light with Accessible Syntax Background) */}
      {selectedLog && (
        <div className="fixed inset-0 z-50 bg-slate-900/40 backdrop-blur-xs flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl max-w-lg w-full p-6 sm:p-8 shadow-2xl border border-slate-200 animate-in fade-in space-y-4">
            <div className="flex items-center justify-between pb-3 border-b border-slate-100">
              <div className="flex items-center gap-2">
                <ShieldCheck className="w-5 h-5 text-indigo-600" />
                <h3 className="text-base font-bold text-slate-900">
                  Audit Event #{selectedLog.id}
                </h3>
              </div>
              <div className="flex items-center gap-2">
                <span
                  className={`px-2.5 py-0.5 rounded-full text-[10px] font-bold uppercase tracking-wider border ${getActionBadge(
                    selectedLog.action
                  )}`}
                >
                  {selectedLog.action}
                </span>
                <button
                  onClick={() => setSelectedLog(null)}
                  className="w-8 h-8 rounded-full bg-slate-100 hover:bg-slate-200 text-slate-500 font-bold flex items-center justify-center transition"
                >
                  <X className="w-4 h-4" />
                </button>
              </div>
            </div>

            <div className="grid grid-cols-2 gap-3 text-xs bg-slate-50 p-4 rounded-2xl border border-slate-200">
              <div>
                <span className="text-[10px] font-bold text-slate-400 uppercase block">Actor</span>
                <span className="font-semibold text-slate-800">{selectedLog.actor_email || "-"}</span>
              </div>
              <div>
                <span className="text-[10px] font-bold text-slate-400 uppercase block">Actor Role</span>
                <span className="font-semibold text-slate-800">{selectedLog.actor_role}</span>
              </div>
              <div>
                <span className="text-[10px] font-bold text-slate-400 uppercase block">Target College</span>
                <span className="font-semibold text-slate-800">
                  {selectedLog.target_college_id ? `ID #${selectedLog.target_college_id}` : "N/A"}
                </span>
              </div>
              <div>
                <span className="text-[10px] font-bold text-slate-400 uppercase block">Target User</span>
                <span className="font-semibold text-slate-800">
                  {selectedLog.target_user_id ? `ID #${selectedLog.target_user_id}` : "N/A"}
                </span>
              </div>
              <div className="col-span-2">
                <span className="text-[10px] font-bold text-slate-400 uppercase block">Timestamp</span>
                <span className="font-mono text-slate-700">
                  {new Date(selectedLog.created_at).toISOString()}
                </span>
              </div>
            </div>

            <div>
              <div className="flex items-center justify-between mb-1.5">
                <span className="text-[10px] font-bold text-slate-500 uppercase tracking-wider flex items-center gap-1">
                  <FileCode className="w-3.5 h-3.5 text-indigo-600" />
                  <span>Contextual Event Payload (JSON):</span>
                </span>
                <button
                  type="button"
                  onClick={handleCopyJson}
                  className="text-[11px] font-semibold text-indigo-600 hover:text-indigo-800 inline-flex items-center gap-1"
                >
                  {copiedJson ? <Check className="w-3 h-3 text-emerald-600" /> : <Copy className="w-3 h-3" />}
                  <span>{copiedJson ? "Copied" : "Copy Payload"}</span>
                </button>
              </div>
              {/* Universal Bright Light JSON Viewer (No dark slate-900 / black backgrounds) */}
              <pre className="p-4 bg-slate-50 text-slate-800 border border-slate-200/80 font-mono text-[11px] rounded-2xl overflow-x-auto max-h-56 leading-relaxed shadow-2xs">
                {JSON.stringify(selectedLog.details_json, null, 2)}
              </pre>
            </div>

            <div className="pt-2">
              <button
                onClick={() => setSelectedLog(null)}
                className="w-full py-2.5 bg-indigo-600 hover:bg-indigo-700 text-white text-xs font-bold rounded-xl transition"
              >
                Close Inspector
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
