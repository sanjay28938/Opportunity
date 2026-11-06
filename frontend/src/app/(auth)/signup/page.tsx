"use client";

import { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { authApi } from "@/lib/api";
import { setToken, setUser } from "@/lib/auth";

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
    <div className="max-w-md mx-auto mt-6 bg-white p-8 rounded-2xl shadow-sm border border-slate-200">
      <div className="text-center mb-6">
        <h1 className="text-2xl font-bold text-slate-900">Create your account</h1>
        <p className="text-sm text-slate-500 mt-1">
          Start your personalized tech career journey
        </p>
      </div>

      {error && (
        <div className="mb-4 p-3.5 bg-rose-50 border border-rose-200 text-rose-700 text-sm rounded-lg">
          {error}
        </div>
      )}

      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label className="block text-sm font-medium text-slate-700 mb-1">
            Full Name
          </label>
          <input
            type="text"
            required
            maxLength={100}
            value={fullName}
            onChange={(e) => setFullName(e.target.value)}
            placeholder="Aarav Sharma"
            className="w-full px-3.5 py-2.5 rounded-lg border border-slate-300 focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 text-slate-900 text-sm"
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-slate-700 mb-1">
            College Email
          </label>
          <input
            type="email"
            required
            maxLength={255}
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            placeholder="student@college.edu.in"
            className="w-full px-3.5 py-2.5 rounded-lg border border-slate-300 focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 text-slate-900 text-sm"
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-slate-700 mb-1">
            College Invite Code
          </label>
          <input
            type="text"
            required
            maxLength={30}
            value={collegeCode}
            onChange={(e) => setCollegeCode(e.target.value)}
            placeholder="CAMPUS-2026"
            className="w-full px-3.5 py-2.5 rounded-lg border border-slate-300 focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 text-slate-900 text-sm font-mono tracking-wider uppercase"
          />
          <p className="text-xs text-slate-400 mt-1">Provided by your college administration or training cell.</p>
        </div>

        <div>
          <label className="block text-sm font-medium text-slate-700 mb-1">
            Password
          </label>
          <input
            type="password"
            required
            minLength={8}
            maxLength={100}
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            placeholder="••••••••"
            className="w-full px-3.5 py-2.5 rounded-lg border border-slate-300 focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 text-slate-900 text-sm"
          />
          <p className="text-xs text-slate-400 mt-1">Between 8 and 100 characters</p>
        </div>

        {/* Draft Privacy Notice */}
        <div className="p-3 bg-slate-50 border border-slate-200 rounded-lg text-xs text-slate-600 space-y-1.5">
          <p className="font-semibold text-slate-800">Academic Progress & Transparency</p>
          <p>
            Your designated college administrator tracks domain readiness, test scores, and roadmaps to assist in placement training and mentoring. Platform administrators have system maintenance access. Your personal data is never sold or shared with third parties.
          </p>
        </div>

        <div className="flex items-start gap-2 pt-1">
          <input
            id="agreeConsent"
            type="checkbox"
            required
            checked={agreeConsent}
            onChange={(e) => setAgreeConsent(e.target.checked)}
            className="mt-1 h-4 w-4 rounded border-slate-300 text-indigo-600 focus:ring-indigo-500 cursor-pointer"
          />
          <label htmlFor="agreeConsent" className="text-xs text-slate-700 leading-snug cursor-pointer font-medium">
            I understand that my college admin and the platform admin can see my domain, test scores and progress.
          </label>
        </div>

        <button
          type="submit"
          disabled={loading || !agreeConsent}
          className="w-full py-2.5 px-4 bg-indigo-600 hover:bg-indigo-700 text-white font-medium rounded-lg text-sm transition-colors shadow-sm disabled:opacity-60 disabled:cursor-not-allowed"
        >
          {loading ? "Creating account..." : "Sign Up"}
        </button>
      </form>


      <div className="mt-6 text-center text-sm text-slate-500">
        Already have an account?{" "}
        <Link href="/login" className="text-indigo-600 hover:underline font-medium">
          Log in
        </Link>
      </div>
    </div>
  );
}
