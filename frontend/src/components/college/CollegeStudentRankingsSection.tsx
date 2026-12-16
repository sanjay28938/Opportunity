"use client";

import { useCallback, useEffect, useState } from "react";
import { domainApi, rankingsApi } from "@/lib/api";
import { Domain, StudentRankingsResponse } from "@/types";
import AlertBanner from "@/components/ui/AlertBanner";
import Button from "@/components/ui/Button";
import { Info, RefreshCw, Search, Trophy } from "lucide-react";

export default function CollegeStudentRankingsSection() {
  const [domains, setDomains] = useState<Domain[]>([]);
  const [selectedDomainId, setSelectedDomainId] = useState<string>("ALL");
  const [searchInput, setSearchInput] = useState("");
  const [data, setData] = useState<StudentRankingsResponse | null>(null);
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
      const res = await rankingsApi.getCollegeRankings({
        domain_id: selectedDomainId === "ALL" ? null : Number(selectedDomainId),
        search: searchInput.trim() || undefined,
      });
      setData(res);
    } catch (err: any) {
      setError(err?.message || "Failed to load college student rankings.");
    } finally {
      setLoading(false);
    }
  }, [selectedDomainId, searchInput]);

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
    <div className="bg-white rounded-3xl border border-slate-200/80 shadow-xs p-6 space-y-5">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 pb-4 border-b border-slate-100">
        <div>
          <div className="flex items-center gap-2 mb-1">
            <Trophy className="w-4 h-4 text-teal-600" />
            <span className="text-xs font-mono font-bold uppercase tracking-wider text-teal-700">
              Campus Performance Rankings
            </span>
          </div>
          <h2 className="text-lg font-bold text-slate-900">
            Understanding-First Student Rankings ({data?.college_name || "Your College"})
          </h2>
          <p className="text-xs text-slate-500 mt-0.5">
            Strictly scoped to approved students enrolled in your institution. Filter by individual domain or overall across all domains.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <select
            aria-label="Filter rankings by domain"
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

      {/* Methodology note */}
      <div className="p-3.5 rounded-2xl bg-teal-50/70 border border-teal-100 text-xs text-teal-950 flex items-start gap-2.5">
        <Info className="w-4 h-4 text-teal-700 shrink-0 mt-0.5" />
        <div>
          <span className="font-bold block">
            Understanding over completion: Transfer (35%), Debugging (25%), Prediction (20%), Retention (20%)
          </span>
          <span className="text-teal-900/90">
            Provisional and insufficient-evidence statuses are explicitly tagged so missing assessment evidence is never misread as established mastery.
          </span>
        </div>
      </div>

      {error && (
        <AlertBanner variant="error" onDismiss={() => setError(null)}>
          {error}
        </AlertBanner>
      )}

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
            placeholder="Search campus students by name or university registration number..."
            className="w-full pl-10 pr-4 py-2 rounded-xl border border-slate-200 bg-slate-50 text-sm text-slate-900 focus:bg-white focus:outline-none focus:ring-2 focus:ring-teal-500/30"
          />
        </div>
        <Button type="submit" variant="secondary" size="md" leftIcon={<RefreshCw className="w-4 h-4" />}>
          Refresh Rankings
        </Button>
      </form>

      {loading || !data ? (
        <div className="py-8 text-center text-sm text-slate-500">
          Loading campus CUI rankings...
        </div>
      ) : data.rankings.length === 0 ? (
        <div className="py-10 rounded-2xl bg-slate-50 border border-slate-200/80 text-center text-xs text-slate-500">
          No approved students found in this domain scope for your college.
        </div>
      ) : (
        <>
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs">
            <div className="p-3 rounded-xl bg-slate-50 border border-slate-200/80">
              <span className="text-slate-500 font-semibold block">Total Ranked</span>
              <span className="text-lg font-extrabold text-slate-900">{data.total_students}</span>
            </div>
            <div className="p-3 rounded-xl bg-emerald-50/70 border border-emerald-200/80">
              <span className="text-emerald-800 font-semibold block">Established CUI</span>
              <span className="text-lg font-extrabold text-emerald-700">{data.evidenced_students}</span>
            </div>
            <div className="p-3 rounded-xl bg-blue-50/70 border border-blue-200/80">
              <span className="text-blue-800 font-semibold block">Provisional CUI</span>
              <span className="text-lg font-extrabold text-blue-700">{data.provisional_students}</span>
            </div>
            <div className="p-3 rounded-xl bg-amber-50/70 border border-amber-200/80">
              <span className="text-amber-800 font-semibold block">Insufficient Evidence</span>
              <span className="text-lg font-extrabold text-amber-700">
                {data.insufficient_evidence_students}
              </span>
            </div>
          </div>

          <div className="overflow-x-auto border border-slate-200/80 rounded-2xl">
            <table className="w-full text-left text-xs sm:text-sm">
              <thead className="bg-slate-50 text-slate-500 text-xs uppercase font-semibold border-b border-slate-200">
                <tr>
                  <th className="py-3 px-4">Rank</th>
                  <th className="py-3 px-4">Student &amp; Reg. No.</th>
                  <th className="py-3 px-4">Domain</th>
                  <th className="py-3 px-4 text-center">Evidence</th>
                  <th className="py-3 px-4 text-center">CUI Score</th>
                  <th className="py-3 px-4 text-center">T / D / P / R</th>
                  <th className="py-3 px-4 text-center">Mastered / Concepts Done</th>
                  <th className="py-3 px-4 text-center">Assessment</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {data.rankings.map((s) => (
                  <tr key={s.user_id} className="hover:bg-slate-50/70">
                    <td className="py-3 px-4 font-extrabold text-teal-700">
                      #{s.rank}
                      {s.is_tied && (
                        <span className="ml-1 text-[10px] font-mono text-slate-500">(Tie)</span>
                      )}
                    </td>
                    <td className="py-3 px-4">
                      <div className="font-bold text-slate-900">{s.full_name}</div>
                      <div className="text-[11px] font-mono text-slate-500">
                        {s.university_registration_number || `ID #${s.user_id}`}
                      </div>
                    </td>
                    <td className="py-3 px-4 text-slate-700 font-medium">
                      {s.domain_name || "Not configured"}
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
                        : "Provisional / None"}
                    </td>
                    <td className="py-3 px-4 text-center font-mono text-[11px] text-slate-700">
                      {[s.transfer_avg, s.debug_avg, s.prediction_avg, s.retention_avg]
                        .map((v) => (v !== null && v !== undefined ? `${Math.round(v * 100)}%` : "—"))
                        .join(" / ")}
                    </td>
                    <td className="py-3 px-4 text-center text-slate-700">
                      <span className="font-bold text-emerald-700">{s.verified_mastered_count}</span> mastered
                      <span className="text-slate-400">
                        {" "}
                        / {s.completed_concepts_count} done ({s.progress_percentage}%)
                      </span>
                    </td>
                    <td className="py-3 px-4 text-center text-xs text-slate-700">
                      {s.checkpoint_avg_score !== null && s.checkpoint_avg_score !== undefined
                        ? `${s.checkpoint_avg_score}% Ckpt`
                        : s.diagnostic_score !== null && s.diagnostic_score !== undefined
                        ? `${s.diagnostic_score}% Diag`
                        : "—"}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      )}
    </div>
  );
}
