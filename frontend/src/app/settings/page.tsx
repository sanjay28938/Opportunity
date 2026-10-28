"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { authApi } from "@/lib/api";
import { isAuthenticated, clearSession, getUser } from "@/lib/auth";
import { User } from "@/types";

export default function SettingsPage() {
  const router = useRouter();
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);
  const [isDeleting, setIsDeleting] = useState(false);
  const [showConfirmModal, setShowConfirmModal] = useState(false);
  const [confirmInput, setConfirmInput] = useState("");
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!isAuthenticated()) {
      router.push("/login");
      return;
    }

    const fetchUser = async () => {
      try {
        setLoading(true);
        const cached = getUser();
        if (cached) {
          setUser(cached);
        } else {
          const remote = await authApi.getMe();
          setUser(remote);
        }
      } catch (err: any) {
        if (err.status === 401) {
          router.push("/login");
        }
      } finally {
        setLoading(false);
      }
    };

    fetchUser();
  }, [router]);

  const handleDeleteAccount = async () => {
    if (confirmInput.trim() !== "DELETE") {
      return;
    }

    try {
      setIsDeleting(true);
      setError(null);
      await authApi.deleteMe();
      clearSession();
      // Store deletion message in sessionStorage to show alert on landing page
      if (typeof window !== "undefined") {
        sessionStorage.setItem(
          "deletion_notice",
          "Your account and all associated data have been permanently deleted."
        );
      }
      router.push("/?deleted=true");
    } catch (err: any) {
      setError(
        err.message || "Failed to delete account. Please try again or contact support."
      );
      setIsDeleting(false);
    }
  };

  if (loading) {
    return (
      <div className="max-w-xl mx-auto py-24 text-center">
        <div className="w-10 h-10 border-4 border-indigo-200 border-t-indigo-600 rounded-full animate-spin mx-auto mb-4" />
        <p className="text-slate-500 font-medium text-sm">Loading settings...</p>
      </div>
    );
  }

  return (
    <div className="max-w-2xl mx-auto py-8 px-4 pb-24">
      {/* Breadcrumb */}
      <div className="mb-6">
        <Link
          href="/dashboard"
          className="text-xs font-semibold text-slate-500 hover:text-indigo-600 transition-colors inline-flex items-center gap-1.5"
        >
          &larr; Back to Dashboard
        </Link>
      </div>

      <h1 className="text-3xl font-extrabold text-slate-900 tracking-tight mb-2">
        Account Settings
      </h1>
      <p className="text-sm text-slate-500 mb-8">
        Manage your profile details, privacy preferences, and account lifecycle.
      </p>

      {/* Account Info Card */}
      <div className="bg-white rounded-2xl border border-slate-200 p-6 sm:p-7 shadow-sm mb-8 space-y-4">
        <h2 className="text-base font-bold text-slate-900">Account Information</h2>
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-xs">
          <div className="p-3 bg-slate-50 rounded-xl">
            <span className="text-slate-500 block mb-0.5">Full Name</span>
            <span className="font-semibold text-slate-900 text-sm">
              {user?.full_name || "Student"}
            </span>
          </div>
          <div className="p-3 bg-slate-50 rounded-xl">
            <span className="text-slate-500 block mb-0.5">Email Address</span>
            <span className="font-semibold text-slate-900 text-sm">
              {user?.email}
            </span>
          </div>
        </div>

        <div className="pt-2 flex items-center justify-between text-xs text-slate-500">
          <span>Member since {user?.created_at ? new Date(user.created_at).toLocaleDateString() : "2026"}</span>
          <Link
            href="/profile"
            className="font-semibold text-indigo-600 hover:text-indigo-700"
          >
            Update Student Profile &rarr;
          </Link>
        </div>
      </div>

      {/* Privacy Notice Card */}
      <div className="bg-slate-50 rounded-2xl border border-slate-200 p-6 mb-8 text-xs text-slate-600 leading-relaxed">
        <h3 className="font-bold text-slate-900 text-sm mb-1">Data Privacy & Rights</h3>
        <p className="mb-3">
          We use your profile data strictly to calculate your career roadmap. We never sell your data or share it with recruiters without your explicit permission.
        </p>
        <Link
          href="/privacy"
          className="text-indigo-600 font-semibold hover:underline"
        >
          Read our complete Privacy Policy &rarr;
        </Link>
      </div>

      {/* Danger Zone: Account Deletion */}
      <div className="bg-white rounded-2xl border border-rose-200 p-6 sm:p-7 shadow-sm space-y-4">
        <div className="flex items-center gap-2 pb-3 border-b border-rose-100">
          <span className="text-lg">⚠️</span>
          <h2 className="text-base font-bold text-rose-900">Danger Zone</h2>
        </div>

        <div>
          <h4 className="font-bold text-slate-900 text-sm mb-1">
            Permanently Delete Account
          </h4>
          <p className="text-xs text-slate-600 leading-relaxed mb-4">
            Once you delete your account, there is no going back. This action
            permanently removes your account, academic profile, all generated
            plans, and all completed progress steps from our database in one
            irreversible transaction.
          </p>

          {error && (
            <div className="p-3 mb-4 bg-rose-50 border border-rose-200 text-rose-800 rounded-xl text-xs">
              {error}
            </div>
          )}

          <button
            onClick={() => setShowConfirmModal(true)}
            className="px-4 py-2.5 rounded-xl bg-rose-600 hover:bg-rose-700 text-white font-bold text-xs transition-colors shadow-sm"
          >
            Delete my account
          </button>
        </div>
      </div>

      {/* Confirmation Modal */}
      {showConfirmModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-sm p-4">
          <div className="bg-white rounded-2xl max-w-md w-full p-6 sm:p-7 border border-slate-200 shadow-2xl space-y-4">
            <div className="flex items-center gap-2 text-rose-600">
              <span className="text-2xl">⚠️</span>
              <h3 className="text-lg font-bold text-slate-900">
                Are you absolutely sure?
              </h3>
            </div>

            <p className="text-xs text-slate-600 leading-relaxed">
              This action cannot be undone. All your student profile data, career plans, and step progress will be permanently erased immediately.
            </p>

            <div className="space-y-2">
              <label className="block text-xs font-semibold text-slate-700">
                Please type <strong className="text-rose-600">DELETE</strong> to confirm:
              </label>
              <input
                type="text"
                value={confirmInput}
                onChange={(e) => setConfirmInput(e.target.value)}
                placeholder="DELETE"
                className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm focus:ring-2 focus:ring-rose-500 focus:outline-none"
              />
            </div>

            <div className="pt-3 flex items-center justify-end gap-3">
              <button
                type="button"
                onClick={() => {
                  setShowConfirmModal(false);
                  setConfirmInput("");
                }}
                disabled={isDeleting}
                className="px-4 py-2 text-xs font-semibold text-slate-600 hover:text-slate-800 rounded-lg hover:bg-slate-100 transition-colors"
              >
                Cancel
              </button>
              <button
                type="button"
                onClick={handleDeleteAccount}
                disabled={confirmInput.trim() !== "DELETE" || isDeleting}
                className="px-4 py-2 text-xs font-bold text-white bg-rose-600 hover:bg-rose-700 rounded-lg disabled:opacity-40 transition-colors shadow-sm flex items-center gap-2"
              >
                {isDeleting && (
                  <span className="w-3.5 h-3.5 border-2 border-white border-t-transparent rounded-full animate-spin" />
                )}
                Permanently Delete
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
