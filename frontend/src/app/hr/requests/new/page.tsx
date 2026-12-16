"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { recruitmentApi } from "@/lib/api";
import { enforceRoleAccess } from "@/lib/auth";
import Card from "@/components/ui/Card";
import Input from "@/components/ui/Input";
import Button from "@/components/ui/Button";
import AlertBanner from "@/components/ui/AlertBanner";
import {
  Briefcase,
  Sparkles,
  GraduationCap,
  Building2,
  Calendar,
  MapPin,
  Sliders,
  ArrowRight,
  Plus,
  X,
  CheckCircle2,
  ChevronLeft,
  Globe,
} from "lucide-react";

export default function NewRecruitmentRequestPage() {
  const router = useRouter();
  const [colleges, setColleges] = useState<Array<{ id: number; name: string; city: string; college_code?: string }>>([]);
  const [loadingColleges, setLoadingColleges] = useState(false);

  // Form Fields
  const [title, setTitle] = useState("");
  const [location, setLocation] = useState("Bengaluru / Hybrid");
  const [employmentType, setEmploymentType] = useState("full_time");
  const [deadline, setDeadline] = useState("2026-12-31");
  const [description, setDescription] = useState("");

  // Scope & Institutional Targeting
  const [collegeScope, setCollegeScope] = useState<"all" | "specific">("all");
  const [targetCollegeId, setTargetCollegeId] = useState<number | "">("");

  // AI Extracted Data
  const [requiredSkills, setRequiredSkills] = useState<string[]>(["Python", "SQL", "Git", "REST APIs"]);
  const [newReqSkill, setNewReqSkill] = useState("");
  const [optionalSkills, setOptionalSkills] = useState<string[]>(["Docker", "Linux"]);
  const [newOptSkill, setNewOptSkill] = useState("");
  const [toolsTech, setToolsTech] = useState<string[]>(["Git", "PostgreSQL", "Docker"]);
  const [responsibilities, setResponsibilities] = useState<string[]>([
    "Design and develop robust, scalable backend and frontend features.",
    "Collaborate with engineering teammates in code review and architecture discussions.",
  ]);
  const [matchingThreshold, setMatchingThreshold] = useState<number>(50.0);

  // Loading & State
  const [analyzing, setAnalyzing] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!enforceRoleAccess(router, ["hr", "head_admin"])) return;

    const loadColleges = async () => {
      try {
        setLoadingColleges(true);
        const res = await recruitmentApi.getColleges();
        setColleges(res);
        if (res.length > 0) {
          setTargetCollegeId(res[0].id);
        }
      } catch (err: any) {
        // Error surfaced via UI state; not console-logged (M-SEC-15/P-SEC-21).
      } finally {
        setLoadingColleges(false);
      }
    };

    loadColleges();
  }, [router]);

  const handleAnalyzeJD = async () => {
    if (!description.trim() || description.length < 20) {
      setError("Please paste a comprehensive Job Description (at least 20 characters) to analyze.");
      return;
    }
    try {
      setAnalyzing(true);
      setError(null);
      const res = await recruitmentApi.analyzeJD({
        job_title: title.trim() || undefined,
        jd_text: description,
      });

      if (res.title && !title) setTitle(res.title);
      if (res.required_skills?.length) setRequiredSkills(res.required_skills);
      if (res.optional_skills?.length) setOptionalSkills(res.optional_skills);
      if (res.tools_technologies?.length) setToolsTech(res.tools_technologies);
      if (res.responsibilities?.length) setResponsibilities(res.responsibilities);
    } catch (err: any) {
      setError(err.message || "Failed to analyze Job Description. You can enter skills manually.");
    } finally {
      setAnalyzing(false);
    }
  };

  const handleAddReqSkill = () => {
    if (newReqSkill.trim() && !requiredSkills.includes(newReqSkill.trim())) {
      setRequiredSkills([...requiredSkills, newReqSkill.trim()]);
      setNewReqSkill("");
    }
  };

  const handleRemoveReqSkill = (skill: string) => {
    setRequiredSkills(requiredSkills.filter((s) => s !== skill));
  };

  const handleAddOptSkill = () => {
    if (newOptSkill.trim() && !optionalSkills.includes(newOptSkill.trim())) {
      setOptionalSkills([...optionalSkills, newOptSkill.trim()]);
      setNewOptSkill("");
    }
  };

  const handleRemoveOptSkill = (skill: string) => {
    setOptionalSkills(optionalSkills.filter((s) => s !== skill));
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);

    if (!title.trim()) {
      setError("Job Title is required.");
      return;
    }

    if (!description.trim() || description.length < 20) {
      setError("Please provide a full Job Description (min 20 characters).");
      return;
    }

    if (collegeScope === "specific" && !targetCollegeId) {
      setError("Please select the target campus for this specific recruitment drive.");
      return;
    }

    try {
      setSubmitting(true);
      const created = await recruitmentApi.createRequest({
        title: title.trim(),
        description: description.trim(),
        location: location.trim(),
        employment_type: employmentType,
        deadline: deadline.trim() || null,
        college_scope: collegeScope,
        target_college_id: collegeScope === "specific" ? Number(targetCollegeId) : null,
        required_skills: requiredSkills,
        optional_skills: optionalSkills,
        tools_technologies: toolsTech,
        responsibilities: responsibilities,
        matching_threshold: matchingThreshold,
      });

      router.push(`/hr/requests/${created.id}`);
    } catch (err: any) {
      setError(err.message || "Failed to create recruitment drive. Please check inputs.");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="max-w-4xl mx-auto my-8 px-4 space-y-6">
      {/* Back Link */}
      <Link
        href="/hr/dashboard"
        className="inline-flex items-center gap-1.5 text-xs font-bold text-slate-500 hover:text-indigo-600 transition-colors"
      >
        <ChevronLeft className="w-4 h-4" />
        <span>Back to Dashboard</span>
      </Link>

      <div className="pb-4 border-b border-slate-200">
        <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight">
          Create Recruitment Request
        </h1>
        <p className="text-sm text-slate-500 mt-1">
          Post role requirements, analyze via AI, and define college placement boundaries.
        </p>
      </div>

      {error && (
        <AlertBanner variant="error" onDismiss={() => setError(null)}>
          {error}
        </AlertBanner>
      )}

      <form onSubmit={handleSubmit} className="space-y-6">
        {/* Core Role Info */}
        <Card className="border-slate-200 space-y-4" padding="lg">
          <h2 className="text-base font-bold text-slate-900 flex items-center gap-2">
            <Briefcase className="w-4 h-4 text-indigo-600" />
            <span>Role Specifications</span>
          </h2>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <Input
              label="Job Title"
              required
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              placeholder="Full Stack Software Engineer"
            />
            <Input
              label="Location"
              value={location}
              onChange={(e) => setLocation(e.target.value)}
              placeholder="Bengaluru / Hybrid / Remote"
              leftIcon={<MapPin className="w-4 h-4 text-slate-400" />}
            />
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Employment Type</label>
              <select
                value={employmentType}
                onChange={(e) => setEmploymentType(e.target.value)}
                className="w-full text-xs font-medium rounded-xl border border-slate-300 bg-white px-3 py-2.5 text-slate-800 focus:outline-hidden focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-600"
              >
                <option value="full_time">Full Time</option>
                <option value="internship">Internship (Pre-Placement Offer)</option>
                <option value="contract">Contract / Apprenticeship</option>
              </select>
            </div>

            <Input
              type="date"
              label="Application Deadline"
              value={deadline}
              onChange={(e) => setDeadline(e.target.value)}
              leftIcon={<Calendar className="w-4 h-4 text-slate-400" />}
            />
          </div>
        </Card>

        {/* College Scope Targeting (Critical Module) */}
        <Card className="border-slate-200 space-y-4" padding="lg">
          <div className="flex items-center justify-between">
            <h2 className="text-base font-bold text-slate-900 flex items-center gap-2">
              <GraduationCap className="w-4 h-4 text-indigo-600" />
              <span>College Scope &amp; Institutional Targeting</span>
            </h2>
            <span className="text-xs text-slate-400 font-medium">Campus Placement Policy</span>
          </div>

          <p className="text-xs text-slate-600 leading-relaxed">
            Choose whether this recruitment drive is opened across all registered colleges or restricted strictly to a dedicated campus drive.
          </p>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div
              onClick={() => setCollegeScope("all")}
              className={`p-4 rounded-xl border-2 cursor-pointer transition-all ${
                collegeScope === "all"
                  ? "border-indigo-600 bg-indigo-50/40 text-indigo-900"
                  : "border-slate-200 hover:border-slate-300 bg-white text-slate-700"
              }`}
            >
              <div className="flex items-center justify-between">
                <span className="font-bold text-sm inline-flex items-center gap-1.5">
                  <Globe className="w-4 h-4 text-indigo-600" />
                  <span>All Partner Institutions</span>
                </span>
                {collegeScope === "all" && <CheckCircle2 className="w-4 h-4 text-indigo-600" />}
              </div>
              <p className="text-xs text-slate-500 mt-1">
                Searches and scores all eligible students across OpportunityAI registered universities.
              </p>
            </div>

            <div
              onClick={() => setCollegeScope("specific")}
              className={`p-4 rounded-xl border-2 cursor-pointer transition-all ${
                collegeScope === "specific"
                  ? "border-amber-600 bg-amber-50/40 text-amber-900"
                  : "border-slate-200 hover:border-slate-300 bg-white text-slate-700"
              }`}
            >
              <div className="flex items-center justify-between">
                <span className="font-bold text-sm">🏫 Specific College Drive</span>
                {collegeScope === "specific" && <CheckCircle2 className="w-4 h-4 text-amber-600" />}
              </div>
              <p className="text-xs text-slate-500 mt-1">
                Restricts candidate matching, shortlisting, and assessments strictly to students of a selected campus.
              </p>
            </div>
          </div>

          {collegeScope === "specific" && (
            <div className="pt-2">
              <label className="block text-xs font-semibold text-slate-700 mb-1">
                Select Target Institution
              </label>
              {loadingColleges ? (
                <p className="text-xs text-slate-400">Loading partner colleges...</p>
              ) : (
                <select
                  value={targetCollegeId}
                  onChange={(e) => setTargetCollegeId(Number(e.target.value))}
                  className="w-full text-xs font-medium rounded-xl border border-slate-300 bg-white px-3 py-2.5 text-slate-800 focus:outline-hidden focus:ring-2 focus:ring-amber-500/20 focus:border-amber-600"
                >
                  {colleges.map((col) => (
                    <option key={col.id} value={col.id}>
                      {col.name} ({col.city})
                    </option>
                  ))}
                </select>
              )}
            </div>
          )}
        </Card>

        {/* Raw JD & AI Parser */}
        <Card className="border-slate-200 space-y-4" padding="lg">
          <div className="flex items-center justify-between">
            <h2 className="text-base font-bold text-slate-900 flex items-center gap-2">
              <Sparkles className="w-4 h-4 text-indigo-600" />
              <span>Job Description &amp; AI Extraction</span>
            </h2>
            <Button
              type="button"
              variant="outline"
              size="sm"
              isLoading={analyzing}
              onClick={handleAnalyzeJD}
              leftIcon={<Sparkles className="w-3.5 h-3.5 text-indigo-600" />}
              className="text-indigo-600 font-bold border-indigo-200 hover:bg-indigo-50"
            >
              {analyzing ? "Parsing..." : "AI Analyze JD"}
            </Button>
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">
              Raw Job Description Text
            </label>
            <textarea
              rows={6}
              required
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              placeholder="Paste raw job description with responsibilities, technical stacks, and qualification criteria..."
              className="w-full text-xs font-mono rounded-xl border border-slate-300 p-3 text-slate-800 placeholder-slate-400 focus:outline-hidden focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-600"
            />
            <p className="text-[11px] text-slate-400 mt-1">
              Click &quot;AI Analyze JD&quot; to automatically extract skills, tools, and responsibilities into structured matching weights.
            </p>
          </div>

          {/* Required Skills Chips */}
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">
              Required Technical Skills (Matched against student learning profiles)
            </label>
            <div className="flex flex-wrap gap-1.5 mb-2">
              {requiredSkills.map((sk) => (
                <span
                  key={sk}
                  className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-xs font-semibold bg-indigo-50 text-indigo-700 border border-indigo-200"
                >
                  {sk}
                  <button
                    type="button"
                    onClick={() => handleRemoveReqSkill(sk)}
                    className="hover:text-rose-600"
                  >
                    <X className="w-3 h-3" />
                  </button>
                </span>
              ))}
            </div>
            <div className="flex gap-2">
              <input
                type="text"
                value={newReqSkill}
                onChange={(e) => setNewReqSkill(e.target.value)}
                placeholder="Add skill (e.g. Java, Docker)..."
                className="text-xs rounded-xl border border-slate-300 px-3 py-1.5 text-slate-800 flex-1 focus:outline-hidden focus:border-indigo-600"
                onKeyDown={(e) => {
                  if (e.key === "Enter") {
                    e.preventDefault();
                    handleAddReqSkill();
                  }
                }}
              />
              <Button type="button" variant="outline" size="sm" onClick={handleAddReqSkill}>
                Add
              </Button>
            </div>
          </div>

          {/* Optional Skills Chips */}
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">
              Preferred / Optional Skills
            </label>
            <div className="flex flex-wrap gap-1.5 mb-2">
              {optionalSkills.map((sk) => (
                <span
                  key={sk}
                  className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-xs font-semibold bg-slate-100 text-slate-700 border border-slate-200"
                >
                  {sk}
                  <button
                    type="button"
                    onClick={() => handleRemoveOptSkill(sk)}
                    className="hover:text-rose-600"
                  >
                    <X className="w-3 h-3" />
                  </button>
                </span>
              ))}
            </div>
            <div className="flex gap-2">
              <input
                type="text"
                value={newOptSkill}
                onChange={(e) => setNewOptSkill(e.target.value)}
                placeholder="Add optional skill..."
                className="text-xs rounded-xl border border-slate-300 px-3 py-1.5 text-slate-800 flex-1 focus:outline-hidden focus:border-indigo-600"
                onKeyDown={(e) => {
                  if (e.key === "Enter") {
                    e.preventDefault();
                    handleAddOptSkill();
                  }
                }}
              />
              <Button type="button" variant="outline" size="sm" onClick={handleAddOptSkill}>
                Add
              </Button>
            </div>
          </div>

          {/* Matching Threshold Slider */}
          <div className="pt-2">
            <div className="flex items-center justify-between mb-1">
              <label className="text-xs font-semibold text-slate-700 flex items-center gap-1.5">
                <Sliders className="w-3.5 h-3.5 text-indigo-600" />
                <span>AI Minimum Match Threshold</span>
              </label>
              <span className="text-xs font-extrabold text-indigo-700 bg-indigo-50 px-2 py-0.5 rounded border border-indigo-200">
                {matchingThreshold}%
              </span>
            </div>
            <input
              type="range"
              min="30"
              max="90"
              step="5"
              value={matchingThreshold}
              onChange={(e) => setMatchingThreshold(Number(e.target.value))}
              className="w-full accent-indigo-600 cursor-pointer"
            />
            <p className="text-[11px] text-slate-400 mt-1">
              Candidates with explainable score &gt;= {matchingThreshold}% will be suggested automatically.
            </p>
          </div>
        </Card>

        {/* Submit */}
        <div className="flex justify-end gap-3 pt-2">
          <Link href="/hr/dashboard">
            <Button variant="ghost" size="lg">
              Cancel
            </Button>
          </Link>
          <Button
            type="submit"
            variant="primary"
            size="lg"
            isLoading={submitting}
            rightIcon={<ArrowRight className="w-4 h-4" />}
          >
            {submitting ? "Publishing Drive..." : "Publish Recruitment Drive"}
          </Button>
        </div>
      </form>
    </div>
  );
}
