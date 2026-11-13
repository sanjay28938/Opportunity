"use client";

import { useEffect, useState, useCallback } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { communityApi, authApi, profileApi } from "@/lib/api";
import { isAuthenticated, getUser } from "@/lib/auth";
import {
  CommunityProblemItem,
  CommunityProblemDetailItem,
  CommunityProblemPayload,
  User,
  Profile,
} from "@/types";
import {
  AlertCircle,
  GraduationCap,
  Plus,
  Users,
  CheckCircle2,
  MessageSquare,
  ChevronUp,
  ChevronDown,
  Lightbulb,
  Send,
  X,
  ArrowLeft,
} from "lucide-react";

export default function CampusCommunityPage() {
  const router = useRouter();
  const [currentUser, setCurrentUser] = useState<User | null>(null);
  const [profile, setProfile] = useState<Profile | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [actionError, setActionError] = useState<string | null>(null);
  const [actionSuccess, setActionSuccess] = useState<string | null>(null);

  // Problem list state
  const [problems, setProblems] = useState<CommunityProblemItem[]>([]);
  const [search, setSearch] = useState("");
  const [domainFilter, setDomainFilter] = useState("all");
  const [statusFilter, setStatusFilter] = useState("all");

  // Active expanded problem detail
  const [activeProblemId, setActiveProblemId] = useState<number | null>(null);
  const [problemDetail, setProblemDetail] = useState<CommunityProblemDetailItem | null>(null);
  const [loadingDetail, setLoadingDetail] = useState(false);

  // New problem modal
  const [showPostModal, setShowPostModal] = useState(false);
  const [newTitle, setNewTitle] = useState("");
  const [newDomain, setNewDomain] = useState("Full Stack Web");
  const [newDesc, setNewDesc] = useState("");
  const [newCode, setNewCode] = useState("");
  const [isSubmittingProblem, setIsSubmittingProblem] = useState(false);

  // New solution form state
  const [solutionText, setSolutionText] = useState("");
  const [solutionCode, setSolutionCode] = useState("");
  const [isSubmittingSolution, setIsSubmittingSolution] = useState(false);

  const loadData = useCallback(async () => {
    if (!isAuthenticated()) {
      router.push("/login");
      return;
    }

    try {
      setLoading(true);
      setError(null);
      const [u, p, probList] = await Promise.all([
        getUser() ? Promise.resolve(getUser()!) : authApi.getMe(),
        profileApi.getProfile().catch(() => null),
        communityApi.listProblems().catch((err) => {
          throw err;
        }),
      ]);
      setCurrentUser(u);
      setProfile(p);
      setProblems(probList);
    } catch (err: any) {
      if (err.status === 401) {
        router.push("/login");
        return;
      }
      setError(err.message || "Failed to load campus community problems.");
    } finally {
      setLoading(false);
    }
  }, [router]);

  useEffect(() => {
    loadData();
  }, [loadData]);

  // Load problem details when selected
  const handleSelectProblem = async (problemId: number) => {
    if (activeProblemId === problemId) {
      setActiveProblemId(null);
      setProblemDetail(null);
      return;
    }

    try {
      setActiveProblemId(problemId);
      setLoadingDetail(true);
      setActionError(null);
      const detail = await communityApi.getProblem(problemId);
      setProblemDetail(detail);
    } catch (err: any) {
      setActionError(err.message || "Could not load problem discussion.");
    } finally {
      setLoadingDetail(false);
    }
  };

  // Post new problem
  const handleCreateProblem = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newTitle.trim() || !newDesc.trim() || isSubmittingProblem) return;

    try {
      setIsSubmittingProblem(true);
      setActionError(null);
      const payload: CommunityProblemPayload = {
        title: newTitle.trim(),
        domain: newDomain,
        description: newDesc.trim(),
        code_snippet: newCode.trim() || undefined,
      };
      const created = await communityApi.createProblem(payload);
      setProblems((prev) => [created, ...prev]);
      setShowPostModal(false);
      setNewTitle("");
      setNewDesc("");
      setNewCode("");
      setActiveProblemId(created.id);
      const detail = await communityApi.getProblem(created.id);
      setProblemDetail(detail);
      setActionSuccess("Your problem was posted successfully.");
    } catch (err: any) {
      setActionError(err.message || "Failed to post problem.");
    } finally {
      setIsSubmittingProblem(false);
    }
  };

  // Post a solution
  const handlePostSolution = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!activeProblemId || !solutionText.trim() || isSubmittingSolution) return;

    try {
      setIsSubmittingSolution(true);
      setActionError(null);
      await communityApi.createSolution(activeProblemId, {
        solution_text: solutionText.trim(),
        code_snippet: solutionCode.trim() || undefined,
      });
      // Refresh problem detail and problems list
      const updated = await communityApi.getProblem(activeProblemId);
      setProblemDetail(updated);
      setProblems((prev) =>
        prev.map((p) =>
          p.id === activeProblemId
            ? { ...p, solution_count: updated.solutions.length }
            : p
        )
      );
      setSolutionText("");
      setSolutionCode("");
      setActionSuccess("Solution posted successfully.");
    } catch (err: any) {
      setActionError(err.message || "Failed to post solution.");
    } finally {
      setIsSubmittingSolution(false);
    }
  };

  // Accept a solution
  const handleAcceptSolution = async (solutionId: number) => {
    if (!activeProblemId) return;
    try {
      setActionError(null);
      await communityApi.acceptSolution(solutionId);
      const updated = await communityApi.getProblem(activeProblemId);
      setProblemDetail(updated);
      setProblems((prev) =>
        prev.map((p) =>
          p.id === activeProblemId
            ? { ...p, status: "resolved", has_accepted_solution: true }
            : p
        )
      );
      setActionSuccess("Marked solution as verified.");
    } catch (err: any) {
      setActionError(err.message || "Failed to accept solution.");
    }
  };

  // Filter problems
  const filteredProblems = problems.filter((p) => {
    const matchesSearch =
      p.title.toLowerCase().includes(search.toLowerCase()) ||
      p.description.toLowerCase().includes(search.toLowerCase()) ||
      p.author.full_name.toLowerCase().includes(search.toLowerCase());

    const matchesDomain = domainFilter === "all" || p.domain === domainFilter;
    const matchesStatus = statusFilter === "all" || p.status === statusFilter;

    return matchesSearch && matchesDomain && matchesStatus;
  });

  const totalCount = problems.length;
  const openCount = problems.filter((p) => p.status === "open").length;
  const resolvedCount = problems.filter((p) => p.status === "resolved").length;

  if (loading) {
    return (
      <div className="max-w-4xl mx-auto py-24 text-center">
        <div className="w-12 h-12 border-4 border-indigo-200 border-t-indigo-600 rounded-full animate-spin mx-auto mb-4" />
        <h2 className="text-lg font-bold text-slate-800">Loading Campus Problem Solving Hub...</h2>
        <p className="text-sm text-slate-500 mt-1">Connecting to your college technical feed...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="max-w-xl mx-auto my-12 bg-white p-8 rounded-2xl border border-slate-200 text-center shadow-xs">
        <div className="w-12 h-12 bg-rose-50 text-rose-600 rounded-full flex items-center justify-center mx-auto mb-4">
          <AlertCircle className="w-6 h-6 text-rose-600" />
        </div>
        <h2 className="text-xl font-bold text-slate-900 mb-2">Campus Hub Unavailable</h2>
        <p className="text-sm text-slate-600 mb-6">{error}</p>
        <Link
          href="/dashboard"
          className="px-5 py-2.5 rounded-xl bg-indigo-600 text-white font-medium hover:bg-indigo-700 transition-colors inline-flex items-center gap-2 text-sm shadow-xs"
        >
          <ArrowLeft className="w-4 h-4" />
          <span>Back to Dashboard</span>
        </Link>
      </div>
    );
  }

  return (
    <div className="max-w-6xl mx-auto pb-20 px-4 sm:px-6 space-y-8">
      {/* Top Banner */}
      <div className="bg-white rounded-3xl border border-slate-200/80 p-6 sm:p-8 shadow-xs">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-6">
          <div className="space-y-2">
            <div className="flex items-center gap-2 flex-wrap">
              <span className="px-3 py-1 rounded-full text-xs font-bold uppercase tracking-wider bg-indigo-50 text-indigo-700 border border-indigo-200 flex items-center gap-1.5">
                <GraduationCap className="w-3.5 h-3.5 text-indigo-600" />
                <span>{currentUser?.college_name || profile?.college_name || "Campus Community"}</span>
              </span>
              <span className="px-3 py-1 rounded-full text-xs font-semibold bg-emerald-50 text-emerald-700 border border-emerald-200">
                Peer &amp; Faculty Problem Solving
              </span>
            </div>
            <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight">
              Campus Problem Solving Hub
            </h1>
            <p className="text-xs sm:text-sm text-slate-600 max-w-2xl leading-relaxed">
              Facing a bug, build error, or tricky concept? Post it here so batchmates and college faculty can troubleshoot, share solutions, and help you get unstuck!
            </p>
          </div>

          <button
            onClick={() => setShowPostModal(true)}
            className="px-5 py-3 rounded-2xl bg-indigo-600 hover:bg-indigo-700 text-white font-bold text-xs transition shadow-xs flex items-center gap-2 self-start md:self-auto shrink-0"
          >
            <Plus className="w-4 h-4" />
            <span>Post Problem / Ask Question</span>
          </button>
        </div>

        {/* Quick Stats Badges */}
        <div className="grid grid-cols-3 gap-3 mt-8 pt-6 border-t border-slate-100">
          <div className="p-3.5 bg-slate-50 rounded-2xl border border-slate-200/80">
            <span className="text-[10px] font-bold uppercase tracking-wider text-slate-500">
              Campus Problems
            </span>
            <p className="text-xl font-black text-slate-900 mt-0.5">{totalCount}</p>
          </div>
          <div className="p-3.5 bg-amber-50/70 rounded-2xl border border-amber-200/80">
            <span className="text-[10px] font-bold uppercase tracking-wider text-amber-800">
              Open / Needs Solution
            </span>
            <p className="text-xl font-black text-amber-700 mt-0.5">{openCount}</p>
          </div>
          <div className="p-3.5 bg-emerald-50/70 rounded-2xl border border-emerald-200/80">
            <span className="text-[10px] font-bold uppercase tracking-wider text-emerald-800">
              Resolved &amp; Verified
            </span>
            <p className="text-xl font-black text-emerald-700 mt-0.5">{resolvedCount}</p>
          </div>
        </div>
      </div>

      {/* In-app action alert banners */}
      {actionError && (
        <div className="p-4 bg-rose-50 border border-rose-200 rounded-2xl flex items-center justify-between gap-3 text-xs sm:text-sm text-rose-900">
          <div className="flex items-center gap-2">
            <AlertCircle className="w-4 h-4 text-rose-600 shrink-0" />
            <span>{actionError}</span>
          </div>
          <button
            onClick={() => setActionError(null)}
            className="p-1 rounded-lg hover:bg-rose-100 text-rose-700"
            aria-label="Dismiss error"
          >
            <X className="w-4 h-4" />
          </button>
        </div>
      )}
      {actionSuccess && (
        <div className="p-4 bg-emerald-50 border border-emerald-200 rounded-2xl flex items-center justify-between gap-3 text-xs sm:text-sm text-emerald-900">
          <div className="flex items-center gap-2">
            <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" />
            <span>{actionSuccess}</span>
          </div>
          <button
            onClick={() => setActionSuccess(null)}
            className="p-1 rounded-lg hover:bg-emerald-100 text-emerald-700"
            aria-label="Dismiss notification"
          >
            <X className="w-4 h-4" />
          </button>
        </div>
      )}

      {/* Filter & Search Bar */}
      <div className="bg-white rounded-2xl border border-slate-200 p-4 shadow-2xs flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div className="w-full sm:w-72">
          <input
            type="text"
            placeholder="Search problems, code, or authors..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full text-xs px-3.5 py-2 rounded-xl border border-slate-200 bg-slate-50 focus:bg-white focus:ring-2 focus:ring-indigo-500 focus:outline-none"
          />
        </div>

        <div className="flex items-center gap-2 flex-wrap">
          {/* Domain Dropdown */}
          <select
            value={domainFilter}
            onChange={(e) => setDomainFilter(e.target.value)}
            className="text-xs font-semibold px-3 py-2 rounded-xl border border-slate-200 bg-slate-50 text-slate-700 focus:outline-none"
          >
            <option value="all">All Domains</option>
            <option value="Full Stack Web">Full Stack Web</option>
            <option value="Python">Python</option>
            <option value="Java">Java</option>
            <option value="Data Analytics">Data Analytics</option>
            <option value="DevOps">DevOps</option>
            <option value="General">General</option>
          </select>

          {/* Status Tabs */}
          <div className="flex items-center gap-1 p-1 bg-slate-100 rounded-xl border border-slate-200">
            {["all", "open", "resolved"].map((st) => (
              <button
                key={st}
                onClick={() => setStatusFilter(st)}
                className={`px-3 py-1 rounded-lg text-xs font-bold capitalize transition ${
                  statusFilter === st
                    ? "bg-white text-indigo-700 shadow-2xs"
                    : "text-slate-600 hover:text-slate-900"
                }`}
              >
                {st}
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Problems Feed & Discussion */}
      <div className="space-y-4">
        {filteredProblems.length === 0 ? (
          <div className="bg-white rounded-3xl border border-slate-200/80 p-12 text-center text-slate-400 space-y-3 shadow-xs">
            <Users className="w-12 h-12 text-slate-300 mx-auto" />
            <p className="font-semibold text-slate-700">No problems found</p>
            <p className="text-xs text-slate-500 max-w-sm mx-auto">
              Be the first in your college to post a bug, programming question, or architecture challenge!
            </p>
            <button
              onClick={() => setShowPostModal(true)}
              className="px-4 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-700 text-white text-xs font-bold transition shadow-xs inline-flex items-center gap-1.5"
            >
              <Plus className="w-3.5 h-3.5" />
              <span>Post First Problem</span>
            </button>
          </div>
        ) : (
          filteredProblems.map((p) => {
            const isExpanded = activeProblemId === p.id;

            return (
              <div
                key={p.id}
                className={`bg-white rounded-3xl border transition-all overflow-hidden ${
                  isExpanded
                    ? "border-indigo-400 ring-2 ring-indigo-500/20 shadow-md"
                    : "border-slate-200/80 hover:border-slate-300 shadow-xs"
                }`}
              >
                {/* Problem Summary Card Header */}
                <div
                  onClick={() => handleSelectProblem(p.id)}
                  className="p-6 cursor-pointer select-none space-y-3"
                >
                  <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-3">
                    <div className="space-y-1">
                      <div className="flex items-center gap-2 flex-wrap">
                        <span className="text-[10px] font-bold uppercase tracking-wider px-2 py-0.5 rounded-md bg-indigo-50 text-indigo-700 border border-indigo-200">
                          {p.domain}
                        </span>
                        <span
                          className={`text-[10px] font-bold uppercase tracking-wider px-2 py-0.5 rounded-full border ${
                            p.status === "resolved"
                              ? "bg-emerald-50 text-emerald-800 border-emerald-300"
                              : "bg-amber-50 text-amber-800 border-amber-300"
                          }`}
                        >
                          {p.status === "resolved" ? (
                            <span className="inline-flex items-center gap-1">
                              <CheckCircle2 className="w-3 h-3 text-emerald-600" />
                              <span>Resolved</span>
                            </span>
                          ) : (
                            <span className="inline-flex items-center gap-1">
                              <span className="w-2 h-2 rounded-full bg-emerald-500 inline-block" />
                              <span>Open</span>
                            </span>
                          )}
                        </span>
                      </div>
                      <h3 className="text-base sm:text-lg font-bold text-slate-900 hover:text-indigo-600 transition">
                        {p.title}
                      </h3>
                    </div>

                    <div className="flex items-center gap-2 shrink-0">
                      <span className="text-xs font-bold px-3 py-1 rounded-full bg-slate-100 text-slate-700 inline-flex items-center gap-1.5">
                        <MessageSquare className="w-3.5 h-3.5 text-slate-500" />
                        <span>{p.solution_count} {p.solution_count === 1 ? "Solution" : "Solutions"}</span>
                      </span>
                      <span className="text-xs text-indigo-600 font-bold inline-flex items-center gap-1">
                        {isExpanded ? (
                          <>
                            <ChevronUp className="w-3.5 h-3.5" />
                            <span>Collapse</span>
                          </>
                        ) : (
                          <>
                            <ChevronDown className="w-3.5 h-3.5" />
                            <span>Discuss</span>
                          </>
                        )}
                      </span>
                    </div>
                  </div>

                  <p className="text-xs text-slate-600 line-clamp-2 leading-relaxed">
                    {p.description}
                  </p>

                  <div className="flex items-center justify-between text-[11px] text-slate-400 pt-1">
                    <span>
                      Posted by <strong className="text-slate-700">{p.author.full_name}</strong> ({p.author.role})
                    </span>
                    <span>{new Date(p.created_at).toLocaleDateString()}</span>
                  </div>
                </div>

                {/* EXPANDED DISCUSSION THREAD & SOLUTIONS */}
                {isExpanded && (
                  <div className="border-t border-slate-100 p-6 sm:p-7 bg-slate-50/50 space-y-6 animate-in fade-in">
                    {/* Full Description & Buggy Code Snippet */}
                    <div className="p-4 bg-white rounded-2xl border border-slate-200/80 space-y-3 shadow-xs">
                      <h4 className="text-xs font-bold text-slate-800 uppercase tracking-wider">
                        Full Problem Statement:
                      </h4>
                      <p className="text-xs text-slate-700 leading-relaxed whitespace-pre-wrap font-medium">
                        {problemDetail ? problemDetail.description : p.description}
                      </p>

                      {p.code_snippet && (
                        <div>
                          <span className="text-[10px] font-mono font-bold text-slate-400 block mb-1">
                            Attached Code Snippet:
                          </span>
                          <pre className="p-4 bg-slate-50 border border-slate-200/80 text-slate-800 rounded-xl font-mono text-xs overflow-x-auto whitespace-pre-wrap">
                            {p.code_snippet}
                          </pre>
                        </div>
                      )}
                    </div>

                    {/* Solutions Thread */}
                    <div className="space-y-4">
                      <h4 className="text-xs font-bold text-slate-800 uppercase tracking-wider flex items-center gap-1.5">
                        <Lightbulb className="w-4 h-4 text-indigo-600" />
                        <span>Solutions &amp; Explanations ({problemDetail?.solutions.length || 0})</span>
                      </h4>

                      {loadingDetail ? (
                        <div className="p-6 text-center text-xs text-slate-400">Loading discussion...</div>
                      ) : problemDetail?.solutions.length === 0 ? (
                        <div className="p-4 bg-white rounded-2xl border border-dashed border-slate-300 text-center text-xs text-slate-500">
                          No solutions posted yet. Know how to solve this? Post your explanation below!
                        </div>
                      ) : (
                        problemDetail?.solutions.map((sol) => (
                          <div
                            key={sol.id}
                            className={`p-5 rounded-2xl border transition-all space-y-3 ${
                              sol.is_accepted
                                ? "bg-emerald-50/80 border-emerald-300 ring-2 ring-emerald-500/10"
                                : "bg-white border-slate-200"
                            }`}
                          >
                            <div className="flex items-center justify-between">
                              <div className="flex items-center gap-2">
                                <span className="font-bold text-xs text-slate-900">
                                  {sol.author.full_name}
                                </span>
                                <span className="text-[10px] font-semibold px-2 py-0.5 rounded-full bg-slate-100 text-slate-600 capitalize">
                                  {sol.author.role}
                                </span>
                                {sol.is_accepted && (
                                  <span className="text-[10px] font-bold px-2.5 py-0.5 rounded-full bg-emerald-600 text-white flex items-center gap-1 shadow-2xs">
                                    <CheckCircle2 className="w-3 h-3" />
                                    <span>Verified Solution</span>
                                  </span>
                                )}
                              </div>
                              <span className="text-[10px] text-slate-400">
                                {new Date(sol.created_at).toLocaleDateString()}
                              </span>
                            </div>

                            <p className="text-xs text-slate-800 leading-relaxed font-medium whitespace-pre-wrap">
                              {sol.solution_text}
                            </p>

                            {sol.code_snippet && (
                              <pre className="p-4 bg-slate-50 border border-slate-200/80 text-slate-800 rounded-xl font-mono text-xs overflow-x-auto whitespace-pre-wrap">
                                {sol.code_snippet}
                              </pre>
                            )}

                            {/* Author or Admin can accept solution */}
                            {!sol.is_accepted && (currentUser?.id === p.user_id || currentUser?.role === "college_admin" || currentUser?.role === "head_admin") && (
                              <div className="pt-2">
                                <button
                                  onClick={() => handleAcceptSolution(sol.id)}
                                  className="px-3 py-1.5 rounded-lg bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-bold transition shadow-xs flex items-center gap-1.5"
                                >
                                  <CheckCircle2 className="w-3.5 h-3.5" />
                                  <span>Mark as Accepted Solution</span>
                                </button>
                              </div>
                            )}
                          </div>
                        ))
                      )}
                    </div>

                    {/* Submit Solution Form */}
                    <form onSubmit={handlePostSolution} className="p-5 bg-white rounded-2xl border border-slate-200/80 space-y-3 shadow-xs">
                      <h4 className="text-xs font-bold text-slate-900 uppercase tracking-wider">
                        Post Your Solution or Code Fix:
                      </h4>
                      <textarea
                        rows={3}
                        value={solutionText}
                        onChange={(e) => setSolutionText(e.target.value)}
                        placeholder="Explain the fix, cause of the bug, or architectural approach..."
                        className="w-full text-xs p-3 rounded-xl border border-slate-200 bg-slate-50 focus:bg-white focus:ring-2 focus:ring-indigo-500 focus:outline-none text-slate-800 placeholder-slate-400"
                      />
                      <textarea
                        rows={2}
                        value={solutionCode}
                        onChange={(e) => setSolutionCode(e.target.value)}
                        placeholder="// Optional corrected code snippet..."
                        className="w-full text-xs font-mono p-3 rounded-xl border border-slate-200 bg-slate-50 focus:bg-white text-slate-800 focus:ring-2 focus:ring-indigo-500 focus:outline-none placeholder-slate-400"
                      />
                      <div className="flex items-center justify-end">
                        <button
                          type="submit"
                          disabled={!solutionText.trim() || isSubmittingSolution}
                          className="px-4 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-700 disabled:opacity-50 text-white text-xs font-bold transition shadow-xs"
                        >
                          {isSubmittingSolution ? (
                            "Posting..."
                          ) : (
                            <span className="flex items-center gap-1.5">
                              <Send className="w-3.5 h-3.5" />
                              <span>Submit Solution</span>
                            </span>
                          )}
                        </button>
                      </div>
                    </form>
                  </div>
                )}
              </div>
            );
          })
        )}
      </div>

      {/* POST NEW PROBLEM MODAL */}
      {showPostModal && (
        <div className="fixed inset-0 z-50 bg-slate-900/60 backdrop-blur-xs flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl border border-slate-200 p-6 sm:p-8 max-w-xl w-full shadow-2xl space-y-4 animate-in fade-in zoom-in-95">
            <div className="flex items-center justify-between pb-3 border-b border-slate-100">
              <h3 className="text-lg font-bold text-slate-900">
                Post Technical Problem / Question
              </h3>
              <button
                onClick={() => setShowPostModal(false)}
                className="w-8 h-8 rounded-full bg-slate-100 hover:bg-slate-200 text-slate-600 flex items-center justify-center transition"
                aria-label="Close modal"
              >
                <X className="w-4 h-4 text-slate-500" />
              </button>
            </div>

            <form onSubmit={handleCreateProblem} className="space-y-4">
              <div>
                <label className="block text-xs font-bold text-slate-700 uppercase tracking-wider mb-1">
                  Title / Summary *
                </label>
                <input
                  type="text"
                  required
                  placeholder="e.g. Next.js 14 API route returns 405 Method Not Allowed"
                  value={newTitle}
                  onChange={(e) => setNewTitle(e.target.value)}
                  className="w-full text-xs p-3 rounded-xl border border-slate-200 bg-slate-50 focus:bg-white focus:ring-2 focus:ring-indigo-500 focus:outline-none"
                />
              </div>

              <div>
                <label className="block text-xs font-bold text-slate-700 uppercase tracking-wider mb-1">
                  Domain Track *
                </label>
                <select
                  value={newDomain}
                  onChange={(e) => setNewDomain(e.target.value)}
                  className="w-full text-xs p-3 rounded-xl border border-slate-200 bg-slate-50 text-slate-700 focus:outline-none"
                >
                  <option value="Full Stack Web">Full Stack Web</option>
                  <option value="Python">Python</option>
                  <option value="Java">Java</option>
                  <option value="Data Analytics">Data Analytics</option>
                  <option value="DevOps">DevOps</option>
                  <option value="General">General</option>
                </select>
              </div>

              <div>
                <label className="block text-xs font-bold text-slate-700 uppercase tracking-wider mb-1">
                  Detailed Description &amp; What You Tried *
                </label>
                <textarea
                  rows={4}
                  required
                  placeholder="Describe what error you encountered, what behavior you expected, and what solutions you have tried..."
                  value={newDesc}
                  onChange={(e) => setNewDesc(e.target.value)}
                  className="w-full text-xs p-3 rounded-xl border border-slate-200 bg-slate-50 focus:bg-white focus:ring-2 focus:ring-indigo-500 focus:outline-none"
                />
              </div>

              <div>
                <label className="block text-xs font-bold text-slate-700 uppercase tracking-wider mb-1">
                  Code Snippet / Terminal Error (Optional)
                </label>
                <textarea
                  rows={3}
                  placeholder="// Paste the problematic code or error log here..."
                  value={newCode}
                  onChange={(e) => setNewCode(e.target.value)}
                  className="w-full text-xs font-mono p-3 rounded-xl border border-slate-200 bg-slate-50 focus:bg-white text-slate-800 focus:ring-2 focus:ring-indigo-500 focus:outline-none placeholder-slate-400"
                />
              </div>

              <div className="flex items-center justify-end gap-3 pt-3 border-t border-slate-100">
                <button
                  type="button"
                  onClick={() => setShowPostModal(false)}
                  className="px-4 py-2 rounded-xl text-xs font-semibold text-slate-600 hover:bg-slate-100"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={isSubmittingProblem || !newTitle.trim() || !newDesc.trim()}
                  className="px-5 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-700 disabled:opacity-50 text-white text-xs font-bold transition shadow-xs"
                >
                  {isSubmittingProblem ? (
                    "Publishing..."
                  ) : (
                    <span className="flex items-center gap-1.5">
                      <Send className="w-3.5 h-3.5" />
                      <span>Publish to College Hub</span>
                    </span>
                  )}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
