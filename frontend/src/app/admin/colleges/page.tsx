"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { adminApi } from "@/lib/api";
import { getUser } from "@/lib/auth";
import { College, CollegeAdmin, CollegeProgramSetting } from "@/types";
import AdminNav from "@/components/AdminNav";
import {
  Building2,
  Plus,
  Edit2,
  UserPlus,
  Sliders,
  RefreshCw,
  Search,
  CheckCircle2,
  AlertCircle,
  AlertTriangle,
  ChevronLeft,
  ChevronRight,
  X,
  Copy,
  Check,
  Power,
  ShieldAlert,
} from "lucide-react";

export default function AdminCollegesPage() {
  const router = useRouter();
  const [colleges, setColleges] = useState<College[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [successMsg, setSuccessMsg] = useState<string | null>(null);

  // Pagination & Search
  const [page, setPage] = useState(1);
  const [pageSize] = useState(10);
  const [total, setTotal] = useState(0);
  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState<string>("all");

  // In-app Confirmation Modal (replaces browser confirm)
  const [pendingConfirm, setPendingConfirm] = useState<{
    type: "toggle_status" | "regenerate_code";
    college: College;
    title: string;
    description: string;
    confirmLabel: string;
    isDestructive?: boolean;
  } | null>(null);

  // New college modal
  const [showAddCollege, setShowAddCollege] = useState(false);
  const [collegeName, setCollegeName] = useState("");
  const [collegeCity, setCollegeCity] = useState("");
  const [collegeCode, setCollegeCode] = useState("");
  const [creatingCollege, setCreatingCollege] = useState(false);

  // Edit college modal
  const [editingCollege, setEditingCollege] = useState<College | null>(null);
  const [editName, setEditName] = useState("");
  const [editCity, setEditCity] = useState("");
  const [savingEdit, setSavingEdit] = useState(false);

  // Provision admin modal
  const [selectedCollegeForAdmin, setSelectedCollegeForAdmin] = useState<College | null>(null);
  const [adminEmail, setAdminEmail] = useState("");
  const [adminFullName, setAdminFullName] = useState("");
  const [creatingAdmin, setCreatingAdmin] = useState(false);
  const [provisionedAdmin, setProvisionedAdmin] = useState<CollegeAdmin | null>(null);
  const [copiedAdminPass, setCopiedAdminPass] = useState(false);

  // Regenerate code state
  const [regeneratingId, setRegeneratingId] = useState<number | null>(null);

  // Program Settings Modal (BCA / MCA Multi-Semester Engine)
  const [selectedCollegeForPrograms, setSelectedCollegeForPrograms] = useState<College | null>(null);
  const [programSettings, setProgramSettings] = useState<CollegeProgramSetting[]>([]);
  const [loadingPrograms, setLoadingPrograms] = useState(false);
  const [activeProgramTab, setActiveProgramTab] = useState<"BCA" | "MCA">("BCA");
  const [editedYearsToSets, setEditedYearsToSets] = useState<Record<string, number>>({});
  const [editedTiersByYear, setEditedTiersByYear] = useState<Record<string, string[]>>({});
  const [savingProgramSettings, setSavingProgramSettings] = useState(false);
  const [programSuccessMsg, setProgramSuccessMsg] = useState<string | null>(null);
  const [programErrorMsg, setProgramErrorMsg] = useState<string | null>(null);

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
    loadColleges();
  }, [router, page, statusFilter]);

  const loadColleges = async () => {
    try {
      setLoading(true);
      setError(null);
      const res = await adminApi.listCollegesPaginated({
        page,
        page_size: pageSize,
        search: search.trim() || undefined,
        status: statusFilter !== "all" ? statusFilter : undefined,
      });
      setColleges(res.items);
      setTotal(res.total);
    } catch (err: any) {
      setError(err.message || "Failed to load colleges");
    } finally {
      setLoading(false);
    }
  };

  const handleSearchSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    setPage(1);
    loadColleges();
  };

  const handleCreateCollege = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      setCreatingCollege(true);
      setError(null);
      await adminApi.createCollege({
        name: collegeName.trim(),
        city: collegeCity.trim(),
        college_code: collegeCode.trim().toUpperCase(),
      });
      setSuccessMsg(`College "${collegeName}" successfully registered.`);
      setCollegeName("");
      setCollegeCity("");
      setCollegeCode("");
      setShowAddCollege(false);
      setPage(1);
      await loadColleges();
    } catch (err: any) {
      setError(err.message || "Failed to create college");
    } finally {
      setCreatingCollege(false);
    }
  };

  const handleEditCollege = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!editingCollege) return;
    try {
      setSavingEdit(true);
      setError(null);
      await adminApi.editCollege(editingCollege.id, {
        name: editName.trim(),
        city: editCity.trim(),
      });
      setSuccessMsg(`Institution "${editName}" updated successfully.`);
      setEditingCollege(null);
      await loadColleges();
    } catch (err: any) {
      setError(err.message || "Failed to update college");
    } finally {
      setSavingEdit(false);
    }
  };

  const handlePromptToggleStatus = (college: College) => {
    const nextStatus = college.status === "active" ? "inactive" : "active";
    setPendingConfirm({
      type: "toggle_status",
      college,
      title: nextStatus === "inactive" ? `Deactivate "${college.name}"?` : `Reactivate "${college.name}"?`,
      description: nextStatus === "inactive"
        ? `Students will no longer be able to sign up or join cohorts using this college's invite code (${college.college_code}). Existing enrolled students will remain in the database.`
        : `Reactivate campus status for "${college.name}". Students can resume onboarding using code ${college.college_code}.`,
      confirmLabel: nextStatus === "inactive" ? "Deactivate Campus" : "Reactivate Campus",
      isDestructive: nextStatus === "inactive",
    });
  };

  const handlePromptRegenerateCode = (college: College) => {
    setPendingConfirm({
      type: "regenerate_code",
      college,
      title: `Regenerate Invite Code for ${college.name}?`,
      description: `Existing students remain enrolled, but any new students must use the new generated code. The current code (${college.college_code}) will be immediately revoked.`,
      confirmLabel: "Generate New Code",
      isDestructive: false,
    });
  };

  const handleExecuteConfirmedAction = async () => {
    if (!pendingConfirm) return;
    const { type, college } = pendingConfirm;
    setPendingConfirm(null);

    if (type === "toggle_status") {
      const nextStatus = college.status === "active" ? "inactive" : "active";
      try {
        setError(null);
        await adminApi.toggleCollegeStatus(college.id, nextStatus as "active" | "inactive");
        setSuccessMsg(`College status updated to ${nextStatus}.`);
        await loadColleges();
      } catch (err: any) {
        setError(err.message || "Failed to change college status");
      }
    } else if (type === "regenerate_code") {
      try {
        setRegeneratingId(college.id);
        setError(null);
        const res = await adminApi.regenerateCollegeCode(college.id);
        setSuccessMsg(`New invite code generated for ${college.name}: ${res.college_code}`);
        await loadColleges();
      } catch (err: any) {
        setError(err.message || "Failed to regenerate code");
      } finally {
        setRegeneratingId(null);
      }
    }
  };

  const handleCreateAdmin = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedCollegeForAdmin) return;
    try {
      setCreatingAdmin(true);
      setError(null);
      const result = await adminApi.createCollegeAdmin(selectedCollegeForAdmin.id, {
        email: adminEmail.trim(),
        full_name: adminFullName.trim(),
      });
      setProvisionedAdmin(result);
      setCopiedAdminPass(false);
      setAdminEmail("");
      setAdminFullName("");
      await loadColleges();
    } catch (err: any) {
      setError(err.message || "Failed to create college admin");
    } finally {
      setCreatingAdmin(false);
    }
  };

  const handleOpenProgramSettings = async (college: College) => {
    setSelectedCollegeForPrograms(college);
    setLoadingPrograms(true);
    setProgramSuccessMsg(null);
    setProgramErrorMsg(null);
    try {
      const settings = await adminApi.getCollegeProgramSettings(college.id);
      setProgramSettings(settings);
      const bca = settings.find((s) => s.program_code === "BCA") || settings[0];
      if (bca) {
        setActiveProgramTab(bca.program_code as "BCA" | "MCA");
        setEditedYearsToSets(bca.years_to_sets || {});
        setEditedTiersByYear(bca.tiers_by_year || {});
      }
    } catch (err: any) {
      setProgramErrorMsg(err.message || "Failed to load program settings");
    } finally {
      setLoadingPrograms(false);
    }
  };

  const handleSwitchProgramTab = (code: "BCA" | "MCA") => {
    setActiveProgramTab(code);
    setProgramSuccessMsg(null);
    setProgramErrorMsg(null);
    const setting = programSettings.find((s) => s.program_code === code);
    if (setting) {
      setEditedYearsToSets(setting.years_to_sets || {});
      setEditedTiersByYear(setting.tiers_by_year || {});
    }
  };

  const handleToggleTierForYear = (yearStr: string, tier: string) => {
    const current = editedTiersByYear[yearStr] || ["essential"];
    const exists = current.includes(tier);
    if (exists && current.length === 1) {
      return;
    }
    const next = exists ? current.filter((t) => t !== tier) : [...current, tier];
    setEditedTiersByYear({ ...editedTiersByYear, [yearStr]: next });
  };

  const handleSetSetsForYear = (yearStr: string, setsCount: number) => {
    setEditedYearsToSets({
      ...editedYearsToSets,
      [yearStr]: Math.max(1, Math.min(6, setsCount)),
    });
  };

  const handleUpdateProgramSettings = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedCollegeForPrograms) return;
    try {
      setSavingProgramSettings(true);
      setProgramSuccessMsg(null);
      setProgramErrorMsg(null);
      const updated = await adminApi.updateCollegeProgramSettings(
        selectedCollegeForPrograms.id,
        activeProgramTab,
        {
          years_to_sets: editedYearsToSets,
          tiers_by_year: editedTiersByYear,
        }
      );
      setProgramSettings((prev) =>
        prev.map((s) => (s.program_code === activeProgramTab ? updated : s))
      );
      setProgramSuccessMsg(`Curriculum settings for ${activeProgramTab} updated successfully.`);
    } catch (err: any) {
      setProgramErrorMsg(err.message || "Failed to update program settings");
    } finally {
      setSavingProgramSettings(false);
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
          <h1 className="text-2xl font-bold text-slate-900">Partner Colleges &amp; Institutions</h1>
          <p className="text-sm text-slate-500 mt-1">
            Create, edit, and deactivate participating campuses. View or regenerate student enrollment invite codes.
          </p>
        </div>
        <div className="flex items-center gap-3">
          <button
            onClick={() => setShowAddCollege(true)}
            className="inline-flex items-center gap-2 px-4 py-2 bg-indigo-600 hover:bg-indigo-700 text-white rounded-xl text-sm font-semibold transition shadow-xs"
          >
            <Plus className="w-4 h-4" />
            <span>Add Partner College</span>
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

      {/* Search & Filter Bar */}
      <div className="bg-white p-4 rounded-2xl border border-slate-200/80 shadow-xs mb-6 flex flex-col sm:flex-row items-center justify-between gap-3">
        <form onSubmit={handleSearchSubmit} className="flex items-center gap-2 w-full sm:w-auto flex-1">
          <div className="relative w-full sm:max-w-md">
            <Search className="w-4 h-4 text-slate-400 absolute left-3 top-2.5" />
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search by college name, city, or invite code..."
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
              onClick={() => { setSearch(""); setPage(1); loadColleges(); }}
              className="text-xs text-slate-500 hover:underline px-1"
            >
              Clear
            </button>
          )}
        </form>

        <div className="flex items-center gap-2 self-end sm:self-auto">
          <label className="text-xs text-slate-500 font-medium">Status:</label>
          <select
            value={statusFilter}
            onChange={(e) => { setStatusFilter(e.target.value); setPage(1); }}
            className="text-xs px-3 py-2 rounded-xl border border-slate-300 bg-white focus:outline-none focus:ring-2 focus:ring-indigo-500"
          >
            <option value="all">All Campuses</option>
            <option value="active">Active Only</option>
            <option value="inactive">Inactive Only</option>
          </select>
        </div>
      </div>

      {/* College Roster Table */}
      <div className="bg-white rounded-2xl shadow-xs border border-slate-200/80 overflow-hidden">
        <div className="px-6 py-4 border-b border-slate-100 flex items-center justify-between">
          <h2 className="text-sm font-bold text-slate-900">
            Institutions ({total})
          </h2>
          <span className="text-xs text-slate-400">
            Page {page} of {totalPages}
          </span>
        </div>

        {loading ? (
          <div className="py-16 text-center">
            <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-indigo-600 mx-auto mb-2" />
            <p className="text-xs text-slate-500">Loading colleges...</p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse text-xs">
              <thead>
                <tr className="bg-slate-50 text-slate-500 font-semibold uppercase tracking-wider border-b border-slate-200">
                  <th className="py-3 px-6">College / Institution</th>
                  <th className="py-3 px-6">Location</th>
                  <th className="py-3 px-6">Student Invite Code</th>
                  <th className="py-3 px-6">Enrolled</th>
                  <th className="py-3 px-6">Status</th>
                  <th className="py-3 px-6 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {colleges.length === 0 ? (
                  <tr>
                    <td colSpan={6} className="py-12 text-center text-slate-400">
                      No colleges match your query.
                    </td>
                  </tr>
                ) : (
                  colleges.map((college) => {
                    const isActive = college.status === "active";
                    return (
                      <tr key={college.id} className="hover:bg-slate-50/70 transition">
                        <td className="py-4 px-6 font-semibold text-slate-900">
                          <div>{college.name}</div>
                          <div className="text-[11px] text-slate-400 font-normal">ID #{college.id}</div>
                        </td>
                        <td className="py-4 px-6 text-slate-600">{college.city}</td>
                        <td className="py-4 px-6">
                          <div className="flex items-center gap-1.5">
                            <span className="font-mono text-xs px-2.5 py-1 bg-indigo-50 text-indigo-900 rounded-md font-bold border border-indigo-200">
                              {college.college_code}
                            </span>
                            <button
                              title="Regenerate Invite Code"
                              disabled={regeneratingId === college.id}
                              onClick={() => handlePromptRegenerateCode(college)}
                              className="px-2 py-1 text-[11px] text-indigo-600 hover:bg-indigo-50 rounded-lg border border-indigo-200 transition font-medium inline-flex items-center gap-1"
                            >
                              <RefreshCw className={`w-3 h-3 ${regeneratingId === college.id ? "animate-spin" : ""}`} />
                              <span>{regeneratingId === college.id ? "..." : "Regenerate"}</span>
                            </button>
                          </div>
                        </td>
                        <td className="py-4 px-6 text-slate-700">
                          <span className="font-semibold">{college.student_count || 0}</span> students
                          <div className="text-[10px] text-slate-400">{college.admin_count || 0} admins</div>
                        </td>
                        <td className="py-4 px-6">
                          <span
                            className={`inline-flex items-center px-2 py-0.5 rounded-full text-[10px] font-bold uppercase tracking-wider ${
                              isActive
                                ? "bg-emerald-50 text-emerald-700 border border-emerald-200"
                                : "bg-slate-100 text-slate-600 border border-slate-300"
                            }`}
                          >
                            {college.status}
                          </span>
                        </td>
                        <td className="py-4 px-6 text-right">
                          <div className="flex items-center justify-end gap-2">
                            <button
                              onClick={() => {
                                setEditingCollege(college);
                                setEditName(college.name);
                                setEditCity(college.city);
                              }}
                              className="px-2.5 py-1 text-slate-700 hover:bg-slate-100 border border-slate-200 rounded-lg font-medium transition inline-flex items-center gap-1"
                            >
                              <Edit2 className="w-3 h-3" />
                              <span>Edit</span>
                            </button>
                            <button
                              onClick={() => {
                                setSelectedCollegeForAdmin(college);
                                setProvisionedAdmin(null);
                              }}
                              className="px-2.5 py-1 text-indigo-700 bg-indigo-50 hover:bg-indigo-100 border border-indigo-200 rounded-lg font-semibold transition inline-flex items-center gap-1"
                            >
                              <UserPlus className="w-3 h-3" />
                              <span>Admin</span>
                            </button>
                            <button
                              onClick={() => handleOpenProgramSettings(college)}
                              className="px-2.5 py-1 text-purple-700 bg-purple-50 hover:bg-purple-100 border border-purple-200 rounded-lg font-semibold transition inline-flex items-center gap-1"
                              title="Configure BCA / MCA Multi-Semester Curriculum Engine"
                            >
                              <Sliders className="w-3 h-3" />
                              <span>Curriculum</span>
                            </button>
                            <button
                              onClick={() => handlePromptToggleStatus(college)}
                              className={`px-2.5 py-1 rounded-lg font-medium transition border ${
                                isActive
                                  ? "text-rose-700 hover:bg-rose-50 border-rose-200"
                                  : "text-emerald-700 hover:bg-emerald-50 border-emerald-200"
                              }`}
                            >
                              {isActive ? "Deactivate" : "Reactivate"}
                            </button>
                          </div>
                        </td>
                      </tr>
                    );
                  })
                )}
              </tbody>
            </table>
          </div>
        )}

        {/* Pagination controls */}
        {total > pageSize && (
          <div className="p-4 border-t border-slate-100 flex items-center justify-between text-xs text-slate-600">
            <span>
              Showing {(page - 1) * pageSize + 1} to {Math.min(page * pageSize, total)} of {total} colleges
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
                <div className={`w-9 h-9 rounded-full flex items-center justify-center ${pendingConfirm.isDestructive ? "bg-rose-100 text-rose-600" : "bg-indigo-100 text-indigo-600"}`}>
                  {pendingConfirm.isDestructive ? <ShieldAlert className="w-5 h-5" /> : <RefreshCw className="w-5 h-5" />}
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

      {/* Add College Modal */}
      {showAddCollege && (
        <div className="fixed inset-0 z-50 bg-slate-900/40 backdrop-blur-xs flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl max-w-md w-full p-6 shadow-2xl border border-slate-200 animate-in fade-in">
            <div className="flex items-start justify-between pb-3 border-b border-slate-100 mb-4">
              <div>
                <h3 className="text-base font-bold text-slate-900">Add Partner College</h3>
                <p className="text-xs text-slate-500 mt-0.5">
                  Register a college institution and specify its initial student enrollment code.
                </p>
              </div>
              <button
                onClick={() => setShowAddCollege(false)}
                className="w-8 h-8 rounded-full bg-slate-100 hover:bg-slate-200 text-slate-500 flex items-center justify-center transition"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            <form onSubmit={handleCreateCollege} className="space-y-4">
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">College Name</label>
                <input
                  type="text"
                  required
                  value={collegeName}
                  onChange={(e) => setCollegeName(e.target.value)}
                  placeholder="e.g. National Institute of Technology"
                  className="w-full px-3 py-2 border border-slate-300 rounded-xl text-xs focus:ring-2 focus:ring-indigo-500 focus:outline-none"
                />
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">City / Campus</label>
                <input
                  type="text"
                  required
                  value={collegeCity}
                  onChange={(e) => setCollegeCity(e.target.value)}
                  placeholder="e.g. Surathkal"
                  className="w-full px-3 py-2 border border-slate-300 rounded-xl text-xs focus:ring-2 focus:ring-indigo-500 focus:outline-none"
                />
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">
                  Invite Code (Uppercase, e.g. NITK-2026)
                </label>
                <input
                  type="text"
                  required
                  value={collegeCode}
                  onChange={(e) => setCollegeCode(e.target.value.toUpperCase())}
                  placeholder="NITK-2026"
                  className="w-full px-3 py-2 border border-slate-300 rounded-xl text-xs font-mono uppercase focus:ring-2 focus:ring-indigo-500 focus:outline-none"
                />
              </div>
              <div className="flex items-center justify-end gap-3 pt-3 border-t border-slate-100">
                <button
                  type="button"
                  onClick={() => setShowAddCollege(false)}
                  className="px-4 py-2 text-xs font-medium text-slate-600 hover:text-slate-800"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={creatingCollege}
                  className="px-4 py-2 bg-indigo-600 hover:bg-indigo-700 text-white rounded-xl text-xs font-semibold transition"
                >
                  {creatingCollege ? "Registering..." : "Create College"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Edit College Modal */}
      {editingCollege && (
        <div className="fixed inset-0 z-50 bg-slate-900/40 backdrop-blur-xs flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl max-w-md w-full p-6 shadow-2xl border border-slate-200 animate-in fade-in">
            <div className="flex items-start justify-between pb-3 border-b border-slate-100 mb-4">
              <div>
                <h3 className="text-base font-bold text-slate-900">Edit Institution Details</h3>
                <p className="text-xs text-slate-500 mt-0.5">
                  Update legal name or campus location for {editingCollege.name}.
                </p>
              </div>
              <button
                onClick={() => setEditingCollege(null)}
                className="w-8 h-8 rounded-full bg-slate-100 hover:bg-slate-200 text-slate-500 flex items-center justify-center transition"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            <form onSubmit={handleEditCollege} className="space-y-4">
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">College Name</label>
                <input
                  type="text"
                  required
                  value={editName}
                  onChange={(e) => setEditName(e.target.value)}
                  className="w-full px-3 py-2 border border-slate-300 rounded-xl text-xs focus:ring-2 focus:ring-indigo-500 focus:outline-none"
                />
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">City / Location</label>
                <input
                  type="text"
                  required
                  value={editCity}
                  onChange={(e) => setEditCity(e.target.value)}
                  className="w-full px-3 py-2 border border-slate-300 rounded-xl text-xs focus:ring-2 focus:ring-indigo-500 focus:outline-none"
                />
              </div>
              <div className="flex items-center justify-end gap-3 pt-3 border-t border-slate-100">
                <button
                  type="button"
                  onClick={() => setEditingCollege(null)}
                  className="px-4 py-2 text-xs font-medium text-slate-600 hover:text-slate-800"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={savingEdit}
                  className="px-4 py-2 bg-indigo-600 hover:bg-indigo-700 text-white rounded-xl text-xs font-semibold transition"
                >
                  {savingEdit ? "Saving..." : "Save Changes"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Provision Admin Modal */}
      {selectedCollegeForAdmin && (
        <div className="fixed inset-0 z-50 bg-slate-900/40 backdrop-blur-xs flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl max-w-md w-full p-6 shadow-2xl border border-slate-200 animate-in fade-in">
            <div className="flex items-start justify-between pb-3 border-b border-slate-100 mb-4">
              <div>
                <h3 className="text-base font-bold text-slate-900">
                  Provision College Administrator
                </h3>
                <p className="text-xs text-slate-500 mt-0.5">
                  Assign an admin to <strong>{selectedCollegeForAdmin.name}</strong>.
                </p>
              </div>
              <button
                onClick={() => setSelectedCollegeForAdmin(null)}
                className="w-8 h-8 rounded-full bg-slate-100 hover:bg-slate-200 text-slate-500 flex items-center justify-center transition"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            {provisionedAdmin ? (
              <div className="space-y-4">
                <div className="p-4 bg-emerald-50 border border-emerald-200 rounded-2xl">
                  <div className="flex items-center gap-1.5 text-xs font-bold text-emerald-800 mb-2">
                    <CheckCircle2 className="w-4 h-4 text-emerald-600" />
                    <span>Administrator Provisioned Successfully</span>
                  </div>
                  <div className="text-xs text-slate-700 space-y-1">
                    <p><strong>Admin Name:</strong> {provisionedAdmin.full_name}</p>
                    <p><strong>Login Email:</strong> {provisionedAdmin.email}</p>
                    <div className="mt-3 p-3 bg-white rounded-xl border border-emerald-300">
                      <span className="text-[10px] text-slate-500 font-bold uppercase block mb-1">
                        One-Time Temporary Password:
                      </span>
                      <div className="flex items-center gap-2">
                        <span className="font-mono text-sm font-bold text-emerald-900 select-all flex-1">
                          {provisionedAdmin.temporary_password}
                        </span>
                        <button
                          type="button"
                          onClick={() => {
                            if (provisionedAdmin.temporary_password) {
                              navigator.clipboard.writeText(provisionedAdmin.temporary_password);
                              setCopiedAdminPass(true);
                              setTimeout(() => setCopiedAdminPass(false), 2000);
                            }
                          }}
                          className="px-2.5 py-1 bg-emerald-100 hover:bg-emerald-200 text-emerald-800 rounded-lg text-xs font-semibold flex items-center gap-1 transition"
                        >
                          {copiedAdminPass ? <Check className="w-3.5 h-3.5 text-emerald-600" /> : <Copy className="w-3.5 h-3.5" />}
                          <span>{copiedAdminPass ? "Copied" : "Copy"}</span>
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
                  onClick={() => setSelectedCollegeForAdmin(null)}
                  className="w-full py-2.5 bg-indigo-600 hover:bg-indigo-700 text-white text-xs font-bold rounded-xl transition"
                >
                  Done
                </button>
              </div>
            ) : (
              <form onSubmit={handleCreateAdmin} className="space-y-4">
                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">Administrator Full Name</label>
                  <input
                    type="text"
                    required
                    value={adminFullName}
                    onChange={(e) => setAdminFullName(e.target.value)}
                    placeholder="e.g. Dr. Rajesh Kumar (TPO Head)"
                    className="w-full px-3 py-2 border border-slate-300 rounded-xl text-xs focus:ring-2 focus:ring-indigo-500 focus:outline-none"
                  />
                </div>
                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">Official Institutional Email</label>
                  <input
                    type="email"
                    required
                    value={adminEmail}
                    onChange={(e) => setAdminEmail(e.target.value)}
                    placeholder="tpo@college.edu"
                    className="w-full px-3 py-2 border border-slate-300 rounded-xl text-xs focus:ring-2 focus:ring-indigo-500 focus:outline-none"
                  />
                </div>
                <div className="flex items-center justify-end gap-3 pt-3 border-t border-slate-100">
                  <button
                    type="button"
                    onClick={() => setSelectedCollegeForAdmin(null)}
                    className="px-4 py-2 text-xs font-medium text-slate-600 hover:text-slate-800"
                  >
                    Cancel
                  </button>
                  <button
                    type="submit"
                    disabled={creatingAdmin}
                    className="px-4 py-2 bg-indigo-600 hover:bg-indigo-700 text-white rounded-xl text-xs font-semibold transition"
                  >
                    {creatingAdmin ? "Provisioning..." : "Generate Account"}
                  </button>
                </div>
              </form>
            )}
          </div>
        </div>
      )}

      {/* College Program Settings Modal (BCA / MCA Multi-Semester Engine) */}
      {selectedCollegeForPrograms && (
        <div className="fixed inset-0 z-50 bg-slate-900/40 backdrop-blur-xs flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl max-w-2xl w-full p-6 sm:p-8 shadow-2xl border border-slate-200 animate-in fade-in max-h-[90vh] overflow-y-auto">
            <div className="flex items-start justify-between mb-4 pb-3 border-b border-slate-100">
              <div>
                <span className="inline-block px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-purple-50 text-purple-700 uppercase tracking-wider mb-1 border border-purple-200">
                  Multi-Semester Engine Control
                </span>
                <h3 className="text-base font-bold text-slate-900">
                  Curriculum Settings: {selectedCollegeForPrograms.name}
                </h3>
                <p className="text-xs text-slate-500 mt-0.5">
                  Configure semester set counts and concept depth tiers for student roadmaps.
                </p>
              </div>
              <button
                type="button"
                onClick={() => setSelectedCollegeForPrograms(null)}
                className="w-8 h-8 rounded-full bg-slate-100 hover:bg-slate-200 text-slate-500 flex items-center justify-center transition"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            {programErrorMsg && (
              <div className="mb-4 p-3 rounded-xl bg-rose-50 border border-rose-200 text-xs text-rose-700 font-medium flex items-center gap-1.5">
                <AlertCircle className="w-3.5 h-3.5 text-rose-600 shrink-0" />
                <span>{programErrorMsg}</span>
              </div>
            )}

            {programSuccessMsg && (
              <div className="mb-4 p-3 rounded-xl bg-emerald-50 border border-emerald-200 text-xs text-emerald-800 font-medium flex items-center gap-1.5">
                <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600 shrink-0" />
                <span>{programSuccessMsg}</span>
              </div>
            )}

            {loadingPrograms ? (
              <div className="py-12 text-center text-slate-400 text-xs">
                Loading college program settings...
              </div>
            ) : (
              <div>
                {/* Program Tabs */}
                <div className="flex border-b border-slate-200 mb-5">
                  <button
                    type="button"
                    onClick={() => handleSwitchProgramTab("BCA")}
                    className={`pb-2.5 px-4 text-xs font-bold transition border-b-2 flex items-center gap-2 ${
                      activeProgramTab === "BCA"
                        ? "border-purple-600 text-purple-700"
                        : "border-transparent text-slate-500 hover:text-slate-700"
                    }`}
                  >
                    <span>BCA Program</span>
                    <span className="text-[10px] px-1.5 py-0.5 rounded-full bg-slate-100 text-slate-600 font-normal">
                      3 Years
                    </span>
                  </button>
                  <button
                    type="button"
                    onClick={() => handleSwitchProgramTab("MCA")}
                    className={`pb-2.5 px-4 text-xs font-bold transition border-b-2 flex items-center gap-2 ${
                      activeProgramTab === "MCA"
                        ? "border-purple-600 text-purple-700"
                        : "border-transparent text-slate-500 hover:text-slate-700"
                    }`}
                  >
                    <span>MCA Program</span>
                    <span className="text-[10px] px-1.5 py-0.5 rounded-full bg-slate-100 text-slate-600 font-normal">
                      2 Years
                    </span>
                  </button>
                </div>

                <form onSubmit={handleUpdateProgramSettings} className="space-y-4">
                  {(activeProgramTab === "BCA" ? [1, 2, 3] : [1, 2]).map((yearNum) => {
                    const yearKey = String(yearNum);
                    const setsVal = editedYearsToSets[yearKey] ?? 2;
                    const tiersVal = editedTiersByYear[yearKey] || ["essential", "standard"];
                    return (
                      <div
                        key={yearKey}
                        className="p-4 rounded-2xl border border-slate-200/80 bg-slate-50/70 space-y-3"
                      >
                        <div className="flex items-center justify-between">
                          <h4 className="text-xs font-bold text-slate-900 flex items-center gap-1.5">
                            <span className="w-2 h-2 rounded-full bg-purple-500 inline-block" />
                            <span>Year {yearNum}</span>
                            <span className="text-slate-400 font-normal">
                              ({yearNum === 1 ? "First Year" : yearNum === 2 ? "Second Year" : "Final Year"})
                            </span>
                          </h4>
                          <span className="text-[11px] font-mono text-purple-700 bg-purple-50 px-2 py-0.5 rounded-lg border border-purple-200">
                            {setsVal} {setsVal === 1 ? "Set" : "Sets"} (~{Math.round(26 / setsVal)} wks/set)
                          </span>
                        </div>

                        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 pt-1">
                          <div>
                            <label className="block text-[11px] font-semibold text-slate-700 mb-1">
                              Semester Sets per Academic Year
                            </label>
                            <select
                              value={setsVal}
                              onChange={(e) => handleSetSetsForYear(yearKey, parseInt(e.target.value))}
                              className="w-full px-3 py-2 border border-slate-300 rounded-xl text-xs bg-white focus:ring-2 focus:ring-purple-500 focus:outline-none"
                            >
                              <option value={1}>1 Set (Full 26 Weeks)</option>
                              <option value={2}>2 Sets (13 Weeks / Sem - Recommended)</option>
                              <option value={3}>3 Sets (Trimester ~9 Weeks)</option>
                              <option value={4}>4 Sets (Quarterly ~6.5 Weeks)</option>
                              <option value={6}>6 Sets (Module-based ~4.3 Weeks)</option>
                            </select>
                            <p className="text-[10px] text-slate-500 mt-1">
                              Splits the 26 units of the chosen domain into calibrated pacing sets.
                            </p>
                          </div>

                          <div>
                            <label className="block text-[11px] font-semibold text-slate-700 mb-1">
                              Included Depth Tiers
                            </label>
                            <div className="space-y-1.5 bg-white p-2.5 rounded-xl border border-slate-200">
                              <label className="flex items-center gap-2 text-xs text-slate-700 cursor-pointer">
                                <input
                                  type="checkbox"
                                  checked={tiersVal.includes("essential")}
                                  onChange={() => handleToggleTierForYear(yearKey, "essential")}
                                  className="rounded text-purple-600 focus:ring-purple-500"
                                />
                                <span className="font-medium">Essential</span>
                                <span className="text-[10px] text-slate-400">Core Foundations</span>
                              </label>
                              <label className="flex items-center gap-2 text-xs text-slate-700 cursor-pointer">
                                <input
                                  type="checkbox"
                                  checked={tiersVal.includes("standard")}
                                  onChange={() => handleToggleTierForYear(yearKey, "standard")}
                                  className="rounded text-purple-600 focus:ring-purple-500"
                                />
                                <span className="font-medium">Standard</span>
                                <span className="text-[10px] text-slate-400">Production Systems</span>
                              </label>
                              <label className="flex items-center gap-2 text-xs text-slate-700 cursor-pointer">
                                <input
                                  type="checkbox"
                                  checked={tiersVal.includes("deep")}
                                  onChange={() => handleToggleTierForYear(yearKey, "deep")}
                                  className="rounded text-purple-600 focus:ring-purple-500"
                                />
                                <span className="font-medium">Deep</span>
                                <span className="text-[10px] text-slate-400">Internals &amp; Diagnostics</span>
                              </label>
                            </div>
                          </div>
                        </div>
                      </div>
                    );
                  })}

                  <div className="flex items-center justify-between pt-3 border-t border-slate-100">
                    <button
                      type="button"
                      onClick={() => setSelectedCollegeForPrograms(null)}
                      className="px-4 py-2 text-xs font-medium text-slate-600 hover:text-slate-800"
                    >
                      Close
                    </button>
                    <button
                      type="submit"
                      disabled={savingProgramSettings}
                      className="px-4 py-2 bg-purple-600 hover:bg-purple-700 text-white rounded-xl text-xs font-semibold transition disabled:opacity-50 flex items-center gap-2 shadow-2xs"
                    >
                      {savingProgramSettings ? "Saving Settings..." : `Save ${activeProgramTab} Configuration`}
                    </button>
                  </div>
                </form>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
