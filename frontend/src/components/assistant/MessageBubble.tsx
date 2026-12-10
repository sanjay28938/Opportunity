"use client";

import { AlertTriangle, Bot, FileText, User, Wrench } from "lucide-react";
import { Badge } from "@/components/ui/Badge";
import MarkdownRenderer from "@/components/MarkdownRenderer";
import { ApprovalCard } from "@/components/assistant/ApprovalCard";
import type { AssistantMessage } from "@/types/assistant";

interface MessageBubbleProps {
  message: AssistantMessage;
  onApprove: (id: number) => void;
  onReject: (id: number) => void;
  busyApprovalId: number | null;
}

export function MessageBubble({ message, onApprove, onReject, busyApprovalId }: MessageBubbleProps) {
  const isUser = message.role === "user";
  const metadata = message.metadata || {};

  if (isUser) {
    return (
      <div className="flex justify-end">
        <div className="max-w-[85%] rounded-2xl rounded-br-sm bg-indigo-600 px-4 py-2.5 text-sm text-white shadow-xs">
          <div className="mb-1 flex items-center justify-end gap-1.5 text-[10px] font-semibold uppercase tracking-wide text-indigo-100">
            <User className="w-3 h-3" aria-hidden="true" /> You
          </div>
          <p className="whitespace-pre-wrap break-words">{message.content}</p>
        </div>
      </div>
    );
  }

  const status = metadata.status;
  const statusVariant =
    status === "needs_approval" ? "warning" : status === "partial" ? "warning" : status === "refused" ? "danger" : "success";

  return (
    <div className="flex justify-start">
      <div className="max-w-[92%] w-full rounded-2xl rounded-bl-sm border border-slate-200 bg-white px-4 py-3 shadow-2xs">
        <div className="mb-2 flex flex-wrap items-center gap-2 text-[11px] text-slate-500">
          <span className="inline-flex items-center gap-1 font-semibold text-slate-700">
            <Bot className="w-3.5 h-3.5" aria-hidden="true" />
            {metadata.agent_name || "Assistant"}
          </span>
          {status ? (
            <Badge variant={statusVariant} size="sm">
              {status.replace(/_/g, " ")}
            </Badge>
          ) : null}
          {metadata.model?.fallback_active ? (
            <Badge variant="neutral" size="sm">
              deterministic
            </Badge>
          ) : null}
        </div>

        <MarkdownRenderer content={message.content} className="text-sm text-slate-800" />

        {metadata.warnings && metadata.warnings.length > 0 ? (
          <div className="mt-3 rounded-lg border border-amber-200 bg-amber-50/70 p-2 text-[11px] text-amber-900">
            <div className="mb-1 flex items-center gap-1 font-semibold">
              <AlertTriangle className="w-3.5 h-3.5" aria-hidden="true" /> Notes
            </div>
            <ul className="list-disc pl-4 space-y-0.5">
              {metadata.warnings.map((warning, index) => (
                <li key={index}>{warning}</li>
              ))}
            </ul>
          </div>
        ) : null}

        {metadata.tool_calls && metadata.tool_calls.length > 0 ? (
          <details className="mt-3 text-[11px] text-slate-600">
            <summary className="cursor-pointer inline-flex items-center gap-1 font-semibold text-slate-700">
              <Wrench className="w-3.5 h-3.5" aria-hidden="true" /> Tool activity ({metadata.tool_calls.length})
            </summary>
            <ul className="mt-1.5 space-y-1">
              {metadata.tool_calls.map((call, index) => (
                <li key={index} className="rounded-md bg-slate-50 border border-slate-200 px-2 py-1">
                  <span className="font-mono font-semibold text-indigo-700">{call.name}</span>
                  {call.summary ? <span> — {call.summary}</span> : null}
                </li>
              ))}
            </ul>
          </details>
        ) : null}

        {metadata.sources && metadata.sources.length > 0 ? (
          <details className="mt-2 text-[11px] text-slate-600">
            <summary className="cursor-pointer inline-flex items-center gap-1 font-semibold text-slate-700">
              <FileText className="w-3.5 h-3.5" aria-hidden="true" /> Verified sources ({metadata.sources.length})
            </summary>
            <ul className="mt-1.5 space-y-1">
              {metadata.sources.map((source, index) => (
                <li key={index} className="rounded-md bg-slate-50 border border-slate-200 px-2 py-1">
                  <span className="font-semibold text-slate-800">{source.title}</span>
                  <span className="block font-mono text-[10px] text-slate-500">{source.source_path}</span>
                </li>
              ))}
            </ul>
          </details>
        ) : null}

        {metadata.approvals && metadata.approvals.length > 0 ? (
          <div className="mt-3 space-y-2">
            {metadata.approvals.map((approval) => (
              <ApprovalCard
                key={approval.id}
                approval={approval}
                onApprove={onApprove}
                onReject={onReject}
                busy={busyApprovalId === approval.id}
              />
            ))}
          </div>
        ) : null}
      </div>
    </div>
  );
}
