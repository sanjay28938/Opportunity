"use client";

import { useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import Link from "next/link";
import { ArrowLeft, ArrowRight } from "lucide-react";
import { projectApi } from "@/lib/api";
import { isAuthenticated } from "@/lib/auth";
import { ProjectTemplate } from "@/types/project";
import { AlertBanner } from "@/components/ui/AlertBanner";

export default function ProjectDetailPage() {
  const router = useRouter();
  const params = useParams();
  const slug = params.slug as string;

  const [template, setTemplate] = useState<ProjectTemplate | null>(null);
  const [loading, setLoading] = useState(true);
  const [enrolling, setEnrolling] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [enrollBanner, setEnrollBanner] = useState<{ variant: "success" | "error"; message: string } | null>(null);

  useEffect(() => {
    async function loadTemplate() {
      try {
        setLoading(true);
        const data = await projectApi.getTemplate(slug);
        setTemplate(data);
      } catch (err: any) {
        setError(err.message || "Failed to load project details.");
      } finally {
        setLoading(false);
      }
    }
    if (slug) loadTemplate();
  }, [slug]);

  const handleEnroll = async () => {
    if (!isAuthenticated()) {
      router.push("/login");
      return;
    }
    try {
      setEnrolling(true);
      setEnrollBanner(null);
      await projectApi.enroll(slug);
      setEnrollBanner({
        variant: "success",
        message: `Successfully enrolled in ${template?.title}!`,
      });
    } catch (err: any) {
      setEnrollBanner({
        variant: "error",
        message: `Enrollment failed: ${err.message || "Unknown error"}`,
      });
    } finally {
      setEnrolling(false);
    }
  };

  if (loading) {
    return (
      <div className="bg-slate-50 text-slate-900 rounded-2xl p-6">
        <div className="max-w-4xl mx-auto py-20 text-center text-slate-500">Loading project specification...</div>
      </div>
    );
  }

  if (error || !template) {
    return (
      <div className="bg-slate-50 text-slate-900 rounded-2xl p-6">
        <div className="max-w-4xl mx-auto py-20 text-center">
          <p className="text-rose-700 font-medium mb-4">{error || "Project not found."}</p>
          <Link href="/projects" className="inline-flex items-center gap-1.5 text-indigo-600 hover:underline font-medium">
            <ArrowLeft className="w-4 h-4" />
            <span>Back to Catalog</span>
          </Link>
        </div>
      </div>
    );
  }

  return (
    <div className="bg-slate-50 text-slate-900 rounded-2xl p-4 sm:p-6">
      <div className="max-w-4xl mx-auto">
        <div className="mb-6 flex items-center justify-between gap-3">
          <Link href="/projects" className="inline-flex items-center gap-1.5 text-sm font-medium text-indigo-600 hover:underline">
            <ArrowLeft className="w-4 h-4" />
            <span>Back to Projects</span>
          </Link>
          <Link href="/portfolio" className="inline-flex items-center gap-1.5 text-xs font-semibold text-slate-600 hover:text-indigo-600">
            <span>My Portfolio &amp; Credentials</span>
            <ArrowRight className="w-3.5 h-3.5" />
          </Link>
        </div>

        <div className="bg-white border border-slate-200 rounded-2xl p-8 mb-8 shadow-sm">
          <div className="flex items-center gap-3 mb-4">
            <span className="px-3 py-1 text-xs font-semibold uppercase tracking-wider rounded-full bg-indigo-50 text-indigo-700 border border-indigo-200">
              Level {template.difficulty_level} · {template.tier}
            </span>
            <span className="text-xs text-slate-500">Suite: {template.test_suite_version}</span>
          </div>

          <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900 mb-4">
            {template.title}
          </h1>

          <p className="text-base text-slate-700 mb-6">
            {template.summary}
          </p>

          <div className="p-4 bg-slate-50 border border-slate-200/80 rounded-xl mb-6">
            <h3 className="text-sm font-semibold uppercase tracking-wider text-slate-500 mb-2">
              Engineering Problem Statement
            </h3>
            <p className="text-sm text-slate-700">
              {template.problem_statement}
            </p>
          </div>

          <div className="flex flex-wrap gap-4 mb-6">
            <div>
              <span className="text-xs text-slate-500 block">Required Concept Prerequisites:</span>
              <div className="flex flex-wrap gap-1 mt-1">
                {template.prerequisites?.map((prereq) => (
                  <span
                    key={prereq}
                    className="px-2 py-0.5 text-xs font-mono bg-slate-100 text-slate-700 border border-slate-200/80 rounded"
                  >
                    {prereq}
                  </span>
                ))}
              </div>
            </div>
          </div>

          {enrollBanner && (
            <div className="mb-4">
              <AlertBanner
                variant={enrollBanner.variant}
                title={enrollBanner.variant === "success" ? "Enrollment Confirmed" : "Enrollment Failed"}
                onDismiss={() => setEnrollBanner(null)}
              >
                {enrollBanner.message}
              </AlertBanner>
            </div>
          )}

          <div className="flex flex-wrap items-center gap-3">
            <button
              onClick={handleEnroll}
              disabled={enrolling}
              className="w-full sm:w-auto px-6 py-3 bg-indigo-600 hover:bg-indigo-700 text-white font-semibold rounded-xl transition-colors disabled:opacity-50"
            >
              {enrolling ? "Enrolling..." : "Enroll & Open Workspace"}
            </button>
            {enrollBanner?.variant === "success" && (
              <Link
                href="/portfolio"
                className="w-full sm:w-auto inline-flex items-center justify-center gap-1.5 px-5 py-3 bg-emerald-600 hover:bg-emerald-700 text-white font-semibold rounded-xl transition-colors"
              >
                <span>Open in My Portfolio</span>
                <ArrowRight className="w-4 h-4" />
              </Link>
            )}
          </div>
        </div>

        {/* Milestones Section */}
        <div className="mb-8">
          <h2 className="text-xl font-bold text-slate-900 mb-4">Milestone Progression ({template.milestones?.length || 0})</h2>
          <div className="space-y-4">
            {template.milestones?.map((m, idx) => (
              <div
                key={m.index}
                className="p-6 bg-white border border-slate-200 rounded-xl shadow-2xs"
              >
                <div className="flex items-center justify-between mb-2">
                  <div className="flex items-center gap-2">
                    <span className="w-6 h-6 flex items-center justify-center rounded-full bg-indigo-100 text-indigo-700 text-xs font-bold">
                      {idx + 1}
                    </span>
                    <h3 className="font-bold text-slate-900">{m.name}</h3>
                  </div>
                  <span
                    className={`text-xs px-2.5 py-0.5 rounded-full font-semibold uppercase ${
                      m.milestone_type === "fault_repair"
                        ? "bg-amber-50 text-amber-800 border border-amber-200"
                        : "bg-emerald-50 text-emerald-700 border border-emerald-200"
                    }`}
                  >
                    {m.milestone_type === "fault_repair" ? "Fault Repair" : "Feature"}
                  </span>
                </div>
                <p className="text-sm text-slate-600 mb-3">{m.instructions}</p>
                <div className="text-xs text-slate-500">
                  <span className="font-semibold text-slate-700">Expected Deliverables: </span>
                  {m.deliverables?.join(", ")}
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Socratic Defense Overview */}
        <div className="p-6 bg-white border border-slate-200 rounded-xl mb-8 shadow-2xs">
          <h2 className="text-lg font-bold text-slate-900 mb-2">Socratic Defense Questions (3)</h2>
          <p className="text-xs text-slate-500 mb-4">
            Prior to completion, you must defend your architectural decisions and invariants.
          </p>
          <ul className="space-y-3">
            {template.defense_questions?.map((q, idx) => (
              <li key={q.id} className="text-sm text-slate-700 flex items-start gap-2">
                <span className="font-semibold text-slate-500">Q{idx + 1}:</span>
                <span>{q.prompt}</span>
              </li>
            ))}
          </ul>
        </div>
      </div>
    </div>
  );
}
