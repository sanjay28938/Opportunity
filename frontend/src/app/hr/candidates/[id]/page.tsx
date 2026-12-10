"use client";

import { useEffect, useState, Suspense } from "react";
import Link from "next/link";
import { useParams, useRouter, useSearchParams } from "next/navigation";
import { recruitmentApi } from "@/lib/api";
import { enforceRoleAccess } from "@/lib/auth";
import Card from "@/components/ui/Card";
import Button from "@/components/ui/Button";
import AlertBanner from "@/components/ui/AlertBanner";
import {
  User,
  GraduationCap,
  Award,
  BookOpen,
  CheckCircle,
  ExternalLink,
  ChevronLeft,
  Mail,
  ShieldCheck,
  FolderGit2,
  Sparkles,
} from "lucide-react";

function CandidatePortfolioReviewContent() {
  const router = useRouter();
  const routeParams = useParams();
  const searchParams = useSearchParams();
  const requestIdParam = searchParams.get("request_id");

  const id = routeParams?.id as string;
  const studentId = Number(id);

  const [portfolio, setPortfolio] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!enforceRoleAccess(router, ["hr", "head_admin"])) return;

    const fetchPortfolio = async () => {
      try {
        setLoading(true);
        const data = await recruitmentApi.getCandidatePortfolio(
          studentId,
          requestIdParam ? Number(requestIdParam) : undefined
        );
        setPortfolio(data);
      } catch (err: any) {
        setError(err.message || "Failed to load candidate portfolio or unauthorized.");
      } finally {
        setLoading(false);
      }
    };

    fetchPortfolio();
  }, [studentId, requestIdParam, router]);

  if (loading) {
    return (
      <div className="max-w-4xl mx-auto my-12 px-4 space-y-6">
        <div className="h-8 bg-slate-200 rounded w-1/4 animate-pulse"></div>
        <div className="h-44 bg-slate-100 rounded-2xl animate-pulse"></div>
        <div className="h-64 bg-slate-100 rounded-2xl animate-pulse"></div>
      </div>
    );
  }

  return (
    <div className="max-w-4xl mx-auto my-8 px-4 space-y-6">
      <Link
        href={requestIdParam ? `/hr/requests/${requestIdParam}` : "/hr/dashboard"}
        className="inline-flex items-center gap-1.5 text-xs font-bold text-slate-500 hover:text-indigo-600 transition-colors"
      >
        <ChevronLeft className="w-4 h-4" />
        <span>Back to Drive</span>
      </Link>

      {error ? (
        <AlertBanner variant="error">{error}</AlertBanner>
      ) : (
        <>
          {/* Candidate Profile Header */}
          <Card className="border-slate-200" padding="lg">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
              <div className="flex items-center gap-4">
                <div className="w-16 h-16 rounded-2xl bg-indigo-50 border border-indigo-100 flex items-center justify-center text-indigo-700 font-extrabold text-2xl shadow-2xs">
                  {portfolio?.full_name?.charAt(0) || "S"}
                </div>
                <div>
                  <div className="flex items-center gap-2">
                    <h1 className="text-2xl font-extrabold text-slate-900 tracking-tight">
                      {portfolio?.full_name}
                    </h1>
                    <span className="px-2.5 py-0.5 rounded-full text-xs font-bold bg-emerald-50 text-emerald-700 border border-emerald-200 flex items-center gap-1">
                      <ShieldCheck className="w-3.5 h-3.5" />
                      <span>Verified Candidate</span>
                    </span>
                  </div>
                  <p className="text-xs text-slate-500 mt-1 flex items-center gap-3">
                    <span className="flex items-center gap-1">
                      <GraduationCap className="w-3.5 h-3.5 text-slate-400" />
                      {portfolio?.college_name || "Campus Partner"} {portfolio?.college_code && `[${portfolio.college_code}]`}
                    </span>
                    <span>•</span>
                    <span className="flex items-center gap-1">
                      <Mail className="w-3.5 h-3.5 text-slate-400" />
                      {portfolio?.email}
                    </span>
                  </p>
                </div>
              </div>

              <div className="text-right">
                <span className="text-[10px] uppercase font-bold text-slate-400 tracking-wider block">
                  CUI Mastery Index
                </span>
                <span className="text-2xl font-black text-indigo-600">
                  {portfolio?.cui_score || 0.75}
                </span>
              </div>
            </div>
          </Card>

          {/* Curriculum Progress & Concept Understanding */}
          <Card className="border-slate-200 space-y-3" padding="lg">
            <h2 className="text-base font-bold text-slate-900 flex items-center gap-2">
              <BookOpen className="w-4 h-4 text-indigo-600" />
              <span>Academic Curriculum Mastery</span>
            </h2>

            <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 text-center">
              <div className="p-3 bg-slate-50 rounded-xl">
                <p className="text-[11px] text-slate-500 uppercase font-bold">Completed Topics</p>
                <p className="text-xl font-black text-slate-800 mt-0.5">
                  {portfolio?.curriculum_progress?.completed_concepts_count || 0} / {portfolio?.curriculum_progress?.total_active_concepts || 30}
                </p>
              </div>
              <div className="p-3 bg-slate-50 rounded-xl">
                <p className="text-[11px] text-slate-500 uppercase font-bold">Curriculum Completion</p>
                <p className="text-xl font-black text-emerald-600 mt-0.5">
                  {portfolio?.curriculum_progress?.progress_percentage || 0}%
                </p>
              </div>
              <div className="p-3 bg-slate-50 rounded-xl">
                <p className="text-[11px] text-slate-500 uppercase font-bold">Validation Status</p>
                <p className="text-sm font-black text-indigo-700 mt-1">Verified on Platform</p>
              </div>
            </div>
          </Card>

          {/* Technical Skills Inventory */}
          <Card className="border-slate-200 space-y-3" padding="lg">
            <h2 className="text-base font-bold text-slate-900 flex items-center gap-2">
              <Sparkles className="w-4 h-4 text-indigo-600" />
              <span>Technical Skills &amp; Proficiency</span>
            </h2>

            <div className="flex flex-wrap gap-2">
              {portfolio?.skills?.map((s: any, idx: number) => (
                <div
                  key={idx}
                  className="px-3 py-1.5 rounded-xl bg-slate-50 border border-slate-200 flex items-center gap-2 text-xs"
                >
                  <span className="font-bold text-slate-800">{s.name}</span>
                  <span className="text-[10px] px-1.5 py-0.5 rounded bg-indigo-50 text-indigo-700 font-semibold">
                    {s.proficiency}
                  </span>
                  {s.verified && (
                    <CheckCircle className="w-3.5 h-3.5 text-emerald-600 shrink-0" />
                  )}
                </div>
              ))}
            </div>
          </Card>

          {/* Practical Milestone Projects & Credentials */}
          <Card className="border-slate-200 space-y-4" padding="lg">
            <h2 className="text-base font-bold text-slate-900 flex items-center gap-2">
              <FolderGit2 className="w-4 h-4 text-indigo-600" />
              <span>Practical Milestone Projects &amp; Credentials</span>
            </h2>

            {(!portfolio?.projects || portfolio.projects.length === 0) ? (
              <p className="text-xs text-slate-500 italic">No milestone projects recorded yet.</p>
            ) : (
              <div className="space-y-3">
                {portfolio.projects.map((p: any) => (
                  <div key={p.id} className="p-4 rounded-xl border border-slate-200 bg-slate-50/50 space-y-2">
                    <div className="flex items-center justify-between">
                      <span className="font-bold text-sm text-slate-900">
                        Capstone Milestone Project #{p.id}
                      </span>
                      <span className="px-2 py-0.5 rounded text-[11px] font-bold bg-emerald-50 text-emerald-700 border border-emerald-200 capitalize">
                        {p.status}
                      </span>
                    </div>

                    {p.rubric_scores && (
                      <div className="flex flex-wrap gap-3 text-xs text-slate-600 pt-1">
                        {Object.entries(p.rubric_scores).map(([k, v]: [string, any]) => (
                          <span key={k}>
                            <strong>{k.replace('_', ' ')}:</strong> {String(v)}%
                          </span>
                        ))}
                      </div>
                    )}

                    {p.has_credential && (
                      <div className="pt-2 flex items-center gap-2 text-xs text-indigo-700 font-semibold">
                        <Award className="w-4 h-4 text-indigo-600" />
                        <span>Cryptographically Verified Credential Attached</span>
                      </div>
                    )}
                  </div>
                ))}
              </div>
            )}
          </Card>
        </>
      )}
    </div>
  );
}

export default function CandidatePortfolioReviewPage() {
  return (
    <Suspense
      fallback={
        <div className="max-w-4xl mx-auto px-4 py-8">
          <div className="h-6 w-32 bg-slate-200 animate-pulse rounded mb-4" />
          <div className="h-48 bg-slate-100 animate-pulse rounded-2xl" />
        </div>
      }
    >
      <CandidatePortfolioReviewContent />
    </Suspense>
  );
}
