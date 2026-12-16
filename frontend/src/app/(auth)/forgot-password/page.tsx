"use client";

import { useState } from "react";
import Link from "next/link";
import { authApi } from "@/lib/api";
import Card from "@/components/ui/Card";
import Input from "@/components/ui/Input";
import Button from "@/components/ui/Button";
import AlertBanner from "@/components/ui/AlertBanner";
import { ArrowLeft, ArrowRight, CheckCircle2, KeyRound, Mail } from "lucide-react";

const GENERIC_SUCCESS_MESSAGE =
  "If an account exists for that email, password reset instructions have been issued.";

export default function ForgotPasswordPage() {
  const [email, setEmail] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [submittedMessage, setSubmittedMessage] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setSubmittedMessage(null);

    const trimmedEmail = email.trim();
    if (!trimmedEmail) {
      setError("Please enter your email address.");
      return;
    }

    try {
      setLoading(true);
      const res = await authApi.requestPasswordReset(trimmedEmail);
      setSubmittedMessage(res?.detail || GENERIC_SUCCESS_MESSAGE);
    } catch (err: any) {
      setError(
        err?.message ||
          "Password reset is temporarily unavailable. Please try again shortly."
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
            <KeyRound className="w-6 h-6 text-indigo-600" />
          </div>
          <h1 className="text-2xl font-extrabold text-slate-900 tracking-tight">
            Reset your password
          </h1>
          <p className="text-xs sm:text-sm text-slate-500 mt-1">
            Enter your registered email to receive single-use reset instructions.
          </p>
        </div>

        {error && (
          <div className="mb-4">
            <AlertBanner variant="error" onDismiss={() => setError(null)}>
              {error}
            </AlertBanner>
          </div>
        )}

        {submittedMessage && (
          <div className="mb-4">
            <AlertBanner variant="success" title="Request Received">
              <div className="space-y-2">
                <p className="flex items-start gap-2">
                  <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0 mt-0.5" />
                  <span>{submittedMessage}</span>
                </p>
                <p className="text-xs text-emerald-900">
                  Reset links expire after 30 minutes and can only be used once. If your campus uses administrator-assisted recovery, contact your college administrator.
                </p>
              </div>
            </AlertBanner>
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4">
          <Input
            type="email"
            label="Email Address"
            required
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            placeholder="student@college.edu.in"
            leftIcon={<Mail className="w-4 h-4 text-slate-400" />}
            autoComplete="email"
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
              {loading ? "Sending instructions..." : "Send Reset Instructions"}
            </Button>
          </div>
        </form>

        <div className="mt-6 pt-4 border-t border-slate-100 flex flex-wrap items-center justify-between gap-2 text-xs sm:text-sm text-slate-500">
          <Link
            href="/login"
            className="inline-flex items-center gap-1 text-slate-600 hover:text-indigo-600 font-medium"
          >
            <ArrowLeft className="w-3.5 h-3.5" />
            <span>Back to Log In</span>
          </Link>
          <Link
            href="/reset-password"
            className="text-indigo-600 hover:text-indigo-700 hover:underline font-semibold"
          >
            Already have a reset token?
          </Link>
        </div>
      </Card>
    </div>
  );
}
