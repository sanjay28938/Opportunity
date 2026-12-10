"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { authApi } from "@/lib/api";
import { clearSession, getUser, setToken, setUser, syncServerSession } from "@/lib/auth";
import Card from "@/components/ui/Card";
import Input from "@/components/ui/Input";
import Button from "@/components/ui/Button";
import AlertBanner from "@/components/ui/AlertBanner";
import { KeyRound, Lock, ArrowRight } from "lucide-react";

export default function ChangePasswordPage() {
  const router = useRouter();
  const [currentPassword, setCurrentPassword] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);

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
      const res = await authApi.changePassword({
        current_password: currentPassword,
        new_password: newPassword,
      });

      if (res.access_token) {
        await syncServerSession(res.access_token);
        setToken(res.access_token);
      }

      setSuccess(true);

      // Refresh current user
      const updatedUser = await authApi.getMe();
      setUser(updatedUser);

      setTimeout(() => {
        if (updatedUser.role === "head_admin") {
          router.push("/admin/colleges");
        } else if (updatedUser.role === "college_admin") {
          router.push("/college/dashboard");
        } else {
          router.push("/dashboard");
        }
      }, 1200);
    } catch (err: any) {
      clearSession();
      setError(err.message || "Failed to update password. Please verify your current password.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-md mx-auto my-8 sm:my-12 px-4">
      <Card className="border-slate-200/90 shadow-xs" padding="lg">
        <div className="text-center mb-6">
          <div className="w-12 h-12 rounded-2xl bg-amber-50 border border-amber-100 flex items-center justify-center mx-auto mb-3 shadow-2xs">
            <KeyRound className="w-6 h-6 text-amber-600" />
          </div>
          <h1 className="text-2xl font-extrabold text-slate-900 tracking-tight">
            Change Password
          </h1>
          <p className="text-xs sm:text-sm text-slate-500 mt-1">
            Please update your temporary or current password to continue.
          </p>
        </div>

        {error && (
          <div className="mb-4">
            <AlertBanner variant="error" onDismiss={() => setError(null)}>
              {error}
            </AlertBanner>
          </div>
        )}

        {success && (
          <div className="mb-4">
            <AlertBanner variant="success">
              Password updated successfully! Redirecting...
            </AlertBanner>
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4">
          <Input
            type="password"
            label="Current / Temporary Password"
            required
            value={currentPassword}
            onChange={(e) => setCurrentPassword(e.target.value)}
            placeholder="••••••••"
            leftIcon={<Lock className="w-4 h-4 text-slate-400" />}
            autoComplete="current-password"
          />

          <Input
            type="password"
            label="New Password"
            required
            minLength={8}
            maxLength={72}
            value={newPassword}
            onChange={(e) => setNewPassword(e.target.value)}
            placeholder="••••••••"
            leftIcon={<Lock className="w-4 h-4 text-slate-400" />}
            helperText="Between 8 and 72 bytes"
            autoComplete="new-password"
          />

          <Input
            type="password"
            label="Confirm New Password"
            required
            minLength={8}
            maxLength={72}
            value={confirmPassword}
            onChange={(e) => setConfirmPassword(e.target.value)}
            placeholder="••••••••"
            leftIcon={<Lock className="w-4 h-4 text-slate-400" />}
            autoComplete="new-password"
          />

          <div className="pt-2">
            <Button
              type="submit"
              variant="primary"
              size="lg"
              isLoading={loading}
              disabled={loading || success}
              className="w-full"
              rightIcon={<ArrowRight className="w-4 h-4" />}
            >
              {loading ? "Updating..." : "Set New Password"}
            </Button>
          </div>
        </form>
      </Card>
    </div>
  );
}
