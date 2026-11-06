"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { profileApi, authApi } from "@/lib/api";
import { isAuthenticated, getUser } from "@/lib/auth";
import { Profile, User } from "@/types";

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

  if (loading) {
    return (
      <div className="py-20 text-center text-slate-500">
        Loading student profile...
      </div>
    );
  }

  if (!profile) {
    return (
      <div className="max-w-xl mx-auto mt-12 bg-white p-8 rounded-2xl border border-slate-200 text-center shadow-sm">
        <div className="w-12 h-12 bg-amber-100 text-amber-700 rounded-full flex items-center justify-center mx-auto mb-4 text-xl">
          📋
        </div>
        <h2 className="text-2xl font-bold text-slate-900">No profile found</h2>
        <p className="text-slate-500 text-sm mt-2">
          You haven&apos;t set up your student profile yet. Complete onboarding to define your target role and skills.
        </p>
        <Link
          href="/onboarding"
          className="inline-block mt-6 px-6 py-2.5 bg-indigo-600 hover:bg-indigo-700 text-white font-medium rounded-lg text-sm transition-colors"
        >
          Complete Onboarding
        </Link>
      </div>
    );
  }

  return (
    <div className="max-w-3xl mx-auto space-y-6">
      {/* Header Profile Card */}
      <div className="bg-white p-6 sm:p-8 rounded-2xl shadow-sm border border-slate-200">
        <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 pb-6 border-b border-slate-100">
          <div>
            <div className="flex items-center gap-3">
              <div className="w-12 h-12 rounded-full bg-indigo-100 text-indigo-700 font-bold flex items-center justify-center text-lg">
                {currentUser?.full_name?.charAt(0).toUpperCase() || "S"}
              </div>
              <div>
                <h1 className="text-2xl font-bold text-slate-900">
                  {currentUser?.full_name || "Student"}
                </h1>
                <p className="text-sm text-slate-500">{currentUser?.email}</p>
              </div>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-2.5">
            <Link
              href="/dashboard"
              className="px-4 py-2 bg-indigo-600 hover:bg-indigo-700 text-white font-medium rounded-lg text-sm transition-colors shadow-sm"
            >
              Dashboard &rarr;
            </Link>
            <Link
              href="/onboarding"
              className="px-3.5 py-2 bg-indigo-50 hover:bg-indigo-100 text-indigo-700 font-medium rounded-lg text-sm transition-colors"
            >
              Edit Profile
            </Link>
            <Link
              href="/settings"
              className="px-3.5 py-2 bg-slate-100 hover:bg-slate-200 text-slate-700 font-medium rounded-lg text-sm transition-colors"
            >
              Settings
            </Link>
            <button
              onClick={loadData}
              title="Refresh from backend"
              className="px-3 py-2 border border-slate-200 hover:bg-slate-50 text-slate-600 rounded-lg text-sm transition-colors"
            >
              🔄 Refresh
            </button>

          </div>
        </div>

        {/* Profile Details Grid */}
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-6 mt-6">
          <div>
            <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider">
              Target Track
            </span>
            <div className="mt-1">
              <span className="inline-flex items-center px-3 py-1 rounded-full text-xs font-semibold bg-indigo-50 text-indigo-700 border border-indigo-200">
                {profile.target_role.toLowerCase().includes("web") ? "🌐" : profile.target_role.toLowerCase().includes("data") ? "📊" : profile.target_role.toLowerCase().includes("java") ? "☕" : profile.target_role.toLowerCase().includes("python") ? "🐍" : "💻"} {profile.target_role}
              </span>
            </div>
          </div>

          <div>
            <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider">
              Program Duration
            </span>
            <p className="mt-1 text-slate-800 font-medium">
              {profile.duration_months || 5} Months Track
            </p>
          </div>

          <div>
            <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider">
              College / University
            </span>
            <p className="mt-1 text-slate-800 font-medium">
              {profile.college_name}
            </p>
          </div>

          <div>
            <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider">
              Degree & Year
            </span>
            <p className="mt-1 text-slate-800 font-medium">
              {profile.course} (Year {profile.year_of_study})
            </p>
          </div>
        </div>

        {/* Skills & Interests */}
        <div className="mt-6 pt-6 border-t border-slate-100 space-y-4">
          <div>
            <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider block mb-2">
              Domain Skills Checklist
            </span>
            {profile.self_rated_skills && profile.self_rated_skills.length > 0 ? (
              <div className="flex flex-wrap gap-2">
                {profile.self_rated_skills.map((s, idx) => (
                  <span
                    key={idx}
                    className="px-3 py-1 rounded-lg bg-slate-50 border border-slate-200 text-slate-700 text-xs font-medium"
                  >
                    {s.skill}: <strong className="text-indigo-600 font-semibold">{s.level}</strong>
                  </span>
                ))}
              </div>
            ) : (
              <div className="flex flex-wrap gap-2">
                {profile.skills.map((skill, idx) => (
                  <span
                    key={idx}
                    className="px-3 py-1 rounded-lg bg-slate-100 text-slate-700 text-xs font-medium"
                  >
                    {skill}
                  </span>
                ))}
              </div>
            )}
          </div>

          {profile.interests && profile.interests.length > 0 && (
            <div>
              <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider block mb-2">
                Interests & Focus Areas
              </span>
              <div className="flex flex-wrap gap-2">
                {profile.interests.map((interest, idx) => (
                  <span
                    key={idx}
                    className="px-3 py-1 rounded-lg bg-slate-50 text-slate-600 border border-slate-200 text-xs font-medium"
                  >
                    {interest}
                  </span>
                ))}
              </div>
            </div>
          )}

          {profile.short_goal && (
            <div>
              <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider block mb-1">
                Primary Goal
              </span>
              <p className="text-sm text-slate-600 bg-slate-50 p-3.5 rounded-xl border border-slate-200/60">
                &ldquo;{profile.short_goal}&rdquo;
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
