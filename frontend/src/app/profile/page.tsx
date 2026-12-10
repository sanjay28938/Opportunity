"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { profileApi, authApi } from "@/lib/api";
import { isAuthenticated, getUser } from "@/lib/auth";
import { Profile, User } from "@/types";
import Card from "@/components/ui/Card";
import Badge from "@/components/ui/Badge";
import Button from "@/components/ui/Button";
import {
  Globe,
  BarChart3,
  Coffee,
  FileCode,
  Laptop,
  FileText,
  ArrowRight,
  Edit3,
  Settings as SettingsIcon,
  RefreshCw,
  GraduationCap,
  Calendar,
  Sparkles,
} from "lucide-react";

export default function ProfilePage() {
  const router = useRouter();
  const [profile, setProfile] = useState<Profile | null>(null);
  const [currentUser, setCurrentUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadData = async () => {
    try {
      setLoading(true);
      setError(null);

      // Check current user
      const user = getUser();
      if (user) {
        setCurrentUser(user);
      } else {
        const remoteUser = await authApi.getMe();
        setCurrentUser(remoteUser);
      }

      // Fetch student profile
      const prof = await profileApi.getProfile();
      setProfile(prof);
    } catch (err: any) {
      setError(err.message || "Failed to load profile data.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (!isAuthenticated()) {
      router.push("/login");
      return;
    }
    loadData();
  }, [router]);

  const getTrackIcon = (role: string) => {
    const lower = role.toLowerCase();
    if (lower.includes("web")) return <Globe className="w-3.5 h-3.5 text-indigo-600" />;
    if (lower.includes("data")) return <BarChart3 className="w-3.5 h-3.5 text-teal-600" />;
    if (lower.includes("java")) return <Coffee className="w-3.5 h-3.5 text-amber-600" />;
    if (lower.includes("python")) return <FileCode className="w-3.5 h-3.5 text-blue-600" />;
    return <Laptop className="w-3.5 h-3.5 text-indigo-600" />;
  };

  if (loading) {
    return (
      <div className="py-24 text-center">
        <div className="w-10 h-10 border-4 border-indigo-200 border-t-indigo-600 rounded-full animate-spin mx-auto mb-4" />
        <p className="text-slate-500 font-medium text-sm">Loading student profile...</p>
      </div>
    );
  }

  if (!profile) {
    return (
      <div className="max-w-xl mx-auto my-12 px-4">
        <Card className="text-center border-slate-200/90 shadow-xs" padding="lg">
          <div className="w-12 h-12 bg-indigo-50 border border-indigo-100 rounded-2xl flex items-center justify-center mx-auto mb-4 text-indigo-600 shadow-2xs">
            <FileText className="w-6 h-6" />
          </div>
          <h2 className="text-2xl font-extrabold text-slate-900 tracking-tight">
            No profile found
          </h2>
          <p className="text-slate-500 text-sm mt-2 max-w-sm mx-auto leading-relaxed">
            You haven&apos;t set up your student profile yet. Complete onboarding to define your target role and skills.
          </p>
          <div className="mt-6">
            <Link href="/onboarding">
              <Button variant="primary" size="md" rightIcon={<ArrowRight className="w-4 h-4" />}>
                Complete Onboarding
              </Button>
            </Link>
          </div>
        </Card>
      </div>
    );
  }

  return (
    <div className="max-w-3xl mx-auto my-8 sm:my-10 px-4 space-y-6">
      {/* Header Profile Card */}
      <Card className="border-slate-200/90 shadow-xs" padding="md">
        <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 pb-6 border-b border-slate-100">
          <div>
            <div className="flex items-center gap-3.5">
              <div className="w-12 h-12 rounded-2xl bg-indigo-100 text-indigo-700 font-extrabold flex items-center justify-center text-lg border border-indigo-200 shadow-2xs">
                {currentUser?.full_name?.charAt(0).toUpperCase() || "S"}
              </div>
              <div>
                <h1 className="text-2xl font-extrabold text-slate-900 tracking-tight">
                  {currentUser?.full_name || "Student"}
                </h1>
                <p className="text-xs sm:text-sm text-slate-500 mt-0.5">{currentUser?.email}</p>
              </div>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <Link href="/dashboard">
              <Button
                variant="primary"
                size="sm"
                rightIcon={<ArrowRight className="w-3.5 h-3.5" />}
              >
                Dashboard
              </Button>
            </Link>
            <Link href="/onboarding">
              <Button
                variant="outline"
                size="sm"
                leftIcon={<Edit3 className="w-3.5 h-3.5 text-slate-500" />}
              >
                Edit Profile
              </Button>
            </Link>
            <Link href="/settings">
              <Button
                variant="ghost"
                size="sm"
                leftIcon={<SettingsIcon className="w-3.5 h-3.5 text-slate-500" />}
              >
                Settings
              </Button>
            </Link>
            <Button
              variant="outline"
              size="sm"
              onClick={loadData}
              title="Refresh from backend"
              leftIcon={<RefreshCw className={`w-3.5 h-3.5 text-slate-500 ${loading ? "animate-spin" : ""}`} />}
            >
              Refresh
            </Button>
          </div>
        </div>

        {/* Profile Details Grid */}
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 sm:gap-6 mt-6">
          <div className="p-4 rounded-2xl bg-slate-50/70 border border-slate-200/80">
            <span className="text-[11px] font-bold text-slate-400 uppercase tracking-wider block mb-2">
              Target Track
            </span>
            <div>
              <Badge variant="brand" size="md" icon={getTrackIcon(profile.target_role)}>
                {profile.target_role}
              </Badge>
            </div>
          </div>

          <div className="p-4 rounded-2xl bg-slate-50/70 border border-slate-200/80">
            <span className="text-[11px] font-bold text-slate-400 uppercase tracking-wider block mb-1">
              Program Duration
            </span>
            <div className="flex items-center gap-1.5 text-slate-900 font-bold text-sm mt-1">
              <Calendar className="w-4 h-4 text-slate-400" />
              <span>{profile.duration_months || 5} Months Track</span>
            </div>
          </div>

          <div className="p-4 rounded-2xl bg-slate-50/70 border border-slate-200/80">
            <span className="text-[11px] font-bold text-slate-400 uppercase tracking-wider block mb-1">
              College / University
            </span>
            <div className="flex items-center gap-1.5 text-slate-900 font-bold text-sm mt-1">
              <GraduationCap className="w-4 h-4 text-slate-400" />
              <span>{profile.college_name}</span>
            </div>
          </div>

          <div className="p-4 rounded-2xl bg-slate-50/70 border border-slate-200/80">
            <span className="text-[11px] font-bold text-slate-400 uppercase tracking-wider block mb-1">
              Degree &amp; Semester
            </span>
            <p className="text-slate-900 font-bold text-sm mt-1">
              {profile.course}{" "}
              {profile.current_semester
                ? `(Semester ${profile.current_semester}${profile.total_semesters ? ` of ${profile.total_semesters}` : ""})`
                : `(Year ${profile.year_of_study} • Semester unconfirmed)`}
            </p>
            <p className="text-xs text-slate-600 mt-1">
              {profile.hours_per_week} hrs/week &bull;{" "}
              {profile.usable_weeks_per_semester ?? 18} usable weeks/sem (
              {profile.available_study_hours_per_semester ?? (profile.usable_weeks_per_semester ?? 18) * profile.hours_per_week}{" "}
              hrs/sem)
              {profile.remaining_semesters ? ` • ${profile.remaining_semesters} semesters remaining` : ""}
            </p>
            {profile.starting_knowledge && (
              <span className="inline-block mt-2 px-2.5 py-0.5 rounded-full bg-indigo-50 text-indigo-700 border border-indigo-200 text-[11px] font-bold">
                Starting Knowledge: {profile.starting_knowledge}
              </span>
            )}
          </div>
        </div>

        {/* Skills & Interests */}
        <div className="mt-6 pt-6 border-t border-slate-100 space-y-5">
          <div>
            <span className="text-[11px] font-bold text-slate-400 uppercase tracking-wider block mb-2.5">
              Domain Skills Checklist
            </span>
            {profile.self_rated_skills && profile.self_rated_skills.length > 0 ? (
              <div className="flex flex-wrap gap-2">
                {profile.self_rated_skills.map((s, idx) => (
                  <span
                    key={idx}
                    className="px-3 py-1.5 rounded-xl bg-slate-50 border border-slate-200/80 text-slate-700 text-xs font-semibold shadow-2xs"
                  >
                    {s.skill}: <strong className="text-indigo-600 font-bold">{s.level}</strong>
                  </span>
                ))}
              </div>
            ) : (
              <div className="flex flex-wrap gap-2">
                {profile.skills.map((skill, idx) => (
                  <span
                    key={idx}
                    className="px-3 py-1.5 rounded-xl bg-slate-100 border border-slate-200/80 text-slate-700 text-xs font-semibold shadow-2xs"
                  >
                    {skill}
                  </span>
                ))}
              </div>
            )}
          </div>

          {profile.interests && profile.interests.length > 0 && (
            <div>
              <span className="text-[11px] font-bold text-slate-400 uppercase tracking-wider block mb-2.5">
                Interests &amp; Focus Areas
              </span>
              <div className="flex flex-wrap gap-2">
                {profile.interests.map((interest, idx) => (
                  <span
                    key={idx}
                    className="px-3 py-1.5 rounded-xl bg-indigo-50/50 text-indigo-700 border border-indigo-200/80 text-xs font-semibold shadow-2xs"
                  >
                    {interest}
                  </span>
                ))}
              </div>
            </div>
          )}

          {profile.short_goal && (
            <div>
              <span className="text-[11px] font-bold text-slate-400 uppercase tracking-wider block mb-1.5">
                Primary Goal
              </span>
              <div className="p-4 rounded-2xl bg-indigo-50/40 border border-indigo-100 text-xs sm:text-sm text-slate-700 leading-relaxed shadow-2xs">
                &ldquo;{profile.short_goal}&rdquo;
              </div>
            </div>
          )}
        </div>
      </Card>
    </div>
  );
}
