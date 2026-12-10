"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { ArrowRight } from "lucide-react";
import { portfolioApi } from "@/lib/api";
import { enforceRoleAccess } from "@/lib/auth";

export default function PortfolioPage() {
  const router = useRouter();
  const [portfolio, setPortfolio] = useState<any | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!enforceRoleAccess(router, ["student", "head_admin"])) {
      return;
    }
    async function loadPortfolio() {
      try {
        setLoading(true);
        const data = await portfolioApi.getMyPortfolio();
        setPortfolio(data);
      } catch (err: any) {
        if (err.status === 401) {
          router.push("/login");
          return;
        }
        setError(err.message || "Failed to load student portfolio.");
      } finally {
        setLoading(false);
      }
    }
    loadPortfolio();
  }, [router]);

  return (
    <div className="bg-slate-50 text-slate-900 rounded-2xl p-4 sm:p-6">
      <div className="max-w-6xl mx-auto">
        <div className="mb-8 flex flex-col sm:flex-row sm:items-end justify-between gap-4">
          <div>
            <div className="flex items-center gap-2 text-xs text-slate-500 mb-2">
              <Link href="/dashboard" className="hover:text-indigo-600 transition">
                Dashboard
              </Link>
              <span>/</span>
              <Link href="/projects" className="hover:text-indigo-600 transition">
                Projects
              </Link>
              <span>/</span>
              <span className="text-slate-800 font-semibold">Portfolio &amp; Credentials</span>
            </div>
            <h1 className="text-3xl font-extrabold tracking-tight text-slate-900">Student Portfolio &amp; Verified Credentials</h1>
            <p className="mt-2 text-slate-600">
              Immutable proof of engineering capability backed by hidden tests, rubric evaluations, and Socratic defense.
            </p>
          </div>
          <Link
            href="/projects"
            className="shrink-0 inline-flex items-center gap-1.5 px-4 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-700 text-xs font-bold text-white shadow-xs transition"
          >
            <span>Explore Projects</span>
            <ArrowRight className="w-3.5 h-3.5" />
          </Link>
        </div>

        {loading ? (
          <div className="py-20 text-center text-slate-500">Loading portfolio evidence...</div>
        ) : error ? (
          <div className="p-4 bg-rose-50 border border-rose-200 text-rose-700 rounded-lg">
            {error}
          </div>
        ) : (
          <div>
            {/* Summary Cards */}
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-6 mb-10">
              <div className="p-6 bg-white border border-slate-200 rounded-2xl shadow-sm">
                <span className="text-xs uppercase font-bold text-slate-500">Enrolled Projects</span>
                <div className="text-3xl font-black mt-2 text-indigo-600">
                  {portfolio?.enrolled_projects_count || 0}
                </div>
              </div>
              <div className="p-6 bg-white border border-slate-200 rounded-2xl shadow-sm">
                <span className="text-xs uppercase font-bold text-slate-500">Completed Projects</span>
                <div className="text-3xl font-black mt-2 text-emerald-600">
                  {portfolio?.completed_projects_count || 0}
                </div>
              </div>
              <div className="p-6 bg-white border border-slate-200 rounded-2xl shadow-sm">
                <span className="text-xs uppercase font-bold text-slate-500">Verified Credentials</span>
                <div className="text-3xl font-black mt-2 text-amber-600">
                  {portfolio?.verified_credentials_count || 0}
                </div>
              </div>
            </div>

            {/* Verified Credentials Section */}
            <div className="mb-10">
              <h2 className="text-xl font-bold text-slate-900 mb-4">Cryptographically Verified Credentials</h2>
              {portfolio?.credentials?.length === 0 ? (
                <div className="p-8 text-center bg-white border border-slate-200 rounded-2xl text-slate-500">
                  No credentials issued yet. Complete a practical project to earn a verified credential.
                </div>
              ) : (
                <div className="space-y-4">
                  {portfolio?.credentials?.map((c: any) => (
                    <div
                      key={c.credential_id}
                      className="p-6 bg-white border border-slate-200 rounded-xl flex flex-col sm:flex-row sm:items-center justify-between gap-4"
                    >
                      <div>
                        <div className="flex items-center gap-2 mb-1">
                          <span className="px-2.5 py-0.5 text-xs font-bold uppercase rounded-full bg-emerald-50 text-emerald-700 border border-emerald-200">
                            HMAC Verified
                          </span>
                          <span className="text-xs text-slate-500">Tier: {c.verification_tier}</span>
                        </div>
                        <div className="text-sm font-mono text-slate-700 break-all">
                          {c.credential_id}
                        </div>
                        <div className="text-xs text-slate-500 mt-1">
                          Issued: {new Date(c.issued_at).toLocaleDateString()} · Expires: {new Date(c.expires_at).toLocaleDateString()}
                        </div>
                      </div>
                      <Link
                        href={`/verify/${c.credential_id}`}
                        className="inline-flex items-center justify-center gap-1.5 px-4 py-2 text-sm font-semibold text-indigo-700 bg-indigo-50 hover:bg-indigo-100 border border-indigo-200/80 rounded-lg"
                      >
                        <span>Verify Record</span>
                        <ArrowRight className="w-3.5 h-3.5" />
                      </Link>
                    </div>
                  ))}
                </div>
              )}
            </div>

            {/* Projects List */}
            <div>
              <h2 className="text-xl font-bold text-slate-900 mb-4">Projects Track</h2>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                {portfolio?.projects?.map((p: any) => (
                  <div
                    key={p.id}
                    className="p-6 bg-white border border-slate-200 rounded-xl shadow-2xs"
                  >
                    <div className="flex items-center justify-between mb-2">
                      <span className="text-xs font-semibold uppercase text-slate-500">{p.tier}</span>
                      <span
                        className={`text-xs px-2 py-0.5 rounded-full font-bold uppercase border ${
                          p.status === "verified"
                            ? "bg-emerald-50 text-emerald-700 border-emerald-200"
                            : p.status === "submitted"
                            ? "bg-blue-50 text-blue-700 border-blue-200"
                            : "bg-amber-50 text-amber-800 border-amber-200"
                        }`}
                      >
                        {p.status}
                      </span>
                    </div>
                    <h3 className="font-bold text-slate-900 mb-2">{p.title}</h3>
                    <div className="text-xs text-slate-500 mb-4">Milestone: {p.current_milestone_index}</div>
                    <Link
                      href={`/projects/${p.slug}`}
                      className="inline-flex items-center gap-1 text-xs font-semibold text-indigo-600 hover:underline"
                    >
                      <span>Open Project</span>
                      <ArrowRight className="w-3.5 h-3.5" />
                    </Link>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
