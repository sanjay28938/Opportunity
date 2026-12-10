"use client";

import type { ReactNode } from "react";
import { CheckCircle2, Clock, ShieldAlert, XCircle } from "lucide-react";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import type { AssistantApproval } from "@/types/assistant";

interface ApprovalCardProps {
  approval: AssistantApproval;
  onApprove: (id: number) => void;
  onReject: (id: number) => void;
  busy: boolean;
}

const statusVariant: Record<AssistantApproval["status"], "warning" | "success" | "danger" | "neutral"> = {
  pending: "warning",
  approved: "success",
  rejected: "danger",
  expired: "neutral",
  failed: "danger",
};

const statusIcon: Record<AssistantApproval["status"], ReactNode> = {
  pending: <Clock className="w-3 h-3" />,
  approved: <CheckCircle2 className="w-3 h-3" />,
  rejected: <XCircle className="w-3 h-3" />,
  expired: <Clock className="w-3 h-3" />,
  failed: <ShieldAlert className="w-3 h-3" />,
};

export function ApprovalCard({ approval, onApprove, onReject, busy }: ApprovalCardProps) {
  const args = Object.entries(approval.args || {})
    .map(([key, value]) => `${key.replace(/_/g, " ")}: ${typeof value === "string" ? value : JSON.stringify(value)}`)
    .join(" · ");

  return (
    <div className="rounded-xl border border-amber-200 bg-amber-50/70 p-3 space-y-2">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-2">
          <ShieldAlert className="w-4 h-4 text-amber-700" aria-hidden="true" />
          <span className="text-xs font-bold text-amber-900">Approval required</span>
        </div>
        <Badge variant={statusVariant[approval.status]} size="sm" icon={statusIcon[approval.status]}>
          {approval.status}
        </Badge>
      </div>
      <p className="text-xs text-amber-950">
        <span className="font-semibold">{approval.tool.replace(/_/g, " ")}</span>
        {args ? ` — ${args}` : null}
      </p>
      {approval.error ? <p className="text-[11px] text-rose-700">{approval.error}</p> : null}
      {approval.status === "pending" ? (
        <div className="flex items-center gap-2 pt-1">
          <Button size="sm" onClick={() => onApprove(approval.id)} isLoading={busy} disabled={busy}>
            Approve
          </Button>
          <Button size="sm" variant="outline" onClick={() => onReject(approval.id)} disabled={busy}>
            Reject
          </Button>
          <span className="text-[11px] text-amber-800">Only you can approve this action.</span>
        </div>
      ) : null}
    </div>
  );
}
