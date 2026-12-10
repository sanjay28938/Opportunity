export type AssistantAgentId =
  | "learning"
  | "website"
  | "developer"
  | "academic"
  | "security"
  | "data"
  | "administration"
  | "automation";

export interface AssistantModelStatus {
  provider: string;
  model: string;
  model_available: boolean;
  fallback_active: boolean;
  detail?: string | null;
  base_url?: string;
  loopback?: boolean;
  latency_ms?: number;
}

export interface AssistantEmbeddingStatus {
  model: string;
  backend: string;
  model_available: boolean;
}

export interface AssistantHealth {
  enabled: boolean;
  role: string;
  model: AssistantModelStatus;
  embedding: AssistantEmbeddingStatus;
  knowledge: {
    documents: number;
    chunks: number;
    by_visibility: Record<string, number>;
  };
  tools: number;
}

export interface AssistantAgent {
  id: AssistantAgentId;
  name: string;
  description: string;
  roles: string[];
  tools: string[];
}

export interface AssistantSource {
  title: string;
  source_path: string;
  version: string;
  score?: number;
}

export interface AssistantApproval {
  id: number;
  tool: string;
  args: Record<string, unknown>;
  status: "pending" | "approved" | "rejected" | "expired" | "failed";
  result?: Record<string, unknown>;
  error?: string | null;
  expires_at?: string | null;
  created_at?: string | null;
}

export interface AssistantToolCall {
  name: string;
  summary: string;
  data?: unknown;
}

export interface AssistantMessageMetadata {
  agent?: string;
  agent_name?: string;
  status?: string;
  sources?: AssistantSource[];
  tool_calls?: AssistantToolCall[];
  approvals?: AssistantApproval[];
  model?: AssistantModelStatus;
  warnings?: string[];
  refused?: boolean;
}

export interface AssistantMessage {
  id: number;
  role: "user" | "assistant" | "system";
  content: string;
  metadata: AssistantMessageMetadata;
  created_at?: string | null;
}

export interface AssistantConversation {
  id: number;
  title: string;
  mode: "explain" | "execute";
  agent_id?: string | null;
  created_at?: string | null;
  updated_at?: string | null;
}

export interface AssistantConversationDetail {
  conversation: AssistantConversation;
  messages: AssistantMessage[];
  runs: Array<{
    id: number;
    agent_id: string;
    mode: string;
    status: string;
    created_at?: string | null;
  }>;
}

export interface AssistantTurnResult {
  run_id: number;
  conversation_id: number;
  status: "completed" | "partial" | "needs_approval" | "refused";
  answer: string;
  agent: AssistantAgent | null;
  sources: AssistantSource[];
  tool_calls: AssistantToolCall[];
  approvals: AssistantApproval[];
  model: AssistantModelStatus;
  warnings: string[];
  message_id: number;
}

export interface AssistantApprovalListResponse {
  approvals: AssistantApproval[];
}

export interface AssistantConversationListResponse {
  conversations: AssistantConversation[];
}

export interface AssistantAgentsResponse {
  agents: AssistantAgent[];
}
