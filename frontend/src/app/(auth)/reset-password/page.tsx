"use client";

import { Suspense, useEffect, useState } from "react";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { authApi } from "@/lib/api";
import { clearSession } from "@/lib/auth";
import Card from "@/components/ui/Card";
import Input from "@/components/ui/Input";
import Button from "@/components/ui/Button";
import AlertBanner from "@/components/ui/AlertBanner";
import { ArrowLeft, ArrowRight, CheckCircle2, KeyRound, Lock, ShieldCheck } from "lucide-react";

function ResetPasswordForm() {
  const searchParams = useSearchParams();
  const [token, setToken] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [completed, setCompleted] = useState(false);

  useEffect(() => {
    const queryToken = searchParams.get("token");
    if (queryToken && queryToken.trim()) {
      setToken(queryToken.trim());
      // Scrub reset token from browser URL bar/history without touching web storage.
      if (typeof window !== "undefined") {
        window.history.replaceState({}, "", "/reset-password");
      }
    }
  }, [searchParams]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);

    const trimmedToken = token.trim();
    if (!trimmedToken) {
      setError("Please enter the single-use reset token from your reset link.");
      return;
    }

    if (newPassword.length < 8) {
      setError("New password must be at least 8 characters long.");
      return;
    }

    if (new TextEncoder().encode(newPassword).length > 72) {
      setError("New password cannot exceed 72 UTF-8 bytes.");
      return;
    }

    if (newPassword !== confirmPassword) {
      setError("New passwords do not match.");
      return;
    }

    try {
      setLoading(true);
      await authApi.confirmPasswordReset(trimmedToken, newPassword);
      clearSession();
      setToken("");
      setNewPassword("");
      setConfirmPassword("");
      setCompleted(true);
    } catch (err: any) {
      setError(
        err?.message ||
          "Invalid or expired password reset token. Please request a new reset link."
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-md mx-auto mt-8 sm:mt-12 px-4">
      <Card className="border-slate-200/90 shadow-xs" padding="lg">
        <div className="text-center mb-6">
          <div className="w-12 h-12 rounded-2xl bg-indigo-50 border border-indigo-100 flex items-center justify-center mx-auto mb-3 shadow-2xs">
            <ShieldCheck className="w-6 h-6 text-indigo-600" />
          </div>
          <h1 className="text-2xl font-extrabold text-slate-900 tracking-tight">
            Set a new password
          </h1>
          <p className="text-xs sm:text-sm text-slate-500 mt-1">
            Confirm your single-use reset token and choose a strong password.
          </p>
        </div>

        {error && (
          <div className="mb-4">
            <AlertBanner variant="error" onDismiss={() => setError(null)}>
              {error}
            </AlertBanner>
          </div>
        )}

        {completed ? (
          <div className="space-y-4">
            <AlertBanner variant="success" title="Password Updated">
              <p className="flex items-start gap-2">
                <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0 mt-0.5" />
                <span>
                  Your password has been updated and all previous sessions have been signed out. Please sign in with your new password.
                </span>
              </p>
            </AlertBanner>
            <Link
              href="/login"
              className="w-full inline-flex items-center justify-center gap-2 rounded-xl bg-indigo-600 hover:bg-indigo-700 px-4 py-2.5 text-sm font-semibold text-white transition shadow-xs"
            >
              <span>Continue to Log In</span>
              <ArrowRight className="w-4 h-4" />
            </Link>
          </div>
        ) : (
          <form onSubmit={handleSubmit} className="space-y-4">
            <Input
              type="password"
              label="Reset Token"
              required
              value={token}
              onChange={(e) => setToken(e.target.value)}
              placeholder="Paste single-use reset token"
              leftIcon={<KeyRound className="w-4 h-4 text-slate-400" />}
              autoComplete="one-time-code"
            />

            <Input
              type="password"
              label="New Password"
              required
              value={newPassword}
              onChange={(e) => setNewPassword(e.target.value)}
              placeholder="At least 8 characters"
              leftIcon={<Lock className="w-4 h-4 text-slate-400" />}
              autoComplete="new-password"
              helperText="8 to 72 UTF-8 bytes; avoid common passwords."
            />

            <Input
              type="password"
              label="Confirm New Password"
              required
              value={confirmPassword}
              onChange={(e) => setConfirmPassword(e.target.value)}
              placeholder="Re-enter new password"
              leftIcon={<Lock className="w-4 h-4 text-slate-400" />}
              autoComplete="new-password"
            />

            <div className="pt-1">
              <Button
                type="submit"
                variant="primary"
                size="lg"
                isLoading={loading}
                className="w-full"
                rightIcon={<ArrowRight className="w-4 h-4" />}
              >
                {loading ? "Updating password..." : "Update Password"}
              </Button>
            </div>
          </form>
        )}

        <div className="mt-6 pt-4 border-t border-slate-100 flex flex-wrap items-center justify-between gap-2 text-xs sm:text-sm text-slate-500">
          <Link
            href="/login"
            className="inline-flex items-center gap-1 text-slate-600 hover:text-indigo-600 font-medium"
          >
            <ArrowLeft className="w-3.5 h-3.5" />
            <span>Back to Log In</span>
          </Link>
          <Link
            href="/forgot-password"
            className="text-indigo-600 hover:text-indigo-700 hover:underline font-semibold"
          >
            Request a new token
          </Link>
        </div>
      </Card>
    </div>
  );
}

export default function ResetPasswordPage() {
  return (
    <Suspense
      fallback={
        <div className="max-w-md mx-auto mt-12 px-4 text-center text-sm text-slate-500">
          Loading password reset...
        </div>
      }
    >
      <ResetPasswordForm />
    </Suspense>
  );
}
