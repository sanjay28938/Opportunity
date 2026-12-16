"use client";

import { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import {
  AlertCircle,
  BookOpen,
  Bot,
  CheckCircle2,
  ChevronDown,
  ChevronRight,
  Clock,
  Cpu,
  History,
  Layers,
  Loader2,
  MessageSquarePlus,
  Play,
  RefreshCw,
  RotateCcw,
  Send,
  ShieldCheck,
  Sparkles,
  Terminal,
  Trash2,
  Wrench,
  XCircle,
} from "lucide-react";
import { AlertBanner } from "@/components/ui/AlertBanner";
import { sanitizeHref } from "@/lib/safeUrl";
import { ConfirmModal } from "@/components/ui/ConfirmModal";
import MarkdownRenderer from "@/components/MarkdownRenderer";
import { agentApi } from "@/lib/api";
import { enforceRoleAccess, getUser } from "@/lib/auth";
import type {
  AgentCatalogItem,
  AgentConversationDetail,
  AgentConversationSummary,
  AgentHealthResponse,
  AgentId,
  AgentMode,
  AgentPlanStep,
  KnowledgeCitation,
  PendingApprovalItem,
  ToolExecutionSummary,
} from "@/types/agents";

const ALLOWED_ROLES = ["student", "college_admin", "head_admin"] as const;

const ROLE_QUICK_PROMPTS: Record<string, string[]> = {
  student: [
    "Summarize my learning path, CUI mastery, and due spaced reviews.",
    "Explain d1_w1d1_c1 JVM memory model with a practical analogy.",
    "Why did I get a timeout error when running my daily task?",
    "Where do I verify my completed project credentials?",
  ],
  college_admin: [
    "Summarize my college cohort health and active learners.",
    "List weak concept bottlenecks and at-risk students in my college.",
    "Where do I create a cohort start request or set supervised mode?",
  ],
  head_admin: [
    "Show cross-college platform overview, system health, and security posture.",
    "List pending cohort, checkpoint, and HR approval requests.",
    "Check syllabus domain 2 publish readiness and recent audit logs.",
  ],
};

function statusBadgeClass(status: string): string {
  switch (status) {
    case "healthy":
    case "completed":
    case "confirmed":
      return "bg-emerald-50 text-emerald-700 border-emerald-200";
    case "awaiting_approval":
    case "degraded_fallback":
    case "pending":
      return "bg-amber-50 text-amber-800 border-amber-200";
    case "failed":
    case "denied":
    case "expired":
      return "bg-rose-50 text-rose-700 border-rose-200";
    default:
      return "bg-slate-100 text-slate-700 border-slate-200";
  }
}

export default function MultiAgentWorkspacePage() {
  const router = useRouter();
  const [role, setRole] = useState<string>("student");
  const [currentRouteContext, setCurrentRouteContext] = useState<string>("/agents");

  const [health, setHealth] = useState<AgentHealthResponse | null>(null);
  const [catalog, setCatalog] = useState<AgentCatalogItem[]>([]);
  const [conversations, setConversations] = useState<AgentConversationSummary[]>([]);
  const [activeConvId, setActiveConvId] = useState<string | null>(null);
  const [activeDetail, setActiveDetail] = useState<AgentConversationDetail | null>(null);
  const [executions, setExecutions] = useState<ToolExecutionSummary[]>([]);

  const [selectedAgent, setSelectedAgent] = useState<AgentId>("auto");
  const [mode, setMode] = useState<AgentMode>("explain");
  const [composerText, setComposerText] = useState("");
  const [sending, setSending] = useState(false);
  const [loadingInit, setLoadingInit] = useState(true);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [lastFailedDraft, setLastFailedDraft] = useState<string | null>(null);

  const [showAllMessages, setShowAllMessages] = useState(false);
  const [expandedCitationsMsgId, setExpandedCitationsMsgId] = useState<number | null>(null);
  const [rightTab, setRightTab] = useState<"steps" | "tools" | "catalog">("steps");
  const [latestSteps, setLatestSteps] = useState<AgentPlanStep[]>([]);
  const [latestCitations, setLatestCitations] = useState<KnowledgeCitation[]>([]);
  const [latestRoutes, setLatestRoutes] = useState<Array<{ route: string; label: string }>>([]);
  const [runtimeModeUsed, setRuntimeModeUsed] = useState<string>("deterministic_fallback");

  // ConfirmModal states (zero native confirm/alert)
  const [deleteTargetConvId, setDeleteTargetConvId] = useState<string | null>(null);
  const [deletingConv, setDeletingConv] = useState(false);
  const [pendingApprovalModal, setPendingApprovalModal] = useState<PendingApprovalItem | null>(null);
  const [confirmingApproval, setConfirmingApproval] = useState(false);
  const [reindexing, setReindexing] = useState(false);

  const loadWorkspace = useCallback(async () => {
    try {
      setLoadingInit(true);
      setErrorMsg(null);
      const [h, cat, convs, execs] = await Promise.all([
        agentApi.getHealth(),
        agentApi.getCatalog(),
        agentApi.listConversations(20),
        agentApi.listExecutions(20),
      ]);
      setHealth(h);
      setCatalog(cat);
      setConversations(convs);
      setExecutions(execs);
      if (convs.length > 0 && !activeConvId) {
        const detail = await agentApi.getConversation(convs[0].id);
        setActiveConvId(convs[0].id);
        setActiveDetail(detail);
      }
    } catch (err: any) {
      setErrorMsg(err?.message || "Failed to load Multi-Agent Workspace.");
    } finally {
      setLoadingInit(false);
    }
  }, [activeConvId]);

  useEffect(() => {
    if (!enforceRoleAccess(router, [...ALLOWED_ROLES])) return;
    const u = getUser();
    if (u?.role) setRole(u.role);
    if (typeof window !== "undefined") {
      const params = new URLSearchParams(window.location.search);
      const r = params.get("route");
      if (r && r.startsWith("/")) setCurrentRouteContext(r);
    }
    loadWorkspace();
  }, [router, loadWorkspace]);

  const selectConversation = async (convId: string) => {
    try {
      setErrorMsg(null);
      setActiveConvId(convId);
      setShowAllMessages(false);
      const detail = await agentApi.getConversation(convId);
      setActiveDetail(detail);
      const lastAssistant = [...detail.messages].reverse().find((m) => m.sender === "assistant");
      if (lastAssistant) {
        setLatestSteps(lastAssistant.plan_steps || []);
        setLatestCitations(lastAssistant.sources || []);
        const metaRoutes = (lastAssistant.metadata?.suggested_routes as Array<{ route: string; label: string }>) || [];
        setLatestRoutes(metaRoutes);
        setRuntimeModeUsed(String(lastAssistant.metadata?.runtime_mode || "deterministic_fallback"));
      }
    } catch (err: any) {
      setErrorMsg(err?.message || "Failed to load conversation history.");
    }
  };

  const handleStartNew = () => {
    setActiveConvId(null);
    setActiveDetail(null);
    setLatestSteps([]);
    setLatestCitations([]);
    setLatestRoutes([]);
    setErrorMsg(null);
  };

  const submitMessage = async (overrideText?: string) => {
    const text = (overrideText ?? composerText).trim();
    if (!text || sending) return;
    setSending(true);
    setErrorMsg(null);
    setLastFailedDraft(null);
    if (!overrideText) setComposerText("");

    try {
      const res = await agentApi.chat({
        message: text,
        conversation_id: activeConvId,
        selected_agent: selectedAgent,
        mode,
        current_route: currentRouteContext,
      });
      setActiveConvId(res.conversation_id);
      setLatestSteps(res.plan_steps || []);
      setLatestCitations(res.citations || []);
      setLatestRoutes(res.suggested_routes || []);
      setRuntimeModeUsed(res.runtime_mode);
      const [convs, detail, execs] = await Promise.all([
        agentApi.listConversations(20),
        agentApi.getConversation(res.conversation_id),
        agentApi.listExecutions(20),
      ]);
      setConversations(convs);
      setActiveDetail(detail);
      setExecutions(execs);
      if (res.pending_approval) {
        setPendingApprovalModal(res.pending_approval);
      }
    } catch (err: any) {
      setErrorMsg(err?.message || "Agent turn failed. Your draft has been preserved.");
      if (!overrideText) {
        setComposerText(text);
        setLastFailedDraft(text);
      }
    } finally {
      setSending(false);
    }
  };

  const handleConfirmApproval = async () => {
    if (!pendingApprovalModal || confirmingApproval) return;
    setConfirmingApproval(true);
    setErrorMsg(null);
    try {
      await agentApi.confirmApproval(pendingApprovalModal.id, "Confirmed in Agent Control Plane");
      setPendingApprovalModal(null);
      if (activeConvId) {
        const [detail, execs] = await Promise.all([
          agentApi.getConversation(activeConvId),
          agentApi.listExecutions(20),
        ]);
        setActiveDetail(detail);
        setExecutions(execs);
      }
    } catch (err: any) {
      setErrorMsg(err?.message || "Failed to execute confirmed action.");
    } finally {
      setConfirmingApproval(false);
    }
  };

  const handleCancelApproval = async (approvalId: string) => {
    try {
      await agentApi.cancelApproval(approvalId, "Cancelled by user");
      setPendingApprovalModal(null);
      if (activeConvId) {
        setActiveDetail(await agentApi.getConversation(activeConvId));
      }
    } catch (err: any) {
      setErrorMsg(err?.message || "Failed to cancel approval.");
    }
  };

  const handleDeleteConversation = async () => {
    if (!deleteTargetConvId || deletingConv) return;
    setDeletingConv(true);
    try {
      await agentApi.deleteConversation(deleteTargetConvId);
      if (activeConvId === deleteTargetConvId) handleStartNew();
      setConversations(await agentApi.listConversations(20));
      setDeleteTargetConvId(null);
    } catch (err: any) {
      setErrorMsg(err?.message || "Could not delete conversation.");
    } finally {
      setDeletingConv(false);
    }
  };

  const handleReindex = async () => {
    if (reindexing) return;
    setReindexing(true);
    try {
      await agentApi.reindexKnowledge(false);
      setHealth(await agentApi.getHealth());
    } catch (err: any) {
      setErrorMsg(err?.message || "Failed to reindex platform knowledge.");
    } finally {
      setReindexing(false);
    }
  };

  const allMessages = activeDetail?.messages || [];
  const visibleMessages = showAllMessages || allMessages.length <= 8 ? allMessages : allMessages.slice(-8);
  const quickPrompts = ROLE_QUICK_PROMPTS[role] || ROLE_QUICK_PROMPTS.student;

  return (
    <div className="bg-slate-50 min-h-[calc(100vh-8rem)] text-slate-900">
      {/* Operational Control-Plane Top Bar */}
      <div className="bg-white border border-slate-200 rounded-2xl p-4 sm:p-5 mb-5 shadow-2xs">
        <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4">
          <div className="flex items-start gap-3">
            <div className="w-10 h-10 rounded-xl bg-indigo-50 border border-indigo-200 flex items-center justify-center shrink-0">
              <Bot className="w-5 h-5 text-indigo-600" />
            </div>
            <div>
              <div className="flex flex-wrap items-center gap-2">
                <h1 className="text-xl font-bold tracking-tight text-slate-900">
                  OpportunityAI Agent Control Plane
                </h1>
                <span className="inline-flex items-center px-2 py-0.5 rounded-md text-xs font-mono font-semibold bg-indigo-50 text-indigo-700 border border-indigo-200">
                  {role}
                </span>
                {health && (
                  <span className={`inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full text-xs font-semibold border ${statusBadgeClass(health.status)}`}>
                    <Cpu className="w-3.5 h-3.5" />
                    <span className="font-mono">
                      {health.reachable ? `${health.active_model} (${health.provider})` : "deterministic_fallback"}
                    </span>
                  </span>
                )}
              </div>
              <p className="text-xs text-slate-600 mt-1">
                100% local open-source orchestration across 8 specialist agents with role-scoped SQLite FTS5 RAG and confirmation-gated tools.
              </p>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <div className="inline-flex rounded-xl border border-slate-200 bg-slate-50 p-1">
              <button
                type="button"
                onClick={() => setMode("explain")}
                className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold transition ${
                  mode === "explain" ? "bg-white text-indigo-700 shadow-2xs border border-slate-200" : "text-slate-600 hover:text-slate-900"
                }`}
              >
                <BookOpen className="w-3.5 h-3.5" />
                <span>Explain</span>
              </button>
              <button
                type="button"
                onClick={() => setMode("execute")}
                className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold transition ${
                  mode === "execute" ? "bg-white text-teal-700 shadow-2xs border border-slate-200" : "text-slate-600 hover:text-slate-900"
                }`}
              >
                <Play className="w-3.5 h-3.5" />
                <span>Execute (Gated)</span>
              </button>
            </div>

            {role === "head_admin" && (
              <button
                type="button"
                onClick={handleReindex}
                disabled={reindexing}
                className="inline-flex items-center gap-1.5 px-3 py-2 rounded-xl border border-slate-200 bg-white hover:bg-slate-50 text-xs font-semibold text-slate-700 transition disabled:opacity-50"
              >
                <RefreshCw className={`w-3.5 h-3.5 ${reindexing ? "animate-spin" : ""}`} />
                <span>Reindex RAG ({health?.indexed_chunks ?? 0})</span>
              </button>
            )}

            <button
              type="button"
              onClick={handleStartNew}
              className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-700 text-xs font-semibold text-white shadow-2xs transition"
            >
              <MessageSquarePlus className="w-3.5 h-3.5" />
              <span>New Thread</span>
            </button>
          </div>
        </div>
      </div>

      {errorMsg && (
        <div className="mb-4">
          <AlertBanner variant="error" title="Operation Notice" onDismiss={() => setErrorMsg(null)}>
            <div className="flex flex-wrap items-center justify-between gap-2">
              <span>{errorMsg}</span>
              {lastFailedDraft && (
                <button
                  type="button"
                  onClick={() => submitMessage(lastFailedDraft)}
                  className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg bg-white border border-rose-200 text-xs font-semibold text-rose-700 hover:bg-rose-50"
                >
                  <RotateCcw className="w-3 h-3" />
                  <span>Retry</span>
                </button>
              )}
            </div>
          </AlertBanner>
        </div>
      )}

      {/* Main 3-Column Bright Workspace */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-5">
        {/* Left Sidebar: Specialist Selector + Privacy-Controlled Threads */}
        <aside className="lg:col-span-3 space-y-4">
          <div className="bg-white border border-slate-200 rounded-2xl p-4 shadow-2xs">
            <label htmlFor="specialist-select" className="block text-xs font-bold uppercase tracking-wider text-slate-500 mb-2">
              Specialist Routing
            </label>
            <select
              id="specialist-select"
              value={selectedAgent}
              onChange={(e) => setSelectedAgent(e.target.value as AgentId)}
              className="w-full rounded-xl border border-slate-200 bg-white px-3 py-2 text-sm text-slate-800 focus:outline-none focus:ring-2 focus:ring-indigo-500/20"
            >
              <option value="auto">Auto Route (Orchestrator)</option>
              {catalog.map((ag) => (
                <option key={ag.id} value={ag.id}>
                  {ag.name}
                </option>
              ))}
            </select>
            <p className="text-xs text-slate-500 mt-2">
              {selectedAgent === "auto"
                ? "Central orchestrator classifies intent and dispatches the appropriate specialist."
                : catalog.find((c) => c.id === selectedAgent)?.description}
            </p>
          </div>

          <div className="bg-white border border-slate-200 rounded-2xl p-4 shadow-2xs">
            <div className="flex items-center justify-between mb-3">
              <h2 className="text-xs font-bold uppercase tracking-wider text-slate-500 flex items-center gap-1.5">
                <History className="w-3.5 h-3.5 text-slate-400" />
                <span>Recent Threads</span>
              </h2>
              <span className="text-xs font-mono text-slate-400">{conversations.length}</span>
            </div>
            {loadingInit ? (
              <div className="py-6 text-center text-xs text-slate-400">Loading threads...</div>
            ) : conversations.length === 0 ? (
              <p className="text-xs text-slate-500 py-2">No saved conversations yet. Send a message to begin.</p>
            ) : (
              <div className="space-y-1.5 max-h-80 overflow-y-auto">
                {conversations.map((conv) => (
                  <div
                    key={conv.id}
                    className={`group flex items-center justify-between gap-2 px-3 py-2 rounded-xl border text-xs transition ${
                      activeConvId === conv.id
                        ? "bg-indigo-50/70 border-indigo-200 text-indigo-900"
                        : "bg-white border-transparent hover:bg-slate-50 text-slate-700"
                    }`}
                  >
                    <button
                      type="button"
                      onClick={() => selectConversation(conv.id)}
                      className="flex-1 text-left truncate font-medium"
                    >
                      {conv.title}
                    </button>
                    <button
                      type="button"
                      aria-label="Delete conversation"
                      onClick={() => setDeleteTargetConvId(conv.id)}
                      className="p-1 rounded-md text-slate-400 hover:text-rose-600 hover:bg-rose-50 transition shrink-0"
                    >
                      <Trash2 className="w-3.5 h-3.5" />
                    </button>
                  </div>
                ))}
              </div>
            )}
          </div>
        </aside>

        {/* Center: Conversation & Draft-Preserving Composer */}
        <section className="lg:col-span-6 flex flex-col bg-white border border-slate-200 rounded-2xl shadow-2xs min-h-[34rem]">
          {/* Pending Approvals Banner */}
          {(activeDetail?.pending_approvals || []).length > 0 && (
            <div className="p-3 border-b border-amber-200 bg-amber-50/70 rounded-t-2xl space-y-2">
              {activeDetail!.pending_approvals.map((ap) => (
                <div key={ap.id} className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 text-xs">
                  <div>
                    <span className="font-semibold text-amber-900">Approval Required: </span>
                    <span className="font-mono text-amber-800">{ap.tool_name}</span>
                    <p className="text-amber-800 mt-0.5">{ap.impact_summary}</p>
                  </div>
                  <div className="flex items-center gap-2 shrink-0">
                    <button
                      type="button"
                      onClick={() => setPendingApprovalModal(ap)}
                      className="px-3 py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-700 text-white font-semibold"
                    >
                      Review &amp; Confirm
                    </button>
                    <button
                      type="button"
                      onClick={() => handleCancelApproval(ap.id)}
                      className="px-2.5 py-1.5 rounded-lg bg-white border border-amber-300 text-amber-900 font-semibold hover:bg-amber-100"
                    >
                      Cancel
                    </button>
                  </div>
                </div>
              ))}
            </div>
          )}

          {/* Message Feed */}
          <div className="flex-1 p-4 sm:p-5 space-y-4 overflow-y-auto max-h-[34rem]">
            {allMessages.length > 8 && !showAllMessages && (
              <div className="text-center">
                <button
                  type="button"
                  onClick={() => setShowAllMessages(true)}
                  className="text-xs font-semibold text-indigo-600 hover:text-indigo-800 px-3 py-1 rounded-full bg-indigo-50 border border-indigo-200"
                >
                  Show {allMessages.length - 8} earlier message(s)
                </button>
              </div>
            )}

            {visibleMessages.length === 0 ? (
              <div className="py-6">
                <div className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-indigo-50 text-indigo-700 text-xs font-semibold mb-3">
                  <Sparkles className="w-3.5 h-3.5" />
                  <span>Verified Multi-Agent Workspace</span>
                </div>
                <h2 className="text-base font-bold text-slate-900 mb-1">
                  Ask anything inside your authorized {role} scope
                </h2>
                <p className="text-xs text-slate-600 mb-4">
                  Every reply distinguishes verified database/doc facts from guidance, and write actions pause for your explicit confirmation.
                </p>
                <div className="grid grid-cols-1 gap-2">
                  {quickPrompts.map((qp) => (
                    <button
                      key={qp}
                      type="button"
                      onClick={() => submitMessage(qp)}
                      className="text-left p-3 rounded-xl border border-slate-200 bg-slate-50/70 hover:bg-indigo-50/60 hover:border-indigo-200 text-xs font-medium text-slate-700 transition"
                    >
                      {qp}
                    </button>
                  ))}
                </div>
              </div>
            ) : (
              visibleMessages.map((msg) => {
                const isUser = msg.sender === "user";
                const msgCitations = msg.sources || [];
                const isExpanded = expandedCitationsMsgId === msg.id;
                return (
                  <div
                    key={msg.id}
                    className={`rounded-2xl p-4 border ${
                      isUser
                        ? "bg-indigo-50/70 border-indigo-200/80 ml-8"
                        : "bg-slate-50/60 border-slate-200 mr-4"
                    }`}
                  >
                    <div className="flex flex-wrap items-center justify-between gap-2 mb-2 text-xs">
                      <div className="flex items-center gap-2">
                        <span className="font-bold text-slate-800">
                          {isUser ? "You" : msg.agent_used ? `${msg.agent_used} agent` : "Assistant"}
                        </span>
                        {!isUser && msg.intent && (
                          <span className="px-2 py-0.5 rounded bg-white border border-slate-200 font-mono text-[11px] text-slate-600">
                            {msg.intent}
                          </span>
                        )}
                      </div>
                      <span className="font-mono text-[11px] text-slate-400">
                        {msg.mode}
                      </span>
                    </div>

                    <div className="text-sm text-slate-800 leading-relaxed">
                      {isUser ? <p className="whitespace-pre-wrap">{msg.content}</p> : <MarkdownRenderer content={msg.content} />}
                    </div>

                    {!isUser && msgCitations.length > 0 && (
                      <div className="mt-3 pt-2.5 border-t border-slate-200/80">
                        <button
                          type="button"
                          onClick={() => setExpandedCitationsMsgId(isExpanded ? null : msg.id)}
                          className="inline-flex items-center gap-1 text-xs font-semibold text-indigo-700 hover:text-indigo-900"
                        >
                          {isExpanded ? <ChevronDown className="w-3.5 h-3.5" /> : <ChevronRight className="w-3.5 h-3.5" />}
                          <span>Verified Sources ({msgCitations.length})</span>
                        </button>
                        {isExpanded && (
                          <div className="mt-2 space-y-1.5">
                            {msgCitations.map((c) => (
                              <div key={c.doc_key} className="p-2.5 rounded-lg bg-white border border-slate-200 text-xs">
                                <div className="font-semibold text-slate-800">{c.title}</div>
                                <div className="font-mono text-[11px] text-slate-500 mb-1">{c.source_path}</div>
                                <p className="text-slate-600">{c.excerpt}</p>
                              </div>
                            ))}
                          </div>
                        )}
                      </div>
                    )}
                  </div>
                );
              })
            )}
          </div>

          {/* Suggested Navigation Pills */}
          {latestRoutes.length > 0 && (
            <div className="px-4 py-2 border-t border-slate-100 bg-slate-50/70 flex flex-wrap items-center gap-2">
              <span className="text-[11px] font-semibold uppercase tracking-wider text-slate-500">Permitted Pages:</span>
              {latestRoutes.map((rt) => {
                // SECURITY REMEDIATION (M-SEC-12): suggested routes are
                // server/LLM-controlled data; never render an unsanitized href.
                const safeHref = sanitizeHref(rt.route, { allowRelative: true });
                if (!safeHref) return null;
                return (
                <Link
                  key={rt.route}
                  href={safeHref}
                  className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg bg-white border border-indigo-200 text-xs font-semibold text-indigo-700 hover:bg-indigo-50"
                >
                  <span>{rt.label}</span>
                  <span className="font-mono text-[11px] text-indigo-500">{safeHref}</span>
                </Link>
                );
              })}
            </div>
          )}

          {/* Composer */}
          <div className="p-4 border-t border-slate-200">
            <form
              onSubmit={(e) => {
                e.preventDefault();
                submitMessage();
              }}
              className="flex items-end gap-2"
            >
              <textarea
                rows={2}
                value={composerText}
                onChange={(e) => setComposerText(e.target.value)}
                onKeyDown={(e) => {
                  if (e.key === "Enter" && !e.shiftKey) {
                    e.preventDefault();
                    submitMessage();
                  }
                }}
                placeholder={
                  mode === "execute"
                    ? "Describe a task or write action (will pause for confirmation before mutating)..."
                    : "Ask a learning, curriculum, navigation, error, analytics, or governance question..."
                }
                className="flex-1 resize-none rounded-xl border border-slate-200 bg-white px-3.5 py-2.5 text-sm text-slate-900 placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-indigo-500/20"
              />
              <button
                type="submit"
                disabled={sending || !composerText.trim()}
                aria-label="Send agent message"
                className="inline-flex items-center gap-1.5 px-4 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-700 text-white text-sm font-semibold shadow-2xs disabled:opacity-50 transition shrink-0"
              >
                {sending ? <Loader2 className="w-4 h-4 animate-spin" /> : <Send className="w-4 h-4" />}
                <span>Send</span>
              </button>
            </form>
          </div>
        </section>

        {/* Right Operational Drawer: Execution Steps, Tool Audit History & Agent Catalog */}
        <aside className="lg:col-span-3 bg-white border border-slate-200 rounded-2xl p-4 shadow-2xs flex flex-col">
          <div className="flex items-center gap-1 p-1 rounded-xl bg-slate-100 mb-4">
            <button
              type="button"
              onClick={() => setRightTab("steps")}
              className={`flex-1 py-1.5 rounded-lg text-xs font-semibold transition ${
                rightTab === "steps" ? "bg-white text-slate-900 shadow-2xs" : "text-slate-600"
              }`}
            >
              Plan Steps
            </button>
            <button
              type="button"
              onClick={() => setRightTab("tools")}
              className={`flex-1 py-1.5 rounded-lg text-xs font-semibold transition ${
                rightTab === "tools" ? "bg-white text-slate-900 shadow-2xs" : "text-slate-600"
              }`}
            >
              Tool Audit
            </button>
            <button
              type="button"
              onClick={() => setRightTab("catalog")}
              className={`flex-1 py-1.5 rounded-lg text-xs font-semibold transition ${
                rightTab === "catalog" ? "bg-white text-slate-900 shadow-2xs" : "text-slate-600"
              }`}
            >
              Agents ({catalog.length})
            </button>
          </div>

          {rightTab === "steps" && (
            <div className="space-y-2.5 flex-1 overflow-y-auto max-h-[30rem]">
              <div className="flex items-center justify-between text-xs text-slate-500 pb-2 border-b border-slate-100">
                <span>Runtime Mode</span>
                <span className="font-mono font-semibold text-slate-700">{runtimeModeUsed}</span>
              </div>
              {latestSteps.length === 0 ? (
                <p className="text-xs text-slate-500 py-4">Task steps and latencies appear here after each turn.</p>
              ) : (
                latestSteps.map((st) => (
                  <div key={st.step_index} className="p-2.5 rounded-xl border border-slate-200 bg-slate-50/70 text-xs">
                    <div className="flex items-center justify-between gap-2 mb-1">
                      <span className="font-mono font-semibold text-slate-700">#{st.step_index} {st.title}</span>
                      <span className={`px-2 py-0.5 rounded-full text-[11px] font-semibold border ${statusBadgeClass(st.status)}`}>
                        {st.status}
                      </span>
                    </div>
                    {st.tool_name && (
                      <div className="font-mono text-[11px] text-indigo-700">
                        tool={st.tool_name} ({st.latency_ms}ms)
                      </div>
                    )}
                    {st.summary && <p className="text-slate-600 mt-1">{st.summary}</p>}
                  </div>
                ))
              )}

              {latestCitations.length > 0 && (
                <div className="pt-2 border-t border-slate-100">
                  <h3 className="text-xs font-bold text-slate-600 mb-1.5 flex items-center gap-1">
                    <ShieldCheck className="w-3.5 h-3.5 text-emerald-600" />
                    <span>Active Citations</span>
                  </h3>
                  <div className="space-y-1">
                    {latestCitations.map((c) => (
                      <div key={c.doc_key} className="text-[11px] font-mono text-slate-600 truncate">
                        {c.source_path}
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}

          {rightTab === "tools" && (
            <div className="space-y-2 flex-1 overflow-y-auto max-h-[30rem]">
              {executions.length === 0 ? (
                <p className="text-xs text-slate-500 py-4">No tool executions recorded yet.</p>
              ) : (
                executions.map((ex, idx) => (
                  <div key={ex.id ?? idx} className="p-2.5 rounded-xl border border-slate-200 bg-slate-50/70 text-xs">
                    <div className="flex items-center justify-between gap-2">
                      <span className="font-mono font-semibold text-slate-800 truncate">{ex.tool_name}</span>
                      <span className={`px-2 py-0.5 rounded-full text-[10px] font-semibold border ${statusBadgeClass(ex.status)}`}>
                        {ex.status}
                      </span>
                    </div>
                    <div className="flex items-center justify-between text-[11px] font-mono text-slate-500 mt-1">
                      <span>{ex.agent_name} · {ex.read_or_write}</span>
                      <span>{ex.duration_ms}ms</span>
                    </div>
                    {ex.error_message && <p className="text-rose-700 mt-1">{ex.error_message}</p>}
                  </div>
                ))
              )}
            </div>
          )}

          {rightTab === "catalog" && (
            <div className="space-y-2.5 flex-1 overflow-y-auto max-h-[30rem]">
              {catalog.map((ag) => (
                <div key={ag.id} className="p-2.5 rounded-xl border border-slate-200 bg-slate-50/70 text-xs">
                  <div className="flex items-center justify-between gap-2">
                    <span className="font-bold text-slate-800">{ag.name}</span>
                    <span className="font-mono text-[11px] text-slate-500">{ag.available_tools.length} tools</span>
                  </div>
                  <p className="text-slate-600 mt-1">{ag.description}</p>
                </div>
              ))}
            </div>
          )}
        </aside>
      </div>

      {/* In-App Confirmation Modals */}
      <ConfirmModal
        isOpen={Boolean(deleteTargetConvId)}
        onClose={() => setDeleteTargetConvId(null)}
        onConfirm={handleDeleteConversation}
        title="Delete Conversation Thread?"
        description="This permanently removes the selected conversation messages from your account history."
        confirmLabel="Delete Thread"
        intent="danger"
        isLoading={deletingConv}
      />

      <ConfirmModal
        isOpen={Boolean(pendingApprovalModal)}
        onClose={() => setPendingApprovalModal(null)}
        onConfirm={handleConfirmApproval}
        title={pendingApprovalModal ? `Confirm Action: ${pendingApprovalModal.tool_name}` : "Confirm Action"}
        description={
          pendingApprovalModal ? (
            <div className="space-y-2 text-xs">
              <p>{pendingApprovalModal.impact_summary}</p>
              <div className="p-2.5 rounded-lg bg-slate-100 font-mono text-slate-800 overflow-x-auto">
                {JSON.stringify(pendingApprovalModal.arguments, null, 2)}
              </div>
              <p className="text-slate-500 font-mono">
                Idempotency Key: {pendingApprovalModal.idempotency_key}
              </p>
            </div>
          ) : null
        }
        confirmLabel="Execute Confirmed Action"
        intent="warning"
        isLoading={confirmingApproval}
      />
    </div>
  );
}
