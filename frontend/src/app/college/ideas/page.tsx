"use client";

import { useEffect, useState, useCallback } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import CollegeNav from "@/components/CollegeNav";
import { ideaBoardApi, authApi } from "@/lib/api";
import { isAuthenticated, getUser } from "@/lib/auth";
import {
  BoardIdeaItem,
  BoardReportItem,
  CollegeIdeasStats,
  User,
} from "@/types";
import {
  Lightbulb,
  ShieldAlert,
  Users,
  CheckCircle2,
  XCircle,
  Eye,
  Sparkles,
  Archive,
  Flag,
  Trash2,
  ExternalLink,
  Search,
  Filter,
  Check,
} from "lucide-react";
import { Button } from "@/components/ui/Button";
import { Card } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { AlertBanner } from "@/components/ui/AlertBanner";

export default function CollegeAdminIdeasPage() {
  const router = useRouter();
  const [currentUser, setCurrentUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [actionSuccess, setActionSuccess] = useState<string | null>(null);
  const [actionError, setActionError] = useState<string | null>(null);

  // Stats & data
  const [stats, setStats] = useState<CollegeIdeasStats | null>(null);
  const [reports, setReports] = useState<BoardReportItem[]>([]);
  const [ideas, setIdeas] = useState<BoardIdeaItem[]>([]);
  const [activeTab, setActiveTab] = useState<"moderation" | "ideas">("moderation");
  const [search, setSearch] = useState("");

  const loadData = useCallback(async () => {
    if (!isAuthenticated()) {
      router.push("/login");
      return;
    }

    try {
      setLoading(true);
      setError(null);
      const [u, s, repList, ideaList] = await Promise.all([
        getUser() ? Promise.resolve(getUser()!) : authApi.getMe(),
        ideaBoardApi.getCollegeStats(),
        ideaBoardApi.listReports("pending"),
        ideaBoardApi.listIdeas({ status: "all" }),
      ]);

      if (u.role !== "college_admin" && u.role !== "head_admin") {
        router.push("/dashboard");
        return;
      }

      setCurrentUser(u);
      setStats(s);
      setReports(repList);
      setIdeas(ideaList);
    } catch (err: any) {
      if (err.status === 401 || err.status === 403) {
        router.push("/login");
        return;
      }
      setError(err.message || "Failed to load college admin idea board data.");
    } finally {
      setLoading(false);
    }
  }, [router]);

  useEffect(() => {
    loadData();
  }, [loadData]);

  // Handle report review
  const handleReviewReport = async (
    reportId: number,
    status: "actioned" | "dismissed",
    hideTarget: boolean = false,
    removeTarget: boolean = false
  ) => {
    try {
      setActionError(null);
      await ideaBoardApi.reviewReport(reportId, {
        status,
        action_taken: hideTarget
          ? "Target content hidden from student view"
          : removeTarget
          ? "Target content permanently deleted"
          : "Report reviewed and dismissed",
        hide_target: hideTarget,
        remove_target: removeTarget,
      });
      setActionSuccess(`Report ${status} successfully.`);
      loadData();
    } catch (err: any) {
      setActionError(err.message || "Failed to review report.");
    }
  };

  // Handle Feature Idea toggle
  const handleToggleFeature = async (ideaId: number, currentFeatured: boolean, consent: boolean) => {
    if (!currentFeatured && !consent) {
      setActionError("Cannot feature this idea: the student author has not granted consent to feature publicly.");
      return;
    }

    try {
      setActionError(null);
      const updated = await ideaBoardApi.featureIdea(ideaId, !currentFeatured);
      setIdeas((prev) => prev.map((item) => (item.id === ideaId ? updated : item)));
      setActionSuccess(
        !currentFeatured
          ? "Idea marked as featured on the campus board."
          : "Idea removed from featured spotlight."
      );
    } catch (err: any) {
      setActionError(err.message || "Failed to toggle featured status.");
    }
  };

  // Handle moderate idea (hide / open / remove)
  const handleModerateIdea = async (ideaId: number, action: "hide" | "open" | "remove") => {
    try {
      setActionError(null);
      await ideaBoardApi.moderateIdea(ideaId, action);
      setActionSuccess(`Idea marked as ${action}.`);
      loadData();
    } catch (err: any) {
      setActionError(err.message || "Failed to moderate idea.");
    }
  };

  const filteredIdeas = ideas.filter((item) => {
    if (!search.trim()) return true;
    const q = search.toLowerCase();
    return (
      item.title.toLowerCase().includes(q) ||
      item.problem.toLowerCase().includes(q) ||
      (item.author.real_name && item.author.real_name.toLowerCase().includes(q)) ||
      item.author.display_nickname.toLowerCase().includes(q)
    );
  });

  return (
    <div className="min-h-screen bg-slate-50 py-6">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 space-y-6">
        <CollegeNav collegeName={currentUser?.college_name || "Campus Admin"} />

        {/* Page Header */}
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 pb-2 border-b border-slate-200">
          <div>
            <div className="flex items-center gap-2">
              <span className="p-1.5 bg-teal-50 border border-teal-200 rounded-lg text-teal-700">
                <Lightbulb className="w-5 h-5" />
              </span>
              <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight">
                Campus Ideas & Collaboration Moderation
              </h1>
            </div>
            <p className="mt-1 text-sm text-slate-600">
              Audit student ideas, review harassment or academic misconduct reports, and spotlight outstanding student projects.
            </p>
          </div>

          <div className="flex items-center gap-2">
            <Link href="/ideas">
              <Button variant="secondary" size="sm" rightIcon={<ExternalLink className="w-3.5 h-3.5" />}>
                View Public Board
              </Button>
            </Link>
          </div>
        </div>

        {/* Action Alerts */}
        {actionSuccess && (
          <AlertBanner
            variant="success"
            title="Success"
            onDismiss={() => setActionSuccess(null)}
          >
            {actionSuccess}
          </AlertBanner>
        )}
        {actionError && (
          <AlertBanner
            variant="error"
            title="Action Error"
            onDismiss={() => setActionError(null)}
          >
            {actionError}
          </AlertBanner>
        )}
        {error && (
          <AlertBanner
            variant="error"
            title="Error"
            onDismiss={() => setError(null)}
          >
            {error}
          </AlertBanner>
        )}

        {/* Stats Row */}
        {stats && (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            <div className="p-5 rounded-xl bg-white border border-slate-200 shadow-2xs space-y-1">
              <span className="text-xs font-bold uppercase tracking-wider text-slate-500">
                Total Campus Ideas
              </span>
              <div className="text-2xl font-extrabold text-slate-900">{stats.total_ideas}</div>
              <p className="text-[11px] text-slate-500">Authored across all cohorts</p>
            </div>

            <div className="p-5 rounded-xl bg-white border border-slate-200 shadow-2xs space-y-1">
              <span className="text-xs font-bold uppercase tracking-wider text-slate-500">
                Teams Formed
              </span>
              <div className="text-2xl font-extrabold text-indigo-700">{stats.teams_formed}</div>
              <p className="text-[11px] text-slate-500">Projects with 2+ members</p>
            </div>

            <div className="p-5 rounded-xl bg-white border border-slate-200 shadow-2xs space-y-1">
              <span className="text-xs font-bold uppercase tracking-wider text-slate-500">
                Active Teams
              </span>
              <div className="text-2xl font-extrabold text-emerald-700">{stats.active_teams}</div>
              <p className="text-[11px] text-slate-500">Active progress in last 30 days</p>
            </div>

            <div className="p-5 rounded-xl bg-white border border-slate-200 shadow-2xs space-y-1">
              <span className="text-xs font-bold uppercase tracking-wider text-slate-500">
                Pending Reports
              </span>
              <div className="text-2xl font-extrabold text-rose-700">{stats.pending_reports_count}</div>
              <p className="text-[11px] text-slate-500">Requires administrator review</p>
            </div>
          </div>
        )}

        {/* Tabs */}
        <div className="flex border-b border-slate-200 gap-4">
          <button
            onClick={() => setActiveTab("moderation")}
            className={`pb-3 text-sm font-bold border-b-2 transition-colors flex items-center gap-2 ${
              activeTab === "moderation"
                ? "border-teal-600 text-teal-800"
                : "border-transparent text-slate-500 hover:text-slate-800"
            }`}
          >
            <ShieldAlert className="w-4 h-4" />
            <span>Moderation Queue</span>
            {reports.length > 0 && (
              <span className="px-2 py-0.5 rounded-full text-xs font-extrabold bg-rose-100 text-rose-800">
                {reports.length}
              </span>
            )}
          </button>

          <button
            onClick={() => setActiveTab("ideas")}
            className={`pb-3 text-sm font-bold border-b-2 transition-colors flex items-center gap-2 ${
              activeTab === "ideas"
                ? "border-teal-600 text-teal-800"
                : "border-transparent text-slate-500 hover:text-slate-800"
            }`}
          >
            <Lightbulb className="w-4 h-4" />
            <span>All Campus Ideas ({ideas.length})</span>
          </button>
        </div>

        {/* Tab 1: Moderation Queue */}
        {activeTab === "moderation" && (
          <div className="space-y-4">
            {reports.length === 0 ? (
              <div className="text-center py-12 bg-white rounded-2xl border border-slate-200 p-8 shadow-2xs">
                <CheckCircle2 className="w-10 h-10 text-emerald-600 mx-auto mb-3" />
                <h3 className="text-base font-bold text-slate-900">Moderation Queue Clear</h3>
                <p className="text-xs text-slate-500 mt-1 max-w-sm mx-auto">
                  No pending student reports or policy violations currently flagged for campus review.
                </p>
              </div>
            ) : (
              <div className="space-y-3">
                {reports.map((report) => (
                  <Card key={report.id} variant="default" className="p-5 bg-white border-slate-200 shadow-2xs space-y-3">
                    <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 border-b border-slate-100 pb-2">
                      <div className="flex items-center gap-2">
                        <span className="px-2.5 py-0.5 rounded-md text-xs font-bold uppercase tracking-wide bg-rose-50 text-rose-800 border border-rose-200">
                          {report.target_type} report
                        </span>
                        <span className="text-xs font-bold text-slate-900">
                          Reason: {report.reason}
                        </span>
                      </div>
                      <span className="text-xs text-slate-400">
                        Reported by {report.reporter_name} on {new Date(report.created_at).toLocaleDateString()}
                      </span>
                    </div>

                    {report.target_snippet && (
                      <div className="p-3 rounded-lg bg-slate-50 border border-slate-200 text-xs text-slate-700">
                        <span className="font-semibold text-slate-800">Target Content Snippet:</span> &ldquo;{report.target_snippet}&rdquo;
                      </div>
                    )}

                    {report.details && (
                      <p className="text-xs text-slate-600 italic">
                        Reporter note: &ldquo;{report.details}&rdquo;
                      </p>
                    )}

                    <div className="flex items-center justify-end gap-2 pt-2">
                      <Button
                        variant="secondary"
                        size="sm"
                        onClick={() => handleReviewReport(report.id, "dismissed")}
                      >
                        Dismiss Report
                      </Button>
                      <Button
                        variant="secondary"
                        size="sm"
                        onClick={() => handleReviewReport(report.id, "actioned", true, false)}
                      >
                        Hide Content
                      </Button>
                      <Button
                        variant="danger"
                        size="sm"
                        onClick={() => handleReviewReport(report.id, "actioned", false, true)}
                      >
                        Remove Content
                      </Button>
                    </div>
                  </Card>
                ))}
              </div>
            )}
          </div>
        )}

        {/* Tab 2: All Campus Ideas Management */}
        {activeTab === "ideas" && (
          <div className="space-y-4">
            <div className="flex items-center justify-between gap-4 bg-white p-3 rounded-xl border border-slate-200 shadow-2xs">
              <div className="w-full sm:w-72 relative">
                <Search className="w-4 h-4 text-slate-400 absolute left-3 top-2.5" />
                <input
                  type="text"
                  placeholder="Filter by title, author, nickname..."
                  value={search}
                  onChange={(e) => setSearch(e.target.value)}
                  className="w-full pl-9 pr-3 py-1.5 text-xs rounded-lg border border-slate-200 bg-slate-50/50"
                />
              </div>
              <span className="text-xs text-slate-500 font-semibold">
                Showing {filteredIdeas.length} of {ideas.length} ideas
              </span>
            </div>

            <div className="bg-white rounded-xl border border-slate-200 overflow-hidden shadow-2xs">
              <div className="overflow-x-auto">
                <table className="w-full text-left border-collapse text-xs">
                  <thead>
                    <tr className="bg-slate-50 border-b border-slate-200 text-slate-600 font-bold uppercase tracking-wider">
                      <th className="p-3">Project Title</th>
                      <th className="p-3">Author Identity (Admin View)</th>
                      <th className="p-3">Stage</th>
                      <th className="p-3">Team</th>
                      <th className="p-3">Status</th>
                      <th className="p-3">Feature Spotlight</th>
                      <th className="p-3 text-right">Moderation Actions</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100">
                    {filteredIdeas.map((idea) => (
                      <tr key={idea.id} className="hover:bg-slate-50/70 transition-colors">
                        <td className="p-3">
                          <Link
                            href={`/ideas/${idea.id}`}
                            className="font-bold text-slate-900 hover:text-teal-700 block max-w-xs truncate"
                          >
                            {idea.title}
                          </Link>
                          <span className="text-[11px] text-slate-400 block truncate max-w-xs">
                            {idea.problem}
                          </span>
                        </td>

                        <td className="p-3">
                          <div className="font-semibold text-slate-800">
                            {idea.author.real_name || idea.author.display_name}
                          </div>
                          <div className="text-[11px] font-mono text-slate-500">
                            {idea.author.real_email}
                          </div>
                          <span className="text-[10px] text-slate-400">
                            Alias: {idea.author.display_nickname}
                          </span>
                        </td>

                        <td className="p-3 capitalize">
                          <span className="px-2 py-0.5 rounded-full bg-slate-100 text-slate-700 font-medium">
                            {idea.stage}
                          </span>
                        </td>

                        <td className="p-3">
                          <span className="inline-flex items-center gap-1 font-semibold text-slate-700">
                            <Users className="w-3.5 h-3.5" />
                            {idea.team_size}
                          </span>
                        </td>

                        <td className="p-3">
                          <span
                            className={`inline-flex items-center px-2 py-0.5 rounded-full text-[11px] font-bold capitalize ${
                              idea.status === "open"
                                ? "bg-emerald-50 text-emerald-800 border border-emerald-200"
                                : idea.status === "hidden"
                                ? "bg-rose-50 text-rose-800 border border-rose-200"
                                : "bg-slate-100 text-slate-700"
                            }`}
                          >
                            {idea.status}
                          </span>
                        </td>

                        <td className="p-3">
                          <div className="flex items-center gap-2">
                            <button
                              type="button"
                              onClick={() => handleToggleFeature(idea.id, idea.is_featured, idea.consent_featured)}
                              className={`inline-flex items-center gap-1 px-2.5 py-1 rounded-lg text-xs font-bold transition-colors ${
                                idea.is_featured
                                  ? "bg-amber-100 text-amber-900 border border-amber-300"
                                  : idea.consent_featured
                                  ? "bg-slate-100 text-slate-700 hover:bg-amber-50 hover:text-amber-800"
                                  : "bg-slate-100 text-slate-400 cursor-not-allowed"
                              }`}
                              title={
                                !idea.consent_featured
                                  ? "Author has not granted consent to feature publicly"
                                  : "Toggle featured spotlight"
                              }
                            >
                              <Sparkles className="w-3.5 h-3.5" />
                              <span>{idea.is_featured ? "Featured" : "Feature"}</span>
                            </button>
                            {!idea.consent_featured && (
                              <span className="text-[10px] text-slate-400 italic">No consent</span>
                            )}
                          </div>
                        </td>

                        <td className="p-3 text-right">
                          <div className="inline-flex items-center gap-1.5">
                            {idea.status === "hidden" ? (
                              <Button
                                variant="secondary"
                                size="sm"
                                onClick={() => handleModerateIdea(idea.id, "open")}
                              >
                                Unhide
                              </Button>
                            ) : (
                              <Button
                                variant="secondary"
                                size="sm"
                                onClick={() => handleModerateIdea(idea.id, "hide")}
                              >
                                Hide
                              </Button>
                            )}

                            <Button
                              variant="danger"
                              size="sm"
                              onClick={() => handleModerateIdea(idea.id, "remove")}
                            >
                              Remove
                            </Button>
                          </div>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
