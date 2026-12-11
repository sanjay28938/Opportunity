export type AgentId =
  | "auto"
  | "learning"
  | "website"
  | "developer"
  | "academic"
  | "security"
  | "data"
  | "administration"
  | "automation";

export type AgentMode = "explain" | "execute";

export interface KnowledgeCitation {
  doc_key: string;
  title: string;
  source_path: string;
  category: string;
  excerpt: string;
  verified_fact: boolean;
  score: number;
}

export interface AgentPlanStep {
  step_index: number;
  title: string;
  agent: string;
  tool_name?: string | null;
  status: "pending" | "running" | "completed" | "failed" | "skipped" | "awaiting_approval";
  summary: string;
  latency_ms: number;
}

export interface PendingApprovalItem {
  id: string;
  tool_name: string;
  agent_name: string;
  impact_summary: string;
  arguments: Record<string, unknown>;
  idempotency_key: string;
  status: string;
  expires_at: string;
}

export interface ToolExecutionSummary {
  id?: number | null;
  tool_name: string;
  agent_name: string;
  read_or_write: string;
  status: string;
  duration_ms: number;
  summary: Record<string, unknown>;
  error_message?: string | null;
  created_at?: string | null;
}

export interface AgentChatResponse {
  conversation_id: string;
  message_id: number;
  agent_used: string;
  intent: string;
  mode: string;
  runtime_mode: "local_llm" | "deterministic_fallback" | string;
  reply: string;
  clarification_needed: boolean;
  suggested_routes: Array<{ route: string; label: string }>;
  plan_steps: AgentPlanStep[];
  tool_executions: ToolExecutionSummary[];
  pending_approval: PendingApprovalItem | null;
  citations: KnowledgeCitation[];
  safety_notices: string[];
}

export interface AgentMessageItem {
  id: number;
  sender: "user" | "assistant" | "system" | string;
  agent_used?: string | null;
  intent?: string | null;
  mode: string;
  content: string;
  sources: KnowledgeCitation[];
  plan_steps: AgentPlanStep[];
  metadata: Record<string, unknown>;
  created_at: string;
}

export interface AgentConversationSummary {
  id: string;
  title: string;
  active_agent: string;
  role_snapshot: string;
  created_at: string;
  updated_at: string;
  message_count: number;
}

export interface AgentConversationDetail {
  conversation: AgentConversationSummary;
  messages: AgentMessageItem[];
  has_more: boolean;
  pending_approvals: PendingApprovalItem[];
}

export interface ApprovalDecisionResponse {
  approval_id: string;
  status: string;
  tool_name: string;
  execution_result: Record<string, unknown>;
  message: string;
}

export interface AgentCatalogItem {
  id: string;
  name: string;
  description: string;
  available_tools: Array<{
    name: string;
    description: string;
    read_or_write: string;
    requires_confirmation: boolean;
    timeout_seconds: number;
    rate_limit: string;
  }>;
}

export interface AgentHealthResponse {
  status: string;
  enabled: boolean;
  provider: string;
  base_url: string;
  reachable: boolean;
  active_model: string;
  fallback_model: string;
  embedding_model: string;
  models_installed: string[];
  embedding_available: boolean;
  degraded_mode: boolean;
  circuit_open: boolean;
  latency_ms: number | null;
  reason: string;
  indexed_chunks: number;
}
