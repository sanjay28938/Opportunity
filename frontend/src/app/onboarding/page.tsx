"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { profileApi } from "@/lib/api";
import { isAuthenticated } from "@/lib/auth";
import { TargetRole } from "@/types";

export default function OnboardingPage() {
  const router = useRouter();
  const [collegeName, setCollegeName] = useState("");
  const [course, setCourse] = useState("");
  const [yearOfStudy, setYearOfStudy] = useState<number>(3);
  const [targetRole, setTargetRole] = useState<TargetRole>("Web Developer");
  const [skillsInput, setSkillsInput] = useState("");
  const [interestsInput, setInterestsInput] = useState("");
  const [hoursPerWeek, setHoursPerWeek] = useState<number>(15);
  const [shortGoal, setShortGoal] = useState("");

  const [loading, setLoading] = useState(false);
  const [initialLoading, setInitialLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [successMsg, setSuccessMsg] = useState<string | null>(null);

  useEffect(() => {
    if (!isAuthenticated()) {
      router.push("/login");
      return;
    }

    // Attempt to load existing profile to pre-fill
    const fetchExisting = async () => {
      try {
        const existing = await profileApi.getProfile();
        if (existing) {
          setCollegeName(existing.college_name);
          setCourse(existing.course);
          setYearOfStudy(existing.year_of_study);
          setTargetRole(existing.target_role);
          setSkillsInput(existing.skills.join(", "));
          setInterestsInput(existing.interests.join(", "));
          setHoursPerWeek(existing.hours_per_week);
          setShortGoal(existing.short_goal || "");
        }
      } catch (err: any) {
        // 404 is expected for first-time onboarding
      } finally {
        setInitialLoading(false);
      }
    };

    fetchExisting();
  }, [router]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setSuccessMsg(null);

    const skills = skillsInput
      .split(",")
      .map((s) => s.trim())
      .filter(Boolean);

    if (skills.length === 0) {
      setError("Please specify at least one current skill (e.g., Python, C++, HTML).");
      return;
    }

    if (skills.length > 20) {
      setError("Maximum 20 skills allowed.");
      return;
    }

    for (const skill of skills) {
      if (skill.length > 50) {
        setError(`Skill "${skill.slice(0, 20)}..." exceeds 50 characters.`);
        return;
      }
    }

    const interests = interestsInput
      .split(",")
      .map((i) => i.trim())
      .filter(Boolean);

    if (hoursPerWeek < 1 || hoursPerWeek > 60) {
      setError("Dedicated hours per week must be between 1 and 60.");
      return;
    }

    try {
      setLoading(true);
      await profileApi.upsertProfile({
        college_name: collegeName.trim(),
        course: course.trim(),
        year_of_study: Number(yearOfStudy),
        target_role: targetRole,
        skills,
        interests,
        hours_per_week: Number(hoursPerWeek),
        short_goal: shortGoal.trim() ? shortGoal.trim() : null,
      });

      setSuccessMsg("Profile saved successfully! Redirecting...");
      setTimeout(() => {
        router.push("/dashboard");
      }, 1200);
    } catch (err: any) {
      setError(err.message || "Failed to save profile. Please check your inputs.");
    } finally {
      setLoading(false);
    }
  };

  if (initialLoading) {
    return (
      <div className="py-20 text-center text-slate-500">
        Loading your profile...
      </div>
    );
  }

  return (
    <div className="max-w-2xl mx-auto bg-white p-8 rounded-2xl shadow-sm border border-slate-200">
      <div className="mb-6">
        <h1 className="text-3xl font-extrabold text-slate-900 tracking-tight">
          Tell us about yourself
        </h1>
        <p className="text-slate-500 mt-2 text-sm">
          We use this information to calculate your skill gaps and generate a customized roadmap.
        </p>
      </div>

      {/* Privacy Notice directly above the profile form */}
      <div className="mb-6 p-3.5 bg-indigo-50/70 border border-indigo-100 rounded-xl text-xs text-indigo-900 flex items-center gap-2">
        <span>🔒</span>
        <span>
          We use your details only to build your plan. See our{" "}
          <a href="/privacy" target="_blank" className="underline font-semibold hover:text-indigo-950">
            Privacy Policy
          </a>{" "}
          for details.
        </span>
      </div>

      {error && (
        <div className="mb-6 p-4 bg-rose-50 border border-rose-200 text-rose-700 text-sm rounded-xl">
          {error}
        </div>
      )}

      {successMsg && (
        <div className="mb-6 p-4 bg-emerald-50 border border-emerald-200 text-emerald-700 text-sm rounded-xl">
          {successMsg}
        </div>
      )}

      <form onSubmit={handleSubmit} className="space-y-6">
        {/* Target Role Selector */}
        <div>
          <label className="block text-sm font-semibold text-slate-900 mb-2">
            Target Career Track <span className="text-rose-500">*</span>
          </label>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <button
              type="button"
              onClick={() => setTargetRole("Web Developer")}
              className={`p-4 rounded-xl border text-left transition-all ${
                targetRole === "Web Developer"
                  ? "border-indigo-600 bg-indigo-50/50 ring-2 ring-indigo-500"
                  : "border-slate-200 hover:border-slate-300 bg-white"
              }`}
            >
              <div className="font-semibold text-slate-900 flex items-center justify-between">
                <span>Web Developer</span>
                {targetRole === "Web Developer" && (
                  <span className="w-2.5 h-2.5 rounded-full bg-indigo-600"></span>
                )}
              </div>
              <p className="text-xs text-slate-500 mt-1">
                Frontend, Backend, APIs, Databases, Full Stack engineering.
              </p>
            </button>

            <button
              type="button"
              onClick={() => setTargetRole("Data/AI Beginner")}
              className={`p-4 rounded-xl border text-left transition-all ${
                targetRole === "Data/AI Beginner"
                  ? "border-indigo-600 bg-indigo-50/50 ring-2 ring-indigo-500"
                  : "border-slate-200 hover:border-slate-300 bg-white"
              }`}
            >
              <div className="font-semibold text-slate-900 flex items-center justify-between">
                <span>Data/AI Beginner</span>
                {targetRole === "Data/AI Beginner" && (
                  <span className="w-2.5 h-2.5 rounded-full bg-indigo-600"></span>
                )}
              </div>
              <p className="text-xs text-slate-500 mt-1">
                Python, Pandas, ML fundamentals, GenAI basics, Data pipelines.
              </p>
            </button>
          </div>
        </div>

        {/* College & Course */}
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">
              College / University Name <span className="text-rose-500">*</span>
            </label>
            <input
              type="text"
              required
              maxLength={200}
              value={collegeName}
              onChange={(e) => setCollegeName(e.target.value)}
              placeholder="e.g. Anna University, VIT, DTU"
              className="w-full px-3.5 py-2.5 rounded-lg border border-slate-300 focus:outline-none focus:ring-2 focus:ring-indigo-500 text-slate-900 text-sm"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">
              Course / Degree <span className="text-rose-500">*</span>
            </label>
            <input
              type="text"
              required
              maxLength={100}
              value={course}
              onChange={(e) => setCourse(e.target.value)}
              placeholder="e.g. B.Tech CSE, BCA, B.Sc IT"
              className="w-full px-3.5 py-2.5 rounded-lg border border-slate-300 focus:outline-none focus:ring-2 focus:ring-indigo-500 text-slate-900 text-sm"
            />
          </div>
        </div>


        {/* Year of study and hours */}
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">
              Year of Study <span className="text-rose-500">*</span>
            </label>
            <select
              value={yearOfStudy}
              onChange={(e) => setYearOfStudy(Number(e.target.value))}
              className="w-full px-3.5 py-2.5 rounded-lg border border-slate-300 focus:outline-none focus:ring-2 focus:ring-indigo-500 text-slate-900 text-sm bg-white"
            >
              <option value={1}>1st Year (Freshman)</option>
              <option value={2}>2nd Year (Sophomore)</option>
              <option value={3}>3rd Year (Junior)</option>
              <option value={4}>4th Year (Senior)</option>
              <option value={5}>5th Year (Dual Degree / Integrated)</option>
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">
              Available Hours per Week (1–60) <span className="text-rose-500">*</span>
            </label>
            <input
              type="number"
              min={1}
              max={60}
              required
              value={hoursPerWeek}
              onChange={(e) => setHoursPerWeek(Number(e.target.value))}
              className="w-full px-3.5 py-2.5 rounded-lg border border-slate-300 focus:outline-none focus:ring-2 focus:ring-indigo-500 text-slate-900 text-sm"
            />
          </div>
        </div>

        {/* Skills */}
        <div>
          <label className="block text-sm font-medium text-slate-700 mb-1">
            Current Skills <span className="text-rose-500">*</span>
          </label>
          <input
            type="text"
            required
            value={skillsInput}
            onChange={(e) => setSkillsInput(e.target.value)}
            placeholder="Separate with commas: C++, Python, HTML, Git, SQL"
            className="w-full px-3.5 py-2.5 rounded-lg border border-slate-300 focus:outline-none focus:ring-2 focus:ring-indigo-500 text-slate-900 text-sm"
          />
          <p className="text-xs text-slate-400 mt-1">
            Enter up to 20 skills you already know, separated by commas.
          </p>
        </div>

        {/* Interests */}
        <div>
          <label className="block text-sm font-medium text-slate-700 mb-1">
            Topics of Interest (Optional)
          </label>
          <input
            type="text"
            value={interestsInput}
            onChange={(e) => setInterestsInput(e.target.value)}
            placeholder="e.g. Open Source, Cloud Architecture, Computer Vision"
            className="w-full px-3.5 py-2.5 rounded-lg border border-slate-300 focus:outline-none focus:ring-2 focus:ring-indigo-500 text-slate-900 text-sm"
          />
        </div>

        {/* Short Goal */}
        <div>
          <div className="flex justify-between items-center mb-1">
            <label className="text-sm font-medium text-slate-700">
              Primary Goal (Optional)
            </label>
            <span className="text-xs text-slate-400">
              {shortGoal.length} / 300
            </span>
          </div>
          <textarea
            rows={3}
            maxLength={300}
            value={shortGoal}
            onChange={(e) => setShortGoal(e.target.value)}
            placeholder="e.g. Looking to crack off-campus internships by next summer and build 2 solid production projects."
            className="w-full px-3.5 py-2.5 rounded-lg border border-slate-300 focus:outline-none focus:ring-2 focus:ring-indigo-500 text-slate-900 text-sm resize-none"
          />
        </div>

        <button
          type="submit"
          disabled={loading}
          className="w-full py-3 px-4 bg-indigo-600 hover:bg-indigo-700 text-white font-semibold rounded-xl text-sm transition-all shadow-md hover:shadow-indigo-500/25 disabled:opacity-60 disabled:cursor-not-allowed"
        >
          {loading ? "Saving Profile..." : "Save Profile & Continue"}
        </button>
      </form>
    </div>
  );
}
