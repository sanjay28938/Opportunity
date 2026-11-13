"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { authApi } from "@/lib/api";
import { isAuthenticated, clearSession, getUser } from "@/lib/auth";
import { User } from "@/types";
import Card from "@/components/ui/Card";
import Button from "@/components/ui/Button";
import AlertBanner from "@/components/ui/AlertBanner";
import ConfirmModal from "@/components/ui/ConfirmModal";
import { ArrowLeft, ArrowRight, AlertTriangle, Shield, User as UserIcon } from "lucide-react";

export default function SettingsPage() {
  const router = useRouter();
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);
  const [isDeleting, setIsDeleting] = useState(false);
  const [showConfirmModal, setShowConfirmModal] = useState(false);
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
      setShowConfirmModal(false);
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
          <ArrowLeft className="w-3.5 h-3.5" />
          <span>Back to Dashboard</span>
        </Link>
      </div>

      <h1 className="text-3xl font-extrabold text-slate-900 tracking-tight mb-2">
        Account Settings
      </h1>
      <p className="text-sm text-slate-500 mb-8">
        Manage your profile details, privacy preferences, and account lifecycle.
      </p>

      {/* Account Info Card */}
      <Card className="border-slate-200/90 shadow-xs mb-8" padding="md">
        <div className="flex items-center gap-2 mb-4">
          <div className="p-2 rounded-xl bg-indigo-50 border border-indigo-100 text-indigo-600">
            <UserIcon className="w-4 h-4" />
          </div>
          <h2 className="text-base font-bold text-slate-900">Account Information</h2>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-xs">
          <div className="p-3.5 bg-slate-50/80 rounded-xl border border-slate-200/80">
            <span className="text-slate-400 font-bold uppercase tracking-wider text-[10px] block mb-1">
              Full Name
            </span>
            <span className="font-bold text-slate-900 text-sm">
              {user?.full_name || "Student"}
            </span>
          </div>
          <div className="p-3.5 bg-slate-50/80 rounded-xl border border-slate-200/80">
            <span className="text-slate-400 font-bold uppercase tracking-wider text-[10px] block mb-1">
              Email Address
            </span>
            <span className="font-bold text-slate-900 text-sm">
              {user?.email}
            </span>
          </div>
        </div>

        <div className="pt-4 mt-2 border-t border-slate-100 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-2 text-xs text-slate-500">
          <span>Member since {user?.created_at ? new Date(user.created_at).toLocaleDateString() : "2026"}</span>
          <Link
            href="/profile"
            className="font-bold text-indigo-600 hover:text-indigo-700 inline-flex items-center gap-1 hover:underline"
          >
            <span>Update Student Profile</span>
            <ArrowRight className="w-3.5 h-3.5" />
          </Link>
        </div>
      </Card>

      {/* Privacy Notice Card */}
      <div className="p-5 sm:p-6 rounded-2xl bg-slate-50/80 border border-slate-200/80 mb-8 text-xs text-slate-600 leading-relaxed shadow-2xs">
        <div className="flex items-center gap-2 mb-2">
          <div className="p-1.5 rounded-lg bg-indigo-50 border border-indigo-100 text-indigo-600">
            <Shield className="w-4 h-4" />
          </div>
          <h3 className="font-bold text-slate-900 text-sm">Data Privacy &amp; Rights</h3>
        </div>
        <p className="mb-3 text-slate-600 leading-relaxed">
          We use your profile data strictly to calculate your career roadmap. We never sell your data or share it with recruiters without your explicit permission.
        </p>
        <Link
          href="/privacy"
          className="text-indigo-600 font-bold hover:text-indigo-700 inline-flex items-center gap-1 hover:underline"
        >
          <span>Read our complete Privacy Policy</span>
          <ArrowRight className="w-3.5 h-3.5" />
        </Link>
      </div>

      {/* Danger Zone: Account Deletion */}
      <Card variant="danger" className="border-rose-200/90 shadow-xs space-y-4" padding="md">
        <div className="flex items-center gap-2 pb-3 border-b border-rose-100">
          <div className="p-1.5 rounded-lg bg-rose-50 border border-rose-200 text-rose-600">
            <AlertTriangle className="w-4 h-4" />
          </div>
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
            <div className="mb-4">
              <AlertBanner variant="error" onDismiss={() => setError(null)}>
                {error}
              </AlertBanner>
            </div>
          )}

          <Button
            type="button"
            variant="danger"
            size="sm"
            onClick={() => setShowConfirmModal(true)}
          >
            Delete my account
          </Button>
        </div>
      </Card>

      {/* Accessible Confirmation Modal from Design System */}
      <ConfirmModal
        isOpen={showConfirmModal}
        onClose={() => {
          if (!isDeleting) {
            setShowConfirmModal(false);
          }
        }}
        onConfirm={handleDeleteAccount}
        title="Are you absolutely sure?"
        description={
          <p className="text-xs sm:text-sm text-slate-600 leading-relaxed">
            This action cannot be undone. All your student profile data, career plans, and step progress will be permanently erased immediately.
          </p>
        }
        confirmLabel="Permanently Delete"
        cancelLabel="Cancel"
        intent="danger"
        isLoading={isDeleting}
        requiredConfirmationText="DELETE"
      />
    </div>
  );
}
