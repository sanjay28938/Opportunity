"use client";

import { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { authApi } from "@/lib/api";
import { setToken, setUser } from "@/lib/auth";
import Card from "@/components/ui/Card";
import Input from "@/components/ui/Input";
import Button from "@/components/ui/Button";
import AlertBanner from "@/components/ui/AlertBanner";
import { User, Mail, KeyRound, Lock, UserPlus, ArrowRight, ShieldCheck } from "lucide-react";

export default function SignupPage() {
  const router = useRouter();
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [collegeCode, setCollegeCode] = useState("");
  const [agreeConsent, setAgreeConsent] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);

    if (password.length < 8) {
      setError("Password must be at least 8 characters long.");
      return;
    }

    if (!collegeCode.trim()) {
      setError("Please enter your college invite code.");
      return;
    }

    if (!agreeConsent) {
      setError("You must acknowledge the academic data sharing consent to create an account.");
      return;
    }

    try {
      setLoading(true);
      // 1. Create account
      const newUser = await authApi.signup({
        full_name: fullName,
        email,
        password,
        college_code: collegeCode.trim().toUpperCase(),
        consent_given: agreeConsent,
      });

      // 2. Automatically log in to retrieve JWT
      const tokenResponse = await authApi.login({
        email,
        password,
      });

      setToken(tokenResponse.access_token);
      setUser(newUser);

      // 3. Direct new student to profile onboarding
      router.push("/onboarding");
    } catch (err: any) {
      setError(err.message || "Failed to create account. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-md mx-auto my-8 sm:my-12 px-4">
      <Card className="border-slate-200/90 shadow-xs" padding="lg">
        <div className="text-center mb-6">
          <div className="w-12 h-12 rounded-2xl bg-indigo-50 border border-indigo-100 flex items-center justify-center mx-auto mb-3 shadow-2xs">
            <UserPlus className="w-6 h-6 text-indigo-600" />
          </div>
          <h1 className="text-2xl font-extrabold text-slate-900 tracking-tight">
            Create your account
          </h1>
          <p className="text-xs sm:text-sm text-slate-500 mt-1">
            Start your personalized tech career journey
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
            type="text"
            label="Full Name"
            required
            maxLength={100}
            value={fullName}
            onChange={(e) => setFullName(e.target.value)}
            placeholder="Aarav Sharma"
            leftIcon={<User className="w-4 h-4 text-slate-400" />}
            autoComplete="name"
          />

          <Input
            type="email"
            label="College Email"
            required
            maxLength={255}
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            placeholder="student@college.edu.in"
            leftIcon={<Mail className="w-4 h-4 text-slate-400" />}
            autoComplete="email"
          />

          <Input
            type="text"
            label="College Invite Code"
            required
            maxLength={30}
            value={collegeCode}
            onChange={(e) => setCollegeCode(e.target.value)}
            placeholder="CAMPUS-2026"
            leftIcon={<KeyRound className="w-4 h-4 text-slate-400" />}
            helperText="Provided by your college administration or training cell."
            className="font-mono tracking-wider uppercase"
          />

          <Input
            type="password"
            label="Password"
            required
            minLength={8}
            maxLength={100}
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            placeholder="••••••••"
            leftIcon={<Lock className="w-4 h-4 text-slate-400" />}
            helperText="Between 8 and 100 characters"
            autoComplete="new-password"
          />

          {/* Academic Progress & Transparency Notice */}
          <div className="p-3.5 bg-slate-50 border border-slate-200/80 rounded-xl text-xs text-slate-600 space-y-1.5">
            <div className="flex items-center gap-1.5 font-bold text-slate-800">
              <ShieldCheck className="w-4 h-4 text-indigo-600 shrink-0" />
              <span>Academic Progress &amp; Transparency</span>
            </div>
            <p className="leading-relaxed">
              Your designated college administrator tracks domain readiness, test scores, and roadmaps to assist in placement training and mentoring. Platform administrators have system maintenance access. Your personal data is never sold or shared with third parties.
            </p>
          </div>

          <div className="flex items-start gap-2.5 pt-1">
            <input
              id="agreeConsent"
              type="checkbox"
              required
              checked={agreeConsent}
              onChange={(e) => setAgreeConsent(e.target.checked)}
              className="mt-1 h-4 w-4 rounded border-slate-300 text-indigo-600 focus:ring-indigo-500 cursor-pointer"
            />
            <label
              htmlFor="agreeConsent"
              className="text-xs text-slate-700 leading-snug cursor-pointer font-medium"
            >
              I understand that my college admin and the platform admin can see my domain, test scores and progress.
            </label>
          </div>

          <div className="pt-2">
            <Button
              type="submit"
              variant="primary"
              size="lg"
              isLoading={loading}
              disabled={loading || !agreeConsent}
              className="w-full"
              rightIcon={<ArrowRight className="w-4 h-4" />}
            >
              {loading ? "Creating account..." : "Sign Up"}
            </Button>
          </div>
        </form>

        <div className="mt-6 pt-4 border-t border-slate-100 text-center text-xs sm:text-sm text-slate-500">
          Already have an account?{" "}
          <Link
            href="/login"
            className="text-indigo-600 hover:text-indigo-700 hover:underline font-semibold"
          >
            Log in
          </Link>
        </div>
      </Card>
    </div>
  );
}
