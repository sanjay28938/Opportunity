"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import { useRouter } from "next/navigation";
import {
  Bot,
  Loader2,
  MessageSquarePlus,
  Send,
  ShieldCheck,
  Sparkles,
  Trash2,
  Wrench,
} from "lucide-react";
import { AlertBanner } from "@/components/ui/AlertBanner";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/Card";
import { ConfirmModal } from "@/components/ui/ConfirmModal";
import { StatusBar } from "@/components/assistant/StatusBar";
import { MessageBubble } from "@/components/assistant/MessageBubble";
import { assistantApi } from "@/lib/api";
import { enforceRoleAccess, getUser } from "@/lib/auth";
import type {
  AssistantAgent,
  AssistantConversation,
  AssistantConversationDetail,
  AssistantHealth,
} from "@/types/assistant";

const ALLOWED_ROLES = ["student", "college_admin", "head_admin"] as const;

const ROLE_PROMPTS: Record<string, string[]> = {
  student: [
    "Explain my current progress and what to do next.",
    "Where can I find the curriculum for this semester?",
    "Why am I getting a 403 error when I open a page?",
    "Update my weekly study goal to 10 hours.",
  ],
  college_admin: [
    "Summarise my college roster and activity.",
    "Where do I schedule a cohort checkpoint?",
    "Explain how shortlist review works for my college.",
    "What do the audit records for my college show?",
  ],
  head_admin: [
    "Show platform statistics.",
    "Summarise recent audit activity.",
    "Where do I manage milestone exams?",
    "Explain the assistant's local model and safety limits.",
  ],
};

function formatWhen(value?: string | null): string {
  if (!value) return "";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return "";
  return date.toLocaleDateString(undefined, { month: "short", day: "numeric" });
}

export default function AssistantPage() {
  const router = useRouter();
  const [role, setRole] = useState<string | null>(null);
  const [agents, setAgents] = useState<AssistantAgent[]>([]);
  const [health, setHealth] = useState<AssistantHealth | null>(null);
  const [conversations, setConversations] = useState<AssistantConversation[]>([]);
  const [activeId, setActiveId] = useState<number | null>(null);
  const [detail, setDetail] = useState<AssistantConversationDetail | null>(null);
  const [mode, setMode] = useState<"explain" | "execute">("explain");
  const [agentId, setAgentId] = useState<string>("");
  const [draft, setDraft] = useState("");
  const [loading, setLoading] = useState(true);
  const [sending, setSending] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);
  const [deleteId, setDeleteId] = useState<number | null>(null);
  const [busyApprovalId, setBusyApprovalId] = useState<number | null>(null);
  const bottomRef = useRef<HTMLDivElement | null>(null);

  const loadConversation = useCallback(async (id: number) => {
    const data = await assistantApi.getConversation(id);
    setActiveId(id);
    setDetail(data);
    setMode(data.conversation.mode || "explain");
    setAgentId(data.conversation.agent_id || "");
  }, []);

  useEffect(() => {
    if (!enforceRoleAccess(router, ALLOWED_ROLES)) return;
    setRole(getUser()?.role || null);

    let cancelled = false;
    (async () => {
      try {
        const [agentsRes, conversationsRes, healthRes] = await Promise.all([
          assistantApi.getAgents(),
          assistantApi.listConversations(),
          assistantApi.getHealth(),
        ]);
        if (cancelled) return;
        setAgents(agentsRes.agents);
        setConversations(conversationsRes.conversations);
        setHealth(healthRes);
        if (conversationsRes.conversations.length > 0) {
          await loadConversation(conversationsRes.conversations[0].id);
        }
      } catch (err: any) {
        if (!cancelled) setError(err?.message || "Could not load the assistant workspace.");
      } finally {
        if (!cancelled) setLoading(false);
      }
    })();

    return () => {
      cancelled = true;
    };
  }, [router, loadConversation]);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth", block: "end" });
  }, [detail?.messages.length, sending]);

  const startNewConversation = () => {
    setActiveId(null);
    setDetail(null);
    setDraft("");
    setMode("explain");
    setAgentId("");
    setNotice(null);
    setError(null);
  };

  const refreshConversationList = async () => {
    const list = await assistantApi.listConversations();
    setConversations(list.conversations);
  };

  const handleSend = async () => {
    const content = draft.trim();
    if (!content || sending) return;
    setSending(true);
    setError(null);
    setNotice(null);
    try {
      let conversationId = activeId;
      if (!conversationId) {
        const created = await assistantApi.createConversation({
          mode,
          agent_id: agentId || null,
        });
        conversationId = created.id;
        setActiveId(created.id);
      }
      setDraft("");
      await assistantApi.sendMessage(conversationId, {
        content,
        agent_id: agentId || null,
        mode,
      });
      await loadConversation(conversationId);
      await refreshConversationList();
    } catch (err: any) {
      setError(err?.message || "The assistant could not answer. Please try again.");
    } finally {
      setSending(false);
    }
  };

  const handleApproval = async (approvalId: number, action: "approve" | "reject") => {
    setBusyApprovalId(approvalId);
    setError(null);
    try {
      if (action === "approve") {
        await assistantApi.approve(approvalId);
        setNotice("Action approved and completed.");
      } else {
        await assistantApi.reject(approvalId);
        setNotice("Action rejected. Nothing was changed.");
      }
      if (activeId) await loadConversation(activeId);
    } catch (err: any) {
      setError(err?.message || "The approval action could not be completed.");
    } finally {
      setBusyApprovalId(null);
    }
  };

  const handleDelete = async () => {
    if (!deleteId) return;
    try {
      await assistantApi.deleteConversation(deleteId);
      setConversations((prev) => prev.filter((c) => c.id !== deleteId));
      if (activeId === deleteId) startNewConversation();
    } catch (err: any) {
      setError(err?.message || "Could not delete the conversation.");
    } finally {
      setDeleteId(null);
    }
  };

  const messages = detail?.messages || [];
  const prompts = ROLE_PROMPTS[role || "student"] || ROLE_PROMPTS.student;

  if (loading) {
    return (
      <div className="flex items-center justify-center py-24 text-slate-500 text-sm gap-2">
        <Loader2 className="w-4 h-4 animate-spin" aria-hidden="true" /> Loading assistant workspace…
      </div>
    );
  }

  return (
    <div className="space-y-4">
      <div className="flex flex-col lg:flex-row lg:items-end justify-between gap-4">
        <div>
          <div className="flex items-center gap-2 text-xs text-slate-500 mb-2">
            <ShieldCheck className="w-3.5 h-3.5" aria-hidden="true" />
            <span>Local, role-aware assistant · data stays on this machine</span>
          </div>
          <h1 className="text-3xl font-extrabold tracking-tight text-slate-900 flex items-center gap-2">
            <Bot className="w-7 h-7 text-indigo-600" aria-hidden="true" /> AI Assistant
          </h1>
          <p className="mt-2 text-slate-600 max-w-3xl">
            Ask about the platform, your learning progress, curriculum, errors, or authorised workflows. Verified
            information is cited. Sensitive changes are proposed and require your explicit approval.
          </p>
        </div>
        <div className="flex flex-col items-start lg:items-end gap-2">
          <StatusBar health={health} />
          <Badge variant="brand" size="sm" icon={<ShieldCheck className="w-3 h-3" />}>
            Role: {role?.replace(/_/g, " ") || "unknown"}
          </Badge>
        </div>
      </div>

      {error ? (
        <AlertBanner variant="error" title="Assistant issue" onDismiss={() => setError(null)}>
          {error}
        </AlertBanner>
      ) : null}
      {notice ? (
        <AlertBanner variant="success" title="Done" onDismiss={() => setNotice(null)}>
          {notice}
        </AlertBanner>
      ) : null}

      <div className="grid grid-cols-1 lg:grid-cols-[280px_minmax(0,1fr)] gap-4 items-start">
        {/* Conversation list */}
        <Card padding="sm" className="lg:sticky lg:top-20 w-full">
          <div className="flex items-center justify-between gap-2 pb-3 border-b border-slate-100">
            <div className="text-sm font-bold text-slate-800 flex items-center gap-1.5">
              <Sparkles className="w-4 h-4 text-indigo-600" aria-hidden="true" /> Conversations
            </div>
            <Button size="sm" variant="outline" onClick={startNewConversation} leftIcon={<MessageSquarePlus className="w-3.5 h-3.5" />}>
              New
            </Button>
          </div>
          <ul className="mt-3 space-y-1.5 max-h-72 lg:max-h-[calc(100vh-16rem)] overflow-y-auto pr-1">
            {conversations.length === 0 ? (
              <li className="text-xs text-slate-500 px-1 py-2">No conversations yet. Start a new one.</li>
            ) : (
              conversations.map((conversation) => {
                const active = conversation.id === activeId;
                return (
                  <li
                    key={conversation.id}
                    className={`flex items-center gap-1 rounded-lg border px-1.5 py-1 ${
                      active ? "border-indigo-200 bg-indigo-50/70" : "border-transparent hover:bg-slate-50"
                    }`}
                  >
                    <button
                      type="button"
                      onClick={() => void loadConversation(conversation.id)}
                      className="flex-1 min-w-0 text-left px-1 py-1"
                      aria-current={active ? "page" : undefined}
                    >
                      <span className="block truncate text-xs font-semibold text-slate-800">{conversation.title}</span>
                      <span className="block text-[10px] text-slate-500">
                        {conversation.mode === "execute" ? "Execute" : "Explain"}
                        {conversation.updated_at ? ` · ${formatWhen(conversation.updated_at)}` : ""}
                      </span>
                    </button>
                    <button
                      type="button"
                      onClick={() => setDeleteId(conversation.id)}
                      className="p-1.5 rounded-md text-slate-400 hover:text-rose-600 hover:bg-rose-50"
                      aria-label={`Delete conversation ${conversation.title}`}
                    >
                      <Trash2 className="w-3.5 h-3.5" aria-hidden="true" />
                    </button>
                  </li>
                );
              })
            )}
          </ul>
        </Card>

        {/* Thread */}
        <Card padding="none" className="flex flex-col min-h-[70vh]">
          <div className="flex flex-wrap items-center justify-between gap-2 px-4 py-3 border-b border-slate-100">
            <div className="flex items-center gap-2">
              <span className="text-xs font-bold text-slate-700">Mode</span>
              <div className="inline-flex rounded-lg border border-slate-200 bg-slate-50 p-0.5" role="group" aria-label="Assistant mode">
                <button
                  type="button"
                  onClick={() => setMode("explain")}
                  className={`px-3 py-1 text-[11px] font-semibold rounded-md ${
                    mode === "explain" ? "bg-white text-indigo-700 shadow-2xs" : "text-slate-600"
                  }`}
                  aria-pressed={mode === "explain"}
                >
                  Explain
                </button>
                <button
                  type="button"
                  onClick={() => setMode("execute")}
                  className={`px-3 py-1 text-[11px] font-semibold rounded-md ${
                    mode === "execute" ? "bg-white text-indigo-700 shadow-2xs" : "text-slate-600"
                  }`}
                  aria-pressed={mode === "execute"}
                >
                  Execute
                </button>
              </div>
            </div>
            <label className="flex items-center gap-2 text-[11px] text-slate-600">
              <Wrench className="w-3.5 h-3.5" aria-hidden="true" />
              <span className="sr-only">Specialist agent</span>
              <select
                value={agentId}
                onChange={(event) => setAgentId(event.target.value)}
                className="rounded-lg border border-slate-200 bg-white px-2 py-1 text-[11px] text-slate-700"
              >
                <option value="">Auto-route</option>
                {agents.map((agent) => (
                  <option key={agent.id} value={agent.id}>
                    {agent.name}
                  </option>
                ))}
              </select>
            </label>
          </div>

          <div className="flex-1 px-3 sm:px-4 py-4 space-y-4 overflow-y-auto max-h-[60vh]" aria-live="polite">
            {messages.length === 0 ? (
              <div className="py-8">
                <div className="text-center mb-5">
                  <div className="inline-flex items-center justify-center w-12 h-12 rounded-2xl bg-indigo-50 border border-indigo-100 mb-3">
                    <Bot className="w-6 h-6 text-indigo-600" aria-hidden="true" />
                  </div>
                  <CardTitle as="h2">How can I help?</CardTitle>
                  <CardDescription className="max-w-xl mx-auto mt-1">
                    I can explain the platform, diagnose errors, summarise your permitted progress, and guide workflows.
                    I cannot access other users, run SQL or shell commands, or change data without your approval.
                  </CardDescription>
                </div>
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 max-w-2xl mx-auto">
                  {prompts.map((prompt) => (
                    <button
                      key={prompt}
                      type="button"
                      onClick={() => setDraft(prompt)}
                      className="text-left rounded-xl border border-slate-200 bg-white hover:bg-slate-50 px-3 py-2.5 text-xs text-slate-700 shadow-2xs"
                    >
                      {prompt}
                    </button>
                  ))}
                </div>
              </div>
            ) : (
              messages.map((message) => (
                <MessageBubble
                  key={message.id}
                  message={message}
                  onApprove={(id) => void handleApproval(id, "approve")}
                  onReject={(id) => void handleApproval(id, "reject")}
                  busyApprovalId={busyApprovalId}
                />
              ))
            )}
            {sending ? (
              <div className="flex items-center gap-2 text-xs text-slate-500 px-1">
                <Loader2 className="w-3.5 h-3.5 animate-spin" aria-hidden="true" /> Working with verified sources…
              </div>
            ) : null}
            <div ref={bottomRef} />
          </div>

          <div className="border-t border-slate-100 p-3 sm:p-4">
            <label htmlFor="assistant-input" className="sr-only">
              Message the assistant
            </label>
            <textarea
              id="assistant-input"
              value={draft}
              onChange={(event) => setDraft(event.target.value)}
              onKeyDown={(event) => {
                if (event.key === "Enter" && !event.shiftKey) {
                  event.preventDefault();
                  void handleSend();
                }
              }}
              rows={3}
              maxLength={4000}
              placeholder={
                mode === "execute"
                  ? "Describe an action, e.g. update my weekly study goal to 12 hours"
                  : "Ask about the platform, your progress, curriculum, or an error…"
              }
              className="w-full resize-none rounded-xl border border-slate-200 bg-white px-3 py-2.5 text-sm text-slate-900 placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-indigo-500/30 focus:border-indigo-400"
            />
            <div className="mt-2 flex flex-wrap items-center justify-between gap-2">
              <span className="text-[11px] text-slate-500">
                {mode === "execute"
                  ? "Sensitive actions are proposed and need your approval; nothing runs automatically."
                  : "Enter to send · Shift+Enter for a new line"}
              </span>
              <div className="flex items-center gap-2">
                <span className="text-[10px] text-slate-400">{draft.length}/4000</span>
                <Button
                  onClick={() => void handleSend()}
                  disabled={!draft.trim() || sending}
                  isLoading={sending}
                  leftIcon={<Send className="w-4 h-4" />}
                >
                  Send
                </Button>
              </div>
            </div>
          </div>
        </Card>
      </div>

      <Card variant="subtle" padding="sm">
        <CardHeader>
          <CardTitle as="h3">Safety and privacy</CardTitle>
        </CardHeader>
        <CardContent className="text-xs text-slate-600 space-y-1.5">
          <p>Role and college scope come from your signed-in account, never from the message.</p>
          <p>The assistant uses a local model only and never sends data to a hosted AI service.</p>
          <p>Every tool call and approval is recorded in an isolated audit database. Writes are idempotent and audited.</p>
        </CardContent>
      </Card>

      <ConfirmModal
        isOpen={deleteId !== null}
        onClose={() => setDeleteId(null)}
        onConfirm={handleDelete}
        title="Delete conversation?"
        description="This hides the conversation from your workspace. The action is recorded in the audit trail."
        confirmLabel="Delete"
        intent="danger"
      />
    </div>
  );
}
