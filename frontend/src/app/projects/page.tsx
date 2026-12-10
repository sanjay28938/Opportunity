"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { ArrowRight } from "lucide-react";
import { projectApi } from "@/lib/api";
import { ProjectTemplate } from "@/types/project";

const DOMAINS = [
  { id: 1, name: "Java Developer", tag: "Java" },
  { id: 2, name: "Python Developer", tag: "Python" },
  { id: 3, name: "Full Stack Web Developer", tag: "Full Stack" },
  { id: 4, name: "Data Analyst", tag: "Data Analysis" },
];

export default function ProjectsCatalogPage() {
  const [selectedDomain, setSelectedDomain] = useState<number | null>(null);
  const [templates, setTemplates] = useState<ProjectTemplate[]>([]);
  const [domainCounts, setDomainCounts] = useState<Record<number, number>>({});
  const [totalCount, setTotalCount] = useState<number | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function loadCatalog() {
      try {
        setLoading(true);
        setError(null);
        const data = await projectApi.getCatalog(selectedDomain || undefined);
        const filtered = selectedDomain !== null ? data.filter((p) => p.domain_id === selectedDomain) : data;
        setTemplates(filtered);
        if (selectedDomain === null) {
          setTotalCount(filtered.length);
          const counts: Record<number, number> = {};
          for (const item of filtered) {
            counts[item.domain_id] = (counts[item.domain_id] || 0) + 1;
          }
          setDomainCounts(counts);
        }
      } catch (err: any) {
        setError(err.message || "Failed to load project catalog.");
      } finally {
        setLoading(false);
      }
    }
    loadCatalog();
  }, [selectedDomain]);

  return (
    <div className="bg-slate-50 text-slate-900 rounded-2xl p-4 sm:p-6">
      <div className="max-w-7xl mx-auto">
        <div className="mb-8 flex flex-col sm:flex-row sm:items-end justify-between gap-4">
          <div>
            <div className="flex items-center gap-2 text-xs text-slate-500 mb-2">
              <Link href="/dashboard" className="hover:text-indigo-600 transition">
                Dashboard
              </Link>
              <span>/</span>
              <Link href="/curriculum" className="hover:text-indigo-600 transition">
                Semester Plan
              </Link>
              <span>/</span>
              <span className="text-slate-800 font-semibold">Projects</span>
            </div>
            <h1 className="text-3xl font-extrabold tracking-tight text-slate-900">Practical Engineering Projects</h1>
            <p className="mt-2 text-slate-600">
              Real-world software projects with hidden test suites, fault-repair milestones, and Socratic defense. Understanding is evaluated through working code.
            </p>
          </div>
          <Link
            href="/portfolio"
            className="shrink-0 inline-flex items-center gap-1.5 px-4 py-2.5 rounded-xl bg-white hover:bg-slate-50 border border-slate-200 text-xs font-bold text-indigo-700 shadow-2xs transition"
          >
            <span>My Portfolio &amp; Credentials</span>
            <ArrowRight className="w-3.5 h-3.5" />
          </Link>
        </div>

        {/* Domain Filter Tabs */}
        <div className="flex flex-wrap gap-2 mb-8 border-b border-slate-200 pb-4">
          <button
            onClick={() => setSelectedDomain(null)}
            className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
              selectedDomain === null
                ? "bg-indigo-600 text-white shadow-xs"
                : "bg-white border border-slate-200 text-slate-700 hover:bg-slate-100"
            }`}
          >
            All Domains{totalCount !== null ? ` (${totalCount})` : ""}
          </button>
          {DOMAINS.map((d) => (
            <button
              key={d.id}
              onClick={() => setSelectedDomain(d.id)}
              className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
                selectedDomain === d.id
                  ? "bg-indigo-600 text-white shadow-xs"
                  : "bg-white border border-slate-200 text-slate-700 hover:bg-slate-100"
              }`}
            >
              {d.name}{domainCounts[d.id] !== undefined ? ` (${domainCounts[d.id]})` : ""}
            </button>
          ))}
        </div>

        {loading ? (
          <div className="text-center py-20 text-slate-500">Loading practical project catalog...</div>
        ) : error ? (
          <div className="p-4 bg-rose-50 border border-rose-200 text-rose-700 rounded-lg">
            {error}
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {templates.map((p) => (
              <div
                key={p.slug}
                className="flex flex-col justify-between p-6 bg-white border border-slate-200 rounded-xl shadow-sm hover:border-indigo-400 transition-all"
              >
                <div>
                  <div className="flex items-center justify-between gap-2 mb-3">
                    <span className="px-2.5 py-0.5 text-xs font-semibold uppercase tracking-wider rounded-full bg-indigo-50 text-indigo-700 border border-indigo-200">
                      Level {p.difficulty_level} · {p.tier}
                    </span>
                    <span className="text-xs text-slate-500">
                      {p.milestones?.length || 0} Milestones
                    </span>
                  </div>
                  <h2 className="text-lg font-bold text-slate-900 mb-2">
                    {p.title}
                  </h2>
                  <p className="text-sm text-slate-600 mb-4 line-clamp-3">
                    {p.summary}
                  </p>
                </div>

                <div>
                  <div className="pt-4 border-t border-slate-100 flex items-center justify-between">
                    <div className="text-xs text-slate-500">
                      {p.prerequisites?.length || 0} Prerequisites
                    </div>
                    <Link
                      href={`/projects/${p.slug}`}
                      className="inline-flex items-center gap-1 text-sm font-semibold text-indigo-600 hover:text-indigo-700"
                    >
                      <span>View Details</span>
                      <ArrowRight className="w-3.5 h-3.5" />
                    </Link>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
