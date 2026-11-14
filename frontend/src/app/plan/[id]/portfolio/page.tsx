"use client";

import { useEffect, useState, useCallback } from "react";
import { useParams, useRouter } from "next/navigation";
import Link from "next/link";
import {
  Briefcase,
  Copy,
  Check,
  Layers,
  Award,
  FileText,
  Code2,
  Download,
  Target,
  ArrowLeft,
  AlertCircle,
} from "lucide-react";
import { portfolioApi } from "@/lib/api";
import { isAuthenticated } from "@/lib/auth";
import { PortfolioResponse, ProjectPortfolioItem } from "@/types";

export default function PortfolioResumePage() {
  const router = useRouter();
  const params = useParams();
  const planId = Number(params?.id);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [portfolio, setPortfolio] = useState<PortfolioResponse | null>(null);

  // Active UI tabs
  const [activeProjectIdx, setActiveProjectIdx] = useState(0);
  const [viewMode, setViewMode] = useState<"resume" | "readme">("resume");

  // Copy states
  const [copiedPitch, setCopiedPitch] = useState(false);
  const [copiedBullets, setCopiedBullets] = useState(false);
  const [copiedReadme, setCopiedReadme] = useState(false);

  const loadPortfolio = useCallback(async () => {
    if (!isAuthenticated()) {
      router.push("/login");
      return;
    }

    if (isNaN(planId)) {
      setError("Invalid plan ID.");
      setLoading(false);
      return;
    }

    try {
      setLoading(true);
      setError(null);
      const data = await portfolioApi.getPortfolio(planId);
      setPortfolio(data);
    } catch (err: any) {
      if (err.status === 401) {
        router.push("/login");
        return;
      }
      setError(err.message || "Failed to load project portfolio & resume data.");
    } finally {
      setLoading(false);
    }
  }, [planId, router]);

  useEffect(() => {
    loadPortfolio();
  }, [loadPortfolio]);

  const handleCopyPitch = () => {
    if (!portfolio?.summary_pitch) return;
    navigator.clipboard.writeText(portfolio.summary_pitch);
    setCopiedPitch(true);
    setTimeout(() => setCopiedPitch(false), 2000);
  };

  const handleCopyBullets = (bullets: string[]) => {
    navigator.clipboard.writeText(bullets.join("\n"));
    setCopiedBullets(true);
    setTimeout(() => setCopiedBullets(false), 2000);
  };

  const handleCopyReadme = (readme: string) => {
    navigator.clipboard.writeText(readme);
    setCopiedReadme(true);
    setTimeout(() => setCopiedReadme(false), 2000);
  };

  const handleDownloadReadme = (project: ProjectPortfolioItem) => {
    const blob = new Blob([project.readme_markdown], { type: "text/markdown;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    const sanitizedTitle = project.title.toLowerCase().replace(/[^a-z0-9]/g, "_");
    link.download = `${sanitizedTitle}_README.md`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
  };

  if (loading) {
    return (
      <div className="max-w-4xl mx-auto py-24 text-center">
        <div className="w-12 h-12 border-4 border-indigo-200 border-t-indigo-600 rounded-full animate-spin mx-auto mb-4" />
        <h2 className="text-lg font-bold text-slate-800">Generating Portfolio &amp; Resume Assets...</h2>
        <p className="text-sm text-slate-500 mt-1">
          Assembling production READMEs, ATS Google XYZ bullets, and skill matrices...
        </p>
      </div>
    );
  }

  if (error || !portfolio) {
    return (
      <div className="max-w-xl mx-auto my-12 bg-white p-8 rounded-2xl border border-slate-200/80 text-center shadow-xs">
        <div className="w-12 h-12 bg-rose-50 text-rose-600 rounded-full flex items-center justify-center mx-auto mb-4 text-xl border border-rose-100">
          <AlertCircle className="w-6 h-6 text-rose-600" />
        </div>
        <h2 className="text-xl font-bold text-slate-900 mb-2">Portfolio Unavailable</h2>
        <p className="text-sm text-slate-600 mb-6">{error || "Could not load portfolio data."}</p>
        <Link
          href={`/plan/${planId}`}
          className="px-5 py-2.5 rounded-xl bg-indigo-600 text-white font-medium hover:bg-indigo-700 transition inline-flex items-center gap-1.5 text-sm shadow-xs"
        >
          <ArrowLeft className="w-4 h-4" />
          <span>Back to Roadmap</span>
        </Link>
      </div>
    );
  }

  const currentProject = portfolio.projects[activeProjectIdx] || portfolio.projects[0];

  return (
    <div className="max-w-5xl mx-auto pb-20 px-4 sm:px-6">
      {/* Top Breadcrumb */}
      <div className="mb-6 flex items-center justify-between">
        <Link
          href={`/plan/${planId}`}
          className="text-sm font-medium text-slate-500 hover:text-indigo-600 transition inline-flex items-center gap-1.5"
        >
          <ArrowLeft className="w-4 h-4" />
          <span>Back to Roadmap</span>
        </Link>
        <span className="text-xs font-semibold px-3 py-1 rounded-full bg-indigo-50 text-indigo-700 border border-indigo-200/80 flex items-center gap-1.5">
          <Briefcase className="w-3.5 h-3.5 text-indigo-600" />
          <span>Placement Accelerator</span>
        </span>
      </div>

      {/* Header Banner */}
      <div className="bg-white border border-slate-200/80 rounded-3xl p-6 sm:p-8 shadow-xs mb-8">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-6">
          <div className="space-y-2">
            <div className="flex items-center gap-2">
              <span className="px-3 py-1 rounded-full text-xs font-bold uppercase tracking-wider bg-indigo-50 text-indigo-700 border border-indigo-200/80">
                {portfolio.target_role}
              </span>
              <span className="text-xs text-slate-500 font-medium">
                3 Production Projects • ATS Optimized
              </span>
            </div>
            <h1 className="text-2xl sm:text-3xl font-extrabold tracking-tight text-slate-900">
              Project Portfolio &amp; Resume Builder
            </h1>
            <p className="text-xs sm:text-sm text-slate-600 max-w-2xl leading-relaxed">
              Export ready-to-commit GitHub documentation and recruiter-differentiating Google XYZ bullet points calibrated to your career roadmap.
            </p>
          </div>

          <div className="shrink-0 flex items-center gap-3">
            <Link
              href={`/plan/${planId}`}
              className="px-4 py-2.5 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-700 border border-slate-200 text-xs font-semibold transition"
            >
              View Plan Checklist
            </Link>
          </div>
        </div>

        {/* Recruiter Summary Pitch Card */}
        {portfolio.summary_pitch && (
          <div className="mt-6 pt-6 border-t border-slate-100 flex flex-col sm:flex-row sm:items-start justify-between gap-4 bg-indigo-50/70 p-4 rounded-2xl border border-indigo-100">
            <div className="space-y-1">
              <span className="text-[10px] font-bold uppercase tracking-wider text-indigo-700 block">
                ATS Professional Summary Pitch (Ready for LinkedIn &amp; Resume Header)
              </span>
              <p className="text-xs text-indigo-950 leading-relaxed font-mono font-medium">
                &ldquo;{portfolio.summary_pitch}&rdquo;
              </p>
            </div>
            <button
              onClick={handleCopyPitch}
              className="shrink-0 px-3 py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-700 text-white text-xs font-semibold transition flex items-center gap-1.5 self-start shadow-xs"
            >
              {copiedPitch ? (
                <>
                  <Check className="w-3.5 h-3.5" />
                  <span>Copied!</span>
                </>
              ) : (
                <>
                  <Copy className="w-3.5 h-3.5" />
                  <span>Copy Pitch</span>
                </>
              )}
            </button>
          </div>
        )}
      </div>

      {/* ========================================================
          CATEGORIZED TECHNICAL SKILL MATRIX
          ======================================================== */}
      {portfolio.skill_matrix && portfolio.skill_matrix.length > 0 && (
        <section className="mb-10">
          <div className="mb-4">
            <h2 className="text-lg font-bold text-slate-900 flex items-center gap-2">
              <Layers className="w-5 h-5 text-indigo-600" />
              <span>Categorized Technical Skill Matrix</span>
            </h2>
            <p className="text-xs text-slate-500 mt-0.5">
              Copy-ready skill groupings tailored for your ATS resume technical skills section.
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {portfolio.skill_matrix.map((group, gIdx) => (
              <div
                key={gIdx}
                className="bg-white rounded-xl border border-slate-200/80 p-5 shadow-xs hover:border-indigo-200 transition"
              >
                <div className="flex items-center justify-between pb-2.5 mb-3 border-b border-slate-100">
                  <h3 className="font-bold text-slate-900 text-xs uppercase tracking-wider">
                    {group.category}
                  </h3>
                  <span className="text-[10px] font-bold px-2 py-0.5 rounded-full bg-slate-100 text-slate-600">
                    {group.skills.length} skills
                  </span>
                </div>
                <div className="flex flex-wrap gap-1.5">
                  {group.skills.map((skill, sIdx) => (
                    <span
                      key={sIdx}
                      className="px-2.5 py-1 rounded-md text-xs font-medium bg-slate-50 text-slate-700 border border-slate-200"
                    >
                      {skill}
                    </span>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </section>
      )}

      {/* ========================================================
          CAPSTONE PROJECTS & DOCUMENTATION GENERATOR
          ======================================================== */}
      <section className="mb-12">
        <div className="mb-4 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div>
            <h2 className="text-lg font-bold text-slate-900 flex items-center gap-2">
              <Award className="w-5 h-5 text-indigo-600" />
              <span>Production Capstone Projects ({portfolio.projects.length})</span>
            </h2>
            <p className="text-xs text-slate-500 mt-0.5">
              Select a project to inspect architecture specs, ATS resume bullets, and full GitHub README.
            </p>
          </div>

          {/* View Mode Toggle */}
          <div className="flex items-center p-1 bg-slate-100 rounded-xl border border-slate-200 self-start">
            <button
              onClick={() => setViewMode("resume")}
              className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition flex items-center gap-1.5 ${
                viewMode === "resume"
                  ? "bg-white text-indigo-700 shadow-2xs font-bold"
                  : "text-slate-600 hover:text-slate-900"
              }`}
            >
              <FileText className="w-3.5 h-3.5" />
              <span>ATS Resume Bullets</span>
            </button>
            <button
              onClick={() => setViewMode("readme")}
              className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition flex items-center gap-1.5 ${
                viewMode === "readme"
                  ? "bg-white text-indigo-700 shadow-2xs font-bold"
                  : "text-slate-600 hover:text-slate-900"
              }`}
            >
              <Code2 className="w-3.5 h-3.5" />
              <span>GitHub README.md</span>
            </button>
          </div>
        </div>

        {/* Project Selector Tabs */}
        <div className="flex items-center gap-2 mb-6 overflow-x-auto pb-1">
          {portfolio.projects.map((proj, pIdx) => {
            const isActive = pIdx === activeProjectIdx;
            return (
              <button
                key={pIdx}
                onClick={() => setActiveProjectIdx(pIdx)}
                className={`px-4 py-2.5 rounded-xl text-xs font-bold transition flex items-center gap-2 shrink-0 border ${
                  isActive
                    ? "bg-indigo-600 text-white border-indigo-600 shadow-xs"
                    : "bg-white text-slate-700 hover:bg-slate-50 border-slate-200"
                }`}
              >
                <span className="w-5 h-5 rounded-full bg-white/20 text-xs flex items-center justify-center font-black">
                  {pIdx + 1}
                </span>
                <span className="truncate max-w-[200px]">{proj.title}</span>
              </button>
            );
          })}
        </div>

        {/* Active Project Card */}
        {currentProject && (
          <div className="bg-white rounded-2xl border border-slate-200/80 shadow-xs overflow-hidden">
            {/* Project Header Bar */}
            <div className="p-6 sm:p-7 border-b border-slate-100 space-y-4">
              <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-4">
                <div>
                  <span className="text-[10px] font-bold uppercase tracking-wider text-indigo-700 bg-indigo-50 px-2.5 py-1 rounded-md border border-indigo-200/80">
                    Capstone Project #{activeProjectIdx + 1}
                  </span>
                  <h3 className="text-xl sm:text-2xl font-bold text-slate-900 mt-2">
                    {currentProject.title}
                  </h3>
                  <p className="text-xs text-slate-600 mt-1 max-w-2xl leading-relaxed">
                    {currentProject.real_world_use_case}
                  </p>
                </div>

                {/* Quick Action Buttons */}
                <div className="flex items-center gap-2 shrink-0">
                  <button
                    onClick={() => handleDownloadReadme(currentProject)}
                    className="px-3 py-2 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-800 text-xs font-semibold transition border border-slate-200 flex items-center gap-1.5"
                    title="Download complete README markdown file"
                  >
                    <Download className="w-3.5 h-3.5 text-slate-600" />
                    <span>Download README</span>
                  </button>
                  <button
                    onClick={() => handleCopyReadme(currentProject.readme_markdown)}
                    className="px-3.5 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-700 text-white text-xs font-bold transition shadow-xs flex items-center gap-1.5"
                  >
                    {copiedReadme ? (
                      <>
                        <Check className="w-3.5 h-3.5" />
                        <span>Copied README!</span>
                      </>
                    ) : (
                      <>
                        <Copy className="w-3.5 h-3.5" />
                        <span>Copy README</span>
                      </>
                    )}
                  </button>
                </div>
              </div>

              {/* Problem Statement & Tech Stack */}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs pt-2">
                <div className="p-3.5 bg-slate-50 rounded-xl border border-slate-100">
                  <strong className="block text-slate-900 font-semibold mb-1">
                    Problem Solved:
                  </strong>
                  <p className="text-slate-600 leading-relaxed">
                    {currentProject.problem_statement}
                  </p>
                </div>

                <div className="p-3.5 bg-slate-50 rounded-xl border border-slate-100">
                  <strong className="block text-slate-900 font-semibold mb-1">
                    Suggested Stack &amp; Tools:
                  </strong>
                  <div className="flex flex-wrap gap-1 mt-1.5">
                    {currentProject.suggested_stack.map((tech, tIdx) => (
                      <span
                        key={tIdx}
                        className="px-2 py-0.5 rounded text-[11px] font-semibold bg-white text-indigo-700 border border-slate-200"
                      >
                        {tech}
                      </span>
                    ))}
                  </div>
                </div>
              </div>
            </div>

            {/* TAB CONTENT: RESUME BULLETS vs README PREVIEW */}
            {viewMode === "resume" ? (
              /* ATS Resume Bullets View */
              <div className="p-6 sm:p-7 space-y-6">
                <div className="flex items-center justify-between">
                  <div>
                    <h4 className="text-sm font-bold text-slate-900 flex items-center gap-1.5">
                      <Target className="w-4 h-4 text-emerald-600" />
                      <span>Google XYZ Resume Bullet Points</span>
                    </h4>
                    <p className="text-xs text-slate-500 mt-0.5">
                      Structured as: <em>&ldquo;Accomplished [X] as measured by [Y], by doing [Z]&rdquo;</em>
                    </p>
                  </div>
                  <button
                    onClick={() => handleCopyBullets(currentProject.resume_bullet_points)}
                    className="px-3 py-1.5 rounded-lg bg-emerald-50 hover:bg-emerald-100 text-emerald-700 border border-emerald-200 text-xs font-semibold transition flex items-center gap-1.5"
                  >
                    {copiedBullets ? (
                      <>
                        <Check className="w-3.5 h-3.5" />
                        <span>Copied Bullets!</span>
                      </>
                    ) : (
                      <>
                        <Copy className="w-3.5 h-3.5" />
                        <span>Copy All Bullets</span>
                      </>
                    )}
                  </button>
                </div>

                <div className="space-y-3">
                  {currentProject.resume_bullet_points.map((bullet, bIdx) => (
                    <div
                      key={bIdx}
                      className="p-4 bg-emerald-50/40 rounded-xl border border-emerald-200/80 text-xs text-emerald-950 flex items-start gap-3 shadow-2xs hover:bg-emerald-50/70 transition"
                    >
                      <span className="w-5 h-5 rounded-full bg-emerald-600 text-white flex items-center justify-center font-bold text-[10px] shrink-0 mt-0.5">
                        {bIdx + 1}
                      </span>
                      <p className="leading-relaxed font-medium flex-1">
                        {bullet}
                      </p>
                    </div>
                  ))}
                </div>

                {/* Recruiter Appeal Callout */}
                <div className="p-4 bg-indigo-50/80 border border-indigo-200/80 rounded-xl text-xs text-indigo-950 flex items-start gap-3">
                  <Briefcase className="w-5 h-5 text-indigo-600 shrink-0 mt-0.5" />
                  <div>
                    <strong className="block font-bold mb-1 text-indigo-950">
                      Why Recruiters Value This Project:
                    </strong>
                    <p className="leading-relaxed text-slate-700 font-medium">
                      {currentProject.why_resume_worthy}
                    </p>
                  </div>
                </div>
              </div>
            ) : (
              /* GitHub README Markdown Preview */
              <div className="p-6 sm:p-7 space-y-4">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <span className="w-2.5 h-2.5 rounded-full bg-indigo-600 animate-pulse" />
                    <h4 className="text-xs font-bold text-slate-900 uppercase tracking-wider font-mono">
                      README.md Source &amp; Architecture
                    </h4>
                  </div>
                  <div className="flex items-center gap-2">
                    <button
                      onClick={() => handleCopyReadme(currentProject.readme_markdown)}
                      className="px-3 py-1.5 rounded-lg bg-slate-100 hover:bg-slate-200 text-slate-700 text-xs font-semibold transition flex items-center gap-1.5"
                    >
                      <Copy className="w-3.5 h-3.5" />
                      <span>Copy Markdown</span>
                    </button>
                    <button
                      onClick={() => handleDownloadReadme(currentProject)}
                      className="px-3 py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-700 text-white text-xs font-semibold transition flex items-center gap-1.5 shadow-xs"
                    >
                      <Download className="w-3.5 h-3.5" />
                      <span>Download .md</span>
                    </button>
                  </div>
                </div>

                <div className="p-5 bg-slate-50 rounded-xl border border-slate-200 text-slate-800 font-mono text-xs leading-relaxed overflow-x-auto whitespace-pre-wrap max-h-[500px]">
                  {currentProject.readme_markdown}
                </div>
              </div>
            )}
          </div>
        )}
      </section>
    </div>
  );
}
