"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { adminApi } from "@/lib/api";
import { getUser } from "@/lib/auth";
import { College, CollegeAdmin } from "@/types";
import AdminNav from "@/components/AdminNav";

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

  // Regenerate code state
  const [regeneratingId, setRegeneratingId] = useState<number | null>(null);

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

  const handleToggleStatus = async (college: College) => {
    const nextStatus = college.status === "active" ? "inactive" : "active";
    const confirmMsg =
      nextStatus === "inactive"
        ? `Are you sure you want to deactivate "${college.name}"? Students will not be able to sign up with its invite code.`
        : `Reactivate "${college.name}"?`;
    if (!confirm(confirmMsg)) return;

    try {
      setError(null);
      await adminApi.toggleCollegeStatus(college.id, nextStatus as "active" | "inactive");
      setSuccessMsg(`College status updated to ${nextStatus}.`);
      await loadColleges();
    } catch (err: any) {
      setError(err.message || "Failed to change college status");
    }
  };

  const handleRegenerateCode = async (college: College) => {
    if (
      !confirm(
        `Regenerate invite code for "${college.name}"? Existing enrolled students remain active, but new students must use the new code.`
      )
    ) {
      return;
    }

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
      setAdminEmail("");
      setAdminFullName("");
      await loadColleges();
    } catch (err: any) {
      setError(err.message || "Failed to create college admin");
    } finally {
      setCreatingAdmin(false);
    }
  };

  const totalPages = Math.ceil(total / pageSize) || 1;

  return (
    <div className="max-w-7xl mx-auto py-8 px-4 sm:px-6">
      {/* Subnav */}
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
            className="inline-flex items-center gap-2 px-4 py-2 bg-indigo-600 hover:bg-indigo-700 text-white rounded-xl text-sm font-semibold transition shadow-sm"
          >
            <span>+ Add Partner College</span>
          </button>
        </div>
      </div>

      {/* Notifications */}
      {error && (
        <div className="mb-6 p-4 bg-rose-50 border border-rose-200 text-rose-700 text-sm rounded-xl flex items-center justify-between">
          <span>{error}</span>
          <button onClick={() => setError(null)} className="text-xs font-bold underline">Dismiss</button>
        </div>
      )}
      {successMsg && (
        <div className="mb-6 p-4 bg-emerald-50 border border-emerald-200 text-emerald-800 text-sm rounded-xl flex items-center justify-between">
          <span>✓ {successMsg}</span>
          <button onClick={() => setSuccessMsg(null)} className="text-xs font-bold underline">Dismiss</button>
        </div>
      )}

      {/* Search & Filter Bar */}
      <div className="bg-white p-4 rounded-2xl border border-slate-200 shadow-xs mb-6 flex flex-col sm:flex-row items-center justify-between gap-3">
        <form onSubmit={handleSearchSubmit} className="flex items-center gap-2 w-full sm:w-auto flex-1">
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search by college name, city, or invite code..."
            className="w-full sm:max-w-md px-3.5 py-2 text-xs rounded-xl border border-slate-300 focus:outline-none focus:ring-2 focus:ring-indigo-500"
          />
          <button
            type="submit"
            className="px-4 py-2 bg-slate-900 hover:bg-slate-800 text-white text-xs font-semibold rounded-xl transition"
          >
            Search
          </button>
          {search && (
            <button
              type="button"
              onClick={() => { setSearch(""); setPage(1); loadColleges(); }}
              className="text-xs text-slate-500 hover:underline"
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
      <div className="bg-white rounded-2xl shadow-xs border border-slate-200 overflow-hidden">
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
                              onClick={() => handleRegenerateCode(college)}
                              className="px-2 py-1 text-[11px] text-indigo-600 hover:bg-indigo-50 rounded border border-indigo-200 transition font-medium"
                            >
                              {regeneratingId === college.id ? "..." : "🔄 Regenerate"}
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
                              className="px-2.5 py-1 text-slate-700 hover:bg-slate-100 border border-slate-200 rounded-lg font-medium transition"
                            >
                              Edit
                            </button>
                            <button
                              onClick={() => {
                                setSelectedCollegeForAdmin(college);
                                setProvisionedAdmin(null);
                              }}
                              className="px-2.5 py-1 text-indigo-700 bg-indigo-50 hover:bg-indigo-100 border border-indigo-200 rounded-lg font-semibold transition"
                            >
                              + Admin
                            </button>
                            <button
                              onClick={() => handleToggleStatus(college)}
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
                className="px-3 py-1.5 rounded-lg border border-slate-200 disabled:opacity-40 hover:bg-slate-50 transition"
              >
                &larr; Previous
              </button>
              <button
                disabled={page >= totalPages}
                onClick={() => setPage((p) => Math.min(totalPages, p + 1))}
                className="px-3 py-1.5 rounded-lg border border-slate-200 disabled:opacity-40 hover:bg-slate-50 transition"
              >
                Next &rarr;
              </button>
            </div>
          </div>
        )}
      </div>

      {/* Add College Modal */}
      {showAddCollege && (
        <div className="fixed inset-0 z-50 bg-slate-900/50 backdrop-blur-xs flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl max-w-md w-full p-6 shadow-xl border border-slate-200 animate-in fade-in">
            <h3 className="text-base font-bold text-slate-900 mb-1">Add Partner College</h3>
            <p className="text-xs text-slate-500 mb-4">
              Register a college institution and specify its initial student enrollment code.
            </p>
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
        <div className="fixed inset-0 z-50 bg-slate-900/50 backdrop-blur-xs flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl max-w-md w-full p-6 shadow-xl border border-slate-200 animate-in fade-in">
            <h3 className="text-base font-bold text-slate-900 mb-1">Edit Institution Details</h3>
            <p className="text-xs text-slate-500 mb-4">
              Update legal name or campus location for {editingCollege.name}.
            </p>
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
        <div className="fixed inset-0 z-50 bg-slate-900/50 backdrop-blur-xs flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl max-w-md w-full p-6 shadow-xl border border-slate-200 animate-in fade-in">
            <h3 className="text-base font-bold text-slate-900 mb-1">
              Provision College Administrator
            </h3>
            <p className="text-xs text-slate-500 mb-4">
              Assign an admin to <strong>{selectedCollegeForAdmin.name}</strong>. A one-time temporary password will be generated.
            </p>

            {provisionedAdmin ? (
              <div className="space-y-4">
                <div className="p-4 bg-emerald-50 border border-emerald-200 rounded-xl">
                  <span className="text-xs font-bold text-emerald-800 block mb-1">
                    ✓ Administrator Provisioned Successfully
                  </span>
                  <div className="text-xs text-slate-700 space-y-1">
                    <p><strong>Admin Name:</strong> {provisionedAdmin.full_name}</p>
                    <p><strong>Login Email:</strong> {provisionedAdmin.email}</p>
                    <div className="mt-3 p-3 bg-white rounded-lg border border-emerald-300">
                      <span className="text-[10px] text-slate-500 font-bold uppercase block">
                        One-Time Temporary Password:
                      </span>
                      <span className="font-mono text-sm font-bold text-emerald-900 select-all">
                        {provisionedAdmin.temporary_password}
                      </span>
                    </div>
                    <p className="text-[11px] text-amber-700 mt-2">
                      ⚠️ Copy this password now. It will not be shown again. The admin is forced to update it at first login.
                    </p>
                  </div>
                </div>
                <button
                  type="button"
                  onClick={() => setSelectedCollegeForAdmin(null)}
                  className="w-full py-2.5 bg-slate-900 hover:bg-slate-800 text-white text-xs font-bold rounded-xl transition"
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
    </div>
  );
}
