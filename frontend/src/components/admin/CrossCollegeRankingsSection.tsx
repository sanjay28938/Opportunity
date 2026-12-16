"use client";

import { useCallback, useEffect, useState } from "react";
import { domainApi, rankingsApi } from "@/lib/api";
import { College, CrossCollegeRankingsResponse, Domain } from "@/types";
import AlertBanner from "@/components/ui/AlertBanner";
import Button from "@/components/ui/Button";
import { Award, Building2, Info, RefreshCw, Search, Trophy } from "lucide-react";

export default function CrossCollegeRankingsSection({ colleges }: { colleges: College[] }) {
  const [domains, setDomains] = useState<Domain[]>([]);
  const [selectedCollegeId, setSelectedCollegeId] = useState<string>("ALL");
  const [selectedDomainId, setSelectedDomainId] = useState<string>("ALL");
  const [searchInput, setSearchInput] = useState("");
  const [data, setData] = useState<CrossCollegeRankingsResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    domainApi
      .list()
      .then(setDomains)
      .catch(() => setDomains([]));
  }, []);

  const loadRankings = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);
      const res = await rankingsApi.getHeadAdminRankings({
        college_id: selectedCollegeId === "ALL" ? null : Number(selectedCollegeId),
        domain_id: selectedDomainId === "ALL" ? null : Number(selectedDomainId),
        search: searchInput.trim() || undefined,
      });
      setData(res);
    } catch (err: any) {
      setError(err?.message || "Failed to load cross-college CUI rankings.");
    } finally {
      setLoading(false);
    }
  }, [selectedCollegeId, selectedDomainId, searchInput]);

  useEffect(() => {
    loadRankings();
  }, [loadRankings]);

  const evidenceBadge = (status: string) => {
    switch (status) {
      case "ESTABLISHED":
        return "bg-emerald-50 text-emerald-700 border-emerald-200";
      case "PROVISIONAL":
        return "bg-blue-50 text-blue-700 border-blue-200";
      default:
        return "bg-amber-50 text-amber-800 border-amber-200";
    }
  };

  return (
    <div className="bg-white rounded-3xl border border-slate-200/80 shadow-xs p-6 space-y-6">
      <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4 pb-4 border-b border-slate-100">
        <div>
          <div className="flex items-center gap-2 mb-1">
            <Trophy className="w-4 h-4 text-indigo-600" />
            <span className="text-xs font-mono font-bold uppercase tracking-wider text-indigo-600">
              Cross-College Understanding Analytics
            </span>
          </div>
          <h2 className="text-lg font-bold text-slate-900">
            College &amp; Domain Performance Rankings
          </h2>
          <p className="text-xs text-slate-500 mt-0.5">
            Compare institutions and verified student rankings using OpportunityAI&apos;s Composite Understanding Index (CUI).
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-3">
          <select
            aria-label="Filter by College"
            value={selectedCollegeId}
            onChange={(e) => setSelectedCollegeId(e.target.value)}
            className="rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-xs font-semibold text-slate-800"
          >
            <option value="ALL">All Partner Colleges</option>
            {colleges.map((c) => (
              <option key={c.id} value={c.id}>
                {c.name}
              </option>
            ))}
          </select>

          <select
            aria-label="Filter by Domain"
            value={selectedDomainId}
            onChange={(e) => setSelectedDomainId(e.target.value)}
            className="rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-xs font-semibold text-slate-800"
          >
            <option value="ALL">All Domains (Overall)</option>
            {domains.map((d) => (
              <option key={d.id} value={d.id}>
                {d.name}
              </option>
            ))}
          </select>
        </div>
      </div>

      {/* Methodology Disclosure */}
      <div className="p-4 rounded-2xl bg-indigo-50/70 border border-indigo-100 text-xs text-indigo-950 flex items-start gap-3">
        <Info className="w-4 h-4 text-indigo-600 shrink-0 mt-0.5" />
        <div className="space-y-1">
          <div className="font-bold">
            CUI Scoring Methodology: Transfer (35%) &middot; Debugging (25%) &middot; Prediction (20%) &middot; Retention (20%)
          </div>
          <p className="text-indigo-900/90 leading-relaxed">
            Demonstrated understanding always ranks above lesson completion. Students without validated CUI evidence are labeled{" "}
            <span className="font-mono font-bold">INSUFFICIENT_EVIDENCE</span> and never shown as proven mastery.
          </p>
        </div>
      </div>

      {error && (
        <AlertBanner variant="error" onDismiss={() => setError(null)}>
          {error}
        </AlertBanner>
      )}

      {/* Search */}
      <form
        onSubmit={(e) => {
          e.preventDefault();
          loadRankings();
        }}
        className="flex flex-col sm:flex-row gap-3"
      >
        <div className="relative flex-1">
          <Search className="w-4 h-4 text-slate-400 absolute left-3.5 top-1/2 -translate-y-1/2" />
          <input
            type="text"
            value={searchInput}
            onChange={(e) => setSearchInput(e.target.value)}
            placeholder="Filter students by full name or university reg no..."
            className="w-full pl-10 pr-4 py-2 rounded-xl border border-slate-200 bg-slate-50 text-sm text-slate-900 focus:bg-white focus:outline-none focus:ring-2 focus:ring-indigo-500/30"
          />
        </div>
        <Button type="submit" variant="secondary" size="md" leftIcon={<RefreshCw className="w-4 h-4" />}>
          Refresh Rankings
        </Button>
      </form>

      {loading || !data ? (
        <div className="py-10 text-center text-sm text-slate-500">
          Calculating understanding rankings...
        </div>
      ) : (
        <div className="space-y-6">
          {/* College comparison table */}
          <div>
            <h3 className="text-xs font-bold uppercase tracking-wider text-slate-500 mb-3 flex items-center gap-1.5">
              <Building2 className="w-3.5 h-3.5 text-indigo-600" />
              <span>College Comparison ({data.domain_name || "All Domains"})</span>
            </h3>
            <div className="overflow-x-auto border border-slate-200/80 rounded-2xl">
              <table className="w-full text-left text-xs sm:text-sm">
                <thead className="bg-slate-50 text-slate-500 text-xs uppercase font-semibold border-b border-slate-200">
                  <tr>
                    <th className="py-3 px-4">Rank</th>
                    <th className="py-3 px-4">Institution</th>
                    <th className="py-3 px-4 text-center">Approved Students</th>
                    <th className="py-3 px-4 text-center">Evidenced</th>
                    <th className="py-3 px-4 text-center">Avg CUI</th>
                    <th className="py-3 px-4 text-center">Verified Mastered</th>
                    <th className="py-3 px-4 text-center">Avg Progress</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {data.college_comparisons.map((col) => (
                    <tr key={col.college_id} className="hover:bg-slate-50/70">
                      <td className="py-3 px-4 font-extrabold text-indigo-700">#{col.rank}</td>
                      <td className="py-3 px-4">
                        <div className="font-bold text-slate-900">{col.college_name}</div>
                        <div className="text-[11px] font-mono text-slate-500">{col.college_code}</div>
                      </td>
                      <td className="py-3 px-4 text-center font-semibold">{col.approved_students_count}</td>
                      <td className="py-3 px-4 text-center text-slate-700">
                        {col.evidenced_students_count}
                        <span className="text-slate-400 text-[11px]">
                          {" "}
                          ({col.insufficient_evidence_students_count} no CUI)
                        </span>
                      </td>
                      <td className="py-3 px-4 text-center font-extrabold text-slate-900">
                        {col.cui_percentage !== null && col.cui_percentage !== undefined
                          ? `${col.cui_percentage}%`
                          : "No evidence"}
                      </td>
                      <td className="py-3 px-4 text-center font-bold text-emerald-700">
                        {col.verified_mastered_concepts_total}
                      </td>
                      <td className="py-3 px-4 text-center text-slate-700">{col.avg_progress_percentage}%</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          {/* Individual student rankings in selection */}
          <div>
            <h3 className="text-xs font-bold uppercase tracking-wider text-slate-500 mb-3 flex items-center gap-1.5">
              <Award className="w-3.5 h-3.5 text-indigo-600" />
              <span>
                Student Rankings ({data.student_rankings.length} students &middot; Scope:{" "}
                {data.domain_name || "All Domains"})
              </span>
            </h3>
            {data.student_rankings.length === 0 ? (
              <div className="p-8 rounded-2xl bg-slate-50 border border-slate-200/80 text-center text-xs text-slate-500">
                No approved students match the current college, domain, or search filter.
              </div>
            ) : (
              <div className="overflow-x-auto border border-slate-200/80 rounded-2xl">
                <table className="w-full text-left text-xs sm:text-sm">
                  <thead className="bg-slate-50 text-slate-500 text-xs uppercase font-semibold border-b border-slate-200">
                    <tr>
                      <th className="py-3 px-4">Rank</th>
                      <th className="py-3 px-4">Student &amp; Reg. No.</th>
                      <th className="py-3 px-4">College &amp; Domain</th>
                      <th className="py-3 px-4 text-center">Evidence Status</th>
                      <th className="py-3 px-4 text-center">Avg CUI</th>
                      <th className="py-3 px-4 text-center">Vectors (T/D/P/R)</th>
                      <th className="py-3 px-4 text-center">Completion</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100">
                    {data.student_rankings.map((s) => (
                      <tr key={s.user_id} className="hover:bg-slate-50/70">
                        <td className="py-3 px-4 font-extrabold text-indigo-700">
                          #{s.rank}
                          {s.is_tied && (
                            <span className="ml-1 text-[10px] font-mono text-slate-500 uppercase">
                              (Tie)
                            </span>
                          )}
                        </td>
                        <td className="py-3 px-4">
                          <div className="font-bold text-slate-900">{s.full_name}</div>
                          <div className="text-[11px] font-mono text-slate-500">
                            {s.university_registration_number || `ID #${s.user_id}`}
                          </div>
                        </td>
                        <td className="py-3 px-4">
                          <div className="font-semibold text-slate-800">{s.college_name}</div>
                          <div className="text-[11px] text-slate-500">
                            {s.domain_name || "Track pending"}
                          </div>
                        </td>
                        <td className="py-3 px-4 text-center">
                          <span
                            className={`inline-block px-2 py-0.5 rounded-full text-[10px] font-mono font-bold border ${evidenceBadge(
                              s.evidence_status
                            )}`}
                          >
                            {s.evidence_status}
                          </span>
                        </td>
                        <td className="py-3 px-4 text-center font-extrabold text-slate-900">
                          {s.cui_percentage !== null && s.cui_percentage !== undefined
                            ? `${s.cui_percentage}%`
                            : "Insufficient"}
                        </td>
                        <td className="py-3 px-4 text-center font-mono text-[11px] text-slate-700">
                          {[s.transfer_avg, s.debug_avg, s.prediction_avg, s.retention_avg]
                            .map((v) => (v !== null && v !== undefined ? `${Math.round(v * 100)}%` : "—"))
                            .join(" / ")}
                        </td>
                        <td className="py-3 px-4 text-center text-slate-700">
                          {s.completed_concepts_count} concepts ({s.progress_percentage}%)
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
