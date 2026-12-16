"use client";

import { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { authApi, recruitmentApi } from "@/lib/api";
import { clearSession, setUser } from "@/lib/auth";
import Card from "@/components/ui/Card";
import Input from "@/components/ui/Input";
import Button from "@/components/ui/Button";
import AlertBanner from "@/components/ui/AlertBanner";
import {
  User,
  Mail,
  KeyRound,
  Lock,
  UserPlus,
  ArrowRight,
  ShieldCheck,
  Building2,
  GraduationCap,
  Globe,
  Phone,
  Briefcase,
  CheckCircle2,
} from "lucide-react";

export default function SignupPage() {
  const router = useRouter();
  const [accountType, setAccountType] = useState<"student" | "hr">("student");

  // Student form state
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [universityRegNo, setUniversityRegNo] = useState("");
  const [password, setPassword] = useState("");
  const [collegeCode, setCollegeCode] = useState("");
  const [agreeConsent, setAgreeConsent] = useState(false);

  // HR form state
  const [hrName, setHrName] = useState("");
  const [hrEmail, setHrEmail] = useState("");
  const [hrPassword, setHrPassword] = useState("");
  const [companyName, setCompanyName] = useState("");
  const [companyWebsite, setCompanyWebsite] = useState("");
  const [contactPhone, setContactPhone] = useState("");
  const [industry, setIndustry] = useState("");
  const [hrAgreeConsent, setHrAgreeConsent] = useState(false);
  const [hrSubmitted, setHrSubmitted] = useState(false);

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleStudentSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);

    if (password.length < 8) {
      setError("Password must be at least 8 characters long.");
      return;
    }

    if (new TextEncoder().encode(password).length > 72) {
      setError("Password cannot exceed 72 UTF-8 bytes.");
      return;
    }

    if (!universityRegNo.trim() || universityRegNo.trim().length < 2) {
      setError("Please enter your university registration number.");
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
      const newUser = await authApi.signup({
        full_name: fullName.trim(),
        email: email.trim(),
        university_registration_number: universityRegNo.trim().toUpperCase(),
        password,
        college_code: collegeCode.trim().toUpperCase(),
        consent_given: agreeConsent,
      });

      await authApi.login({
        email: email.trim(),
        password,
      });

      const currentUser = await authApi.getMe().catch(() => newUser);
      setUser(currentUser);
      if (currentUser.admission_status && currentUser.admission_status !== "APPROVED") {
        router.push("/pending-approval");
      } else {
        router.push("/onboarding");
      }
    } catch (err: any) {
      clearSession();
      setError(err.message || "Failed to create student account. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  const handleHrSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);

    if (hrPassword.length < 8) {
      setError("Password must be at least 8 characters long.");
      return;
    }

    if (new TextEncoder().encode(hrPassword).length > 72) {
      setError("Password cannot exceed 72 UTF-8 bytes.");
      return;
    }

    if (!companyName.trim()) {
      setError("Please specify your company name.");
      return;
    }

    if (!hrAgreeConsent) {
      setError("You must acknowledge the privacy consent to submit an HR access request.");
      return;
    }

    try {
      setLoading(true);
      await recruitmentApi.hrSignup({
        name: hrName.trim(),
        email: hrEmail.trim(),
        password: hrPassword,
        company_name: companyName.trim(),
        company_website: companyWebsite.trim() || undefined,
        contact_phone: contactPhone.trim() || undefined,
        industry: industry.trim() || undefined,
        consent_given: hrAgreeConsent,
      });

      setHrSubmitted(true);
    } catch (err: any) {
      setError(err.message || "Failed to submit HR access request. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  if (hrSubmitted) {
    return (
      <div className="max-w-md mx-auto my-8 sm:my-12 px-4">
        <Card className="border-slate-200/90 shadow-xs text-center" padding="lg">
          <div className="w-14 h-14 rounded-2xl bg-emerald-50 border border-emerald-100 flex items-center justify-center mx-auto mb-4">
            <CheckCircle2 className="w-8 h-8 text-emerald-600" />
          </div>
          <h1 className="text-2xl font-extrabold text-slate-900 tracking-tight">
            Registration Submitted!
          </h1>
          <p className="text-sm text-slate-600 mt-2 leading-relaxed">
            Thank you, <span className="font-semibold text-slate-900">{hrName}</span>. Your HR recruitment access request for <span className="font-semibold text-slate-900">{companyName}</span> has been submitted to OpportunityAI Campus Placement Administrators.
          </p>
          <div className="mt-4 p-3 bg-slate-50 border border-slate-200/80 rounded-xl text-xs text-slate-600 text-left">
            <p className="font-semibold text-slate-800 mb-1">What happens next?</p>
            <ul className="list-disc list-inside space-y-1">
              <li>Our team reviews official employer credentials.</li>
              <li>Once verified, your account is upgraded to Recruiter status.</li>
              <li>You can sign in anytime to monitor your verification state.</li>
            </ul>
          </div>
          <div className="mt-6">
            <Link href="/login">
              <Button variant="primary" size="lg" className="w-full">
                Return to Login
              </Button>
            </Link>
          </div>
        </Card>
      </div>
    );
  }

  return (
    <div className="max-w-md mx-auto my-8 sm:my-12 px-4">
      <Card className="border-slate-200/90 shadow-xs" padding="lg">
        <div className="text-center mb-6">
          <div className="w-12 h-12 rounded-2xl bg-indigo-50 border border-indigo-100 flex items-center justify-center mx-auto mb-3 shadow-2xs">
            {accountType === "student" ? (
              <UserPlus className="w-6 h-6 text-indigo-600" />
            ) : (
              <Building2 className="w-6 h-6 text-indigo-600" />
            )}
          </div>
          <h1 className="text-2xl font-extrabold text-slate-900 tracking-tight">
            Create your account
          </h1>
          <p className="text-xs sm:text-sm text-slate-500 mt-1">
            {accountType === "student"
              ? "Start your personalized tech career journey"
              : "Hire campus-tested engineering talent"}
          </p>
        </div>

        {/* Account Type Toggle */}
        <div className="grid grid-cols-2 p-1 bg-slate-100/80 rounded-xl mb-6 text-xs font-semibold text-slate-600">
          <button
            type="button"
            onClick={() => {
              setAccountType("student");
              setError(null);
            }}
            className={`flex items-center justify-center gap-1.5 py-2.5 rounded-lg transition-all ${
              accountType === "student"
                ? "bg-white text-indigo-600 shadow-xs font-bold"
                : "hover:text-slate-900"
            }`}
          >
            <GraduationCap className="w-4 h-4" />
            <span>Student</span>
          </button>
          <button
            type="button"
            onClick={() => {
              setAccountType("hr");
              setError(null);
            }}
            className={`flex items-center justify-center gap-1.5 py-2.5 rounded-lg transition-all ${
              accountType === "hr"
                ? "bg-white text-indigo-600 shadow-xs font-bold"
                : "hover:text-slate-900"
            }`}
          >
            <Building2 className="w-4 h-4" />
            <span>Company / HR</span>
          </button>
        </div>

        {error && (
          <div className="mb-4">
            <AlertBanner variant="error" onDismiss={() => setError(null)}>
              {error}
            </AlertBanner>
          </div>
        )}

        {accountType === "student" ? (
          <form onSubmit={handleStudentSubmit} className="space-y-4">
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
              label="University Registration Number"
              required
              maxLength={64}
              value={universityRegNo}
              onChange={(e) => setUniversityRegNo(e.target.value)}
              placeholder="2026CSE0142"
              leftIcon={<GraduationCap className="w-4 h-4 text-slate-400" />}
              helperText="Official registration or roll number issued by your university."
              className="font-mono tracking-wider uppercase"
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
              maxLength={72}
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="••••••••"
              leftIcon={<Lock className="w-4 h-4 text-slate-400" />}
              helperText="Between 8 and 72 bytes"
              autoComplete="new-password"
            />

            <div className="p-3.5 bg-slate-50 border border-slate-200/80 rounded-xl text-xs text-slate-600 space-y-1.5">
              <div className="flex items-center gap-1.5 font-bold text-slate-800">
                <ShieldCheck className="w-4 h-4 text-indigo-600 shrink-0" />
                <span>Academic Progress &amp; Transparency</span>
              </div>
              <p className="leading-relaxed">
                Your designated college administrator tracks domain readiness, test scores, and roadmaps to assist in placement training and mentoring.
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
                {loading ? "Creating account..." : "Sign Up as Student"}
              </Button>
            </div>
          </form>
        ) : (
          <form onSubmit={handleHrSubmit} className="space-y-4">
            <Input
              type="text"
              label="HR / Recruiter Full Name"
              required
              maxLength={100}
              value={hrName}
              onChange={(e) => setHrName(e.target.value)}
              placeholder="Pooja Verma"
              leftIcon={<User className="w-4 h-4 text-slate-400" />}
              autoComplete="name"
            />

            <Input
              type="email"
              label="Official Work Email"
              required
              maxLength={255}
              value={hrEmail}
              onChange={(e) => setHrEmail(e.target.value)}
              placeholder="recruiter@techcorp.com"
              leftIcon={<Mail className="w-4 h-4 text-slate-400" />}
              autoComplete="email"
            />

            <Input
              type="text"
              label="Company Name"
              required
              maxLength={150}
              value={companyName}
              onChange={(e) => setCompanyName(e.target.value)}
              placeholder="Acme Technologies Ltd"
              leftIcon={<Building2 className="w-4 h-4 text-slate-400" />}
            />

            <div className="grid grid-cols-2 gap-3">
              <Input
                type="url"
                label="Company Website"
                value={companyWebsite}
                onChange={(e) => setCompanyWebsite(e.target.value)}
                placeholder="https://acme.com"
                leftIcon={<Globe className="w-4 h-4 text-slate-400" />}
              />
              <Input
                type="tel"
                label="Contact Phone"
                value={contactPhone}
                onChange={(e) => setContactPhone(e.target.value)}
                placeholder="+91 9876543210"
                leftIcon={<Phone className="w-4 h-4 text-slate-400" />}
              />
            </div>

            <Input
              type="text"
              label="Industry / Domain"
              value={industry}
              onChange={(e) => setIndustry(e.target.value)}
              placeholder="Software / FinTech / AI"
              leftIcon={<Briefcase className="w-4 h-4 text-slate-400" />}
            />

            <Input
              type="password"
              label="Password"
              required
              minLength={8}
              maxLength={72}
              value={hrPassword}
              onChange={(e) => setHrPassword(e.target.value)}
              placeholder="••••••••"
              leftIcon={<Lock className="w-4 h-4 text-slate-400" />}
              helperText="Between 8 and 72 bytes"
              autoComplete="new-password"
            />

            <div className="p-3 bg-amber-50/80 border border-amber-200/80 rounded-xl text-xs text-amber-900 space-y-1">
              <span className="font-bold">Institutional Access Verification</span>
              <p className="leading-relaxed">
                HR accounts require administrator approval before candidate matching and shortlist features are unlocked.
              </p>
            </div>

            <div className="flex items-start gap-2.5 pt-1">
              <input
                id="hrAgreeConsent"
                type="checkbox"
                required
                checked={hrAgreeConsent}
                onChange={(e) => setHrAgreeConsent(e.target.checked)}
                className="mt-1 h-4 w-4 rounded border-slate-300 text-indigo-600 focus:ring-indigo-500 cursor-pointer"
              />
              <label
                htmlFor="hrAgreeConsent"
                className="text-xs text-slate-700 leading-snug cursor-pointer font-medium"
              >
                I consent to OpportunityAI storing and processing my name, work email, company and contact phone to review this HR access request, as described in the Privacy Policy.
              </label>
            </div>

            <div className="pt-2">
              <Button
                type="submit"
                variant="primary"
                size="lg"
                isLoading={loading}
                disabled={loading || !hrAgreeConsent}
                className="w-full"
                rightIcon={<ArrowRight className="w-4 h-4" />}
              >
                {loading ? "Submitting Request..." : "Register as Recruiter"}
              </Button>
            </div>
          </form>
        )}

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
