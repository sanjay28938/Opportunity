"use client";

import { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { authApi, profileApi } from "@/lib/api";
import { clearSession, setUser } from "@/lib/auth";
import Card from "@/components/ui/Card";
import Input from "@/components/ui/Input";
import Button from "@/components/ui/Button";
import AlertBanner from "@/components/ui/AlertBanner";
import { Mail, Lock, ArrowRight, LogIn } from "lucide-react";

export default function LoginPage() {
  const router = useRouter();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);

    try {
      setLoading(true);
      // 1. Authenticate via BFF (sets HttpOnly access + rotating refresh cookies; no tokens stored in browser)
      const tokenResponse = await authApi.login({
        email,
        password,
      });

      // 2. Fetch authenticated user data via server-managed BFF session
      const currentUser = await authApi.getMe();
      setUser(currentUser);

      // 3. If must change password, route directly to change-password
      if (tokenResponse.must_change_password || currentUser.must_change_password) {
        router.push("/change-password");
        return;
      }

      // 4. Role-based landing pages
      if (currentUser.role === "head_admin") {
        router.push("/admin");
        return;
      }
      if (currentUser.role === "college_admin") {
        router.push("/college/dashboard");
        return;
      }
      if (currentUser.role === "hr") {
        router.push("/hr/dashboard");
        return;
      }
      if (currentUser.role === "hr_pending") {
        router.push("/hr/pending");
        return;
      }

      if (
        currentUser.role === "student" &&
        (tokenResponse.admission_status || currentUser.admission_status || "APPROVED") !== "APPROVED"
      ) {
        router.push("/pending-approval");
        return;
      }

      // 5. Route student based on profile status
      const existingProfile = await profileApi.getProfile().catch(() => null);
      if (existingProfile) {
        router.push("/dashboard");
      } else {
        router.push("/onboarding");
      }
    } catch (err: any) {
      clearSession();
      setError(err.message || "Invalid email or password. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-md mx-auto mt-8 sm:mt-12 px-4">
      <Card className="border-slate-200/90 shadow-xs" padding="lg">
        <div className="text-center mb-6">
          <div className="w-12 h-12 rounded-2xl bg-indigo-50 border border-indigo-100 flex items-center justify-center mx-auto mb-3 shadow-2xs">
            <LogIn className="w-6 h-6 text-indigo-600" />
          </div>
          <h1 className="text-2xl font-extrabold text-slate-900 tracking-tight">
            Welcome back
          </h1>
          <p className="text-xs sm:text-sm text-slate-500 mt-1">
            Sign in to access your roadmaps and profile
          </p>
        </div>

        {error && (
          <div className="mb-4">
            <AlertBanner variant="error" onDismiss={() => setError(null)}>
              {error}
            </AlertBanner>
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4">
          <Input
            type="email"
            label="Email"
            required
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            placeholder="student@college.edu.in"
            leftIcon={<Mail className="w-4 h-4 text-slate-400" />}
            autoComplete="email"
          />

          <Input
            type="password"
            label="Password"
            required
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            placeholder="••••••••"
            leftIcon={<Lock className="w-4 h-4 text-slate-400" />}
            autoComplete="current-password"
          />

          <div className="flex justify-end">
            <Link
              href="/forgot-password"
              className="text-xs font-semibold text-indigo-600 hover:text-indigo-700 hover:underline focus:outline-none focus:ring-2 focus:ring-indigo-400 rounded"
            >
              Forgot password?
            </Link>
          </div>

          <div className="pt-2">
            <Button
              type="submit"
              variant="primary"
              size="lg"
              isLoading={loading}
              className="w-full"
              rightIcon={<ArrowRight className="w-4 h-4" />}
            >
              {loading ? "Signing in..." : "Log In"}
            </Button>
          </div>
        </form>

        <div className="mt-6 pt-4 border-t border-slate-100 text-center text-xs sm:text-sm text-slate-500">
          Don&apos;t have an account yet?{" "}
          <Link
            href="/signup"
            className="text-indigo-600 hover:text-indigo-700 hover:underline font-semibold"
          >
            Create one now
          </Link>
        </div>
      </Card>
    </div>
  );
}
