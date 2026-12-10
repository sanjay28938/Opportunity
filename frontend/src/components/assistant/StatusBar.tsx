"use client";

import { AlertTriangle, CheckCircle2, Cpu, Database, Wrench } from "lucide-react";
import { Badge } from "@/components/ui/Badge";
import type { AssistantHealth } from "@/types/assistant";

interface StatusBarProps {
  health: AssistantHealth | null;
}

export function StatusBar({ health }: StatusBarProps) {
  if (!health) {
    return (
      <div className="flex flex-wrap items-center gap-2 text-xs text-slate-500">
        <Cpu className="w-3.5 h-3.5" aria-hidden="true" />
        <span>Checking local runtime…</span>
      </div>
    );
  }

  const { model, embedding, knowledge } = health;
  const modelOk = model.model_available && !model.fallback_active;

  return (
    <div className="flex flex-wrap items-center gap-2 text-xs">
      <Badge variant={modelOk ? "success" : "warning"} size="sm" icon={modelOk ? <CheckCircle2 className="w-3 h-3" /> : <AlertTriangle className="w-3 h-3" />}>
        {modelOk ? `Local model: ${model.model}` : "Deterministic fallback"}
      </Badge>
      <Badge variant="neutral" size="sm" icon={<Cpu className="w-3 h-3" />}>
        {model.provider}
      </Badge>
      <Badge variant="neutral" size="sm" icon={<Database className="w-3 h-3" />}>
        {knowledge.documents} docs · {knowledge.chunks} chunks
      </Badge>
      <Badge variant="neutral" size="sm" icon={<Wrench className="w-3 h-3" />}>
        {health.tools} tools
      </Badge>
      <Badge variant="curriculum" size="sm">
        embeddings: {embedding.backend}
      </Badge>
      {model.detail ? <span className="text-[11px] text-slate-500">{model.detail}</span> : null}
    </div>
  );
}
