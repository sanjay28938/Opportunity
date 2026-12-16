"use client";

import { useEffect, useState, useRef } from "react";
import { useRouter } from "next/navigation";
import AdminNav from "@/components/AdminNav";
import MarkdownRenderer from "@/components/MarkdownRenderer";
import { getUser } from "@/lib/auth";
import { syllabusAdminApi, DomainSyllabusSummary } from "@/lib/api";
import {
  BlueprintPreviewResult,
  BatchGenerationEstimate,
  BatchJobStatus,
  ConceptQualityCheckResult,
  PublishBlockingError,
  PublishValidationResult,
  PublishResult,
  ConceptInlineUpdatePayload,
} from "@/types";
import {
  Rocket,
  Zap,
  Download,
  Copy,
  Plus,
  RefreshCw,
  Edit2,
  Trash2,
  CheckCircle2,
  AlertCircle,
  X,
  ChevronUp,
  ChevronDown,
  ChevronRight,
  ChevronLeft,
  Layers,
  Search,
  FileText,
  Code,
  Sparkles,
  Clock,
  ArrowRight,
  ShieldCheck,
  Check,
  RotateCcw,
  Info,
  FolderOpen,
  HelpCircle,
  Pause,
  Play,
  Square,
  AlertTriangle,
  Eye,
  Upload,
  Minus,
  XCircle,
} from "lucide-react";
import { Button } from "@/components/ui/Button";
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { Input } from "@/components/ui/Input";
import { AlertBanner } from "@/components/ui/AlertBanner";
import { ConfirmModal } from "@/components/ui/ConfirmModal";
import { CodeContainer } from "@/components/ui/CodeContainer";

interface ConceptData {
  id: string;
  title: string;
  order_index: number;
  estimated_minutes: number;
  difficulty: string;
  is_core: boolean;
  content_blocks: any[];
  tier?: string;
  visual_needed?: boolean;
  status?: string;
  reviewer_note?: string | null;
  shared_from_concept_id?: string | null;
  shared_from_title?: string | null;
}

interface TaskData {
  id: number;
  task_key: string;
  task_type?: string;
  title: string;
  statement: string;
  starter_code?: string;
  expected_output?: string;
  verification_criteria?: string;
}

interface DayData {
  id: number;
  day_number: number;
  title: string;
  goal: string;
  estimated_minutes: number;
  status: string;
  day_type?: string;
  concepts: ConceptData[];
  tasks: TaskData[];
}

interface WeekData {
  id: number;
  week_number: number;
  title: string;
  goal: string;
  status: string;
  days: DayData[];
}

export interface DynamicTopicBlock {
  id: string;
  type: "notes" | "subpoints" | "code" | "diagram" | "problem" | "failures" | "takeaways" | "godeeper";
  title?: string;
  notesText?: string;
  subpointsText?: string;
  codeSnippet?: string;
  codeOutput?: string;
  diagramText?: string;
  diagramCaption?: string;
  problemCase?: string;
  problemCode?: string;
  failuresText?: string;
  takeawaysText?: string;
  goDeeperInternals?: string;
  goDeeperTradeoffs?: string;
}

function createEmptyBlock(type: DynamicTopicBlock["type"]): DynamicTopicBlock {
  const id = `blk_${Date.now()}_${Math.random().toString(36).substring(2, 7)}`;
  switch (type) {
    case "notes":
      return { id, type: "notes", notesText: "" };
    case "subpoints":
      return { id, type: "subpoints", subpointsText: "" };
    case "code":
      return { id, type: "code", codeSnippet: "", codeOutput: "" };
    case "diagram":
      return { id, type: "diagram", diagramText: "", diagramCaption: "" };
    case "problem":
      return { id, type: "problem", problemCase: "", problemCode: "" };
    case "failures":
      return { id, type: "failures", failuresText: "" };
    case "takeaways":
      return { id, type: "takeaways", takeawaysText: "" };
    case "godeeper":
      return { id, type: "godeeper", goDeeperInternals: "", goDeeperTradeoffs: "" };
  }
}

function serializeDynamicBlocks(blocks: DynamicTopicBlock[]): any[] {
  return blocks.map((b) => {
    switch (b.type) {
      case "notes":
        return {
          type: "theory_deep_dive",
          title: b.title || undefined,
          paragraphs: (b.notesText || "").split("\n\n").map((s) => s.trim()).filter(Boolean),
        };
      case "subpoints":
        return {
          type: "points",
          title: b.title || undefined,
          items: (b.subpointsText || "").split("\n").map((s) => s.trim()).filter(Boolean),
        };
      case "code":
        return {
          type: "example",
          title: b.title || "Code Example",
          code: b.codeSnippet || "",
          output: b.codeOutput || "",
          needs_execution_check: true,
        };
      case "diagram":
        return {
          type: "visual",
          caption: b.diagramCaption || "Architecture Diagram",
          diagram: b.diagramText || "",
        };
      case "problem":
        return {
          type: "worked_problem",
          title: b.title || "Production Case Study",
          case_study: b.problemCase || "",
          solution_code: b.problemCode || "",
          needs_execution_check: true,
        };
      case "failures":
        return {
          type: "common_mistakes",
          title: b.title || "Common Mistakes & Defensive Coding",
          items: (b.failuresText || "").split("\n").map((s) => s.trim()).filter(Boolean),
        };
      case "takeaways":
        return {
          type: "takeaway",
          title: b.title || "Architectural Takeaways",
          items: (b.takeawaysText || "").split("\n").map((s) => s.trim()).filter(Boolean),
        };
      case "godeeper":
        return {
          type: "go_deeper",
          title: b.title || "Go Deeper: Internals & Tradeoffs",
          under_the_hood: (b.goDeeperInternals || "").split("\n").map((s) => s.trim()).filter(Boolean),
          complexity_and_tradeoffs: (b.goDeeperTradeoffs || "").split("\n").map((s) => s.trim()).filter(Boolean),
        };
      default:
        return b;
    }
  });
}

function formatBlockItemText(item: any): string {
  if (item === null || item === undefined) return "";
  if (typeof item === "string") return item;
  if (typeof item === "number" || typeof item === "boolean") return String(item);
  if (typeof item === "object") {
    if (item.title && item.text) return `${item.title}: ${item.text}`;
    if (item.text) return String(item.text);
    if (item.point) return String(item.point);
    if (item.caption) return String(item.caption);
    if (item.content) return String(item.content);
    if (item.term && item.definition) return `${item.term}: ${item.definition}`;
    const vals = Object.values(item).filter((v) => v !== null && v !== undefined && String(v).trim() !== "");
    return vals.map((v) => (typeof v === "string" ? v : String(v))).join(" — ");
  }
  return String(item);
}

function formatFailureModeText(item: any): string {
  if (item === null || item === undefined) return "";
  if (typeof item === "string") return item;
  if (typeof item === "object") {
    if (item.misconception || item.truth || item.correction) {
      const parts: string[] = [];
      if (item.misconception) parts.push(`Misconception: ${item.misconception}`);
      if (item.truth) parts.push(`Reality: ${item.truth}`);
      if (item.correction) parts.push(`Fix: ${item.correction}`);
      return parts.join(" | ");
    }
    if (item.mistake) {
      const parts = [String(item.mistake)];
      if (item.why) parts.push(`Why: ${item.why}`);
      if (item.correction || item.fix) parts.push(`Fix: ${item.correction || item.fix}`);
      return parts.join(" — ");
    }
  }
  return formatBlockItemText(item);
}

function deserializeDynamicBlocks(rawBlocks: any[], fallbackTitle: string): DynamicTopicBlock[] {
  if (!rawBlocks || rawBlocks.length === 0) {
    return [
      {
        id: `blk_${Date.now()}_1`,
        type: "notes",
        notesText: `Overview and foundation for ${fallbackTitle}.`,
      },
      {
        id: `blk_${Date.now()}_2`,
        type: "subpoints",
        subpointsText: `Core principle 1\nCore principle 2`,
      },
    ];
  }

  const result: DynamicTopicBlock[] = [];
  rawBlocks.forEach((b: any, idx: number) => {
    const id = `blk_${Date.now()}_${idx}_${Math.random().toString(36).substring(2, 6)}`;
    if (b.type === "theory_deep_dive") {
      const paras = (b.paragraphs || []).map(formatBlockItemText).filter(Boolean);
      if (b.analogy) {
        paras.push(`Mental Model: ${formatBlockItemText(b.analogy)}`);
      }
      const paraText = paras.join("\n\n");
      const mechList = (b.mechanics || b.key_principles || []).map(formatBlockItemText).filter(Boolean);
      const mechText = mechList.join("\n");
      result.push({
        id,
        type: "notes",
        title: b.title || "",
        notesText: paraText || (b.rule_of_thumb ? `Rule: ${b.rule_of_thumb}` : ""),
      });
      if (mechText.trim()) {
        result.push({
          id: `${id}_mech`,
          type: "subpoints",
          title: b.key_principles && !b.mechanics ? "Key Execution Principles" : "Mechanics",
          subpointsText: mechText,
        });
      }
    } else if (b.type === "points") {
      result.push({
        id,
        type: "subpoints",
        title: b.title || "",
        subpointsText: (b.items || []).map(formatBlockItemText).filter(Boolean).join("\n"),
      });
    } else if (b.type === "example") {
      result.push({
        id,
        type: "code",
        title: b.title || "",
        codeSnippet: b.code || "",
        codeOutput: b.output || b.expected_output || "",
      });
    } else if (b.type === "visual") {
      result.push({
        id,
        type: "diagram",
        title: b.title || "",
        diagramCaption: b.caption || "",
        diagramText: b.diagram || (b.steps || []).map(formatBlockItemText).filter(Boolean).join("\n"),
      });
    } else if (b.type === "worked_problem") {
      result.push({
        id,
        type: "problem",
        title: b.title || "",
        problemCase: b.case_study || b.scenario || b.statement || "",
        problemCode: b.solution_code || b.code || "",
      });
    } else if (b.type === "common_mistakes") {
      const items = (b.items || b.mistakes || []).map(formatFailureModeText).filter(Boolean);
      result.push({
        id,
        type: "failures",
        title: b.title || "",
        failuresText: items.join("\n"),
      });
    } else if (b.type === "takeaway" || b.type === "summary") {
      const items = (b.items || (b.content ? [b.content] : [])).map(formatBlockItemText).filter(Boolean);
      result.push({
        id,
        type: "takeaways",
        title: b.title || (b.type === "summary" ? "Lesson Summary" : ""),
        takeawaysText: items.join("\n"),
      });
    } else if (b.type === "go_deeper") {
      result.push({
        id,
        type: "godeeper",
        title: b.title || "",
        goDeeperInternals: (b.under_the_hood || []).map(formatBlockItemText).filter(Boolean).join("\n"),
        goDeeperTradeoffs: (b.complexity_and_tradeoffs || []).map(formatBlockItemText).filter(Boolean).join("\n"),
      });
    }
  });

  return result.length > 0
    ? result
    : [
        {
          id: `blk_${Date.now()}_empty`,
          type: "notes",
          notesText: `Overview for ${fallbackTitle}`,
        },
      ];
}

function renderBlockCard(
  block: DynamicTopicBlock,
  index: number,
  blockList: DynamicTopicBlock[],
  setBlockList: React.Dispatch<React.SetStateAction<DynamicTopicBlock[]>>
) {
  const countForType = blockList.slice(0, index + 1).filter((b) => b.type === block.type).length;

  const moveUp = () => {
    if (index === 0) return;
    setBlockList((prev) => {
      const next = [...prev];
      const temp = next[index];
      next[index] = next[index - 1];
      next[index - 1] = temp;
      return next;
    });
  };

  const moveDown = () => {
    if (index === blockList.length - 1) return;
    setBlockList((prev) => {
      const next = [...prev];
      const temp = next[index];
      next[index] = next[index + 1];
      next[index + 1] = temp;
      return next;
    });
  };

  const removeBlock = () => {
    setBlockList((prev) => prev.filter((b) => b.id !== block.id));
  };

  const updateField = (field: keyof DynamicTopicBlock, value: any) => {
    setBlockList((prev) => prev.map((b) => (b.id === block.id ? { ...b, [field]: value } : b)));
  };

  let accentBorder = "border-l-4 border-l-blue-600";
  let labelText = "Notes / Overview";
  let labelBadge = "bg-blue-50 text-blue-700 border border-blue-200";
  if (block.type === "subpoints") {
    accentBorder = "border-l-4 border-l-indigo-600";
    labelText = "Core Sub-Points & Mechanics";
    labelBadge = "bg-indigo-50 text-indigo-700 border border-indigo-200";
  } else if (block.type === "code") {
    accentBorder = "border-l-4 border-l-emerald-600";
    labelText = "Code Example & Output";
    labelBadge = "bg-emerald-50 text-emerald-700 border border-emerald-200";
  } else if (block.type === "diagram") {
    accentBorder = "border-l-4 border-l-cyan-600";
    labelText = "Architecture Diagram";
    labelBadge = "bg-cyan-50 text-cyan-700 border border-cyan-200";
  } else if (block.type === "problem") {
    accentBorder = "border-l-4 border-l-amber-600";
    labelText = "Worked Problem / Case Study";
    labelBadge = "bg-amber-50 text-amber-700 border border-amber-200";
  } else if (block.type === "failures") {
    accentBorder = "border-l-4 border-l-rose-600";
    labelText = "Failures & Pitfalls";
    labelBadge = "bg-rose-50 text-rose-700 border border-rose-200";
  } else if (block.type === "takeaways") {
    accentBorder = "border-l-4 border-l-purple-600";
    labelText = "Key Architectural Takeaways";
    labelBadge = "bg-purple-50 text-purple-700 border border-purple-200";
  } else if (block.type === "godeeper") {
    accentBorder = "border-l-4 border-l-violet-600";
    labelText = "Go Deeper: Internals & Tradeoffs";
    labelBadge = "bg-violet-50 text-violet-700 border border-violet-200";
  }

  return (
    <div key={block.id} className={`p-4 bg-white border border-slate-200/90 rounded-2xl shadow-xs space-y-3 ${accentBorder}`}>
      <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 pb-2.5">
        <div className="flex items-center gap-2">
          <span className={`font-bold text-[11px] uppercase tracking-wider px-2 py-0.5 rounded-md ${labelBadge}`}>
            {labelText} #{countForType}
          </span>
          <input
            type="text"
            placeholder="Optional sub-heading..."
            value={block.title || ""}
            onChange={(e) => updateField("title", e.target.value)}
            className="bg-slate-50 border border-slate-200 text-slate-800 rounded-lg px-2 py-0.5 text-xs w-48 focus:border-indigo-500 focus:bg-white font-sans outline-none"
          />
        </div>
        <div className="flex items-center gap-1.5 text-xs">
          <button
            type="button"
            disabled={index === 0}
            onClick={moveUp}
            className="inline-flex items-center gap-1 px-2 py-0.5 bg-slate-50 hover:bg-slate-100 disabled:opacity-30 rounded-lg text-slate-600 text-xs border border-slate-200 transition"
            title="Move block up"
          >
            <ChevronUp className="w-3.5 h-3.5" />
            <span>Up</span>
          </button>
          <button
            type="button"
            disabled={index === blockList.length - 1}
            onClick={moveDown}
            className="inline-flex items-center gap-1 px-2 py-0.5 bg-slate-50 hover:bg-slate-100 disabled:opacity-30 rounded-lg text-slate-600 text-xs border border-slate-200 transition"
            title="Move block down"
          >
            <ChevronDown className="w-3.5 h-3.5" />
            <span>Down</span>
          </button>
          <button
            type="button"
            onClick={removeBlock}
            className="inline-flex items-center gap-1 px-2.5 py-0.5 bg-rose-50 hover:bg-rose-100 text-rose-700 rounded-lg text-xs font-semibold border border-rose-200 transition"
            title="Delete this block"
          >
            <Trash2 className="w-3 h-3" />
            <span>Remove</span>
          </button>
        </div>
      </div>

      {block.type === "notes" && (
        <div className="space-y-1">
          <label className="text-[10px] font-bold uppercase text-slate-500 tracking-wider block">
            Explanation Paragraphs (Double line-break for new paragraph)
          </label>
          <textarea
            rows={4}
            placeholder="Explain the concept in clear prose..."
            value={block.notesText || ""}
            onChange={(e) => updateField("notesText", e.target.value)}
            className="w-full bg-slate-50 border border-slate-200 text-slate-800 rounded-xl p-3 focus:outline-none focus:bg-white focus:border-blue-500 text-xs leading-relaxed"
          />
        </div>
      )}

      {block.type === "subpoints" && (
        <div className="space-y-1">
          <label className="text-[10px] font-bold uppercase text-slate-500 tracking-wider block">
            Core Sub-Points &amp; Mechanics (One item per line)
          </label>
          <textarea
            rows={3}
            placeholder="Key point 1&#10;Key point 2&#10;Key point 3..."
            value={block.subpointsText || ""}
            onChange={(e) => updateField("subpointsText", e.target.value)}
            className="w-full bg-slate-50 border border-slate-200 text-slate-800 rounded-xl p-3 focus:outline-none focus:bg-white focus:border-indigo-500 font-mono text-xs"
          />
        </div>
      )}

      {block.type === "code" && (
        <div className="space-y-2">
          <label className="text-[10px] font-bold uppercase text-slate-500 tracking-wider block">
            Code Snippet &amp; Expected Output
          </label>
          <textarea
            rows={5}
            placeholder="// Production code snippet..."
            value={block.codeSnippet || ""}
            onChange={(e) => updateField("codeSnippet", e.target.value)}
            className="w-full bg-white border border-slate-300 text-slate-900 rounded-xl p-2.5 font-mono text-xs leading-relaxed focus:border-emerald-500 outline-none"
          />
          <input
            type="text"
            placeholder="Expected console output..."
            value={block.codeOutput || ""}
            onChange={(e) => updateField("codeOutput", e.target.value)}
            className="w-full bg-slate-50 border border-slate-200 text-slate-800 rounded-xl p-2 font-mono text-xs focus:bg-white focus:border-emerald-500 outline-none"
          />
        </div>
      )}

      {block.type === "diagram" && (
        <div className="space-y-2">
          <label className="text-[10px] font-bold uppercase text-slate-500 tracking-wider block">
            Architecture Flowchart / Diagram (Mermaid or ASCII flow)
          </label>
          <input
            type="text"
            placeholder="Diagram caption (e.g. Asynchronous Event Loop Progression)..."
            value={block.diagramCaption || ""}
            onChange={(e) => updateField("diagramCaption", e.target.value)}
            className="w-full bg-slate-50 border border-slate-200 text-slate-800 rounded-xl p-2 text-xs focus:bg-white focus:border-cyan-500 outline-none"
          />
          <textarea
            rows={4}
            placeholder="graph TD&#10;  A[Client] --> B[API Gateway]&#10;  B --> C[Microservice]"
            value={block.diagramText || ""}
            onChange={(e) => updateField("diagramText", e.target.value)}
            className="w-full bg-slate-50 border border-slate-200 text-slate-800 rounded-xl p-3 focus:outline-none focus:bg-white focus:border-cyan-500 font-mono text-xs"
          />
        </div>
      )}

      {block.type === "problem" && (
        <div className="space-y-2">
          <label className="text-[10px] font-bold uppercase text-slate-500 tracking-wider block">
            Production Scenario &amp; Resolution Code
          </label>
          <textarea
            rows={3}
            placeholder="Production scenario / case study description..."
            value={block.problemCase || ""}
            onChange={(e) => updateField("problemCase", e.target.value)}
            className="w-full bg-slate-50 border border-slate-200 text-slate-800 rounded-xl p-2.5 text-xs focus:bg-white focus:border-amber-500 outline-none"
          />
          <textarea
            rows={4}
            placeholder="// Production resolution code..."
            value={block.problemCode || ""}
            onChange={(e) => updateField("problemCode", e.target.value)}
            className="w-full bg-white border border-slate-300 text-slate-900 rounded-xl p-2.5 font-mono text-xs focus:border-amber-500 outline-none"
          />
        </div>
      )}

      {block.type === "failures" && (
        <div className="space-y-1">
          <label className="text-[10px] font-bold uppercase text-slate-500 tracking-wider block">
            Common Mistakes &amp; Defensive Habits (One per line)
          </label>
          <textarea
            rows={3}
            placeholder="Assuming inputs are always valid&#10;Ignoring network timeouts under load..."
            value={block.failuresText || ""}
            onChange={(e) => updateField("failuresText", e.target.value)}
            className="w-full bg-slate-50 border border-slate-200 text-slate-800 rounded-xl p-3 focus:outline-none focus:bg-white focus:border-rose-500 text-xs"
          />
        </div>
      )}

      {block.type === "takeaways" && (
        <div className="space-y-1">
          <label className="text-[10px] font-bold uppercase text-slate-500 tracking-wider block">
            Key Architectural Takeaways (One per line)
          </label>
          <textarea
            rows={3}
            placeholder="Rule of thumb 1&#10;Rule of thumb 2..."
            value={block.takeawaysText || ""}
            onChange={(e) => updateField("takeawaysText", e.target.value)}
            className="w-full bg-slate-50 border border-slate-200 text-slate-800 rounded-xl p-3 focus:outline-none focus:bg-white focus:border-purple-500 text-xs"
          />
        </div>
      )}

      {block.type === "godeeper" && (
        <div className="space-y-2">
          <label className="text-[10px] font-bold uppercase text-slate-500 tracking-wider block">
            Runtime Internals &amp; Scaling Tradeoffs
          </label>
          <textarea
            rows={3}
            placeholder="Under the hood execution model &amp; runtime memory layout..."
            value={block.goDeeperInternals || ""}
            onChange={(e) => updateField("goDeeperInternals", e.target.value)}
            className="w-full bg-slate-50 border border-slate-200 text-slate-800 rounded-xl p-2.5 text-xs focus:bg-white focus:border-violet-500 outline-none"
          />
          <textarea
            rows={3}
            placeholder="Complexity &amp; scaling tradeoffs..."
            value={block.goDeeperTradeoffs || ""}
            onChange={(e) => updateField("goDeeperTradeoffs", e.target.value)}
            className="w-full bg-slate-50 border border-slate-200 text-slate-800 rounded-xl p-2.5 text-xs focus:bg-white focus:border-violet-500 outline-none"
          />
        </div>
      )}
    </div>
  );
}

export default function HeadAdminSyllabusPage() {
  const router = useRouter();
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const [domains, setDomains] = useState<DomainSyllabusSummary[]>([]);
  const [selectedDomainId, setSelectedDomainId] = useState<number>(3); // Default to Full Stack Web Developer
  const [weeksTree, setWeeksTree] = useState<WeekData[]>([]);
  const [treeLoading, setTreeLoading] = useState(false);

  // Filter state
  const [selectedWeekFilter, setSelectedWeekFilter] = useState<number | "all">("all");
  const [searchQuery, setSearchQuery] = useState("");
  const [expandedWeeks, setExpandedWeeks] = useState<Record<number, boolean>>({ 1: true });

  // Modal / Drawer Editor State
  const [editingEntity, setEditingEntity] = useState<{
    type: "week" | "day" | "concept" | "task";
    data: any;
  } | null>(null);

  const [editFormData, setEditFormData] = useState<any>({});
  const [saving, setSaving] = useState(false);
  const [toast, setToast] = useState<{ message: string; type: "success" | "error" | "info" } | null>(null);
  const toastTimerRef = useRef<NodeJS.Timeout | null>(null);

  // Inline Validation & Error States for Modals
  const [createDomainError, setCreateDomainError] = useState<string | null>(null);
  const [editDomainError, setEditDomainError] = useState<string | null>(null);
  const [deleteDomainError, setDeleteDomainError] = useState<string | null>(null);
  const [addWeekError, setAddWeekError] = useState<string | null>(null);
  const [addDayError, setAddDayError] = useState<string | null>(null);
  const [addConceptError, setAddConceptError] = useState<string | null>(null);
  const [addTaskError, setAddTaskError] = useState<string | null>(null);
  const [cloneDomainError, setCloneDomainError] = useState<string | null>(null);
  const [linkConceptError, setLinkConceptError] = useState<string | null>(null);
  const [rejectError, setRejectError] = useState<string | null>(null);
  const [editEntityError, setEditEntityError] = useState<string | null>(null);
  const [isCancelBatchConfirmOpen, setIsCancelBatchConfirmOpen] = useState(false);

  // Domain Management Modals
  const [isCreateDomainOpen, setIsCreateDomainOpen] = useState(false);
  const [createDomainData, setCreateDomainData] = useState({ name: "", description: "", skills: "" });

  const [isEditDomainOpen, setIsEditDomainOpen] = useState(false);
  const [editDomainData, setEditDomainData] = useState({ name: "", description: "" });

  const [isDeleteDomainOpen, setIsDeleteDomainOpen] = useState(false);
  const [deleteDomainConfirmText, setDeleteDomainConfirmText] = useState("");

  // Roadmap Structure Creation Modals
  const [isAddWeekOpen, setIsAddWeekOpen] = useState(false);
  const [addWeekData, setAddWeekData] = useState({ week_number: 1, title: "", goal: "", status: "published" });

  const [isAddDayOpen, setIsAddDayOpen] = useState(false);
  const [targetWeekForNewDay, setTargetWeekForNewDay] = useState<number | null>(null);
  const [addDayData, setAddDayData] = useState({ day_number: 1, title: "", goal: "", estimated_minutes: 150 });

  const [isAddConceptOpen, setIsAddConceptOpen] = useState(false);
  const [targetDayForNewConcept, setTargetDayForNewConcept] = useState<number | null>(null);
  const [addConceptData, setAddConceptData] = useState({ title: "", estimated_minutes: 10, difficulty: "basic", is_core: true });
  const [addConceptMode, setAddConceptMode] = useState<"modular" | "ai">("modular");
  const [addConceptBlocksList, setAddConceptBlocksList] = useState<DynamicTopicBlock[]>([
    { id: "init_1", type: "notes", notesText: "" },
    { id: "init_2", type: "subpoints", subpointsText: "" },
  ]);

  const [isAddTaskOpen, setIsAddTaskOpen] = useState(false);
  const [targetDayForNewTask, setTargetDayForNewTask] = useState<number | null>(null);
  const [addTaskData, setAddTaskData] = useState({
    title: "",
    statement: "",
    task_format: "code" as "code" | "notepad",
    starter_code: "",
    expected_output: "",
    verification_criteria: "",
  });

  // Generic Deletion Confirmation Modal
  const [confirmDeleteTarget, setConfirmDeleteTarget] = useState<{
    type: "week" | "day" | "concept" | "task";
    id: number | string;
    parentId?: number;
    title: string;
  } | null>(null);

  // Domain Builder Phase 1: Blueprint Import Modal State
  const [isImportBlueprintOpen, setIsImportBlueprintOpen] = useState(false);
  const [blueprintMode, setBlueprintMode] = useState<"paste" | "upload">("paste");
  const [blueprintCsvText, setBlueprintCsvText] = useState("");
  const [blueprintFile, setBlueprintFile] = useState<File | null>(null);
  const [blueprintPreview, setBlueprintPreview] = useState<BlueprintPreviewResult | null>(null);
  const [validatingBlueprint, setValidatingBlueprint] = useState(false);
  const [importingBlueprint, setImportingBlueprint] = useState(false);
  const [blueprintError, setBlueprintError] = useState<string | null>(null);

  // Domain Builder Phase 1: Clone Domain Modal State
  const [isCloneDomainOpen, setIsCloneDomainOpen] = useState(false);
  const [cloneSourceDomainId, setCloneSourceDomainId] = useState<number>(3);
  const [cloneDomainData, setCloneDomainData] = useState({ name: "", description: "", skills: "" });
  const [cloningDomain, setCloningDomain] = useState(false);

  // Domain Builder Phase 1: Link Shared Concept Modal State
  const [linkingConcept, setLinkingConcept] = useState<ConceptData | null>(null);
  const [linkSourceDomainId, setLinkSourceDomainId] = useState<number | null>(null);
  const [availableSourceConcepts, setAvailableSourceConcepts] = useState<Array<{ id: string; title: string; week_number?: number; day_number?: number }>>([]);
  const [selectedSourceConceptId, setSelectedSourceConceptId] = useState<string>("");
  const [conceptSearchFilter, setConceptSearchFilter] = useState("");
  const [loadingSourceConcepts, setLoadingSourceConcepts] = useState(false);
  const [savingConceptLink, setSavingConceptLink] = useState(false);

  // Domain Builder Phase 2: Batch Generation State
  const [isEstimateModalOpen, setIsEstimateModalOpen] = useState(false);
  const [estimateScope, setEstimateScope] = useState<"domain" | "week" | "concept">("domain");
  const [estimateWeekId, setEstimateWeekId] = useState<number | null>(null);
  const [estimateConceptIds, setEstimateConceptIds] = useState<string[]>([]);
  const [estimateData, setEstimateData] = useState<BatchGenerationEstimate | null>(null);
  const [loadingEstimate, setLoadingEstimate] = useState(false);
  const [confirmedMultiWeek, setConfirmedMultiWeek] = useState(false);
  const [startingBatch, setStartingBatch] = useState(false);
  const [estimateError, setEstimateError] = useState<string | null>(null);

  // Active Batch Job & Drawer State
  const [activeJob, setActiveJob] = useState<BatchJobStatus | null>(null);
  const [jobActionLoading, setJobActionLoading] = useState(false);

  // Quality Checks Modal State
  const [isChecksModalOpen, setIsChecksModalOpen] = useState(false);
  const [checksConcept, setChecksConcept] = useState<ConceptData | null>(null);
  const [checksResult, setChecksResult] = useState<ConceptQualityCheckResult | null>(null);
  const [loadingChecks, setLoadingChecks] = useState(false);
  const [regeneratingSingle, setRegeneratingSingle] = useState(false);

  // Phase 3: Review Queue Status Filter
  const [selectedStatusFilter, setSelectedStatusFilter] = useState<"all" | "needs_content" | "drafted" | "reviewed" | "published">("all");

  // Phase 3: Concept Review & Inline Edit Drawer
  const [reviewConcept, setReviewConcept] = useState<ConceptData | null>(null);
  const [reviewQualityReport, setReviewQualityReport] = useState<ConceptQualityCheckResult | null>(null);
  const [loadingReviewQuality, setLoadingReviewQuality] = useState(false);
  const [expandedGoDeeper, setExpandedGoDeeper] = useState(false);
  const [isInlineEditing, setIsInlineEditing] = useState(false);
  const [inlineFormMeta, setInlineFormMeta] = useState({
    title: "",
    estimated_minutes: 10,
    tier: "standard",
  });
  const [inlineBlocks, setInlineBlocks] = useState<DynamicTopicBlock[]>([]);
  const [savingInlineEdit, setSavingInlineEdit] = useState(false);
  const [approvingConcept, setApprovingConcept] = useState(false);
  const [reviewApproveNote, setReviewApproveNote] = useState("");

  // Phase 3: Rejection with Note Modal
  const [isRejectModalOpen, setIsRejectModalOpen] = useState(false);
  const [rejectNoteInput, setRejectNoteInput] = useState("");
  const [rejectingConcept, setRejectingConcept] = useState(false);

  // Phase 3: Publish Validation Gating Modal
  const [isPublishModalOpen, setIsPublishModalOpen] = useState(false);
  const [publishTarget, setPublishTarget] = useState<{
    type: "week" | "domain";
    id: number;
    title: string;
    weekNumber?: number;
  } | null>(null);
  const [publishValidation, setPublishValidation] = useState<PublishValidationResult | null>(null);
  const [loadingValidation, setLoadingValidation] = useState(false);
  const [publishingAction, setPublishingAction] = useState(false);
  const [domainVersionTagInput, setDomainVersionTagInput] = useState("v1.0");

  useEffect(() => {
    const user = getUser();
    if (!user) {
      router.push("/login");
      return;
    }
    if (user.role !== "head_admin") {
      router.push("/dashboard");
      return;
    }
    loadDomains();
  }, [router]);

  useEffect(() => {
    if (getUser()?.role !== "head_admin") return;
    if (selectedDomainId) {
      loadWeeksTree(selectedDomainId);
      setCloneSourceDomainId(selectedDomainId);
    }
  }, [selectedDomainId]);

  const showToast = (message: string, type: "success" | "error" | "info" = "success") => {
    if (toastTimerRef.current) {
      clearTimeout(toastTimerRef.current);
    }
    setToast({ message, type });
    toastTimerRef.current = setTimeout(() => {
      setToast(null);
      toastTimerRef.current = null;
    }, 4000);
  };

  // -------------------------------------------------------------
  // Domain Builder Phase 1 Handlers
  // -------------------------------------------------------------
  const sampleCsvTemplate = `week,week_title,day,day_title,day_type,concept_title,tier,visual_needed
1,Core Foundations,1,Environment Setup,learn,Runtime Internals and Toolchain,essential,yes
1,Core Foundations,1,Environment Setup,learn,Virtual Environments and Dependency Resolution,standard,no
1,Core Foundations,2,Syntax Deep Dive,learn,Memory Model and Primitive Types,essential,yes
1,Core Foundations,2,Syntax Deep Dive,learn,Control Flow and Branching Optimization,standard,no
1,Core Foundations,3,Production Lab,project,Hands-On Scaffolding Project,deep,yes`;

  const handlePreviewBlueprint = async () => {
    try {
      setValidatingBlueprint(true);
      setBlueprintError(null);
      let res: BlueprintPreviewResult;
      if (blueprintMode === "upload") {
        if (!blueprintFile) {
          setBlueprintError("Please select a CSV file to upload.");
          return;
        }
        res = await syllabusAdminApi.previewBlueprintFile(selectedDomainId, blueprintFile);
      } else {
        if (!blueprintCsvText.trim()) {
          setBlueprintError("Please paste CSV text or load the sample template.");
          return;
        }
        res = await syllabusAdminApi.previewBlueprintText(selectedDomainId, blueprintCsvText);
      }
      setBlueprintPreview(res);
      if (!res.valid) {
        setBlueprintError(`Validation found ${res.error_count} error(s). Review the errors below before importing.`);
      }
    } catch (err: any) {
      setBlueprintError(err.message || "Failed to parse blueprint CSV.");
    } finally {
      setValidatingBlueprint(false);
    }
  };

  const handleImportBlueprint = async () => {
    if (!blueprintPreview || blueprintPreview.rows.length === 0) {
      setBlueprintError("No valid blueprint rows to import.");
      return;
    }
    try {
      setImportingBlueprint(true);
      const res = await syllabusAdminApi.importBlueprint(selectedDomainId, {
        rows: blueprintPreview.rows,
      });
      showToast(`Blueprint imported: ${res.weeks_created} weeks, ${res.days_created} days, ${res.concepts_created} concept stubs created.`, "success");
      setIsImportBlueprintOpen(false);
      setBlueprintPreview(null);
      setBlueprintCsvText("");
      setBlueprintFile(null);
      await loadDomains();
      await loadWeeksTree(selectedDomainId);
    } catch (err: any) {
      setBlueprintError(err.message || "Failed to import blueprint.");
    } finally {
      setImportingBlueprint(false);
    }
  };

  const handleCloneDomain = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!cloneDomainData.name.trim() || !cloneDomainData.description.trim()) {
      setCloneDomainError("Please provide both a name and description for the cloned domain.");
      return;
    }
    try {
      setCloningDomain(true);
      const skillsArray = cloneDomainData.skills
        .split(",")
        .map((s) => s.trim())
        .filter(Boolean);

      const cloned = await syllabusAdminApi.cloneDomain(cloneSourceDomainId, {
        new_name: cloneDomainData.name.trim(),
        new_description: cloneDomainData.description.trim(),
        skills: skillsArray.length > 0 ? skillsArray : undefined,
      });

      setDomains((prev) => [...prev, cloned]);
      setSelectedDomainId(cloned.id);
      setIsCloneDomainOpen(false);
      setCloneDomainData({ name: "", description: "", skills: "" });
      showToast(`Domain successfully cloned as "${cloned.name}" with draft curriculum!`, "success");
      await loadWeeksTree(cloned.id);
    } catch (err: any) {
      setCloneDomainError(err.message || "Failed to clone domain.");
    } finally {
      setCloningDomain(false);
    }
  };

  const openLinkSharedModal = async (concept: ConceptData) => {
    setLinkingConcept(concept);
    setSelectedSourceConceptId(concept.shared_from_concept_id || "");
    setConceptSearchFilter("");

    const otherDomain = domains.find((d) => d.id !== selectedDomainId);
    const initialSourceDomainId = otherDomain ? otherDomain.id : domains[0]?.id;
    setLinkSourceDomainId(initialSourceDomainId);

    if (initialSourceDomainId) {
      loadSourceDomainConcepts(initialSourceDomainId);
    }
  };

  const loadSourceDomainConcepts = async (domainId: number) => {
    try {
      setLoadingSourceConcepts(true);
      const tree = await syllabusAdminApi.getWeeksTree(domainId);
      const flattened: Array<{ id: string; title: string; week_number?: number; day_number?: number }> = [];
      for (const w of tree) {
        for (const d of w.days) {
          for (const c of d.concepts) {
            flattened.push({
              id: c.id,
              title: c.title,
              week_number: w.week_number,
              day_number: d.day_number,
            });
          }
        }
      }
      setAvailableSourceConcepts(flattened);
    } catch (err: any) {
      // Error surfaced via UI state; not console-logged (M-SEC-15/P-SEC-21).
    } finally {
      setLoadingSourceConcepts(false);
    }
  };

  const handleConfirmLinkConcept = async () => {
    if (!linkingConcept || !selectedSourceConceptId) {
      setLinkConceptError("Please select a concept to link.");
      return;
    }
    try {
      setSavingConceptLink(true);
      const res = await syllabusAdminApi.linkSharedConcept(linkingConcept.id, selectedSourceConceptId);
      showToast(`Concept "${linkingConcept.title}" now shares content from "${res.shared_from_title || selectedSourceConceptId}".`, "success");
      setLinkingConcept(null);
      await loadWeeksTree(selectedDomainId);
    } catch (err: any) {
      setLinkConceptError(err.message || "Failed to link shared concept.");
    } finally {
      setSavingConceptLink(false);
    }
  };

  const handleUnlinkConcept = async () => {
    if (!linkingConcept) return;
    try {
      setSavingConceptLink(true);
      await syllabusAdminApi.unlinkSharedConcept(linkingConcept.id);
      showToast(`Removed shared link from "${linkingConcept.title}".`, "info");
      setLinkingConcept(null);
      await loadWeeksTree(selectedDomainId);
    } catch (err: any) {
      showToast(err.message || "Failed to unlink shared concept.", "error");
    } finally {
      setSavingConceptLink(false);
    }
  };

  // -------------------------------------------------------------
  // Domain Builder Phase 2: Batch Generation Handlers
  // -------------------------------------------------------------
  useEffect(() => {
    if (getUser()?.role !== "head_admin") return;
    if (!selectedDomainId) return;

    let timer: NodeJS.Timeout | null = null;
    const fetchStatus = async () => {
      try {
        const status = await syllabusAdminApi.getBatchGenerationStatus(selectedDomainId);
        if (status && status.status !== "idle") {
          setActiveJob(status);
        }
      } catch (e) {
        // ignore
      }
    };

    fetchStatus();

    if (activeJob && (activeJob.status === "running" || activeJob.status === "paused")) {
      timer = setInterval(async () => {
        try {
          const status = await syllabusAdminApi.getBatchGenerationStatus(selectedDomainId);
          setActiveJob(status);
          if (status.status === "completed") {
            await loadDomains();
            await loadWeeksTree(selectedDomainId);
            showToast("Batch generation completed successfully!", "success");
          }
        } catch (e) {
          // ignore
        }
      }, 1500);
    }

    return () => {
      if (timer) clearInterval(timer);
    };
  }, [selectedDomainId, activeJob?.status]);

  const openEstimateModal = async (
    scope: "domain" | "week" | "concept",
    weekId?: number | null,
    conceptIds?: string[]
  ) => {
    try {
      setEstimateScope(scope);
      setEstimateWeekId(weekId ?? null);
      setEstimateConceptIds(conceptIds ?? []);
      setConfirmedMultiWeek(false);
      setEstimateError(null);
      setLoadingEstimate(true);
      setIsEstimateModalOpen(true);

      const res = await syllabusAdminApi.estimateBatchGeneration(selectedDomainId, {
        scope,
        week_id: weekId,
        concept_ids: conceptIds,
      });
      setEstimateData(res);
    } catch (err: any) {
      setEstimateError(err.message || "Failed to calculate batch generation estimate.");
    } finally {
      setLoadingEstimate(false);
    }
  };

  const handleStartBatchGeneration = async () => {
    if (!estimateData) return;
    if (estimateData.requires_multi_week_confirmation && !confirmedMultiWeek) {
      setEstimateError("Please confirm the multi-week batch generation guardrail to proceed.");
      return;
    }

    try {
      setStartingBatch(true);
      const res = await syllabusAdminApi.startBatchGeneration(selectedDomainId, {
        scope: estimateScope,
        week_id: estimateWeekId,
        concept_ids: estimateConceptIds,
        confirmed_multi_week: confirmedMultiWeek,
      });
      setActiveJob(res);
      setIsEstimateModalOpen(false);
      showToast(`Batch generation started for ${res.total_items} concept(s)!`, "info");
    } catch (err: any) {
      setEstimateError(err.message || "Failed to start batch generation.");
    } finally {
      setStartingBatch(false);
    }
  };

  const handlePauseBatch = async () => {
    try {
      setJobActionLoading(true);
      const res = await syllabusAdminApi.pauseBatchGeneration(selectedDomainId);
      setActiveJob(res);
      showToast("Batch generation paused.", "info");
    } catch (err: any) {
      showToast(err.message || "Failed to pause batch job.", "error");
    } finally {
      setJobActionLoading(false);
    }
  };

  const handleResumeBatch = async () => {
    try {
      setJobActionLoading(true);
      const res = await syllabusAdminApi.resumeBatchGeneration(selectedDomainId);
      setActiveJob(res);
      showToast("Batch generation resumed.", "info");
    } catch (err: any) {
      showToast(err.message || "Failed to resume batch job.", "error");
    } finally {
      setJobActionLoading(false);
    }
  };

  const handleCancelBatch = () => {
    setIsCancelBatchConfirmOpen(true);
  };

  const handleConfirmCancelBatch = async () => {
    try {
      setJobActionLoading(true);
      const res = await syllabusAdminApi.cancelBatchGeneration(selectedDomainId);
      setActiveJob(res);
      setIsCancelBatchConfirmOpen(false);
      showToast("Batch generation cancelled.", "info");
      await loadDomains();
      await loadWeeksTree(selectedDomainId);
    } catch (err: any) {
      showToast(err.message || "Failed to cancel batch job.", "error");
    } finally {
      setJobActionLoading(false);
    }
  };

  const handleOpenQualityChecks = async (concept: ConceptData) => {
    try {
      setChecksConcept(concept);
      setChecksResult(null);
      setLoadingChecks(true);
      setIsChecksModalOpen(true);
      const res = await syllabusAdminApi.getConceptQualityChecks(concept.id);
      setChecksResult(res);
    } catch (err: any) {
      showToast(err.message || "Failed to load concept quality checks.", "error");
    } finally {
      setLoadingChecks(false);
    }
  };

  const handleRegenerateSingleConcept = async (conceptId: string) => {
    try {
      setRegeneratingSingle(true);
      const res = await syllabusAdminApi.regenerateConcept(conceptId);
      setChecksResult(res);
      await loadDomains();
      await loadWeeksTree(selectedDomainId);
      showToast(`Concept "${res.title}" successfully regenerated! Quality checks passed.`, "success");
    } catch (err: any) {
      showToast(err.message || "Failed to regenerate concept.", "error");
    } finally {
      setRegeneratingSingle(false);
    }
  };

  // -------------------------------------------------------------
  // Domain Builder Phase 3 Handlers (Review Queue & Publishing)
  // -------------------------------------------------------------

  const handleOpenReview = async (concept: ConceptData) => {
    setReviewConcept(concept);
    setReviewQualityReport(null);
    setExpandedGoDeeper(false);
    setIsInlineEditing(false);
    setReviewApproveNote("");

    // Parse all content blocks into dynamic blocks
    const parsed = deserializeDynamicBlocks(concept.content_blocks, concept.title);
    setInlineBlocks(parsed);
    setInlineFormMeta({
      title: concept.title,
      estimated_minutes: concept.estimated_minutes || 10,
      tier: concept.tier || "standard",
    });

    try {
      setLoadingReviewQuality(true);
      const qRes = await syllabusAdminApi.getConceptQualityChecks(concept.id);
      setReviewQualityReport(qRes);
    } catch {
      // Non-blocking quality checks fetch
    } finally {
      setLoadingReviewQuality(false);
    }
  };

  const handleApproveConcept = async () => {
    if (!reviewConcept) return;
    try {
      setApprovingConcept(true);
      const res = await syllabusAdminApi.approveConcept(reviewConcept.id, reviewApproveNote);
      setReviewConcept({ ...reviewConcept, status: "reviewed", reviewer_note: reviewApproveNote || reviewConcept.reviewer_note });
      await loadDomains();
      await loadWeeksTree(selectedDomainId);
      showToast(`Concept "${reviewConcept.title}" approved! Status set to Reviewed.`, "success");
    } catch (err: any) {
      showToast(err.message || "Failed to approve concept.", "error");
    } finally {
      setApprovingConcept(false);
    }
  };

  const handleOpenRejectModal = () => {
    setRejectNoteInput("");
    setRejectError(null);
    setIsRejectModalOpen(true);
  };

  const handleConfirmReject = async () => {
    if (!reviewConcept) return;
    if (!rejectNoteInput.trim()) {
      setRejectError("A feedback note explaining the required changes is strictly required.");
      return;
    }
    try {
      setRejectingConcept(true);
      await syllabusAdminApi.rejectConcept(reviewConcept.id, rejectNoteInput.trim());
      setIsRejectModalOpen(false);
      setReviewConcept(null);
      await loadDomains();
      await loadWeeksTree(selectedDomainId);
      showToast("Concept rejected back to Needs Content with feedback note.", "info");
    } catch (err: any) {
      setRejectError(err.message || "Failed to reject concept.");
    } finally {
      setRejectingConcept(false);
    }
  };

  const handleSaveInlineEdit = async () => {
    if (!reviewConcept) return;
    try {
      setSavingInlineEdit(true);

      const serialized = serializeDynamicBlocks(inlineBlocks);
      const finalBlocks =
        serialized.length > 0
          ? serialized
          : [
              {
                type: "theory_deep_dive",
                paragraphs: [`Study notes for ${inlineFormMeta.title}`],
                mechanics: [],
              },
            ];

      const hasVisual = finalBlocks.some((b) => b.type === "visual" && Boolean(b.diagram?.trim()));

      const payload: ConceptInlineUpdatePayload = {
        title: inlineFormMeta.title,
        estimated_minutes: Number(inlineFormMeta.estimated_minutes) || 10,
        tier: inlineFormMeta.tier,
        visual_needed: hasVisual,
        content_blocks: finalBlocks,
      };

      const res = await syllabusAdminApi.updateConceptContent(reviewConcept.id, payload);
      setReviewConcept({
        ...reviewConcept,
        title: res.concept.title,
        estimated_minutes: res.concept.estimated_minutes,
        tier: res.concept.tier,
        visual_needed: res.concept.visual_needed,
        content_blocks: res.concept.content_blocks,
      });

      setInlineBlocks(deserializeDynamicBlocks(res.concept.content_blocks, res.concept.title));

      if (res.quality_report) {
        setReviewQualityReport(res.quality_report);
      }

      setIsInlineEditing(false);
      await loadWeeksTree(selectedDomainId);
      showToast(`Concept updated with ${finalBlocks.length} content block(s) & quality checks re-evaluated!`, "success");
    } catch (err: any) {
      showToast(err.message || "Failed to save inline content edits.", "error");
    } finally {
      setSavingInlineEdit(false);
    }
  };

  const handleOpenPublishModal = async (type: "week" | "domain", id: number, title: string, weekNumber?: number) => {
    setPublishTarget({ type, id, title, weekNumber });
    setIsPublishModalOpen(true);
    setPublishValidation(null);
    setLoadingValidation(true);

    if (type === "domain") {
      const curDom = domains.find((d) => d.id === id);
      setDomainVersionTagInput(curDom?.version_tag || "v1.0");
    }

    try {
      const val = type === "week"
        ? await syllabusAdminApi.validateWeekPublish(id)
        : await syllabusAdminApi.validateDomainPublish(id);
      setPublishValidation(val);
    } catch (err: any) {
      showToast(err.message || "Failed to validate publish readiness.", "error");
      setIsPublishModalOpen(false);
    } finally {
      setLoadingValidation(false);
    }
  };

  const handleJumpToBlockingConcept = (conceptId?: string, weekNumber?: number) => {
    if (!conceptId) return;
    setIsPublishModalOpen(false);

    if (weekNumber) {
      setExpandedWeeks((prev) => ({ ...prev, [weekNumber]: true }));
    }

    // Locate concept across tree
    for (const w of weeksTree) {
      for (const d of w.days) {
        const found = d.concepts.find((c) => c.id === conceptId);
        if (found) {
          handleOpenReview(found);
          return;
        }
      }
    }
  };

  const handleExecutePublish = async () => {
    if (!publishTarget || !publishValidation?.can_publish) return;
    try {
      setPublishingAction(true);
      if (publishTarget.type === "week") {
        const res = await syllabusAdminApi.publishWeek(publishTarget.id);
        showToast(res.message, "success");
      } else {
        const res = await syllabusAdminApi.publishDomain(publishTarget.id, domainVersionTagInput);
        showToast(res.message, "success");
      }
      setIsPublishModalOpen(false);
      await loadDomains();
      await loadWeeksTree(selectedDomainId);
    } catch (err: any) {
      showToast(err.message || "Failed to publish curriculum.", "error");
    } finally {
      setPublishingAction(false);
    }
  };


  const loadDomains = async () => {
    try {
      setLoading(true);
      setError(null);
      const res = await syllabusAdminApi.listDomains();
      setDomains(res);
      if (res.length > 0 && !res.some((d) => d.id === selectedDomainId)) {
        setSelectedDomainId(res[0].id);
      }
    } catch (err: any) {
      setError(err.message || "Failed to load domain syllabus summary.");
    } finally {
      setLoading(false);
    }
  };

  const loadWeeksTree = async (domainId: number) => {
    try {
      setTreeLoading(true);
      const res = await syllabusAdminApi.getWeeksTree(domainId);
      setWeeksTree(res);
      if (res.length > 0) {
        setExpandedWeeks({ [res[0].week_number]: true });
      }
    } catch (err: any) {
      setError(err.message || "Failed to load curriculum weeks.");
    } finally {
      setTreeLoading(false);
    }
  };

  const toggleWeek = (weekNum: number) => {
    setExpandedWeeks((prev) => ({
      ...prev,
      [weekNum]: !prev[weekNum],
    }));
  };

  // -------------------------------------------------------------
  // Domain Handlers
  // -------------------------------------------------------------
  const handleCreateDomain = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!createDomainData.name.trim() || !createDomainData.description.trim()) {
      setCreateDomainError("Please provide both name and description for the new domain.");
      return;
    }

    try {
      setSaving(true);
      const skillsArray = createDomainData.skills
        .split(",")
        .map((s) => s.trim())
        .filter(Boolean);

      const created = await syllabusAdminApi.createDomain({
        name: createDomainData.name.trim(),
        description: createDomainData.description.trim(),
        skills: skillsArray,
      });

      setDomains((prev) => [...prev, created]);
      setSelectedDomainId(created.id);
      setIsCreateDomainOpen(false);
      setCreateDomainData({ name: "", description: "", skills: "" });
      setCreateDomainError(null);
      showToast(`Domain "${created.name}" created successfully!`, "success");
    } catch (err: any) {
      setCreateDomainError(err.message || "Failed to create domain.");
    } finally {
      setSaving(false);
    }
  };

  const handleUpdateDomain = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedDomainId) return;

    try {
      setSaving(true);
      const updated = await syllabusAdminApi.updateDomain(selectedDomainId, {
        name: editDomainData.name.trim() || undefined,
        description: editDomainData.description.trim() || undefined,
      });

      setDomains((prev) => prev.map((d) => (d.id === selectedDomainId ? updated : d)));
      setIsEditDomainOpen(false);
      setEditDomainError(null);
      showToast("Domain details updated successfully!", "success");
    } catch (err: any) {
      setEditDomainError(err.message || "Failed to update domain.");
    } finally {
      setSaving(false);
    }
  };

  const handleDeleteDomain = async () => {
    const curDomain = domains.find((d) => d.id === selectedDomainId);
    if (!curDomain) return;

    if (deleteDomainConfirmText.trim() !== curDomain.name.trim()) {
      setDeleteDomainError(`Please type "${curDomain.name}" exactly to confirm deletion.`);
      return;
    }

    try {
      setSaving(true);
      await syllabusAdminApi.deleteDomain(selectedDomainId, true);
      const remaining = domains.filter((d) => d.id !== selectedDomainId);
      setDomains(remaining);
      if (remaining.length > 0) {
        setSelectedDomainId(remaining[0].id);
      }
      setIsDeleteDomainOpen(false);
      setDeleteDomainConfirmText("");
      setDeleteDomainError(null);
      showToast(`Domain "${curDomain.name}" and all roadmap assets deleted.`, "success");
    } catch (err: any) {
      setDeleteDomainError(err.message || "Failed to delete domain.");
    } finally {
      setSaving(false);
    }
  };

  // -------------------------------------------------------------
  // Week Handlers
  // -------------------------------------------------------------
  const openAddWeekModal = () => {
    const nextWeekNum = weeksTree.length > 0 ? Math.max(...weeksTree.map((w) => w.week_number)) + 1 : 1;
    setAddWeekData({
      week_number: nextWeekNum,
      title: `Week ${nextWeekNum}: Core Competency Mastery`,
      goal: "Systematically master fundamentals, code architectures, and production best practices.",
      status: "published",
    });
    setAddWeekError(null);
    setIsAddWeekOpen(true);
  };

  const handleAddWeek = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      setSaving(true);
      const newWeek = await syllabusAdminApi.createWeek(selectedDomainId, {
        week_number: Number(addWeekData.week_number),
        title: addWeekData.title.trim(),
        goal: addWeekData.goal.trim(),
        status: addWeekData.status,
      });

      setWeeksTree((prev) => [...prev, newWeek].sort((a, b) => a.week_number - b.week_number));
      setExpandedWeeks((prev) => ({ ...prev, [newWeek.week_number]: true }));
      setDomains((prev) =>
        prev.map((d) => (d.id === selectedDomainId ? { ...d, total_weeks: d.total_weeks + 1 } : d))
      );
      setIsAddWeekOpen(false);
      setAddWeekError(null);
      showToast(`Week ${newWeek.week_number} added to roadmap!`, "success");
    } catch (err: any) {
      setAddWeekError(err.message || "Failed to add week.");
    } finally {
      setSaving(false);
    }
  };

  const handleToggleWeekStatus = async (week: WeekData) => {
    const nextStatus = week.status === "published" ? "draft" : "published";
    try {
      await syllabusAdminApi.toggleWeekStatus(week.id, nextStatus);
      setWeeksTree((prev) =>
        prev.map((w) => (w.id === week.id ? { ...w, status: nextStatus } : w))
      );
      showToast(`Week ${week.week_number} marked as ${nextStatus.toUpperCase()}`, "info");
    } catch (err: any) {
      showToast(err.message || "Failed to update week status.", "error");
    }
  };

  // -------------------------------------------------------------
  // Day Handlers
  // -------------------------------------------------------------
  const openAddDayModal = (week: WeekData) => {
    const nextDayNum = week.days.length > 0 ? Math.max(...week.days.map((d) => d.day_number)) + 1 : 1;
    if (nextDayNum > 7) {
      showToast("This week already has the maximum of 7 days.", "error");
      return;
    }
    setTargetWeekForNewDay(week.id);
    setAddDayData({
      day_number: nextDayNum,
      title: `Day ${nextDayNum}: In-Depth Engineering & Practice`,
      goal: "Deep-dive into mental models, code mechanics, and verified problem solving.",
      estimated_minutes: 150,
    });
    setAddDayError(null);
    setIsAddDayOpen(true);
  };

  const handleAddDay = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!targetWeekForNewDay) return;

    try {
      setSaving(true);
      const newDay = await syllabusAdminApi.createDay(targetWeekForNewDay, {
        day_number: Number(addDayData.day_number),
        title: addDayData.title.trim(),
        goal: addDayData.goal.trim(),
        estimated_minutes: Number(addDayData.estimated_minutes) || 150,
      });

      setWeeksTree((prev) =>
        prev.map((w) =>
          w.id === targetWeekForNewDay
            ? { ...w, days: [...w.days, newDay].sort((a, b) => a.day_number - b.day_number) }
            : w
        )
      );
      setDomains((prev) =>
        prev.map((d) => (d.id === selectedDomainId ? { ...d, total_days: d.total_days + 1 } : d))
      );
      setIsAddDayOpen(false);
      setAddDayError(null);
      showToast(`Day ${newDay.day_number} added to week!`, "success");
    } catch (err: any) {
      setAddDayError(err.message || "Failed to add day.");
    } finally {
      setSaving(false);
    }
  };

  // -------------------------------------------------------------
  // Concept Handlers
  // -------------------------------------------------------------
  const openAddConceptModal = (day: DayData) => {
    setTargetDayForNewConcept(day.id);
    setAddConceptData({
      title: "",
      estimated_minutes: 10,
      difficulty: "basic",
      is_core: true,
    });
    setAddConceptMode("modular");
    setAddConceptBlocksList([
      { id: `init_${Date.now()}_1`, type: "notes", notesText: "" },
      { id: `init_${Date.now()}_2`, type: "subpoints", subpointsText: "" },
    ]);
    setAddConceptError(null);
    setIsAddConceptOpen(true);
  };

  const handleAddConcept = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!targetDayForNewConcept) return;

    try {
      setSaving(true);
      let customBlocks: any[] | undefined = undefined;

      if (addConceptMode === "modular") {
        const title = addConceptData.title.trim();
        customBlocks = serializeDynamicBlocks(addConceptBlocksList);

        if (customBlocks.length === 0) {
          customBlocks = [
            {
              type: "theory_deep_dive",
              paragraphs: [`Core foundation notes for ${title}.`],
              mechanics: [],
            },
          ];
        }
      }

      const newConcept = await syllabusAdminApi.createConcept(targetDayForNewConcept, {
        title: addConceptData.title.trim(),
        estimated_minutes: Number(addConceptData.estimated_minutes) || 10,
        difficulty: addConceptData.difficulty,
        is_core: addConceptData.is_core,
        content_blocks: customBlocks,
      });

      setWeeksTree((prev) =>
        prev.map((w) => ({
          ...w,
          days: w.days.map((d) =>
            d.id === targetDayForNewConcept ? { ...d, concepts: [...d.concepts, newConcept] } : d
          ),
        }))
      );
      setDomains((prev) =>
        prev.map((d) => (d.id === selectedDomainId ? { ...d, total_concepts: d.total_concepts + 1 } : d))
      );
      setIsAddConceptOpen(false);
      setAddConceptError(null);
      showToast(`Topic "${newConcept.title}" created with ${customBlocks ? customBlocks.length : "AI"} content block(s)!`, "success");
    } catch (err: any) {
      setAddConceptError(err.message || "Failed to add concept.");
    } finally {
      setSaving(false);
    }
  };

  // -------------------------------------------------------------
  // Task Handlers
  // -------------------------------------------------------------
  const openAddTaskModal = (day: DayData) => {
    setTargetDayForNewTask(day.id);
    setAddTaskData({
      title: "Production Algorithm Drill",
      statement: "Implement the required production logic with strict edge-case validation.",
      task_format: "code",
      starter_code: "// Complete the function below\nfunction solution() {\n  return 'verified';\n}",
      expected_output: "verified",
      verification_criteria: "Must return 'verified' without unhandled runtime exceptions.",
    });
    setAddTaskError(null);
    setIsAddTaskOpen(true);
  };

  const handleAddTask = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!targetDayForNewTask) return;

    try {
      setSaving(true);
      const isNotepad = addTaskData.task_format === "notepad";
      const newTask = await syllabusAdminApi.createTask(targetDayForNewTask, {
        title: addTaskData.title.trim(),
        statement: addTaskData.statement.trim(),
        task_type: isNotepad ? "short_explanation" : "write_code",
        starter_code: isNotepad ? (addTaskData.starter_code || "") : addTaskData.starter_code,
        expected_output: isNotepad ? "" : addTaskData.expected_output,
        verification_criteria:
          addTaskData.verification_criteria.trim() ||
          (isNotepad
            ? "Clear analytical reasoning and accurate architectural explanation."
            : "Must return verified without unhandled runtime exceptions."),
      });

      setWeeksTree((prev) =>
        prev.map((w) => ({
          ...w,
          days: w.days.map((d) =>
            d.id === targetDayForNewTask ? { ...d, tasks: [...d.tasks, newTask] } : d
          ),
        }))
      );
      setDomains((prev) =>
        prev.map((d) => (d.id === selectedDomainId ? { ...d, total_tasks: d.total_tasks + 1 } : d))
      );
      setIsAddTaskOpen(false);
      setAddTaskError(null);
      showToast(`${isNotepad ? "Notepad written challenge" : "Coding challenge"} "${newTask.title}" added to day!`, "success");
    } catch (err: any) {
      setAddTaskError(err.message || "Failed to add task.");
    } finally {
      setSaving(false);
    }
  };

  // -------------------------------------------------------------
  // Generic Delete Handler
  // -------------------------------------------------------------
  const handleConfirmDelete = async () => {
    if (!confirmDeleteTarget) return;

    try {
      setSaving(true);
      const { type, id, parentId, title } = confirmDeleteTarget;

      if (type === "week") {
        await syllabusAdminApi.deleteWeek(Number(id));
        setWeeksTree((prev) => prev.filter((w) => w.id !== id));
        setDomains((prev) =>
          prev.map((d) => (d.id === selectedDomainId ? { ...d, total_weeks: Math.max(0, d.total_weeks - 1) } : d))
        );
        showToast(`${title} successfully deleted.`, "success");
      } else if (type === "day") {
        await syllabusAdminApi.deleteDay(Number(id));
        setWeeksTree((prev) =>
          prev.map((w) =>
            w.id === parentId ? { ...w, days: w.days.filter((d) => d.id !== id) } : w
          )
        );
        setDomains((prev) =>
          prev.map((d) => (d.id === selectedDomainId ? { ...d, total_days: Math.max(0, d.total_days - 1) } : d))
        );
        showToast(`${title} successfully deleted.`, "success");
      } else if (type === "concept") {
        await syllabusAdminApi.deleteConcept(String(id));
        setWeeksTree((prev) =>
          prev.map((w) => ({
            ...w,
            days: w.days.map((d) =>
              d.id === parentId ? { ...d, concepts: d.concepts.filter((c) => c.id !== id) } : d
            ),
          }))
        );
        setDomains((prev) =>
          prev.map((d) => (d.id === selectedDomainId ? { ...d, total_concepts: Math.max(0, d.total_concepts - 1) } : d))
        );
        showToast(`Topic "${title}" successfully deleted.`, "success");
      } else if (type === "task") {
        await syllabusAdminApi.deleteTask(Number(id));
        setWeeksTree((prev) =>
          prev.map((w) => ({
            ...w,
            days: w.days.map((d) =>
              d.id === parentId ? { ...d, tasks: d.tasks.filter((t) => t.id !== id) } : d
            ),
          }))
        );
        setDomains((prev) =>
          prev.map((d) => (d.id === selectedDomainId ? { ...d, total_tasks: Math.max(0, d.total_tasks - 1) } : d))
        );
        showToast(`Task "${title}" successfully deleted.`, "success");
      }

      setConfirmDeleteTarget(null);
    } catch (err: any) {
      showToast(err.message || "Failed to delete item.", "error");
    } finally {
      setSaving(false);
    }
  };

  // -------------------------------------------------------------
  // Drawer Edit Handler
  // -------------------------------------------------------------
  const openEditor = (type: "week" | "day" | "concept" | "task", data: any) => {
    setEditingEntity({ type, data });
    setEditEntityError(null);
    if (type === "week") {
      setEditFormData({ title: data.title, goal: data.goal });
    } else if (type === "day") {
      setEditFormData({ title: data.title, goal: data.goal, estimated_minutes: data.estimated_minutes });
    } else if (type === "concept") {
      const tdBlock = data.content_blocks?.find((b: any) => b.type === "theory_deep_dive") || {};
      const exBlock = data.content_blocks?.find((b: any) => b.type === "example") || {};
      const progBlock = data.content_blocks?.find((b: any) => b.type === "program") || {};
      const takeBlock = data.content_blocks?.find((b: any) => b.type === "takeaway") || {};

      setEditFormData({
        title: data.title,
        estimated_minutes: data.estimated_minutes,
        difficulty: data.difficulty,
        overviewParagraphs: (tdBlock.paragraphs || []).join("\n\n"),
        analogy: tdBlock.analogy || "",
        mechanics: (tdBlock.mechanics || []).join("\n"),
        problemSolved: tdBlock.problem_solved || "",
        takeaway: takeBlock.content || "",
        exampleCode: exBlock.code || "",
        exampleOutput: exBlock.output || "",
        starterCode: progBlock.code || "",
        expectedOutput: progBlock.expected_output || "",
      });
    } else if (type === "task") {
      const isNotepad =
        data.task_type === "short_explanation" ||
        data.task_type === "notepad" ||
        data.task_type === "written" ||
        (!data.expected_output && !data.starter_code);
      setEditFormData({
        title: data.title,
        statement: data.statement,
        task_format: isNotepad ? "notepad" : "code",
        starter_code: data.starter_code || "",
        expected_output: data.expected_output || "",
        verification_criteria: data.verification_criteria || "",
      });
    }
  };

  const handleSave = async () => {
    if (!editingEntity) return;
    try {
      setSaving(true);
      const { type, data } = editingEntity;

      if (type === "week") {
        await syllabusAdminApi.updateWeek(data.id, {
          title: editFormData.title,
          goal: editFormData.goal,
        });

        setWeeksTree((prev) =>
          prev.map((w) => (w.id === data.id ? { ...w, title: editFormData.title, goal: editFormData.goal } : w))
        );
      } else if (type === "day") {
        await syllabusAdminApi.updateDay(data.id, {
          title: editFormData.title,
          goal: editFormData.goal,
          estimated_minutes: Number(editFormData.estimated_minutes) || 150,
        });

        setWeeksTree((prev) =>
          prev.map((w) => ({
            ...w,
            days: w.days.map((d) =>
              d.id === data.id
                ? {
                    ...d,
                    title: editFormData.title,
                    goal: editFormData.goal,
                    estimated_minutes: Number(editFormData.estimated_minutes) || 150,
                  }
                : d
            ),
          }))
        );
      } else if (type === "concept") {
        const paragraphs = (editFormData.overviewParagraphs || "")
          .split("\n\n")
          .map((p: string) => p.trim())
          .filter(Boolean);

        const mechanics = (editFormData.mechanics || "")
          .split("\n")
          .map((m: string) => m.trim())
          .filter(Boolean);

        const originalBlocks = data.content_blocks || [];
        const originalTd = originalBlocks.find((b: any) => b.type === "theory_deep_dive") || {};

        const updatedBlocks = [
          {
            type: "theory_deep_dive",
            title: `Executive Overview & Mechanics: ${editFormData.title}`,
            paragraphs: paragraphs.length > 0 ? paragraphs : originalTd.paragraphs || ["Core architecture deep dive."],
            analogy: editFormData.analogy || originalTd.analogy,
            mechanics: mechanics.length > 0 ? mechanics : originalTd.mechanics || ["Step 1: Execute."],
            problem_solved: editFormData.problemSolved || originalTd.problem_solved,
            formal_foundations: originalTd.formal_foundations,
            case_study: originalTd.case_study,
            code_anatomy: originalTd.code_anatomy,
            failure_modes: originalTd.failure_modes,
            tradeoffs_matrix: originalTd.tradeoffs_matrix,
            interview_qa: originalTd.interview_qa,
            rule_of_thumb: originalTd.rule_of_thumb,
          },
          {
            type: "example",
            title: `Production Implementation: ${editFormData.title}`,
            code: editFormData.exampleCode,
            output: editFormData.exampleOutput,
          },
          {
            type: "takeaway",
            content: editFormData.takeaway,
          },
          {
            type: "program",
            title: `Practice Task: ${editFormData.title}`,
            code: editFormData.starterCode,
            expected_output: editFormData.expectedOutput,
          },
        ];

        await syllabusAdminApi.updateConcept(data.id, {
          title: editFormData.title,
          estimated_minutes: Number(editFormData.estimated_minutes) || 30,
          difficulty: editFormData.difficulty,
          content_blocks: updatedBlocks,
        });

        setWeeksTree((prev) =>
          prev.map((w) => ({
            ...w,
            days: w.days.map((d) => ({
              ...d,
              concepts: d.concepts.map((c) =>
                c.id === data.id
                  ? {
                      ...c,
                      title: editFormData.title,
                      estimated_minutes: Number(editFormData.estimated_minutes) || 30,
                      difficulty: editFormData.difficulty,
                      content_blocks: updatedBlocks,
                    }
                  : c
              ),
            })),
          }))
        );
      } else if (type === "task") {
        const isNotepad = editFormData.task_format === "notepad";
        const taskType = isNotepad ? "short_explanation" : "write_code";
        await syllabusAdminApi.updateTask(data.id, {
          title: editFormData.title,
          statement: editFormData.statement,
          task_type: taskType,
          starter_code: isNotepad ? (editFormData.starter_code || "") : editFormData.starter_code,
          expected_output: isNotepad ? "" : editFormData.expected_output,
          verification_criteria:
            editFormData.verification_criteria ||
            (isNotepad
              ? "Clear analytical reasoning and accurate architectural explanation."
              : "Must return verified without unhandled runtime exceptions."),
        });

        setWeeksTree((prev) =>
          prev.map((w) => ({
            ...w,
            days: w.days.map((d) => ({
              ...d,
              tasks: d.tasks.map((t) =>
                t.id === data.id
                  ? {
                      ...t,
                      title: editFormData.title,
                      statement: editFormData.statement,
                      task_type: taskType,
                      starter_code: isNotepad ? (editFormData.starter_code || "") : editFormData.starter_code,
                      expected_output: isNotepad ? "" : editFormData.expected_output,
                      verification_criteria: editFormData.verification_criteria,
                    }
                  : t
              ),
            })),
          }))
        );
      }

      showToast(`${type.toUpperCase()} successfully updated and recorded in audit log!`, "success");
      setEditingEntity(null);
      setEditEntityError(null);
    } catch (err: any) {
      setEditEntityError(err.message || "Failed to save syllabus update.");
    } finally {
      setSaving(false);
    }
  };

  const selectedDomain = domains.find((d) => d.id === selectedDomainId);

  // Filter weeks by week number, review status, and search query
  const filteredWeeks = weeksTree
    .map((w) => {
      if (selectedStatusFilter === "all") return w;
      const filteredDays = w.days.map((d) => {
        const filteredConcepts = d.concepts.filter((c) => {
          const s = c.status || "published";
          return s === selectedStatusFilter;
        });
        return { ...d, concepts: filteredConcepts };
      });
      return { ...w, days: filteredDays };
    })
    .filter((w) => {
      if (selectedWeekFilter !== "all" && w.week_number !== selectedWeekFilter) {
        return false;
      }
      if (selectedStatusFilter !== "all") {
        const hasMatchingConcepts = w.days.some((d) => d.concepts.length > 0);
        if (!hasMatchingConcepts) return false;
      }
      if (searchQuery.trim()) {
        const q = searchQuery.toLowerCase();
        const inWeek = w.title.toLowerCase().includes(q) || w.goal.toLowerCase().includes(q);
        const inDays = w.days.some(
          (d) =>
            d.title.toLowerCase().includes(q) ||
            d.goal.toLowerCase().includes(q) ||
            d.concepts.some((c) => c.title.toLowerCase().includes(q)) ||
            d.tasks.some((t) => t.title.toLowerCase().includes(q))
        );
        return inWeek || inDays;
      }
      return true;
    });

  return (
    <div className="min-h-screen bg-slate-50/50 text-slate-900 flex flex-col">
      <AdminNav />

      {/* Toast Notification */}
      {toast && (
        <div
          role="status"
          aria-live="polite"
          className={`fixed bottom-6 right-6 z-50 font-semibold text-xs sm:text-sm px-4 sm:px-5 py-3 rounded-2xl shadow-xl flex items-center gap-2.5 animate-in slide-in-from-bottom duration-200 border ${
            toast.type === "error"
              ? "bg-rose-600 text-white border-rose-700 shadow-rose-600/20"
              : toast.type === "info"
              ? "bg-indigo-600 text-white border-indigo-700 shadow-indigo-600/20"
              : "bg-emerald-600 text-white border-emerald-700 shadow-emerald-600/20"
          }`}
        >
          {toast.type === "error" ? (
            <AlertCircle className="w-4 h-4 shrink-0 text-white" />
          ) : toast.type === "info" ? (
            <Info className="w-4 h-4 shrink-0 text-white" />
          ) : (
            <CheckCircle2 className="w-4 h-4 shrink-0 text-white" />
          )}
          <span>{toast.message}</span>
          <button
            type="button"
            onClick={() => {
              if (toastTimerRef.current) clearTimeout(toastTimerRef.current);
              setToast(null);
            }}
            className="ml-2 hover:opacity-75 transition-opacity p-0.5 rounded focus:outline-none"
            aria-label="Dismiss notification"
          >
            <X className="w-3.5 h-3.5" />
          </button>
        </div>
      )}

      <section className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8">
        {/* Header Bar */}
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-slate-200/80 pb-6">
          <div>
            <div className="flex items-center gap-2 mb-1">
              <span className="w-2.5 h-2.5 rounded-full bg-indigo-600 animate-pulse" />
              <span className="text-xs font-semibold uppercase tracking-wider text-indigo-600">
                Platform Roadmap &amp; Domain Studio
              </span>
            </div>
            <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight">
              Roadmap Control &amp; Domain Management
            </h1>
            <p className="text-slate-500 text-xs sm:text-sm mt-1">
              Govern learning tracks, add or remove engineering domains, manage roadmap week structures, and modify daily drills with live audit logging.
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-2.5">
            {selectedDomain && (
              <button
                onClick={() => handleOpenPublishModal("domain", selectedDomain.id, selectedDomain.name)}
                className="px-4 py-2 rounded-xl text-xs font-semibold bg-emerald-600 hover:bg-emerald-700 text-white transition flex items-center gap-2 shadow-sm shadow-emerald-600/20"
                title="Validate criteria and publish entire domain curriculum with version tag"
              >
                <Rocket className="w-3.5 h-3.5" />
                <span>Publish Domain</span>
                <span className="text-[10px] font-mono px-1.5 py-0.5 rounded bg-emerald-700 text-emerald-100 font-bold">
                  {selectedDomain.version_tag || "v1.0"}
                </span>
              </button>
            )}

            <button
              onClick={() => openEstimateModal("domain")}
              className="px-4 py-2 rounded-xl text-xs font-semibold bg-amber-600 hover:bg-amber-700 text-white transition flex items-center gap-2 shadow-sm shadow-amber-600/20"
              title="Estimate & batch synthesize drafted lesson content for this entire domain"
            >
              <Zap className="w-3.5 h-3.5" />
              <span>Batch Generate</span>
            </button>

            <button
              onClick={() => {
                setBlueprintCsvText("");
                setBlueprintFile(null);
                setBlueprintPreview(null);
                setBlueprintError(null);
                setIsImportBlueprintOpen(true);
              }}
              className="px-4 py-2 rounded-xl text-xs font-semibold bg-indigo-600 hover:bg-indigo-700 text-white transition flex items-center gap-2 shadow-sm shadow-indigo-600/20"
            >
              <Download className="w-3.5 h-3.5" />
              <span>Import Blueprint</span>
            </button>

            <button
              onClick={() => {
                setCloneSourceDomainId(selectedDomainId);
                const cur = domains.find((d) => d.id === selectedDomainId);
                setCloneDomainData({
                  name: cur ? `${cur.name} (Clone)` : "Cloned Domain",
                  description: cur ? `Cloned from ${cur.name}. Specialized career track.` : "",
                  skills: cur?.skills?.join(", ") || "",
                });
                setIsCloneDomainOpen(true);
              }}
              className="px-4 py-2 rounded-xl text-xs font-semibold bg-sky-700 hover:bg-sky-800 text-white transition flex items-center gap-2 shadow-sm shadow-sky-700/20"
            >
              <Copy className="w-3.5 h-3.5" />
              <span>Clone Domain</span>
            </button>

            <button
              onClick={() => {
                setCreateDomainData({ name: "", description: "", skills: "" });
                setIsCreateDomainOpen(true);
              }}
              className="px-4 py-2 rounded-xl text-xs font-semibold bg-emerald-600 hover:bg-emerald-700 text-white transition flex items-center gap-2 shadow-sm shadow-emerald-600/20"
            >
              <Plus className="w-3.5 h-3.5" />
              <span>New Domain</span>
            </button>

            <button
              onClick={() => loadWeeksTree(selectedDomainId)}
              disabled={treeLoading}
              className="px-4 py-2 rounded-xl text-xs font-semibold bg-white hover:bg-slate-50 text-slate-700 transition border border-slate-200/90 shadow-sm flex items-center gap-2 disabled:opacity-50"
            >
              <RefreshCw className={`w-3.5 h-3.5 ${treeLoading ? "animate-spin text-indigo-600" : "text-slate-500"}`} />
              <span>{treeLoading ? "Refreshing..." : "Refresh"}</span>
            </button>
          </div>
        </div>

        {/* Domain Switcher Tabs & Controls */}
        <div className="bg-white border border-slate-200/80 rounded-2xl p-3 shadow-sm space-y-3">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div className="flex flex-wrap items-center gap-2">
              {domains.map((d) => {
                const isSelected = d.id === selectedDomainId;

                return (
                  <button
                    key={d.id}
                    onClick={() => setSelectedDomainId(d.id)}
                    className={`px-4 py-2 rounded-xl text-xs sm:text-sm font-semibold flex items-center gap-2 transition ${
                      isSelected
                        ? "bg-indigo-600 text-white shadow-sm shadow-indigo-600/20"
                        : "text-slate-600 hover:text-slate-900 hover:bg-slate-100/70 border border-transparent hover:border-slate-200"
                    }`}
                  >
                    <Layers className="w-4 h-4 shrink-0" />
                    <span>{d.name}</span>
                    <span
                      className={`text-[10px] px-1.5 py-0.5 rounded-full font-mono font-bold ${
                        isSelected ? "bg-indigo-800 text-indigo-100" : "bg-slate-100 text-slate-600"
                      }`}
                    >
                      {d.total_concepts} topics
                    </span>
                  </button>
                );
              })}
            </div>

            {/* Selected Domain Actions */}
            {selectedDomain && (
              <div className="flex items-center gap-2 ml-auto">
                <button
                  onClick={() => {
                    setEditDomainData({ name: selectedDomain.name, description: selectedDomain.description });
                    setIsEditDomainOpen(true);
                  }}
                  className="px-3 py-1.5 rounded-xl bg-slate-50 hover:bg-slate-100 text-slate-700 text-xs font-semibold border border-slate-200/90 transition flex items-center gap-1.5 shadow-xs"
                >
                  <Edit2 className="w-3.5 h-3.5 text-slate-500" />
                  <span>Edit Domain</span>
                </button>

                <button
                  onClick={() => {
                    setDeleteDomainConfirmText("");
                    setIsDeleteDomainOpen(true);
                  }}
                  className="px-3 py-1.5 rounded-xl bg-rose-50 hover:bg-rose-100 text-rose-700 text-xs font-semibold border border-rose-200 transition flex items-center gap-1.5 shadow-xs"
                >
                  <Trash2 className="w-3.5 h-3.5 text-rose-600" />
                  <span>Delete Domain</span>
                </button>
              </div>
            )}
          </div>
        </div>

        {/* Selected Domain KPI Bar */}
        {selectedDomain && (
          <div className="grid grid-cols-2 sm:grid-cols-5 gap-3.5">
            <div className="bg-white border border-slate-200/80 rounded-2xl p-4 shadow-sm">
              <span className="text-[10px] uppercase font-bold text-slate-500 tracking-wider block">Duration</span>
              <span className="text-xl font-bold text-slate-900 font-mono mt-0.5 block">{selectedDomain.total_weeks} Weeks</span>
              <span className="text-[11px] text-slate-500 block mt-0.5">Roadmap Structure</span>
            </div>

            <div className="bg-white border border-slate-200/80 rounded-2xl p-4 shadow-sm">
              <span className="text-[10px] uppercase font-bold text-slate-500 tracking-wider block">Daily Drills</span>
              <span className="text-xl font-bold text-indigo-600 font-mono mt-0.5 block">{selectedDomain.total_days} Days</span>
              <span className="text-[11px] text-slate-500 block mt-0.5">Structured Daily Units</span>
            </div>

            <div className="bg-white border border-slate-200/80 rounded-2xl p-4 shadow-sm">
              <span className="text-[10px] uppercase font-bold text-slate-500 tracking-wider block">Master Topics</span>
              <span className="text-xl font-bold text-emerald-600 font-mono mt-0.5 block">{selectedDomain.total_concepts} Concepts</span>
              <span className="text-[11px] text-slate-500 block mt-0.5">10-Part Chapters</span>
            </div>

            <div className="bg-white border border-slate-200/80 rounded-2xl p-4 shadow-sm">
              <span className="text-[10px] uppercase font-bold text-slate-500 tracking-wider block">Challenges</span>
              <span className="text-xl font-bold text-amber-600 font-mono mt-0.5 block">{selectedDomain.total_tasks} Tasks</span>
              <span className="text-[11px] text-slate-500 block mt-0.5">Hands-On Code Drills</span>
            </div>

            <div className="bg-white border border-slate-200/80 rounded-2xl p-4 shadow-sm col-span-2 sm:col-span-1">
              <span className="text-[10px] uppercase font-bold text-slate-500 tracking-wider block">Enrolled Students</span>
              <span className="text-xl font-bold text-sky-600 font-mono mt-0.5 block">{selectedDomain.enrolled_students}</span>
              <span className="text-[11px] text-slate-500 block mt-0.5">Active Learners</span>
            </div>
          </div>
        )}

        {/* Selected Domain Content Progress Meter */}
        {selectedDomain && (
          <div className="bg-white border border-slate-200/80 rounded-2xl p-4 sm:p-5 space-y-4 shadow-sm">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 border-b border-slate-100 pb-3">
              <div>
                <div className="flex items-center gap-2">
                  <span className="text-xs font-semibold uppercase tracking-wider text-indigo-600">
                    Domain Content Progress Pipeline
                  </span>
                  <span className="text-[10px] font-mono font-semibold px-2 py-0.5 rounded-full bg-slate-100 text-slate-700 border border-slate-200">
                    {selectedDomain.progress?.total_concepts ?? selectedDomain.total_concepts} Total Concepts
                  </span>
                </div>
                <h3 className="text-base font-bold text-slate-900 mt-0.5">
                  Readiness by Status: {selectedDomain.name}
                </h3>
              </div>
              <div className="text-xs text-slate-500 font-mono">
                Published Rate: <strong className="text-emerald-600 font-bold">{selectedDomain.progress?.pct_published ?? 0}%</strong>
              </div>
            </div>

            {/* Segmented Stacked Progress Bar */}
            <div className="space-y-1.5">
              <div className="h-3.5 w-full bg-slate-100 rounded-full overflow-hidden flex border border-slate-200">
                <div
                  style={{ width: `${selectedDomain.progress?.pct_published ?? 0}%` }}
                  className="bg-emerald-500 transition-all duration-300"
                  title={`Published: ${selectedDomain.progress?.published ?? 0} concepts (${selectedDomain.progress?.pct_published ?? 0}%)`}
                />
                <div
                  style={{ width: `${selectedDomain.progress?.pct_reviewed ?? 0}%` }}
                  className="bg-purple-500 transition-all duration-300"
                  title={`Reviewed: ${selectedDomain.progress?.reviewed ?? 0} concepts (${selectedDomain.progress?.pct_reviewed ?? 0}%)`}
                />
                <div
                  style={{ width: `${selectedDomain.progress?.pct_drafted ?? 0}%` }}
                  className="bg-sky-500 transition-all duration-300"
                  title={`Drafted: ${selectedDomain.progress?.drafted ?? 0} concepts (${selectedDomain.progress?.pct_drafted ?? 0}%)`}
                />
                <div
                  style={{ width: `${selectedDomain.progress?.pct_needs_content ?? 0}%` }}
                  className="bg-amber-500 transition-all duration-300"
                  title={`Needs Content: ${selectedDomain.progress?.needs_content ?? 0} concepts (${selectedDomain.progress?.pct_needs_content ?? 0}%)`}
                />
              </div>
              <div className="flex items-center justify-between text-[10px] font-mono text-slate-400">
                <span>0%</span>
                <span>Pipeline Stage Distribution</span>
                <span>100%</span>
              </div>
            </div>

            {/* 4 Status Metric Cards (Interactive Queue Filters) */}
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 pt-1">
              <button
                type="button"
                onClick={() => setSelectedStatusFilter(selectedStatusFilter === "needs_content" ? "all" : "needs_content")}
                className={`bg-amber-50/70 border text-left rounded-xl p-3 flex flex-col transition cursor-pointer hover:bg-amber-100/60 ${
                  selectedStatusFilter === "needs_content" ? "border-amber-500 ring-2 ring-amber-500/20" : "border-amber-200/90"
                }`}
                title="Filter to concepts needing content"
              >
                <div className="flex items-center justify-between">
                  <span className="text-[10px] uppercase font-bold text-amber-800">Needs Content</span>
                  {selectedStatusFilter === "needs_content" && <span className="text-[9px] font-mono text-amber-800 font-bold uppercase tracking-wider bg-amber-100/90 px-1.5 py-0.5 rounded">Active</span>}
                </div>
                <div className="flex items-baseline gap-2 mt-1">
                  <span className="text-xl font-bold font-mono text-amber-900">{selectedDomain.progress?.needs_content ?? 0}</span>
                  <span className="text-xs text-amber-700/80 font-mono">({selectedDomain.progress?.pct_needs_content ?? 0}%)</span>
                </div>
                <span className="text-[10px] text-amber-700/80 mt-1">Empty stubs awaiting synthesis</span>
              </button>

              <button
                type="button"
                onClick={() => setSelectedStatusFilter(selectedStatusFilter === "drafted" ? "all" : "drafted")}
                className={`bg-sky-50/70 border text-left rounded-xl p-3 flex flex-col transition cursor-pointer hover:bg-sky-100/60 ${
                  selectedStatusFilter === "drafted" ? "border-sky-500 ring-2 ring-sky-500/20" : "border-sky-200/90"
                }`}
                title="Filter to drafted concepts pending review"
              >
                <div className="flex items-center justify-between">
                  <span className="text-[10px] uppercase font-bold text-sky-800">Drafted</span>
                  {selectedStatusFilter === "drafted" && <span className="text-[9px] font-mono text-sky-800 font-bold uppercase tracking-wider bg-sky-100/90 px-1.5 py-0.5 rounded">Active</span>}
                </div>
                <div className="flex items-baseline gap-2 mt-1">
                  <span className="text-xl font-bold font-mono text-sky-900">{selectedDomain.progress?.drafted ?? 0}</span>
                  <span className="text-xs text-sky-700/80 font-mono">({selectedDomain.progress?.pct_drafted ?? 0}%)</span>
                </div>
                <span className="text-[10px] text-sky-700/80 mt-1">Synthesized &amp; pending review</span>
              </button>

              <button
                type="button"
                onClick={() => setSelectedStatusFilter(selectedStatusFilter === "reviewed" ? "all" : "reviewed")}
                className={`bg-purple-50/70 border text-left rounded-xl p-3 flex flex-col transition cursor-pointer hover:bg-purple-100/60 ${
                  selectedStatusFilter === "reviewed" ? "border-purple-500 ring-2 ring-purple-500/20" : "border-purple-200/90"
                }`}
                title="Filter to reviewed concepts ready for publish"
              >
                <div className="flex items-center justify-between">
                  <span className="text-[10px] uppercase font-bold text-purple-800">Reviewed</span>
                  {selectedStatusFilter === "reviewed" && <span className="text-[9px] font-mono text-purple-800 font-bold uppercase tracking-wider bg-purple-100/90 px-1.5 py-0.5 rounded">Active</span>}
                </div>
                <div className="flex items-baseline gap-2 mt-1">
                  <span className="text-xl font-bold font-mono text-purple-900">{selectedDomain.progress?.reviewed ?? 0}</span>
                  <span className="text-xs text-purple-700/80 font-mono">({selectedDomain.progress?.pct_reviewed ?? 0}%)</span>
                </div>
                <span className="text-[10px] text-purple-700/80 mt-1">Inspected &amp; approved</span>
              </button>

              <button
                type="button"
                onClick={() => setSelectedStatusFilter(selectedStatusFilter === "published" ? "all" : "published")}
                className={`bg-emerald-50/70 border text-left rounded-xl p-3 flex flex-col transition cursor-pointer hover:bg-emerald-100/60 ${
                  selectedStatusFilter === "published" ? "border-emerald-500 ring-2 ring-emerald-500/20" : "border-emerald-200/90"
                }`}
                title="Filter to published concepts"
              >
                <div className="flex items-center justify-between">
                  <span className="text-[10px] uppercase font-bold text-emerald-800">Published</span>
                  {selectedStatusFilter === "published" && <span className="text-[9px] font-mono text-emerald-800 font-bold uppercase tracking-wider bg-emerald-100/90 px-1.5 py-0.5 rounded">Active</span>}
                </div>
                <div className="flex items-baseline gap-2 mt-1">
                  <span className="text-xl font-bold font-mono text-emerald-900">{selectedDomain.progress?.published ?? 0}</span>
                  <span className="text-xs text-emerald-700/80 font-mono">({selectedDomain.progress?.pct_published ?? 0}%)</span>
                </div>
                <span className="text-[10px] text-emerald-700/80 mt-1">Active student curriculum</span>
              </button>
            </div>
          </div>
        )}

        {/* Active Batch Generation Status Drawer */}
        {activeJob && activeJob.status !== "idle" && (
          <div className="bg-white border-2 border-amber-300 rounded-2xl p-4 sm:p-5 shadow-sm space-y-3.5 animate-in fade-in duration-300">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
              <div className="space-y-1">
                <div className="flex items-center gap-2">
                  <span className={`w-2.5 h-2.5 rounded-full ${
                    activeJob.status === "running" ? "bg-emerald-500 animate-ping" :
                    activeJob.status === "paused" ? "bg-amber-500" :
                    activeJob.status === "completed" ? "bg-emerald-500" : "bg-rose-500"
                  }`} />
                  <span className="text-xs font-bold uppercase tracking-wider text-amber-700 flex items-center gap-1">
                    <Zap className="w-3.5 h-3.5" />
                    Batch Content Synthesis Engine
                  </span>
                  <span className={`text-[10px] font-mono px-2 py-0.5 rounded-full font-bold uppercase ${
                    activeJob.status === "running" ? "bg-emerald-50 text-emerald-700 border border-emerald-200" :
                    activeJob.status === "paused" ? "bg-amber-50 text-amber-700 border border-amber-200" :
                    activeJob.status === "completed" ? "bg-emerald-50 text-emerald-700 border border-emerald-200" :
                    "bg-rose-50 text-rose-700 border border-rose-200"
                  }`}>
                    {activeJob.status}
                  </span>
                </div>
                <div className="text-sm font-bold text-slate-900 flex items-center gap-2">
                  <span>Scope: <strong className="text-indigo-600 uppercase font-mono">{activeJob.scope}</strong></span>
                  <span className="text-slate-300">&bull;</span>
                  <span className="text-slate-600 font-medium">{activeJob.completed_items} of {activeJob.total_items} concepts generated ({activeJob.progress_pct}%)</span>
                </div>
              </div>

              {/* Job Controls */}
              <div className="flex items-center gap-2">
                {activeJob.status === "running" && (
                  <button
                    onClick={handlePauseBatch}
                    disabled={jobActionLoading}
                    className="px-3 py-1.5 rounded-xl bg-amber-50 hover:bg-amber-100 text-amber-800 text-xs font-semibold border border-amber-200 transition flex items-center gap-1.5 shadow-xs"
                  >
                    <Pause className="w-3.5 h-3.5" />
                    <span>Pause</span>
                  </button>
                )}

                {activeJob.status === "paused" && (
                  <button
                    onClick={handleResumeBatch}
                    disabled={jobActionLoading}
                    className="px-3 py-1.5 rounded-xl bg-emerald-50 hover:bg-emerald-100 text-emerald-800 text-xs font-semibold border border-emerald-200 transition flex items-center gap-1.5 shadow-xs"
                  >
                    <Play className="w-3.5 h-3.5" />
                    <span>Resume</span>
                  </button>
                )}

                {(activeJob.status === "running" || activeJob.status === "paused") && (
                  <button
                    onClick={handleCancelBatch}
                    disabled={jobActionLoading}
                    className="px-3 py-1.5 rounded-xl bg-rose-50 hover:bg-rose-100 text-rose-700 text-xs font-semibold border border-rose-200 transition flex items-center gap-1.5 shadow-xs"
                  >
                    <Square className="w-3.5 h-3.5" />
                    <span>Cancel</span>
                  </button>
                )}

                {(activeJob.status === "completed" || activeJob.status === "cancelled" || activeJob.status === "error") && (
                  <button
                    onClick={() => setActiveJob(null)}
                    className="px-3 py-1.5 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-700 text-xs font-semibold border border-slate-200 transition shadow-xs"
                  >
                    Dismiss
                  </button>
                )}
              </div>
            </div>

            {/* Live Progress Bar */}
            <div className="space-y-1.5">
              <div className="h-3 w-full bg-slate-100 rounded-full overflow-hidden border border-slate-200 relative">
                <div
                  style={{ width: `${activeJob.progress_pct}%` }}
                  className="h-full bg-gradient-to-r from-amber-500 to-emerald-500 transition-all duration-300"
                />
              </div>
              <div className="flex items-center justify-between text-[11px] font-mono text-slate-500">
                <div className="flex items-center gap-2">
                  {activeJob.current_concept_title ? (
                    <span className="text-amber-800 truncate max-w-sm font-medium">
                      Synthesizing: <strong>{activeJob.current_concept_title}</strong>...
                    </span>
                  ) : (
                    <span>Ready</span>
                  )}
                </div>
                <div>
                  {activeJob.estimated_remaining_seconds > 0 ? (
                    <span>Est. Remaining: <strong>{Math.ceil(activeJob.estimated_remaining_seconds)}s</strong></span>
                  ) : (
                    <span>{activeJob.status === "completed" ? "All items synthesized" : "0s"}</span>
                  )}
                </div>
              </div>
            </div>

            {/* Error banner if present */}
            {activeJob.error && (
              <div className="p-3 rounded-xl bg-rose-50 border border-rose-200 text-rose-800 text-xs flex items-center gap-2">
                <AlertCircle className="w-4 h-4 text-rose-600 shrink-0" />
                <span><strong>Generation Error:</strong> {activeJob.error}</span>
              </div>
            )}
          </div>
        )}

        {/* Filter & Roadmap Controls Bar */}
        <div className="bg-white border border-slate-200/80 rounded-2xl p-4 shadow-sm flex flex-col md:flex-row items-center justify-between gap-4">
          <div className="flex flex-wrap items-center gap-3 w-full md:w-auto">
            <button
              onClick={openAddWeekModal}
              className="px-4 py-2 rounded-xl text-xs font-semibold bg-indigo-600 hover:bg-indigo-700 text-white transition flex items-center gap-1.5 shadow-sm shadow-indigo-600/20"
            >
              <Plus className="w-3.5 h-3.5" />
              <span>Add Week</span>
            </button>

            <div className="flex items-center gap-2">
              <span className="text-xs text-slate-500 font-semibold whitespace-nowrap">Week:</span>
              <select
                value={selectedWeekFilter}
                onChange={(e) => setSelectedWeekFilter(e.target.value === "all" ? "all" : Number(e.target.value))}
                className="bg-slate-50 border border-slate-200 text-slate-800 text-xs rounded-xl px-3 py-2 font-medium focus:outline-none focus:border-indigo-500 focus:bg-white cursor-pointer"
              >
                <option value="all">All Weeks ({weeksTree.length})</option>
                {weeksTree.map((w) => (
                  <option key={w.id} value={w.week_number}>
                    Week {w.week_number}
                  </option>
                ))}
              </select>
            </div>

            {/* Review Queue Status Filters */}
            <div className="flex flex-wrap items-center gap-1 p-1 bg-slate-100 border border-slate-200 rounded-xl">
              <button
                type="button"
                onClick={() => setSelectedStatusFilter("all")}
                className={`px-2.5 py-1 rounded-lg text-xs font-semibold transition ${
                  selectedStatusFilter === "all" ? "bg-white text-slate-900 shadow-xs" : "text-slate-600 hover:text-slate-900"
                }`}
              >
                All Status
              </button>
              <button
                type="button"
                onClick={() => setSelectedStatusFilter("needs_content")}
                className={`px-2.5 py-1 rounded-lg text-xs font-semibold transition flex items-center gap-1 ${
                  selectedStatusFilter === "needs_content" ? "bg-amber-600 text-white shadow-xs" : "text-amber-700 hover:text-amber-900"
                }`}
              >
                <span>Needs Content</span>
                <span className={`text-[10px] font-mono px-1 rounded ${selectedStatusFilter === "needs_content" ? "bg-amber-800 text-white" : "bg-amber-100 text-amber-800"}`}>
                  {selectedDomain?.progress?.needs_content ?? 0}
                </span>
              </button>
              <button
                type="button"
                onClick={() => setSelectedStatusFilter("drafted")}
                className={`px-2.5 py-1 rounded-lg text-xs font-semibold transition flex items-center gap-1 ${
                  selectedStatusFilter === "drafted" ? "bg-sky-600 text-white shadow-xs" : "text-sky-700 hover:text-sky-900"
                }`}
              >
                <span>Drafted</span>
                <span className={`text-[10px] font-mono px-1 rounded ${selectedStatusFilter === "drafted" ? "bg-sky-800 text-white" : "bg-sky-100 text-sky-800"}`}>
                  {selectedDomain?.progress?.drafted ?? 0}
                </span>
              </button>
              <button
                type="button"
                onClick={() => setSelectedStatusFilter("reviewed")}
                className={`px-2.5 py-1 rounded-lg text-xs font-semibold transition flex items-center gap-1 ${
                  selectedStatusFilter === "reviewed" ? "bg-purple-600 text-white shadow-xs" : "text-purple-700 hover:text-purple-900"
                }`}
              >
                <span>Reviewed</span>
                <span className={`text-[10px] font-mono px-1 rounded ${selectedStatusFilter === "reviewed" ? "bg-purple-800 text-white" : "bg-purple-100 text-purple-800"}`}>
                  {selectedDomain?.progress?.reviewed ?? 0}
                </span>
              </button>
              <button
                type="button"
                onClick={() => setSelectedStatusFilter("published")}
                className={`px-2.5 py-1 rounded-lg text-xs font-semibold transition flex items-center gap-1 ${
                  selectedStatusFilter === "published" ? "bg-emerald-600 text-white shadow-xs" : "text-emerald-700 hover:text-emerald-900"
                }`}
              >
                <span>Published</span>
                <span className={`text-[10px] font-mono px-1 rounded ${selectedStatusFilter === "published" ? "bg-emerald-800 text-white" : "bg-emerald-100 text-emerald-800"}`}>
                  {selectedDomain?.progress?.published ?? 0}
                </span>
              </button>
            </div>
          </div>

          <div className="w-full md:w-64">
            <input
              type="text"
              placeholder="Search concepts, days, or tasks..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="w-full bg-slate-50 border border-slate-200 text-slate-800 placeholder-slate-400 text-xs rounded-xl px-3.5 py-2 focus:outline-none focus:border-indigo-500 focus:bg-white"
            />
          </div>
        </div>

        {/* Syllabus Weeks Accordion List */}
        {treeLoading ? (
          <div className="p-12 text-center text-slate-400 text-sm">Loading syllabus tree...</div>
        ) : filteredWeeks.length === 0 ? (
          <div className="p-12 text-center bg-white border border-slate-200/80 rounded-3xl text-slate-500 text-sm space-y-3 shadow-sm">
            <p>No curriculum weeks found for this domain.</p>
            <button
              onClick={openAddWeekModal}
              className="px-4 py-2 rounded-xl text-xs font-semibold bg-indigo-600 hover:bg-indigo-700 text-white transition inline-flex items-center gap-1.5 shadow-sm shadow-indigo-600/20"
            >
              <Plus className="w-3.5 h-3.5" />
              <span>Add Week 1</span>
            </button>
          </div>
        ) : (
          <div className="space-y-4">
            {filteredWeeks.map((week) => {
              const isExpanded = expandedWeeks[week.week_number] ?? false;

              return (
                <div
                  key={week.id}
                  className="bg-white border border-slate-200/80 rounded-3xl overflow-hidden shadow-sm transition"
                >
                  {/* Week Header Row */}
                  <div className="p-5 flex flex-wrap items-center justify-between gap-3 bg-white border-b border-slate-100">
                    <div
                      onClick={() => toggleWeek(week.week_number)}
                      className="flex items-center gap-3 cursor-pointer select-none flex-1 min-w-[260px]"
                    >
                      <span className="w-8 h-8 rounded-xl bg-indigo-50 border border-indigo-200 text-indigo-700 flex items-center justify-center text-xs font-bold font-mono shrink-0">
                        W{week.week_number}
                      </span>
                      <div>
                        <div className="flex items-center gap-2">
                          <h3 className="text-base font-bold text-slate-900">{week.title}</h3>
                          <span
                            className={`text-[10px] uppercase font-mono px-2 py-0.5 rounded-full font-bold ${
                              week.status === "published"
                                ? "bg-emerald-50 text-emerald-700 border border-emerald-200"
                                : "bg-amber-50 text-amber-700 border border-amber-200"
                            }`}
                          >
                            {week.status}
                          </span>
                        </div>
                        <p className="text-xs text-slate-500 line-clamp-1 mt-0.5">{week.goal}</p>
                      </div>
                    </div>

                    <div className="flex items-center gap-2">
                      <button
                        onClick={(e) => {
                          e.stopPropagation();
                          handleOpenPublishModal("week", week.id, `Week ${week.week_number}: ${week.title}`, week.week_number);
                        }}
                        title={`Validate gating criteria and publish Week ${week.week_number}`}
                        className={`px-3 py-1.5 rounded-xl text-xs font-semibold transition flex items-center gap-1.5 shadow-xs ${
                          week.status === "published"
                            ? "bg-slate-50 hover:bg-slate-100 text-emerald-700 border border-emerald-200"
                            : "bg-emerald-600 hover:bg-emerald-700 text-white shadow-emerald-600/20"
                        }`}
                      >
                        <Rocket className="w-3.5 h-3.5" />
                        <span>{week.status === "published" ? "Re-publish Week" : "Publish Week"}</span>
                      </button>

                      <button
                        onClick={() => openAddDayModal(week)}
                        className="px-3 py-1.5 rounded-xl bg-emerald-50 hover:bg-emerald-100 text-emerald-700 text-xs font-semibold border border-emerald-200 transition flex items-center gap-1 shadow-xs"
                      >
                        <Plus className="w-3.5 h-3.5" />
                        <span>Add Day</span>
                      </button>

                      <button
                        onClick={(e) => {
                          e.stopPropagation();
                          openEstimateModal("week", week.id);
                        }}
                        className="px-3 py-1.5 rounded-xl bg-amber-50 hover:bg-amber-100 text-amber-800 text-xs font-semibold border border-amber-200 transition flex items-center gap-1 shadow-xs"
                        title={`Batch synthesize drafted lessons for Week ${week.week_number}`}
                      >
                        <Zap className="w-3.5 h-3.5" />
                        <span>Generate Week</span>
                      </button>

                      <button
                        onClick={() => openEditor("week", week)}
                        className="px-3 py-1.5 rounded-xl bg-slate-50 hover:bg-slate-100 text-slate-700 text-xs font-semibold border border-slate-200 transition flex items-center gap-1.5 shadow-xs"
                      >
                        <Edit2 className="w-3.5 h-3.5 text-slate-500" />
                        <span>Edit</span>
                      </button>

                      <button
                        onClick={() =>
                          setConfirmDeleteTarget({
                            type: "week",
                            id: week.id,
                            title: `Week ${week.week_number} (${week.title})`,
                          })
                        }
                        className="p-1.5 rounded-xl text-rose-600 hover:bg-rose-50 text-xs transition border border-rose-200 shadow-xs"
                        title="Delete Week"
                      >
                        <Trash2 className="w-3.5 h-3.5" />
                      </button>

                      <button
                        onClick={() => toggleWeek(week.week_number)}
                        className="p-1.5 rounded-xl text-slate-500 hover:text-slate-900 hover:bg-slate-100 text-xs transition"
                      >
                        {isExpanded ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
                      </button>
                    </div>
                  </div>

                  {/* Expanded Days Content */}
                  {isExpanded && (
                    <div className="p-4 sm:p-6 space-y-6 bg-slate-50/50">
                      {week.days.length === 0 ? (
                        <div className="p-8 text-center bg-white border border-slate-200/80 rounded-2xl text-slate-500 text-xs space-y-2 shadow-xs">
                          <p>No days created in Week {week.week_number} yet.</p>
                          <button
                            onClick={() => openAddDayModal(week)}
                            className="px-3 py-1.5 rounded-lg bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-semibold"
                          >
                            + Add Day 1
                          </button>
                        </div>
                      ) : (
                        week.days.map((day) => (
                          <div
                            key={day.id}
                            className="bg-white border border-slate-200/80 rounded-2xl p-5 space-y-4 shadow-xs"
                          >
                            {/* Day Title Row */}
                            <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 pb-3">
                              <div className="flex items-center gap-2.5">
                                <span className="text-[11px] font-mono font-bold uppercase px-2 py-0.5 rounded-md bg-slate-100 text-slate-700 border border-slate-200">
                                  Day {day.day_number}
                                </span>
                                <h4 className="text-sm sm:text-base font-bold text-slate-900">{day.title}</h4>
                                <span className={`text-[10px] font-mono font-bold uppercase px-2 py-0.5 rounded-md ${
                                  day.day_type === "project" ? "bg-emerald-50 text-emerald-700 border border-emerald-200" :
                                  day.day_type === "revision" ? "bg-purple-50 text-purple-700 border border-purple-200" :
                                  "bg-blue-50 text-blue-700 border border-blue-200"
                                }`}>
                                  {day.day_type || "learn"}
                                </span>
                                <span className="text-[11px] text-slate-500 font-mono">
                                  ({day.estimated_minutes}m)
                                </span>
                              </div>

                              <div className="flex items-center gap-2">
                                <button
                                  onClick={() => openAddConceptModal(day)}
                                  className="px-2.5 py-1 rounded-lg bg-indigo-50 hover:bg-indigo-100 text-indigo-700 text-xs font-semibold border border-indigo-200 transition flex items-center gap-1 shadow-xs"
                                >
                                  <Plus className="w-3.5 h-3.5" />
                                  <span>Add Topic</span>
                                </button>

                                <button
                                  onClick={() => openAddTaskModal(day)}
                                  className="px-2.5 py-1 rounded-lg bg-emerald-50 hover:bg-emerald-100 text-emerald-700 text-xs font-semibold border border-emerald-200 transition flex items-center gap-1 shadow-xs"
                                >
                                  <Plus className="w-3.5 h-3.5" />
                                  <span>Add Drill</span>
                                </button>

                                <button
                                  onClick={() => openEditor("day", day)}
                                  className="px-2.5 py-1 rounded-lg bg-slate-50 hover:bg-slate-100 text-slate-700 text-xs font-medium border border-slate-200 transition flex items-center gap-1 shadow-xs"
                                >
                                  <Edit2 className="w-3.5 h-3.5 text-slate-500" />
                                  <span>Edit</span>
                                </button>

                                <button
                                  onClick={() =>
                                    setConfirmDeleteTarget({
                                      type: "day",
                                      id: day.id,
                                      parentId: week.id,
                                      title: `Day ${day.day_number} (${day.title})`,
                                    })
                                  }
                                  className="p-1 rounded-lg text-rose-600 hover:bg-rose-50 text-xs transition border border-rose-200 shadow-xs"
                                  title="Delete Day"
                                >
                                  <Trash2 className="w-3.5 h-3.5" />
                                </button>
                              </div>
                            </div>

                            {/* Concepts / Topics Cards Grid */}
                            <div className="space-y-2">
                              <span className="text-[11px] font-bold uppercase tracking-wider text-slate-500 block">
                                Core Topics (10-Part Textbook Chapters):
                              </span>

                              {day.concepts.length === 0 ? (
                                <p className="text-xs text-slate-400 italic">No topics created for this day yet.</p>
                              ) : (
                                <div className="grid gap-3 sm:grid-cols-3">
                                  {day.concepts.map((concept) => (
                                    <div
                                      key={concept.id}
                                      className="p-3.5 rounded-xl bg-slate-50/60 border border-slate-200/90 hover:border-indigo-300 hover:bg-white text-left transition group space-y-2.5 shadow-xs relative flex flex-col justify-between"
                                    >
                                      <div className="space-y-2">
                                        <div className="flex items-center justify-between text-[10px]">
                                          <div className="flex items-center gap-1.5 flex-wrap">
                                            <span className="font-mono text-indigo-700 font-bold uppercase">
                                              Topic {concept.order_index}
                                            </span>
                                            <span className={`px-1.5 py-0.5 rounded text-[9px] font-mono font-bold uppercase ${
                                              concept.tier === "essential" ? "bg-cyan-50 text-cyan-700 border border-cyan-200" :
                                              concept.tier === "deep" ? "bg-fuchsia-50 text-fuchsia-700 border border-fuchsia-200" :
                                              "bg-indigo-50 text-indigo-700 border border-indigo-200"
                                            }`}>
                                              {concept.tier || "standard"}
                                            </span>
                                          </div>
                                          <div className="flex items-center gap-1.5">
                                            <span className="text-slate-500 font-mono flex items-center gap-1">
                                              <Clock className="w-3 h-3 text-slate-400" />
                                              {concept.estimated_minutes}m
                                            </span>
                                            <button
                                              type="button"
                                              onClick={(e) => {
                                                e.stopPropagation();
                                                setConfirmDeleteTarget({
                                                  type: "concept",
                                                  id: concept.id,
                                                  parentId: day.id,
                                                  title: concept.title,
                                                });
                                              }}
                                              className="text-slate-400 hover:text-rose-600 text-xs transition p-0.5"
                                              title="Delete Topic"
                                            >
                                              <X className="w-3.5 h-3.5" />
                                            </button>
                                          </div>
                                        </div>

                                        <h5
                                          onClick={() => openEditor("concept", concept)}
                                          className="text-xs sm:text-sm font-bold text-slate-900 group-hover:text-indigo-600 transition line-clamp-2 cursor-pointer"
                                        >
                                          {concept.title}
                                        </h5>

                                        <div className="flex flex-wrap items-center gap-1.5 text-[9px] font-mono">
                                          <span className={`px-1.5 py-0.5 rounded font-bold uppercase ${
                                            concept.status === "needs_content" ? "bg-amber-50 text-amber-700 border border-amber-200" :
                                            concept.status === "drafted" ? "bg-sky-50 text-sky-700 border border-sky-200" :
                                            concept.status === "reviewed" ? "bg-purple-50 text-purple-700 border border-purple-200" :
                                            "bg-emerald-50 text-emerald-700 border border-emerald-200"
                                          }`}>
                                            {concept.status?.replace("_", " ") || "published"}
                                          </span>

                                          <span className={`px-1.5 py-0.5 rounded ${
                                            concept.visual_needed !== false ? "bg-blue-50 text-blue-700 border border-blue-200" : "bg-slate-100 text-slate-600 border border-slate-200"
                                          }`}>
                                            {concept.visual_needed !== false ? "Visual" : "No Visual"}
                                          </span>

                                          {concept.shared_from_concept_id && (
                                            <span className="px-1.5 py-0.5 rounded bg-violet-50 text-violet-700 border border-violet-200 truncate max-w-[130px]" title={`Shared from: ${concept.shared_from_title || concept.shared_from_concept_id}`}>
                                              Shared: {concept.shared_from_title ? concept.shared_from_title : "Linked"}
                                            </span>
                                          )}
                                        </div>

                                        {concept.reviewer_note && (
                                          <div className="p-1.5 rounded-lg bg-amber-50 border border-amber-200 text-[10px] text-amber-800 line-clamp-2" title={`Reviewer Feedback: ${concept.reviewer_note}`}>
                                            <span className="font-bold text-amber-900">Note:</span> {concept.reviewer_note}
                                          </div>
                                        )}
                                      </div>

                                      <div className="flex flex-wrap items-center justify-between pt-2 border-t border-slate-100 gap-1 text-[10px]">
                                        <div className="flex flex-wrap items-center gap-1">
                                          <button
                                            type="button"
                                            onClick={(e) => {
                                              e.stopPropagation();
                                              handleOpenReview(concept);
                                            }}
                                            className={`px-2 py-0.5 rounded font-bold text-[10px] transition flex items-center gap-1 border ${
                                              concept.status === "reviewed"
                                                ? "bg-purple-50 hover:bg-purple-100 text-purple-700 border-purple-200"
                                                : concept.status === "drafted"
                                                ? "bg-sky-600 hover:bg-sky-700 text-white border-sky-600 shadow-xs"
                                                : "bg-slate-50 hover:bg-slate-100 text-slate-700 border-slate-200"
                                            }`}
                                            title="Open 10-part lesson review queue drawer & quality check inspection"
                                          >
                                            <FileText className="w-3 h-3" />
                                            <span>Review</span>
                                          </button>

                                          {concept.status === "needs_content" ? (
                                            <button
                                              type="button"
                                              onClick={(e) => {
                                                e.stopPropagation();
                                                openEstimateModal("concept", null, [concept.id]);
                                              }}
                                              className="px-2 py-0.5 rounded bg-amber-50 hover:bg-amber-100 text-amber-800 font-semibold border border-amber-200 transition flex items-center gap-1 text-[10px]"
                                              title="Synthesize 10-part lesson content for this concept"
                                            >
                                              <Zap className="w-3 h-3" />
                                              <span>Generate</span>
                                            </button>
                                          ) : (
                                            <>
                                              <button
                                                type="button"
                                                onClick={(e) => {
                                                  e.stopPropagation();
                                                  handleOpenQualityChecks(concept);
                                                }}
                                                className="px-2 py-0.5 rounded bg-slate-50 hover:bg-slate-100 text-slate-700 font-semibold border border-slate-200 transition flex items-center gap-1 text-[10px]"
                                                title="Inspect automated quality checks (required fields, URLs, reading time, uniqueness)"
                                              >
                                                <Search className="w-3 h-3 text-slate-500" />
                                                <span>Checks</span>
                                              </button>

                                              <button
                                                type="button"
                                                onClick={(e) => {
                                                  e.stopPropagation();
                                                  openEstimateModal("concept", null, [concept.id]);
                                                }}
                                                className="px-2 py-0.5 rounded bg-sky-50 hover:bg-sky-100 text-sky-700 font-semibold border border-sky-200 transition flex items-center gap-1 text-[10px]"
                                                title="Regenerate lesson content for this concept"
                                              >
                                                <RotateCcw className="w-3 h-3" />
                                                <span>Regen</span>
                                              </button>
                                            </>
                                          )}

                                          <button
                                            type="button"
                                            onClick={() => openLinkSharedModal(concept)}
                                            className="px-2 py-0.5 rounded bg-slate-50 hover:bg-slate-100 text-slate-700 font-semibold border border-slate-200 transition flex items-center gap-1 text-[10px]"
                                          >
                                            <Copy className="w-3 h-3 text-slate-500" />
                                            <span>{concept.shared_from_concept_id ? "Shared" : "Link"}</span>
                                          </button>
                                        </div>

                                        <button
                                          type="button"
                                          onClick={() => openEditor("concept", concept)}
                                          className="text-indigo-600 hover:text-indigo-800 font-bold group-hover:translate-x-0.5 transition flex items-center gap-0.5"
                                        >
                                          <span>Edit</span>
                                          <ArrowRight className="w-3 h-3" />
                                        </button>
                                      </div>
                                    </div>
                                  ))}
                                </div>
                              )}
                            </div>

                            {/* Day Tasks Row */}
                            {day.tasks.length > 0 && (
                              <div className="pt-2 border-t border-slate-100">
                                <span className="text-[11px] font-bold uppercase tracking-wider text-slate-500 block mb-2">
                                  Day Challenges &amp; Practice Drills:
                                </span>
                                <div className="space-y-2">
                                  {day.tasks.map((task) => {
                                    const isNotepad =
                                      task.task_type === "short_explanation" ||
                                      task.task_type === "notepad" ||
                                      task.task_type === "written" ||
                                      (!task.expected_output && !task.starter_code);
                                    return (
                                      <div
                                        key={task.id}
                                        className="p-3 rounded-xl bg-slate-50/60 border border-slate-200/90 hover:border-slate-300 hover:bg-white transition flex flex-wrap items-center justify-between gap-3 group shadow-xs"
                                      >
                                        <div
                                          onClick={() => openEditor("task", task)}
                                          className="space-y-0.5 flex-1 min-w-[200px] cursor-pointer"
                                        >
                                          <div className="flex items-center gap-2">
                                            {isNotepad ? (
                                              <FileText className="w-3.5 h-3.5 text-amber-600 shrink-0" />
                                            ) : (
                                              <Code className="w-3.5 h-3.5 text-emerald-600 shrink-0" />
                                            )}
                                            <span className="text-xs font-bold text-slate-900 group-hover:text-indigo-600 transition">
                                              {task.title}
                                            </span>
                                            <span
                                              className={`px-1.5 py-0.5 rounded text-[10px] font-mono font-bold border ${
                                                isNotepad
                                                  ? "bg-amber-50 border-amber-200 text-amber-700"
                                                  : "bg-emerald-50 border-emerald-200 text-emerald-700"
                                              }`}
                                            >
                                              {isNotepad ? "NOTEPAD" : "CODE"}
                                            </span>
                                          </div>
                                          <MarkdownRenderer content={task.statement} compact className="mt-1 text-slate-600 max-h-24 overflow-y-auto pr-1" />
                                        </div>

                                        <div className="flex items-center gap-3">
                                          <button
                                            onClick={() => openEditor("task", task)}
                                            className={`text-xs font-semibold flex items-center gap-1 transition ${
                                              isNotepad ? "text-amber-700 hover:text-amber-800" : "text-emerald-700 hover:text-emerald-800"
                                            }`}
                                          >
                                            <span>{isNotepad ? "Edit Written Challenge" : "Edit Code Challenge"}</span>
                                            <ArrowRight className="w-3 h-3" />
                                          </button>

                                          <button
                                            onClick={() =>
                                              setConfirmDeleteTarget({
                                                type: "task",
                                                id: task.id,
                                                parentId: day.id,
                                                title: task.title,
                                              })
                                            }
                                            className="text-slate-400 hover:text-rose-600 text-xs transition p-1"
                                            title="Delete Task"
                                          >
                                            <Trash2 className="w-3.5 h-3.5" />
                                          </button>
                                        </div>
                                      </div>
                                    );
                                  })}
                                </div>
                              </div>
                            )}
                          </div>
                        ))
                      )}
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        )}
      </section>

      {/* ------------------------------------------------------------- */}
      {/* Create Domain Modal */}
      {/* ------------------------------------------------------------- */}
      {isCreateDomainOpen && (
        <div className="fixed inset-0 z-50 overflow-y-auto bg-slate-900/40 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white border border-slate-200 w-full max-w-lg rounded-3xl p-6 shadow-xl space-y-5 animate-in zoom-in-95 duration-150">
            <div className="flex items-center justify-between border-b border-slate-100 pb-3">
              <div>
                <span className="text-[10px] uppercase font-bold text-emerald-700 tracking-wider">
                  Domain Governance
                </span>
                <h3 className="text-lg font-bold text-slate-900">Create New Engineering Domain</h3>
              </div>
              <button
                onClick={() => setIsCreateDomainOpen(false)}
                className="text-slate-400 hover:text-slate-600 p-1 rounded-lg hover:bg-slate-100 transition"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            <form onSubmit={handleCreateDomain} className="space-y-4 text-xs sm:text-sm">
              {createDomainError && (
                <AlertBanner variant="error" onDismiss={() => setCreateDomainError(null)}>
                  {createDomainError}
                </AlertBanner>
              )}
              <div className="space-y-1">
                <label className="font-bold text-slate-700 uppercase text-[11px] tracking-wider block">
                  Domain Name
                </label>
                <input
                  type="text"
                  required
                  placeholder="e.g. Mobile App Developer, DevOps Engineer"
                  value={createDomainData.name}
                  onChange={(e) => setCreateDomainData({ ...createDomainData, name: e.target.value })}
                  className="w-full bg-slate-50 border border-slate-200 text-slate-900 rounded-xl p-3 focus:outline-none focus:border-emerald-500 focus:bg-white font-semibold"
                />
              </div>

              <div className="space-y-1">
                <label className="font-bold text-slate-700 uppercase text-[11px] tracking-wider block">
                  Description &amp; Industry Scope
                </label>
                <textarea
                  required
                  rows={3}
                  placeholder="Comprehensive career roadmap and curriculum focus..."
                  value={createDomainData.description}
                  onChange={(e) => setCreateDomainData({ ...createDomainData, description: e.target.value })}
                  className="w-full bg-slate-50 border border-slate-200 text-slate-800 rounded-xl p-3 focus:outline-none focus:border-emerald-500 focus:bg-white leading-relaxed"
                />
              </div>

              <div className="space-y-1">
                <label className="font-bold text-slate-700 uppercase text-[11px] tracking-wider block">
                  Initial Core Skills (Comma-separated)
                </label>
                <input
                  type="text"
                  placeholder="e.g. React Native, Flutter, Swift, Kotlin"
                  value={createDomainData.skills}
                  onChange={(e) => setCreateDomainData({ ...createDomainData, skills: e.target.value })}
                  className="w-full bg-slate-50 border border-slate-200 text-slate-800 rounded-xl p-3 focus:outline-none focus:border-emerald-500 focus:bg-white font-mono text-xs"
                />
              </div>

              <div className="flex items-center justify-end gap-3 pt-3 border-t border-slate-100">
                <button
                  type="button"
                  onClick={() => setIsCreateDomainOpen(false)}
                  className="px-4 py-2 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-700 font-semibold text-xs transition"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={saving}
                  className="px-5 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-semibold text-xs transition shadow-sm disabled:opacity-50 flex items-center gap-1.5"
                >
                  <Plus className="w-3.5 h-3.5" />
                  <span>{saving ? "Creating..." : "Create Domain"}</span>
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* ------------------------------------------------------------- */}
      {/* Edit Domain Modal */}
      {/* ------------------------------------------------------------- */}
      {isEditDomainOpen && selectedDomain && (
        <div className="fixed inset-0 z-50 overflow-y-auto bg-slate-900/40 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white border border-slate-200 w-full max-w-lg rounded-3xl p-6 shadow-xl space-y-5 animate-in zoom-in-95 duration-150">
            <div className="flex items-center justify-between border-b border-slate-100 pb-3">
              <div>
                <span className="text-[10px] uppercase font-bold text-indigo-700 tracking-wider">
                  Domain Governance
                </span>
                <h3 className="text-lg font-bold text-slate-900">Edit Domain Details</h3>
              </div>
              <button
                onClick={() => setIsEditDomainOpen(false)}
                className="text-slate-400 hover:text-slate-600 p-1 rounded-lg hover:bg-slate-100 transition"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            <form onSubmit={handleUpdateDomain} className="space-y-4 text-xs sm:text-sm">
              {editDomainError && (
                <AlertBanner variant="error" onDismiss={() => setEditDomainError(null)}>
                  {editDomainError}
                </AlertBanner>
              )}
              <div className="space-y-1">
                <label className="font-bold text-slate-700 uppercase text-[11px] tracking-wider block">
                  Domain Name
                </label>
                <input
                  type="text"
                  required
                  value={editDomainData.name}
                  onChange={(e) => setEditDomainData({ ...editDomainData, name: e.target.value })}
                  className="w-full bg-slate-50 border border-slate-200 text-slate-900 rounded-xl p-3 focus:outline-none focus:border-indigo-500 focus:bg-white font-semibold"
                />
              </div>

              <div className="space-y-1">
                <label className="font-bold text-slate-700 uppercase text-[11px] tracking-wider block">
                  Description
                </label>
                <textarea
                  rows={4}
                  value={editDomainData.description}
                  onChange={(e) => setEditDomainData({ ...editDomainData, description: e.target.value })}
                  className="w-full bg-slate-50 border border-slate-200 text-slate-800 rounded-xl p-3 focus:outline-none focus:border-indigo-500 focus:bg-white leading-relaxed"
                />
              </div>

              <div className="flex items-center justify-end gap-3 pt-3 border-t border-slate-100">
                <button
                  type="button"
                  onClick={() => setIsEditDomainOpen(false)}
                  className="px-4 py-2 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-700 font-semibold text-xs transition"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={saving}
                  className="px-5 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-700 text-white font-semibold text-xs transition shadow-sm disabled:opacity-50 flex items-center gap-1.5"
                >
                  <Check className="w-3.5 h-3.5" />
                  <span>{saving ? "Updating..." : "Save Changes"}</span>
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* ------------------------------------------------------------- */}
      {/* Delete Domain Safety Modal */}
      {/* ------------------------------------------------------------- */}
      {isDeleteDomainOpen && selectedDomain && (
        <div className="fixed inset-0 z-50 overflow-y-auto bg-slate-900/40 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white border border-rose-200 w-full max-w-lg rounded-3xl p-6 shadow-xl space-y-5 animate-in zoom-in-95 duration-150">
            <div className="flex items-center justify-between border-b border-slate-100 pb-3">
              <div>
                <span className="text-[10px] uppercase font-bold text-rose-700 tracking-wider flex items-center gap-1">
                  <AlertTriangle className="w-3.5 h-3.5" />
                  Danger Zone
                </span>
                <h3 className="text-lg font-bold text-slate-900">Delete Domain: {selectedDomain.name}</h3>
              </div>
              <button
                onClick={() => setIsDeleteDomainOpen(false)}
                className="text-slate-400 hover:text-slate-600 p-1 rounded-lg hover:bg-slate-100 transition"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            <div className="bg-rose-50 border border-rose-200 rounded-2xl p-4 space-y-2 text-xs text-rose-900">
              <p className="font-bold">This is an irreversible administrative action:</p>
              <ul className="list-disc pl-4 space-y-1 text-rose-800">
                <li>Permanently removes all <strong>{selectedDomain.total_weeks} weeks</strong>, <strong>{selectedDomain.total_days} days</strong>, <strong>{selectedDomain.total_concepts} topics</strong>, and <strong>{selectedDomain.total_tasks} coding tasks</strong>.</li>
                <li>Safely detaches <strong>{selectedDomain.enrolled_students} enrolled student profile(s)</strong> without deleting student accounts.</li>
              </ul>
            </div>

            {deleteDomainError && (
              <AlertBanner variant="error" onDismiss={() => setDeleteDomainError(null)}>
                {deleteDomainError}
              </AlertBanner>
            )}

            <div className="space-y-1.5 text-xs">
              <label className="font-bold text-slate-700 block">
                Type <span className="font-mono text-rose-700 font-extrabold">{selectedDomain.name}</span> to confirm deletion:
              </label>
              <input
                type="text"
                placeholder={selectedDomain.name}
                value={deleteDomainConfirmText}
                onChange={(e) => setDeleteDomainConfirmText(e.target.value)}
                className="w-full bg-slate-50 border border-slate-200 text-slate-900 rounded-xl p-3 focus:outline-none focus:border-rose-500 focus:bg-white font-mono text-sm"
              />
            </div>

            <div className="flex items-center justify-end gap-3 pt-3 border-t border-slate-100">
              <button
                type="button"
                onClick={() => setIsDeleteDomainOpen(false)}
                className="px-4 py-2 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-700 font-semibold text-xs transition"
              >
                Cancel
              </button>
              <button
                type="button"
                disabled={saving || deleteDomainConfirmText.trim() !== selectedDomain.name.trim()}
                onClick={handleDeleteDomain}
                className="px-5 py-2.5 rounded-xl bg-rose-600 hover:bg-rose-700 text-white font-semibold text-xs transition shadow-sm disabled:opacity-40 flex items-center gap-1.5"
              >
                <Trash2 className="w-3.5 h-3.5" />
                <span>{saving ? "Deleting Domain..." : "Confirm Delete Domain"}</span>
              </button>
            </div>
          </div>
        </div>
      )}

      {/* ------------------------------------------------------------- */}
      {/* Add Week Modal */}
      {/* ------------------------------------------------------------- */}
      {isAddWeekOpen && (
        <div className="fixed inset-0 z-50 overflow-y-auto bg-slate-900/40 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white border border-slate-200 w-full max-w-lg rounded-3xl p-6 shadow-xl space-y-5 animate-in zoom-in-95 duration-150">
            <div className="flex items-center justify-between border-b border-slate-100 pb-3">
              <div>
                <span className="text-[10px] uppercase font-bold text-indigo-700 tracking-wider">
                  Roadmap Structure
                </span>
                <h3 className="text-lg font-bold text-slate-900">Add Curriculum Week</h3>
              </div>
              <button
                onClick={() => setIsAddWeekOpen(false)}
                className="text-slate-400 hover:text-slate-600 p-1 rounded-lg hover:bg-slate-100 transition"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            <form onSubmit={handleAddWeek} className="space-y-4 text-xs sm:text-sm">
              {addWeekError && (
                <AlertBanner variant="error" onDismiss={() => setAddWeekError(null)}>
                  {addWeekError}
                </AlertBanner>
              )}
              <div className="grid grid-cols-2 gap-3">
                <div className="space-y-1">
                  <label className="font-bold text-slate-700 uppercase text-[11px] tracking-wider block">
                    Week Number
                  </label>
                  <input
                    type="number"
                    min={1}
                    required
                    value={addWeekData.week_number}
                    onChange={(e) => setAddWeekData({ ...addWeekData, week_number: Number(e.target.value) })}
                    className="w-full bg-slate-50 border border-slate-200 text-slate-900 rounded-xl p-3 focus:outline-none focus:border-indigo-500 focus:bg-white font-mono"
                  />
                </div>

                <div className="space-y-1">
                  <label className="font-bold text-slate-700 uppercase text-[11px] tracking-wider block">
                    Initial Status
                  </label>
                  <select
                    value={addWeekData.status}
                    onChange={(e) => setAddWeekData({ ...addWeekData, status: e.target.value })}
                    className="w-full bg-slate-50 border border-slate-200 text-slate-800 rounded-xl p-3 focus:outline-none focus:border-indigo-500 focus:bg-white font-mono"
                  >
                    <option value="published">Published</option>
                    <option value="draft">Draft</option>
                  </select>
                </div>
              </div>

              <div className="space-y-1">
                <label className="font-bold text-slate-700 uppercase text-[11px] tracking-wider block">
                  Week Title
                </label>
                <input
                  type="text"
                  required
                  placeholder="e.g. Week 1: Foundational Architecture & Networking"
                  value={addWeekData.title}
                  onChange={(e) => setAddWeekData({ ...addWeekData, title: e.target.value })}
                  className="w-full bg-slate-50 border border-slate-200 text-slate-900 rounded-xl p-3 focus:outline-none focus:border-indigo-500 focus:bg-white font-semibold"
                />
              </div>

              <div className="space-y-1">
                <label className="font-bold text-slate-700 uppercase text-[11px] tracking-wider block">
                  Educational Goal
                </label>
                <textarea
                  required
                  rows={3}
                  placeholder="Master core algorithmic invariants, state transitions, and system trade-offs."
                  value={addWeekData.goal}
                  onChange={(e) => setAddWeekData({ ...addWeekData, goal: e.target.value })}
                  className="w-full bg-slate-50 border border-slate-200 text-slate-800 rounded-xl p-3 focus:outline-none focus:border-indigo-500 focus:bg-white leading-relaxed"
                />
              </div>

              <div className="flex items-center justify-end gap-3 pt-3 border-t border-slate-100">
                <button
                  type="button"
                  onClick={() => setIsAddWeekOpen(false)}
                  className="px-4 py-2 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-700 font-semibold text-xs transition"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={saving}
                  className="px-5 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-700 text-white font-semibold text-xs transition shadow-sm disabled:opacity-50 flex items-center gap-1.5"
                >
                  <Plus className="w-3.5 h-3.5" />
                  <span>{saving ? "Adding..." : "Add Week"}</span>
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* ------------------------------------------------------------- */}
      {/* Add Day Modal */}
      {/* ------------------------------------------------------------- */}
      {isAddDayOpen && (
        <div className="fixed inset-0 z-50 overflow-y-auto bg-slate-900/40 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white border border-slate-200 w-full max-w-lg rounded-3xl p-6 shadow-xl space-y-5 animate-in zoom-in-95 duration-150">
            <div className="flex items-center justify-between border-b border-slate-100 pb-3">
              <div>
                <span className="text-[10px] uppercase font-bold text-emerald-700 tracking-wider">
                  Daily Drills
                </span>
                <h3 className="text-lg font-bold text-slate-900">Add Curriculum Day</h3>
              </div>
              <button
                onClick={() => setIsAddDayOpen(false)}
                className="text-slate-400 hover:text-slate-600 p-1 rounded-lg hover:bg-slate-100 transition"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            <form onSubmit={handleAddDay} className="space-y-4 text-xs sm:text-sm">
              {addDayError && (
                <AlertBanner variant="error" onDismiss={() => setAddDayError(null)}>
                  {addDayError}
                </AlertBanner>
              )}
              <div className="grid grid-cols-2 gap-3">
                <div className="space-y-1">
                  <label className="font-bold text-slate-700 uppercase text-[11px] tracking-wider block">
                    Day Number (1-7)
                  </label>
                  <input
                    type="number"
                    min={1}
                    max={7}
                    required
                    value={addDayData.day_number}
                    onChange={(e) => setAddDayData({ ...addDayData, day_number: Number(e.target.value) })}
                    className="w-full bg-slate-50 border border-slate-200 text-slate-900 rounded-xl p-3 focus:outline-none focus:border-emerald-500 focus:bg-white font-mono"
                  />
                </div>

                <div className="space-y-1">
                  <label className="font-bold text-slate-700 uppercase text-[11px] tracking-wider block">
                    Estimated Time (Minutes)
                  </label>
                  <input
                    type="number"
                    min={15}
                    max={480}
                    required
                    value={addDayData.estimated_minutes}
                    onChange={(e) => setAddDayData({ ...addDayData, estimated_minutes: Number(e.target.value) })}
                    className="w-full bg-slate-50 border border-slate-200 text-slate-900 rounded-xl p-3 focus:outline-none focus:border-emerald-500 focus:bg-white font-mono"
                  />
                </div>
              </div>

              <div className="space-y-1">
                <label className="font-bold text-slate-700 uppercase text-[11px] tracking-wider block">
                  Day Title
                </label>
                <input
                  type="text"
                  required
                  placeholder="e.g. Day 1: Memory Models & Execution Context"
                  value={addDayData.title}
                  onChange={(e) => setAddDayData({ ...addDayData, title: e.target.value })}
                  className="w-full bg-slate-50 border border-slate-200 text-slate-900 rounded-xl p-3 focus:outline-none focus:border-emerald-500 focus:bg-white font-semibold"
                />
              </div>

              <div className="space-y-1">
                <label className="font-bold text-slate-700 uppercase text-[11px] tracking-wider block">
                  Day Learning Focus
                </label>
                <textarea
                  required
                  rows={3}
                  placeholder="Focus on concrete mechanics, line-by-line code anatomy, and edge-case testing."
                  value={addDayData.goal}
                  onChange={(e) => setAddDayData({ ...addDayData, goal: e.target.value })}
                  className="w-full bg-slate-50 border border-slate-200 text-slate-800 rounded-xl p-3 focus:outline-none focus:border-emerald-500 focus:bg-white leading-relaxed"
                />
              </div>

              <div className="flex items-center justify-end gap-3 pt-3 border-t border-slate-100">
                <button
                  type="button"
                  onClick={() => setIsAddDayOpen(false)}
                  className="px-4 py-2 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-700 font-semibold text-xs transition"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={saving}
                  className="px-5 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-semibold text-xs transition shadow-sm disabled:opacity-50 flex items-center gap-1.5"
                >
                  <Plus className="w-3.5 h-3.5" />
                  <span>{saving ? "Adding..." : "Add Day"}</span>
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* ------------------------------------------------------------- */}
      {/* Add Concept Modal */}
      {/* ------------------------------------------------------------- */}
      {isAddConceptOpen && (
        <div className="fixed inset-0 z-50 overflow-y-auto bg-slate-900/40 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white border border-slate-200 w-full max-w-2xl max-h-[92vh] flex flex-col rounded-3xl shadow-xl overflow-hidden animate-in zoom-in-95 duration-150">
            <div className="flex items-center justify-between border-b border-slate-100 p-6 pb-4 bg-white sticky top-0 z-10">
              <div>
                <span className="text-[10px] uppercase font-bold text-indigo-700 tracking-wider">
                  Textbook Curriculum Builder
                </span>
                <h3 className="text-lg font-bold text-slate-900">Add Master Concept Topic</h3>
              </div>
              <button
                onClick={() => setIsAddConceptOpen(false)}
                className="text-slate-400 hover:text-slate-600 p-1 rounded-lg hover:bg-slate-100 transition"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            <form onSubmit={handleAddConcept} className="flex-1 overflow-y-auto p-6 space-y-5 text-xs sm:text-sm">
              {addConceptError && (
                <AlertBanner variant="error" onDismiss={() => setAddConceptError(null)}>
                  {addConceptError}
                </AlertBanner>
              )}
              <div className="space-y-1">
                <label className="font-bold text-slate-700 uppercase text-[11px] tracking-wider block">
                  Concept Title
                </label>
                <input
                  type="text"
                  required
                  placeholder="e.g. Asynchronous Event Loop Invariants or Learning objectives"
                  value={addConceptData.title}
                  onChange={(e) => setAddConceptData({ ...addConceptData, title: e.target.value })}
                  className="w-full bg-slate-50 border border-slate-200 text-slate-900 rounded-xl p-3 focus:outline-none focus:border-indigo-500 focus:bg-white font-semibold"
                />
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div className="space-y-1">
                  <label className="font-bold text-slate-700 uppercase text-[11px] tracking-wider block">
                    Estimated Time (Minutes)
                  </label>
                  <input
                    type="number"
                    min={5}
                    max={120}
                    required
                    value={addConceptData.estimated_minutes}
                    onChange={(e) => setAddConceptData({ ...addConceptData, estimated_minutes: Number(e.target.value) })}
                    className="w-full bg-slate-50 border border-slate-200 text-slate-900 rounded-xl p-3 focus:outline-none focus:border-indigo-500 focus:bg-white font-mono"
                  />
                </div>

                <div className="space-y-1">
                  <label className="font-bold text-slate-700 uppercase text-[11px] tracking-wider block">
                    Difficulty
                  </label>
                  <select
                    value={addConceptData.difficulty}
                    onChange={(e) => setAddConceptData({ ...addConceptData, difficulty: e.target.value })}
                    className="w-full bg-slate-50 border border-slate-200 text-slate-800 rounded-xl p-3 focus:outline-none focus:border-indigo-500 focus:bg-white font-medium cursor-pointer"
                  >
                    <option value="basic">Basic</option>
                    <option value="intermediate">Intermediate</option>
                    <option value="advanced">Advanced</option>
                  </select>
                </div>
              </div>

              {/* Authoring Mode Switch */}
              <div className="p-3 bg-slate-50 border border-slate-200 rounded-2xl space-y-2">
                <span className="text-[11px] font-bold uppercase tracking-wider text-slate-500 block">
                  Authoring Mode
                </span>
                <div className="grid grid-cols-2 gap-2">
                  <button
                    type="button"
                    onClick={() => setAddConceptMode("modular")}
                    className={`p-2.5 rounded-xl font-bold text-xs transition border flex items-center justify-center gap-1.5 ${
                      addConceptMode === "modular"
                        ? "bg-indigo-600 text-white border-indigo-600 shadow-xs"
                        : "bg-white text-slate-700 border-slate-200 hover:bg-slate-50"
                    }`}
                  >
                    <Layers className="w-3.5 h-3.5" />
                    <span>Custom Content Blocks</span>
                  </button>

                  <button
                    type="button"
                    onClick={() => setAddConceptMode("ai")}
                    className={`p-2.5 rounded-xl font-bold text-xs transition border flex items-center justify-center gap-1.5 ${
                      addConceptMode === "ai"
                        ? "bg-indigo-600 text-white border-indigo-600 shadow-xs"
                        : "bg-white text-slate-700 border-slate-200 hover:bg-slate-50"
                    }`}
                  >
                    <Sparkles className="w-3.5 h-3.5" />
                    <span>Full AI Synthesis</span>
                  </button>
                </div>
              </div>

              {addConceptMode === "modular" ? (
                /* Dynamic Content Blocks Builder */
                <div className="space-y-4">
                  <div className="p-3.5 bg-slate-50 border border-slate-200 rounded-2xl space-y-2.5">
                    <div className="flex items-center justify-between">
                      <span className="text-[11px] font-bold uppercase tracking-wider text-slate-700">
                        Topic Content Blocks ({addConceptBlocksList.length} Total):
                      </span>
                      <span className="text-[10px] text-indigo-700 font-mono font-bold">
                        Add any block type multiple times in any order
                      </span>
                    </div>
                    <p className="text-[11px] text-slate-500">
                      Click any block type below to append it. You can add multiple code blocks, notes, diagrams, etc.
                    </p>
                    <div className="flex flex-wrap gap-1.5 text-xs">
                      {[
                        { type: "notes", label: "+ Notes / Overview" },
                        { type: "subpoints", label: "+ Sub-Points" },
                        { type: "code", label: "+ Code Example" },
                        { type: "diagram", label: "+ Architecture Diagram" },
                        { type: "problem", label: "+ Worked Problem" },
                        { type: "failures", label: "+ Failures & Pitfalls" },
                        { type: "takeaways", label: "+ Takeaways" },
                        { type: "godeeper", label: "+ Go Deeper" },
                      ].map((b) => (
                        <button
                          key={b.type}
                          type="button"
                          onClick={() =>
                            setAddConceptBlocksList((prev) => [...prev, createEmptyBlock(b.type as any)])
                          }
                          className="px-3 py-1.5 rounded-xl font-semibold transition flex items-center gap-1 border text-xs bg-white text-slate-700 border-slate-200 hover:border-indigo-400 hover:text-indigo-600 hover:bg-indigo-50/50 shadow-xs"
                        >
                          <span>{b.label}</span>
                        </button>
                      ))}
                    </div>
                  </div>

                  {/* Render Dynamic Block Cards */}
                  <div className="space-y-3">
                    {addConceptBlocksList.length === 0 ? (
                      <div className="p-6 text-center border border-dashed border-slate-200 rounded-2xl text-slate-400 text-xs">
                        No content blocks added yet. Click any button above to add notes, code, diagrams, etc.
                      </div>
                    ) : (
                      addConceptBlocksList.map((block, idx) =>
                        renderBlockCard(block, idx, addConceptBlocksList, setAddConceptBlocksList)
                      )
                    )}
                  </div>
                </div>
              ) : (
                <div className="bg-indigo-50 border border-indigo-200 rounded-xl p-3.5 text-xs text-indigo-900 space-y-1">
                  <span className="font-bold flex items-center gap-1 text-indigo-700">
                    <Sparkles className="w-3.5 h-3.5" />
                    Automatic 10-Part Synthesis:
                  </span>
                  <p className="leading-relaxed text-indigo-800">
                    A complete textbook chapter (Invariants, Mechanics, Case Study, Line-by-Line Anatomy, Failure Modes, Tradeoffs, Q&amp;A, and Code Drills) will be automatically generated.
                  </p>
                </div>
              )}

              <div className="flex items-center justify-end gap-3 pt-4 border-t border-slate-100 sticky bottom-0 bg-white pb-1">
                <button
                  type="button"
                  onClick={() => setIsAddConceptOpen(false)}
                  className="px-4 py-2 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-700 font-semibold text-xs transition"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={saving}
                  className="px-5 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-700 text-white font-semibold text-xs transition shadow-sm disabled:opacity-50 flex items-center gap-1.5"
                >
                  <Plus className="w-3.5 h-3.5" />
                  <span>{saving ? "Creating..." : "Create Concept"}</span>
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* ------------------------------------------------------------- */}
      {/* Add Task Modal */}
      {/* ------------------------------------------------------------- */}
      {isAddTaskOpen && (
        <div className="fixed inset-0 z-50 overflow-y-auto bg-slate-900/40 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white border border-slate-200 w-full max-w-lg rounded-3xl p-6 shadow-xl space-y-5 animate-in zoom-in-95 duration-150">
            <div className="flex items-center justify-between border-b border-slate-100 pb-3">
              <div>
                <span className={`text-[10px] uppercase font-bold tracking-wider ${addTaskData.task_format === "notepad" ? "text-amber-700" : "text-emerald-700"}`}>
                  {addTaskData.task_format === "notepad" ? "Written Reasoning Challenge" : "Hands-On Coding Drill"}
                </span>
                <h3 className="text-lg font-bold text-slate-900">
                  {addTaskData.task_format === "notepad" ? "Add Written Notepad Challenge" : "Add Practice Coding Drill"}
                </h3>
              </div>
              <button
                onClick={() => setIsAddTaskOpen(false)}
                className="text-slate-400 hover:text-slate-600 p-1 rounded-lg hover:bg-slate-100 transition"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            {/* Challenge Format Switcher: Code vs Notepad */}
            <div className="flex items-center gap-2 p-1 bg-slate-100 border border-slate-200 rounded-2xl">
              <button
                type="button"
                onClick={() => setAddTaskData({ ...addTaskData, task_format: "code" })}
                className={`flex-1 py-2 px-3 rounded-xl font-bold text-xs transition flex items-center justify-center gap-1.5 ${
                  addTaskData.task_format === "code"
                    ? "bg-emerald-600 text-white shadow-xs"
                    : "text-slate-600 hover:text-slate-900"
                }`}
              >
                <Code className="w-3.5 h-3.5" />
                <span>Code Challenge</span>
              </button>
              <button
                type="button"
                onClick={() => setAddTaskData({ ...addTaskData, task_format: "notepad" })}
                className={`flex-1 py-2 px-3 rounded-xl font-bold text-xs transition flex items-center justify-center gap-1.5 ${
                  addTaskData.task_format === "notepad"
                    ? "bg-amber-600 text-white shadow-xs"
                    : "text-slate-600 hover:text-slate-900"
                }`}
              >
                <FileText className="w-3.5 h-3.5" />
                <span>Notepad / Written</span>
              </button>
            </div>

            <form onSubmit={handleAddTask} className="space-y-4 text-xs sm:text-sm">
              {addTaskError && (
                <AlertBanner variant="error" onDismiss={() => setAddTaskError(null)}>
                  {addTaskError}
                </AlertBanner>
              )}
              <div className="space-y-1">
                <label className="font-bold text-slate-700 uppercase text-[11px] tracking-wider block">
                  Challenge Title
                </label>
                <input
                  type="text"
                  required
                  placeholder={
                    addTaskData.task_format === "notepad"
                      ? "e.g. Distributed Lock Split-Brain Post-Mortem"
                      : "e.g. Distributed Lock Heartbeat Handler"
                  }
                  value={addTaskData.title}
                  onChange={(e) => setAddTaskData({ ...addTaskData, title: e.target.value })}
                  className="w-full bg-slate-50 border border-slate-200 text-slate-900 rounded-xl p-3 focus:outline-none focus:border-indigo-500 focus:bg-white font-semibold"
                />
              </div>

              <div className="space-y-1">
                <label className="font-bold text-slate-700 uppercase text-[11px] tracking-wider block">
                  {addTaskData.task_format === "notepad" ? "Problem Statement / Case Study Question" : "Problem Statement"}
                </label>
                <textarea
                  required
                  rows={3}
                  placeholder={
                    addTaskData.task_format === "notepad"
                      ? "Describe the production dilemma, design question, or analytical failure scenario for students to explain in their notepad..."
                      : "Implement production handler with exponential backoff and timeout handling."
                  }
                  value={addTaskData.statement}
                  onChange={(e) => setAddTaskData({ ...addTaskData, statement: e.target.value })}
                  className="w-full bg-slate-50 border border-slate-200 text-slate-800 rounded-xl p-3 focus:outline-none focus:border-indigo-500 focus:bg-white leading-relaxed"
                />
              </div>

              {addTaskData.task_format === "code" ? (
                <>
                  <div className="space-y-1">
                    <label className="font-bold text-slate-700 uppercase text-[11px] tracking-wider block">
                      Starter Code
                    </label>
                    <textarea
                      rows={3}
                      value={addTaskData.starter_code}
                      onChange={(e) => setAddTaskData({ ...addTaskData, starter_code: e.target.value })}
                      className="w-full bg-slate-50 border border-slate-300 text-slate-900 font-mono text-xs rounded-xl p-3 focus:outline-none focus:border-emerald-600 focus:ring-1 focus:ring-emerald-600/20 leading-relaxed"
                    />
                  </div>

                  <div className="grid grid-cols-2 gap-3">
                    <div className="space-y-1">
                      <label className="font-bold text-slate-700 uppercase text-[11px] tracking-wider block">
                        Expected Output
                      </label>
                      <input
                        type="text"
                        value={addTaskData.expected_output}
                        onChange={(e) => setAddTaskData({ ...addTaskData, expected_output: e.target.value })}
                        className="w-full bg-slate-50 border border-slate-200 text-slate-800 font-mono text-xs rounded-xl p-3 focus:outline-none focus:border-emerald-500 focus:bg-white"
                      />
                    </div>

                    <div className="space-y-1">
                      <label className="font-bold text-slate-700 uppercase text-[11px] tracking-wider block">
                        Verification Criteria
                      </label>
                      <input
                        type="text"
                        value={addTaskData.verification_criteria}
                        onChange={(e) => setAddTaskData({ ...addTaskData, verification_criteria: e.target.value })}
                        className="w-full bg-slate-50 border border-slate-200 text-slate-800 text-xs rounded-xl p-3 focus:outline-none focus:border-emerald-500 focus:bg-white"
                      />
                    </div>
                  </div>
                </>
              ) : (
                <>
                  <div className="space-y-1">
                    <label className="font-bold text-amber-800 uppercase text-[11px] tracking-wider block">
                      Optional Notepad Starter Prompt / Guided Sub-questions
                    </label>
                    <textarea
                      rows={3}
                      placeholder={"1. Primary Failure Mode:\n2. Architectural Fix:\n3. Resilience Tradeoffs:"}
                      value={addTaskData.starter_code}
                      onChange={(e) => setAddTaskData({ ...addTaskData, starter_code: e.target.value })}
                      className="w-full bg-slate-50 border border-slate-200 text-slate-800 rounded-xl p-3 focus:outline-none focus:border-amber-500 focus:bg-white leading-relaxed text-xs"
                    />
                  </div>

                  <div className="space-y-1">
                    <label className="font-bold text-slate-700 uppercase text-[11px] tracking-wider block">
                      Evaluation &amp; Self-Check Criteria
                    </label>
                    <textarea
                      rows={2}
                      placeholder="e.g. Student response must correctly identify network partition edge cases and quorum consensus requirements."
                      value={addTaskData.verification_criteria}
                      onChange={(e) => setAddTaskData({ ...addTaskData, verification_criteria: e.target.value })}
                      className="w-full bg-slate-50 border border-slate-200 text-slate-800 text-xs rounded-xl p-3 focus:outline-none focus:border-amber-500 focus:bg-white"
                    />
                  </div>
                </>
              )}

              <div className="flex items-center justify-end gap-3 pt-3 border-t border-slate-100">
                <button
                  type="button"
                  onClick={() => setIsAddTaskOpen(false)}
                  className="px-4 py-2 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-700 font-semibold text-xs transition"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={saving}
                  className={`px-5 py-2.5 rounded-xl font-semibold text-xs transition disabled:opacity-50 text-white shadow-sm flex items-center gap-1.5 ${
                    addTaskData.task_format === "notepad"
                      ? "bg-amber-600 hover:bg-amber-700 shadow-amber-600/20"
                      : "bg-emerald-600 hover:bg-emerald-700 shadow-emerald-600/20"
                  }`}
                >
                  <Plus className="w-3.5 h-3.5" />
                  <span>
                    {saving
                      ? "Adding..."
                      : addTaskData.task_format === "notepad"
                      ? "Add Written Challenge"
                      : "Add Code Drill"}
                  </span>
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* ------------------------------------------------------------- */}
      {/* Generic Item Deletion Confirmation Modal */}
      {/* ------------------------------------------------------------- */}
      {confirmDeleteTarget && (
        <div className="fixed inset-0 z-50 overflow-y-auto bg-slate-900/40 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white border border-rose-200 w-full max-w-md rounded-3xl p-6 shadow-xl space-y-4 animate-in zoom-in-95 duration-150">
            <div className="flex items-center justify-between border-b border-slate-100 pb-3">
              <div>
                <span className="text-[10px] uppercase font-bold text-rose-700 tracking-wider flex items-center gap-1">
                  <AlertTriangle className="w-3.5 h-3.5" />
                  Confirm Deletion
                </span>
                <h3 className="text-base font-bold text-slate-900">Delete {confirmDeleteTarget.type.toUpperCase()}</h3>
              </div>
              <button
                onClick={() => setConfirmDeleteTarget(null)}
                className="text-slate-400 hover:text-slate-600 p-1 rounded-lg hover:bg-slate-100 transition"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            <div className="text-xs text-slate-600 space-y-2">
              <p>Are you sure you want to permanently delete:</p>
              <div className="p-3 bg-slate-50 border border-slate-200 rounded-xl font-semibold text-slate-900">
                {confirmDeleteTarget.title}
              </div>
              {confirmDeleteTarget.type === "week" && (
                <div className="p-2.5 rounded-xl bg-rose-50 border border-rose-200 text-rose-800 text-[11px] flex items-center gap-1.5">
                  <AlertCircle className="w-4 h-4 shrink-0 text-rose-600" />
                  <span>This will cascade-delete all days, concepts, and tasks inside this week.</span>
                </div>
              )}
              {confirmDeleteTarget.type === "day" && (
                <div className="p-2.5 rounded-xl bg-rose-50 border border-rose-200 text-rose-800 text-[11px] flex items-center gap-1.5">
                  <AlertCircle className="w-4 h-4 shrink-0 text-rose-600" />
                  <span>This will cascade-delete all concepts and tasks in this day.</span>
                </div>
              )}
            </div>

            <div className="flex items-center justify-end gap-3 pt-3 border-t border-slate-100">
              <button
                type="button"
                onClick={() => setConfirmDeleteTarget(null)}
                className="px-4 py-2 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-700 font-semibold text-xs transition"
              >
                Cancel
              </button>
              <button
                type="button"
                disabled={saving}
                onClick={handleConfirmDelete}
                className="px-5 py-2.5 rounded-xl bg-rose-600 hover:bg-rose-700 text-white font-semibold text-xs transition shadow-sm disabled:opacity-50 flex items-center gap-1.5"
              >
                <Trash2 className="w-3.5 h-3.5" />
                <span>{saving ? "Deleting..." : `Delete ${confirmDeleteTarget.type.toUpperCase()}`}</span>
              </button>
            </div>
          </div>
        </div>
      )}

      {/* ------------------------------------------------------------- */}
      {/* Slide-Over / Modal Editor for Weeks, Days, Concepts, Tasks */}
      {/* ------------------------------------------------------------- */}
      {editingEntity && (
        <div className="fixed inset-0 z-50 overflow-y-auto bg-slate-900/40 backdrop-blur-sm flex justify-end p-0 sm:p-4 animate-in fade-in duration-150">
          <div className="bg-white border-l sm:border border-slate-200 w-full max-w-3xl h-full sm:h-auto sm:max-h-[94vh] flex flex-col shadow-2xl overflow-hidden sm:rounded-3xl my-auto">
            {/* Modal Header */}
            <div className="px-6 py-4 border-b border-slate-100 bg-white flex items-center justify-between sticky top-0 z-10">
              <div>
                <span className="text-[10px] font-bold uppercase tracking-wider text-indigo-700">
                  Syllabus Plan Editor &bull; {editingEntity.type.toUpperCase()}
                </span>
                <h3 className="text-lg sm:text-xl font-bold text-slate-900 truncate max-w-md">
                  Edit {editingEntity.type}: {editingEntity.data.title}
                </h3>
              </div>

              <button
                onClick={() => setEditingEntity(null)}
                className="p-2 text-slate-400 hover:text-slate-600 rounded-xl hover:bg-slate-100 transition"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            {/* Modal Form Body */}
            <div className="flex-1 overflow-y-auto p-6 space-y-5 text-xs sm:text-sm">
              {editEntityError && (
                <AlertBanner variant="error" onDismiss={() => setEditEntityError(null)}>
                  {editEntityError}
                </AlertBanner>
              )}
              {/* Common: Title */}
              <div className="space-y-1.5">
                <label className="font-bold text-slate-700 block uppercase text-[11px] tracking-wider">
                  Title
                </label>
                <input
                  type="text"
                  value={editFormData.title || ""}
                  onChange={(e) => setEditFormData({ ...editFormData, title: e.target.value })}
                  className="w-full bg-slate-50 border border-slate-200 text-slate-900 rounded-xl p-3 focus:outline-none focus:border-indigo-500 focus:bg-white font-semibold"
                />
              </div>

              {/* Week / Day: Goal */}
              {(editingEntity.type === "week" || editingEntity.type === "day") && (
                <div className="space-y-1.5">
                  <label className="font-bold text-slate-700 block uppercase text-[11px] tracking-wider">
                    Educational Focus &amp; Goals
                  </label>
                  <textarea
                    rows={4}
                    value={editFormData.goal || ""}
                    onChange={(e) => setEditFormData({ ...editFormData, goal: e.target.value })}
                    className="w-full bg-slate-50 border border-slate-200 text-slate-800 rounded-xl p-3 focus:outline-none focus:border-indigo-500 focus:bg-white leading-relaxed"
                  />
                </div>
              )}

              {/* Day / Concept: Estimated Minutes */}
              {(editingEntity.type === "day" || editingEntity.type === "concept") && (
                <div className="space-y-1.5">
                  <label className="font-bold text-slate-700 block uppercase text-[11px] tracking-wider">
                    Estimated Time (Minutes)
                  </label>
                  <input
                    type="number"
                    value={editFormData.estimated_minutes || 30}
                    onChange={(e) =>
                      setEditFormData({ ...editFormData, estimated_minutes: Number(e.target.value) })
                    }
                    className="w-32 bg-slate-50 border border-slate-200 text-slate-900 rounded-xl p-2.5 focus:outline-none focus:border-indigo-500 focus:bg-white font-mono"
                  />
                </div>
              )}

              {/* Concept Specific: Theory Deep-Dive Fields */}
              {editingEntity.type === "concept" && (
                <>
                  <div className="space-y-1.5">
                    <label className="font-bold text-blue-700 block uppercase text-[11px] tracking-wider">
                      Core Architecture Paragraphs (Separate with double line-break)
                    </label>
                    <textarea
                      rows={6}
                      value={editFormData.overviewParagraphs || ""}
                      onChange={(e) => setEditFormData({ ...editFormData, overviewParagraphs: e.target.value })}
                      className="w-full bg-slate-50 border border-slate-200 text-slate-800 rounded-xl p-3 focus:outline-none focus:border-blue-500 focus:bg-white leading-relaxed font-sans"
                    />
                  </div>

                  <div className="space-y-1.5">
                    <label className="font-bold text-amber-700 block uppercase text-[11px] tracking-wider">
                      Intuitive Everyday Analogy &amp; Mental Model
                    </label>
                    <textarea
                      rows={3}
                      value={editFormData.analogy || ""}
                      onChange={(e) => setEditFormData({ ...editFormData, analogy: e.target.value })}
                      className="w-full bg-slate-50 border border-slate-200 text-slate-800 rounded-xl p-3 focus:outline-none focus:border-amber-500 focus:bg-white leading-relaxed"
                    />
                  </div>

                  <div className="space-y-1.5">
                    <label className="font-bold text-cyan-700 block uppercase text-[11px] tracking-wider">
                      Internal Engine Mechanics Steps (One step per line)
                    </label>
                    <textarea
                      rows={4}
                      value={editFormData.mechanics || ""}
                      onChange={(e) => setEditFormData({ ...editFormData, mechanics: e.target.value })}
                      className="w-full bg-slate-50 border border-slate-200 text-slate-800 rounded-xl p-3 focus:outline-none focus:border-cyan-500 focus:bg-white font-mono text-xs leading-relaxed"
                    />
                  </div>

                  <div className="space-y-1.5">
                    <label className="font-bold text-emerald-700 block uppercase text-[11px] tracking-wider">
                      Real-World Problem Solved in Production
                    </label>
                    <textarea
                      rows={3}
                      value={editFormData.problemSolved || ""}
                      onChange={(e) => setEditFormData({ ...editFormData, problemSolved: e.target.value })}
                      className="w-full bg-slate-50 border border-slate-200 text-slate-800 rounded-xl p-3 focus:outline-none focus:border-emerald-500 focus:bg-white leading-relaxed"
                    />
                  </div>

                  <div className="space-y-1.5">
                    <label className="font-bold text-indigo-700 block uppercase text-[11px] tracking-wider">
                      Key Takeaway &amp; Mental Model
                    </label>
                    <input
                      type="text"
                      value={editFormData.takeaway || ""}
                      onChange={(e) => setEditFormData({ ...editFormData, takeaway: e.target.value })}
                      className="w-full bg-slate-50 border border-slate-200 text-slate-800 rounded-xl p-3 focus:outline-none focus:border-indigo-500 focus:bg-white"
                    />
                  </div>

                  <div className="space-y-1.5">
                    <label className="font-bold text-slate-700 block uppercase text-[11px] tracking-wider">
                      Working Code Example Snippet
                    </label>
                    <textarea
                      rows={6}
                      value={editFormData.exampleCode || ""}
                      onChange={(e) => setEditFormData({ ...editFormData, exampleCode: e.target.value })}
                      className="w-full bg-slate-50 border border-slate-300 text-slate-900 font-mono text-xs rounded-xl p-3 focus:outline-none focus:border-emerald-600 focus:ring-1 focus:ring-emerald-600/20 leading-relaxed"
                    />
                  </div>
                </>
              )}

              {/* Task Specific: Coding / Notepad Challenge Fields */}
              {editingEntity.type === "task" && (
                <>
                  {/* Challenge Format Switcher: Code vs Notepad */}
                  <div className="flex items-center gap-2 p-1 bg-slate-100 border border-slate-200 rounded-2xl mb-2">
                    <button
                      type="button"
                      onClick={() => setEditFormData({ ...editFormData, task_format: "code" })}
                      className={`flex-1 py-2 px-3 rounded-xl font-bold text-xs transition flex items-center justify-center gap-1.5 ${
                        editFormData.task_format !== "notepad"
                          ? "bg-emerald-600 text-white shadow-xs"
                          : "text-slate-600 hover:text-slate-900"
                      }`}
                    >
                      <Code className="w-3.5 h-3.5" />
                      <span>Code Challenge Format</span>
                    </button>
                    <button
                      type="button"
                      onClick={() => setEditFormData({ ...editFormData, task_format: "notepad" })}
                      className={`flex-1 py-2 px-3 rounded-xl font-bold text-xs transition flex items-center justify-center gap-1.5 ${
                        editFormData.task_format === "notepad"
                          ? "bg-amber-600 text-white shadow-xs"
                          : "text-slate-600 hover:text-slate-900"
                      }`}
                    >
                      <FileText className="w-3.5 h-3.5" />
                      <span>Notepad / Written Format</span>
                    </button>
                  </div>

                  {editFormData.task_format === "notepad" ? (
                    <>
                      <div className="space-y-1.5">
                        <label className="font-bold text-amber-700 block uppercase text-[11px] tracking-wider">
                          Problem Statement / Case Study Question
                        </label>
                        <textarea
                          rows={4}
                          value={editFormData.statement || ""}
                          onChange={(e) => setEditFormData({ ...editFormData, statement: e.target.value })}
                          placeholder="Describe the production dilemma, design question, or failure scenario for students to solve in their notepad..."
                          className="w-full bg-slate-50 border border-slate-200 text-slate-800 rounded-xl p-3 focus:outline-none focus:border-amber-500 focus:bg-white leading-relaxed font-sans"
                        />
                      </div>

                      <div className="space-y-1.5">
                        <label className="font-bold text-amber-700 block uppercase text-[11px] tracking-wider">
                          Optional Notepad Starter Prompt / Scaffold
                        </label>
                        <textarea
                          rows={4}
                          value={editFormData.starter_code || ""}
                          onChange={(e) => setEditFormData({ ...editFormData, starter_code: e.target.value })}
                          placeholder={"1. Primary Failure Mode:\n2. Architectural Fix:\n3. Resilience Tradeoffs:"}
                          className="w-full bg-slate-50 border border-slate-200 text-slate-800 rounded-xl p-3 focus:outline-none focus:border-amber-500 focus:bg-white leading-relaxed text-xs"
                        />
                      </div>

                      <div className="space-y-1.5">
                        <label className="font-bold text-slate-700 block uppercase text-[11px] tracking-wider">
                          Evaluation &amp; Self-Check Criteria
                        </label>
                        <textarea
                          rows={3}
                          value={editFormData.verification_criteria || ""}
                          onChange={(e) => setEditFormData({ ...editFormData, verification_criteria: e.target.value })}
                          placeholder="Points or key considerations students will self-check after submission..."
                          className="w-full bg-slate-50 border border-slate-200 text-slate-800 rounded-xl p-3 focus:outline-none focus:border-amber-500 focus:bg-white text-xs"
                        />
                      </div>
                    </>
                  ) : (
                    <>
                      <div className="space-y-1.5">
                        <label className="font-bold text-emerald-700 block uppercase text-[11px] tracking-wider">
                          Problem Statement &amp; Requirements
                        </label>
                        <textarea
                          rows={4}
                          value={editFormData.statement || ""}
                          onChange={(e) => setEditFormData({ ...editFormData, statement: e.target.value })}
                          className="w-full bg-slate-50 border border-slate-200 text-slate-800 rounded-xl p-3 focus:outline-none focus:border-emerald-500 focus:bg-white leading-relaxed font-sans"
                        />
                      </div>

                      <div className="space-y-1.5">
                        <label className="font-bold text-slate-700 block uppercase text-[11px] tracking-wider">
                          Starter Code Scaffold
                        </label>
                        <textarea
                          rows={5}
                          value={editFormData.starter_code || ""}
                          onChange={(e) => setEditFormData({ ...editFormData, starter_code: e.target.value })}
                          className="w-full bg-slate-50 border border-slate-300 text-slate-900 font-mono text-xs rounded-xl p-3 focus:outline-none focus:border-emerald-600 focus:ring-1 focus:ring-emerald-600/20 leading-relaxed"
                        />
                      </div>

                      <div className="space-y-1.5">
                        <label className="font-bold text-emerald-700 block uppercase text-[11px] tracking-wider">
                          Expected Output
                        </label>
                        <input
                          type="text"
                          value={editFormData.expected_output || ""}
                          onChange={(e) => setEditFormData({ ...editFormData, expected_output: e.target.value })}
                          className="w-full bg-slate-50 border border-slate-200 text-slate-800 font-mono text-xs rounded-xl p-3 focus:outline-none focus:border-emerald-500 focus:bg-white"
                        />
                      </div>

                      <div className="space-y-1.5">
                        <label className="font-bold text-slate-700 block uppercase text-[11px] tracking-wider">
                          Verification Criteria
                        </label>
                        <input
                          type="text"
                          value={editFormData.verification_criteria || ""}
                          onChange={(e) => setEditFormData({ ...editFormData, verification_criteria: e.target.value })}
                          placeholder="e.g. Must handle edge cases without throwing exceptions"
                          className="w-full bg-slate-50 border border-slate-200 text-slate-800 rounded-xl p-3 focus:outline-none focus:border-emerald-500 focus:bg-white text-xs"
                        />
                      </div>
                    </>
                  )}
                </>
              )}
            </div>

            {/* Modal Action Bar */}
            <div className="px-6 py-4 border-t border-slate-100 bg-white flex items-center justify-between sticky bottom-0 z-10">
              <button
                type="button"
                onClick={() => setEditingEntity(null)}
                className="px-4 py-2 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-700 font-semibold text-xs transition"
              >
                Cancel
              </button>

              <button
                type="button"
                disabled={saving}
                onClick={handleSave}
                className="px-6 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-700 disabled:opacity-50 text-white font-semibold text-xs transition flex items-center gap-1.5 shadow-sm shadow-indigo-600/20"
              >
                <Check className="w-3.5 h-3.5" />
                <span>{saving ? "Saving Changes..." : "Save Syllabus Changes"}</span>
              </button>
            </div>
          </div>
        </div>
      )}

      {/* ------------------------------------------------------------- */}
      {/* Domain Builder Phase 1: Import Blueprint Modal */}
      {/* ------------------------------------------------------------- */}
      {isImportBlueprintOpen && (
        <div className="fixed inset-0 z-50 overflow-y-auto bg-slate-900/40 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white border border-slate-200/80 w-full max-w-4xl max-h-[92vh] flex flex-col rounded-3xl shadow-2xl overflow-hidden animate-in zoom-in-95 duration-150">
            {/* Header */}
            <div className="px-6 py-4 border-b border-slate-100 bg-white flex items-center justify-between">
              <div>
                <span className="text-[10px] uppercase font-bold text-indigo-600 tracking-wider">
                  Bulk Curriculum Blueprint
                </span>
                <h3 className="text-lg font-bold text-slate-900">
                  Import Blueprint &bull; {selectedDomain?.name}
                </h3>
              </div>
              <button
                onClick={() => setIsImportBlueprintOpen(false)}
                className="p-1.5 rounded-lg text-slate-400 hover:text-slate-600 hover:bg-slate-100 transition"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            {/* Body */}
            <div className="p-6 overflow-y-auto space-y-5 text-xs sm:text-sm">
              <div className="bg-slate-50 border border-slate-200/80 rounded-2xl p-4 space-y-2">
                <span className="text-[11px] font-bold uppercase text-slate-700">Expected CSV Columns</span>
                <p className="text-slate-700 font-mono text-xs">
                  week, week_title, day, day_title, day_type, concept_title, tier, visual_needed
                </p>
                <p className="text-[11px] text-slate-500">
                  <strong className="text-slate-700">day_type:</strong> learn | project | revision &bull;{" "}
                  <strong className="text-slate-700">tier:</strong> essential | standard | deep &bull;{" "}
                  <strong className="text-slate-700">visual_needed:</strong> yes | no
                </p>
              </div>

              {/* Input Mode Selector */}
              <div className="flex items-center gap-2 border-b border-slate-100 pb-3">
                <button
                  type="button"
                  onClick={() => setBlueprintMode("paste")}
                  className={`px-3 py-1.5 rounded-xl text-xs font-semibold transition flex items-center gap-1.5 ${
                    blueprintMode === "paste"
                      ? "bg-indigo-600 text-white shadow-sm shadow-indigo-600/20"
                      : "bg-slate-100 text-slate-600 hover:text-slate-900 hover:bg-slate-200"
                  }`}
                >
                  <FileText className="w-3.5 h-3.5" />
                  <span>Paste CSV Text</span>
                </button>
                <button
                  type="button"
                  onClick={() => setBlueprintMode("upload")}
                  className={`px-3 py-1.5 rounded-xl text-xs font-semibold transition flex items-center gap-1.5 ${
                    blueprintMode === "upload"
                      ? "bg-indigo-600 text-white shadow-sm shadow-indigo-600/20"
                      : "bg-slate-100 text-slate-600 hover:text-slate-900 hover:bg-slate-200"
                  }`}
                >
                  <Upload className="w-3.5 h-3.5" />
                  <span>Upload CSV File</span>
                </button>
              </div>

              {/* Paste Mode Input */}
              {blueprintMode === "paste" && (
                <div className="space-y-2">
                  <div className="flex items-center justify-between">
                    <label className="text-[11px] font-bold uppercase text-slate-700">
                      Paste Blueprint CSV Content
                    </label>
                    <div className="flex items-center gap-2">
                      <button
                        type="button"
                        onClick={() => setBlueprintCsvText(sampleCsvTemplate)}
                        className="text-[11px] text-indigo-600 hover:text-indigo-700 font-semibold"
                      >
                        Load Sample Template
                      </button>
                      <button
                        type="button"
                        onClick={() => {
                          setBlueprintCsvText("");
                          setBlueprintPreview(null);
                        }}
                        className="text-[11px] text-slate-400 hover:text-slate-600"
                      >
                        Clear
                      </button>
                    </div>
                  </div>
                  <textarea
                    rows={8}
                    value={blueprintCsvText}
                    onChange={(e) => setBlueprintCsvText(e.target.value)}
                    placeholder="week,week_title,day,day_title,day_type,concept_title,tier,visual_needed..."
                    className="w-full bg-slate-50 border border-slate-200 text-slate-900 rounded-xl p-3 font-mono text-xs focus:bg-white focus:outline-none focus:border-indigo-500 leading-relaxed placeholder:text-slate-400"
                  />
                </div>
              )}

              {/* Upload Mode Input */}
              {blueprintMode === "upload" && (
                <div className="space-y-2">
                  <label className="text-[11px] font-bold uppercase text-slate-700 block">
                    Choose .CSV File
                  </label>
                  <input
                    type="file"
                    accept=".csv,text/csv"
                    onChange={(e) => {
                      if (e.target.files && e.target.files[0]) {
                        setBlueprintFile(e.target.files[0]);
                      }
                    }}
                    className="w-full bg-slate-50 border border-slate-200 text-slate-800 rounded-xl p-3 file:mr-4 file:py-2 file:px-4 file:rounded-lg file:border-0 file:text-xs file:font-semibold file:bg-indigo-600 file:text-white hover:file:bg-indigo-700"
                  />
                  {blueprintFile && (
                    <p className="text-xs text-emerald-600 font-medium">
                      Selected file: <strong>{blueprintFile.name}</strong> ({(blueprintFile.size / 1024).toFixed(1)} KB)
                    </p>
                  )}
                </div>
              )}

              {/* Validation Action */}
              <div className="flex items-center justify-between pt-2">
                <button
                  type="button"
                  disabled={validatingBlueprint}
                  onClick={handlePreviewBlueprint}
                  className="px-4 py-2 rounded-xl text-xs font-semibold bg-indigo-600 hover:bg-indigo-700 disabled:opacity-50 text-white transition flex items-center gap-1.5 shadow-sm shadow-indigo-600/20"
                >
                  <Search className="w-3.5 h-3.5" />
                  <span>{validatingBlueprint ? "Validating Blueprint..." : "Validate & Preview"}</span>
                </button>
              </div>

              {/* Validation Error Banner */}
              {blueprintError && (
                <div className="p-3.5 rounded-xl bg-rose-50 border border-rose-200 text-rose-700 text-xs flex items-center gap-2">
                  <AlertCircle className="w-4 h-4 text-rose-500 shrink-0" />
                  <span>{blueprintError}</span>
                </div>
              )}

              {/* Preview Results */}
              {blueprintPreview && (
                <div className="space-y-4 pt-3 border-t border-slate-100">
                  {/* Summary Bar */}
                  <div className="grid grid-cols-2 sm:grid-cols-4 gap-2.5">
                    <div className="p-3 rounded-xl bg-slate-50 border border-slate-200">
                      <span className="text-[10px] uppercase font-bold text-slate-500 block">Total Rows</span>
                      <span className="text-lg font-bold font-mono text-slate-900">{blueprintPreview.total_rows}</span>
                    </div>
                    <div className="p-3 rounded-xl bg-emerald-50 border border-emerald-200">
                      <span className="text-[10px] uppercase font-bold text-emerald-700 block">Valid Rows</span>
                      <span className="text-lg font-bold font-mono text-emerald-700">{blueprintPreview.valid_rows_count}</span>
                    </div>
                    <div className="p-3 rounded-xl bg-rose-50 border border-rose-200">
                      <span className="text-[10px] uppercase font-bold text-rose-700 block">Row Errors</span>
                      <span className="text-lg font-bold font-mono text-rose-700">{blueprintPreview.error_count}</span>
                    </div>
                    <div className="p-3 rounded-xl bg-indigo-50 border border-indigo-200">
                      <span className="text-[10px] uppercase font-bold text-indigo-700 block">Stubs To Create</span>
                      <span className="text-lg font-bold font-mono text-indigo-700">
                        {blueprintPreview.summary.weeks_count}W / {blueprintPreview.summary.days_count}D / {blueprintPreview.summary.concepts_count}C
                      </span>
                    </div>
                  </div>

                  {/* Errors Table if any */}
                  {blueprintPreview.errors.length > 0 && (
                    <div className="space-y-2">
                      <span className="text-xs font-bold text-rose-600 uppercase tracking-wider block">
                        Errors by Row ({blueprintPreview.errors.length})
                      </span>
                      <div className="max-h-40 overflow-y-auto border border-rose-200 rounded-xl">
                        <table className="w-full text-left text-xs">
                          <thead className="bg-rose-50 text-rose-700 font-mono text-[10px] uppercase sticky top-0">
                            <tr>
                              <th className="p-2">Row</th>
                              <th className="p-2">Column</th>
                              <th className="p-2">Invalid Value</th>
                              <th className="p-2">Message</th>
                            </tr>
                          </thead>
                          <tbody className="divide-y divide-rose-100 font-mono text-[11px] text-rose-800">
                            {blueprintPreview.errors.map((err, i) => (
                              <tr key={i} className="hover:bg-rose-50/50">
                                <td className="p-2 font-bold">{err.row}</td>
                                <td className="p-2 text-rose-600">{err.column}</td>
                                <td className="p-2 truncate max-w-[120px]">{err.value || "(empty)"}</td>
                                <td className="p-2 text-rose-700 font-sans">{err.message}</td>
                              </tr>
                            ))}
                          </tbody>
                        </table>
                      </div>
                    </div>
                  )}

                  {/* Preview Rows Table */}
                  {blueprintPreview.rows.length > 0 && (
                    <div className="space-y-2">
                      <span className="text-xs font-bold text-slate-700 uppercase tracking-wider block">
                        Preview Parsed Rows ({blueprintPreview.rows.length})
                      </span>
                      <div className="max-h-56 overflow-y-auto border border-slate-200 rounded-xl">
                        <table className="w-full text-left text-xs">
                          <thead className="bg-slate-50 text-slate-600 font-mono text-[10px] uppercase sticky top-0">
                            <tr>
                              <th className="p-2">Week</th>
                              <th className="p-2">Day</th>
                              <th className="p-2">Type</th>
                              <th className="p-2">Concept Title</th>
                              <th className="p-2">Tier</th>
                              <th className="p-2">Visual</th>
                            </tr>
                          </thead>
                          <tbody className="divide-y divide-slate-100 font-mono text-[11px] text-slate-700">
                            {blueprintPreview.rows.slice(0, 30).map((r, i) => (
                              <tr key={i} className="hover:bg-slate-50">
                                <td className="p-2 font-bold">W{r.week}</td>
                                <td className="p-2">D{r.day}</td>
                                <td className="p-2 uppercase text-indigo-600 font-semibold">{r.day_type}</td>
                                <td className="p-2 font-sans font-medium text-slate-900">{r.concept_title}</td>
                                <td className="p-2 uppercase text-cyan-600 font-semibold">{r.tier}</td>
                                <td className="p-2">{r.visual_needed ? "Yes" : "No"}</td>
                              </tr>
                            ))}
                          </tbody>
                        </table>
                      </div>
                      {blueprintPreview.rows.length > 30 && (
                        <p className="text-[10px] text-slate-500 italic">
                          Showing first 30 of {blueprintPreview.rows.length} rows.
                        </p>
                      )}
                    </div>
                  )}
                </div>
              )}
            </div>

            {/* Footer */}
            <div className="px-6 py-4 border-t border-slate-100 bg-white flex items-center justify-between">
              <button
                type="button"
                onClick={() => setIsImportBlueprintOpen(false)}
                className="px-4 py-2 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-700 font-semibold transition text-xs"
              >
                Cancel
              </button>

              <button
                type="button"
                disabled={importingBlueprint || !blueprintPreview || blueprintPreview.rows.length === 0}
                onClick={handleImportBlueprint}
                className="px-6 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 disabled:opacity-50 text-white font-semibold transition flex items-center gap-2 shadow-sm shadow-emerald-600/20 text-xs sm:text-sm"
              >
                <Check className="w-4 h-4" />
                <span>
                  {importingBlueprint
                    ? "Creating Draft Stubs..."
                    : `Confirm & Import ${blueprintPreview?.rows.length || 0} Stubs`}
                </span>
              </button>
            </div>
          </div>
        </div>
      )}

      {/* ------------------------------------------------------------- */}
      {/* Domain Builder Phase 1: Clone Domain Modal */}
      {/* ------------------------------------------------------------- */}
      {isCloneDomainOpen && (
        <div className="fixed inset-0 z-50 overflow-y-auto bg-slate-900/40 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white border border-slate-200/80 w-full max-w-lg rounded-3xl p-6 shadow-2xl space-y-5 animate-in zoom-in-95 duration-150">
            <div className="flex items-center justify-between border-b border-slate-100 pb-3">
              <div>
                <span className="text-[10px] uppercase font-bold text-cyan-600 tracking-wider">
                  Domain Duplication
                </span>
                <h3 className="text-lg font-bold text-slate-900">Clone Engineering Domain</h3>
              </div>
              <button
                onClick={() => setIsCloneDomainOpen(false)}
                className="p-1.5 rounded-lg text-slate-400 hover:text-slate-600 hover:bg-slate-100 transition"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            <form onSubmit={handleCloneDomain} className="space-y-4 text-xs sm:text-sm">
              {cloneDomainError && (
                <AlertBanner variant="error" onDismiss={() => setCloneDomainError(null)}>
                  {cloneDomainError}
                </AlertBanner>
              )}
              <div className="space-y-1">
                <label className="font-bold text-slate-700 uppercase text-[11px] tracking-wider block">
                  Source Domain To Clone
                </label>
                <select
                  value={cloneSourceDomainId}
                  onChange={(e) => setCloneSourceDomainId(Number(e.target.value))}
                  className="w-full bg-slate-50 border border-slate-200 text-slate-900 rounded-xl p-3 focus:bg-white focus:outline-none focus:border-cyan-500 font-semibold text-xs"
                >
                  {domains.map((d) => (
                    <option key={d.id} value={d.id}>
                      {d.name} ({d.total_weeks} weeks, {d.total_concepts} topics)
                    </option>
                  ))}
                </select>
                <p className="text-[11px] text-slate-500">
                  All weeks, days, concepts, and practice tasks will be copied into the new domain as drafts.
                </p>
              </div>

              <div className="space-y-1">
                <label className="font-bold text-slate-700 uppercase text-[11px] tracking-wider block">
                  New Domain Name
                </label>
                <input
                  type="text"
                  required
                  placeholder="e.g. AI-Assisted Full Stack Engineer"
                  value={cloneDomainData.name}
                  onChange={(e) => setCloneDomainData({ ...cloneDomainData, name: e.target.value })}
                  className="w-full bg-slate-50 border border-slate-200 text-slate-900 rounded-xl p-3 focus:bg-white focus:outline-none focus:border-cyan-500 font-semibold text-xs"
                />
              </div>

              <div className="space-y-1">
                <label className="font-bold text-slate-700 uppercase text-[11px] tracking-wider block">
                  New Domain Description
                </label>
                <textarea
                  required
                  rows={3}
                  placeholder="Specialization track scope and curriculum objectives..."
                  value={cloneDomainData.description}
                  onChange={(e) => setCloneDomainData({ ...cloneDomainData, description: e.target.value })}
                  className="w-full bg-slate-50 border border-slate-200 text-slate-900 rounded-xl p-3 focus:bg-white focus:outline-none focus:border-cyan-500 leading-relaxed text-xs"
                />
              </div>

              <div className="space-y-1">
                <label className="font-bold text-slate-700 uppercase text-[11px] tracking-wider block">
                  Skills (Comma-separated)
                </label>
                <input
                  type="text"
                  placeholder="e.g. React, TypeScript, FastAPI, Docker"
                  value={cloneDomainData.skills}
                  onChange={(e) => setCloneDomainData({ ...cloneDomainData, skills: e.target.value })}
                  className="w-full bg-slate-50 border border-slate-200 text-slate-900 rounded-xl p-3 focus:bg-white focus:outline-none focus:border-cyan-500 font-mono text-xs"
                />
              </div>

              <div className="flex items-center justify-end gap-3 pt-3 border-t border-slate-100">
                <button
                  type="button"
                  onClick={() => setIsCloneDomainOpen(false)}
                  className="px-4 py-2 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-700 font-semibold transition text-xs"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={cloningDomain}
                  className="px-6 py-2.5 rounded-xl bg-cyan-600 hover:bg-cyan-700 disabled:opacity-50 text-white font-semibold transition shadow-sm shadow-cyan-600/20 text-xs sm:text-sm flex items-center gap-1.5"
                >
                  <Copy className="w-3.5 h-3.5" />
                  <span>{cloningDomain ? "Cloning Domain..." : "Clone Domain"}</span>
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* ------------------------------------------------------------- */}
      {/* Domain Builder Phase 1: Link Shared Concept Modal */}
      {/* ------------------------------------------------------------- */}
      {linkingConcept && (
        <div className="fixed inset-0 z-50 overflow-y-auto bg-slate-900/40 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white border border-slate-200/80 w-full max-w-2xl max-h-[90vh] flex flex-col rounded-3xl shadow-2xl overflow-hidden animate-in zoom-in-95 duration-150">
            {/* Header */}
            <div className="px-6 py-4 border-b border-slate-100 bg-white flex items-center justify-between">
              <div>
                <span className="text-[10px] uppercase font-bold text-violet-600 tracking-wider">
                  Shared Curriculum Asset
                </span>
                <h3 className="text-lg font-bold text-slate-900">Link Shared Concept</h3>
              </div>
              <button
                onClick={() => setLinkingConcept(null)}
                className="p-1.5 rounded-lg text-slate-400 hover:text-slate-600 hover:bg-slate-100 transition"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            {/* Body */}
            <div className="p-6 overflow-y-auto space-y-4 text-xs sm:text-sm">
              {linkConceptError && (
                <AlertBanner variant="error" onDismiss={() => setLinkConceptError(null)}>
                  {linkConceptError}
                </AlertBanner>
              )}
              <div className="bg-slate-50 border border-slate-200 rounded-xl p-3.5 space-y-1">
                <span className="text-[10px] uppercase font-bold text-slate-500">Target Concept</span>
                <p className="text-sm font-bold text-slate-900">{linkingConcept.title}</p>
                <p className="text-[11px] font-mono text-slate-500">ID: {linkingConcept.id}</p>
              </div>

              {/* Current Shared Link Info */}
              {linkingConcept.shared_from_concept_id && (
                <div className="p-3.5 rounded-xl bg-violet-50 border border-violet-200 flex items-center justify-between gap-3">
                  <div>
                    <span className="text-[10px] uppercase font-bold text-violet-700 block">
                      Currently Linked To Concept
                    </span>
                    <p className="text-xs font-semibold text-slate-900">
                      {linkingConcept.shared_from_title || linkingConcept.shared_from_concept_id}
                    </p>
                    <span className="text-[10px] font-mono text-violet-600">
                      ID: {linkingConcept.shared_from_concept_id}
                    </span>
                  </div>
                  <button
                    type="button"
                    disabled={savingConceptLink}
                    onClick={handleUnlinkConcept}
                    className="px-3 py-1.5 rounded-lg bg-rose-50 hover:bg-rose-100 text-rose-700 font-semibold border border-rose-200 text-xs transition"
                  >
                    Unlink
                  </button>
                </div>
              )}

              {/* Source Domain Selection */}
              <div className="space-y-1.5">
                <label className="text-[11px] font-bold uppercase text-slate-700 block">
                  Borrow Content From Domain:
                </label>
                <select
                  value={linkSourceDomainId || ""}
                  onChange={(e) => {
                    const domId = Number(e.target.value);
                    setLinkSourceDomainId(domId);
                    loadSourceDomainConcepts(domId);
                  }}
                  className="w-full bg-slate-50 border border-slate-200 text-slate-900 rounded-xl p-2.5 font-semibold text-xs focus:bg-white focus:outline-none focus:border-violet-500"
                >
                  {domains.map((d) => (
                    <option key={d.id} value={d.id}>
                      {d.name} {d.id === selectedDomainId ? "(Current Domain)" : ""}
                    </option>
                  ))}
                </select>
              </div>

              {/* Concept Search Filter */}
              <div className="space-y-1.5">
                <label className="text-[11px] font-bold uppercase text-slate-700 block">
                  Search &amp; Select Concept To Share
                </label>
                <input
                  type="text"
                  placeholder="Filter concepts by keyword..."
                  value={conceptSearchFilter}
                  onChange={(e) => setConceptSearchFilter(e.target.value)}
                  className="w-full bg-slate-50 border border-slate-200 text-slate-900 rounded-xl p-2.5 text-xs focus:bg-white focus:outline-none focus:border-violet-500"
                />
              </div>

              {/* Concept Selection List */}
              <div className="space-y-1">
                <span className="text-[10px] uppercase font-bold text-slate-500">
                  Available Source Concepts ({availableSourceConcepts.length})
                </span>
                <div className="max-h-56 overflow-y-auto border border-slate-200 rounded-xl divide-y divide-slate-100">
                  {loadingSourceConcepts ? (
                    <div className="p-4 text-center text-xs text-slate-400">Loading domain concepts...</div>
                  ) : availableSourceConcepts.length === 0 ? (
                    <div className="p-4 text-center text-xs text-slate-500 italic">No concepts found in domain.</div>
                  ) : (
                    availableSourceConcepts
                      .filter(
                        (c) =>
                          c.id !== linkingConcept.id &&
                          (!conceptSearchFilter.trim() ||
                            c.title.toLowerCase().includes(conceptSearchFilter.toLowerCase()))
                      )
                      .map((c) => {
                        const isSelected = selectedSourceConceptId === c.id;
                        return (
                          <div
                            key={c.id}
                            onClick={() => setSelectedSourceConceptId(c.id)}
                            className={`p-2.5 text-xs flex items-center justify-between cursor-pointer transition ${
                              isSelected
                                ? "bg-violet-50 text-slate-900 border-l-4 border-violet-600 font-medium"
                                : "hover:bg-slate-50 text-slate-700"
                            }`}
                          >
                            <div className="space-y-0.5">
                              <span className="font-semibold block">{c.title}</span>
                              <span className="text-[10px] font-mono text-slate-500">
                                W{c.week_number}D{c.day_number} &bull; ID: {c.id}
                              </span>
                            </div>
                            <span className={`text-xs font-semibold ${isSelected ? "text-violet-600" : "text-slate-400"}`}>
                              {isSelected ? "Selected" : ""}
                            </span>
                          </div>
                        );
                      })
                  )}
                </div>
              </div>
            </div>

            {/* Footer */}
            <div className="px-6 py-4 border-t border-slate-100 bg-white flex items-center justify-between">
              <button
                type="button"
                onClick={() => setLinkingConcept(null)}
                className="px-4 py-2 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-700 font-semibold transition text-xs"
              >
                Cancel
              </button>

              <button
                type="button"
                disabled={savingConceptLink || !selectedSourceConceptId}
                onClick={handleConfirmLinkConcept}
                className="px-6 py-2.5 rounded-xl bg-violet-600 hover:bg-violet-700 disabled:opacity-50 text-white font-semibold transition flex items-center gap-2 shadow-sm shadow-violet-600/20 text-xs sm:text-sm"
              >
                <Check className="w-4 h-4" />
                <span>{savingConceptLink ? "Linking..." : "Link & Reuse Content"}</span>
              </button>
            </div>
          </div>
        </div>
      )}

      {/* ------------------------------------------------------------- */}
      {/* Domain Builder Phase 2: Estimate & Confirmation Modal */}
      {/* ------------------------------------------------------------- */}
      {isEstimateModalOpen && (
        <div className="fixed inset-0 z-50 bg-slate-900/40 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white border border-slate-200/80 rounded-3xl max-w-2xl w-full max-h-[90vh] flex flex-col shadow-2xl overflow-hidden animate-in zoom-in-95 duration-200">
            {/* Header */}
            <div className="p-6 border-b border-slate-100 bg-white flex items-center justify-between">
              <div>
                <div className="flex items-center gap-2">
                  <span className="text-xs font-mono font-bold uppercase tracking-wider text-amber-600">
                    AI Content Synthesis Pipeline
                  </span>
                  <span className="text-[10px] font-mono px-2 py-0.5 rounded-full bg-slate-100 text-slate-600 border border-slate-200 uppercase font-bold">
                    Scope: {estimateScope}
                  </span>
                </div>
                <h3 className="text-lg font-bold text-slate-900 mt-1">
                  Batch Generation Estimate &amp; Usage Preview
                </h3>
              </div>
              <button
                onClick={() => setIsEstimateModalOpen(false)}
                className="p-2 rounded-xl text-slate-400 hover:text-slate-600 hover:bg-slate-100 transition"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            {/* Modal Content */}
            <div className="p-6 space-y-5 overflow-y-auto flex-1">
              {loadingEstimate ? (
                <div className="py-12 text-center text-slate-500 text-sm space-y-3">
                  <div className="w-8 h-8 border-2 border-amber-500 border-t-transparent rounded-full animate-spin mx-auto" />
                  <p>Calculating generation scope, token projection, and multi-week guardrails...</p>
                </div>
              ) : estimateError ? (
                <div className="p-4 rounded-2xl bg-rose-50 border border-rose-200 text-rose-700 text-xs">
                  <strong>Estimate Error:</strong> {estimateError}
                </div>
              ) : estimateData ? (
                <div className="space-y-5">
                  {/* Scope & Cost Preview Cards */}
                  <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
                    <div className="bg-slate-50 border border-slate-200 rounded-2xl p-3">
                      <span className="text-[10px] uppercase font-bold text-slate-500 block">Total Concepts</span>
                      <span className="text-xl font-bold font-mono text-slate-900 mt-0.5 block">
                        {estimateData.concept_count}
                      </span>
                      <span className="text-[10px] text-slate-500">Short lessons</span>
                    </div>

                    <div className="bg-indigo-50/50 border border-indigo-200 rounded-2xl p-3">
                      <span className="text-[10px] uppercase font-bold text-indigo-700 block">Weeks Spanned</span>
                      <span className="text-xl font-bold font-mono text-indigo-700 mt-0.5 block">
                        {estimateData.weeks_count}
                      </span>
                      <span className="text-[10px] text-indigo-600/80">
                        {estimateData.weeks_count > 1 ? "Multi-Week" : "Single Week"}
                      </span>
                    </div>

                    <div className="bg-amber-50/50 border border-amber-200 rounded-2xl p-3">
                      <span className="text-[10px] uppercase font-bold text-amber-700 block">Projected Tokens</span>
                      <span className="text-xl font-bold font-mono text-amber-700 mt-0.5 block">
                        {estimateData.total_estimated_tokens.toLocaleString()}
                      </span>
                      <span className="text-[10px] text-amber-600/80">In + Out estimate</span>
                    </div>

                    <div className="bg-emerald-50/50 border border-emerald-200 rounded-2xl p-3">
                      <span className="text-[10px] uppercase font-bold text-emerald-700 block">Est. Duration</span>
                      <span className="text-xl font-bold font-mono text-emerald-700 mt-0.5 block">
                        ~{estimateData.estimated_duration_seconds}s
                      </span>
                      <span className="text-[10px] text-emerald-600/80">Rate-limited</span>
                    </div>
                  </div>

                  {/* Mock Mode Pill / Offline Notice */}
                  <div className="p-3.5 rounded-2xl bg-slate-50 border border-slate-200 flex items-center justify-between text-xs">
                    <div className="flex items-center gap-2.5">
                      <div className="w-8 h-8 rounded-xl bg-white border border-slate-200 flex items-center justify-center text-slate-700 shadow-sm">
                        {estimateData.is_mock_mode ? <FileText className="w-4 h-4 text-emerald-600" /> : <Sparkles className="w-4 h-4 text-indigo-600" />}
                      </div>
                      <div>
                        <span className="font-bold text-slate-900 block">
                          {estimateData.is_mock_mode ? "AI Mock Mode Active" : "Live Google Gemini Production Mode"}
                        </span>
                        <span className="text-[11px] text-slate-500 block">
                          {estimateData.is_mock_mode
                            ? "Deterministic mock synthesis with 100% full structure and zero API token cost."
                            : "Synthesizes lessons using Gemini model with backoff and retry pacing."}
                        </span>
                      </div>
                    </div>
                    <span className={`text-[10px] font-mono px-2 py-0.5 rounded font-bold uppercase ${
                      estimateData.is_mock_mode
                        ? "bg-emerald-50 text-emerald-700 border border-emerald-200"
                        : "bg-blue-50 text-blue-700 border border-blue-200"
                    }`}>
                      {estimateData.is_mock_mode ? "Offline Mock" : "Production AI"}
                    </span>
                  </div>

                  {/* Multi-Week Guardrail Confirmation Box */}
                  {estimateData.requires_multi_week_confirmation && (
                    <div className="p-4 rounded-2xl bg-amber-50 border border-amber-200 space-y-3">
                      <div className="flex items-start gap-2.5">
                        <AlertTriangle className="w-5 h-5 text-amber-600 shrink-0 mt-0.5" />
                        <div className="space-y-1">
                          <h4 className="text-xs font-bold text-amber-900 uppercase tracking-wide">
                            Multi-Week Batch Generation Guardrail
                          </h4>
                          <p className="text-xs text-amber-800 leading-relaxed">
                            This generation job spans <strong>{estimateData.weeks_count} weeks</strong> ({estimateData.concept_count} concepts across Weeks {estimateData.distinct_week_numbers?.join(", ")}).
                            Generating high-volume curriculum offline requires explicit confirmation before initiating the background worker.
                          </p>
                        </div>
                      </div>

                      <label className="flex items-center gap-2.5 pt-1 cursor-pointer select-none">
                        <input
                          type="checkbox"
                          checked={confirmedMultiWeek}
                          onChange={(e) => setConfirmedMultiWeek(e.target.checked)}
                          className="w-4 h-4 rounded text-amber-600 bg-white border-slate-300 focus:ring-amber-500"
                        />
                        <span className="text-xs font-semibold text-amber-900">
                          I confirm starting batch generation across multiple weeks ({estimateData.weeks_count} weeks).
                        </span>
                      </label>
                    </div>
                  )}

                  {/* Concepts Preview List */}
                  <div className="space-y-2">
                    <span className="text-xs font-bold text-slate-700 uppercase tracking-wider block">
                      Target Concepts to Synthesize ({estimateData.concepts_preview.length})
                    </span>
                    <div className="max-h-52 overflow-y-auto border border-slate-200 rounded-xl divide-y divide-slate-100">
                      {estimateData.concepts_preview.map((c) => (
                        <div key={c.id} className="p-2.5 text-xs flex items-center justify-between hover:bg-slate-50">
                          <div className="space-y-0.5">
                            <span className="font-semibold text-slate-900 block">{c.title}</span>
                            <span className="text-[10px] font-mono text-slate-500">ID: {c.id}</span>
                          </div>
                          <div className="flex items-center gap-1.5 font-mono text-[9px]">
                            <span className="px-1.5 py-0.5 rounded uppercase font-semibold bg-indigo-50 text-indigo-700 border border-indigo-200">
                              {c.tier}
                            </span>
                            <span className={`px-1.5 py-0.5 rounded ${
                              c.visual_needed ? "bg-blue-50 text-blue-700 border border-blue-200 font-medium" : "bg-slate-100 text-slate-600"
                            }`}>
                              {c.visual_needed ? "Visual" : "No Vis"}
                            </span>
                            <span className="px-1.5 py-0.5 rounded uppercase font-semibold bg-amber-50 text-amber-700 border border-amber-200">
                              {c.status}
                            </span>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                </div>
              ) : null}
            </div>

            {/* Modal Footer */}
            <div className="px-6 py-4 border-t border-slate-100 bg-white flex items-center justify-between">
              <button
                type="button"
                onClick={() => setIsEstimateModalOpen(false)}
                className="px-4 py-2 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-700 font-semibold transition text-xs"
              >
                Cancel
              </button>

              <button
                type="button"
                disabled={
                  startingBatch ||
                  !estimateData ||
                  (estimateData.requires_multi_week_confirmation && !confirmedMultiWeek)
                }
                onClick={handleStartBatchGeneration}
                className="px-6 py-2.5 rounded-xl bg-amber-600 hover:bg-amber-700 disabled:opacity-50 text-white font-semibold transition flex items-center gap-2 shadow-sm shadow-amber-600/20 text-xs sm:text-sm"
              >
                <Zap className="w-4 h-4" />
                <span>{startingBatch ? "Starting Worker..." : "Start Batch Generation"}</span>
              </button>
            </div>
          </div>
        </div>
      )}

      {/* ------------------------------------------------------------- */}
      {/* Domain Builder Phase 2: Concept Quality Checks Modal */}
      {/* ------------------------------------------------------------- */}
      {isChecksModalOpen && checksConcept && (
        <div className="fixed inset-0 z-50 bg-slate-900/40 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white border border-slate-200/80 rounded-3xl max-w-2xl w-full max-h-[90vh] flex flex-col shadow-2xl overflow-hidden animate-in zoom-in-95 duration-200">
            {/* Header */}
            <div className="p-6 border-b border-slate-100 bg-white flex items-center justify-between">
              <div>
                <div className="flex items-center gap-2">
                  <span className="text-xs font-mono font-bold uppercase tracking-wider text-indigo-600">
                    Automated Quality Assurance
                  </span>
                  <span className="text-[10px] font-mono px-2 py-0.5 rounded-full bg-slate-100 text-slate-600 border border-slate-200 uppercase font-bold">
                    Tier: {checksConcept.tier || "standard"}
                  </span>
                </div>
                <h3 className="text-lg font-bold text-slate-900 mt-1">
                  Quality Inspection: {checksConcept.title}
                </h3>
              </div>
              <button
                onClick={() => setIsChecksModalOpen(false)}
                className="p-2 rounded-xl text-slate-400 hover:text-slate-600 hover:bg-slate-100 transition"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            {/* Modal Body */}
            <div className="p-6 space-y-5 overflow-y-auto flex-1">
              {loadingChecks ? (
                <div className="py-12 text-center text-slate-500 text-sm space-y-3">
                  <div className="w-8 h-8 border-2 border-indigo-500 border-t-transparent rounded-full animate-spin mx-auto" />
                  <p>Running automated post-generation checks...</p>
                </div>
              ) : checksResult ? (
                <div className="space-y-5">
                  {/* Pass / Fail Banner */}
                  <div className={`p-4 rounded-2xl border flex items-center gap-3 ${
                    checksResult.passed
                      ? "bg-emerald-50 border-emerald-200 text-emerald-800"
                      : "bg-rose-50 border-rose-200 text-rose-800"
                  }`}>
                    {checksResult.passed ? (
                      <CheckCircle2 className="w-6 h-6 text-emerald-600 shrink-0" />
                    ) : (
                      <AlertTriangle className="w-6 h-6 text-rose-600 shrink-0" />
                    )}
                    <div>
                      <h4 className="text-sm font-bold uppercase tracking-wide">
                        {checksResult.passed ? "All Quality Checks Passed" : "Quality Inspection Warnings / Failures Detected"}
                      </h4>
                      <p className="text-xs opacity-90 mt-0.5">
                        {checksResult.passed
                          ? "This concept satisfies all five automated quality gates and is ready for curriculum review."
                          : "Review the quality check breakdowns below and regenerate or edit the concept content."}
                      </p>
                    </div>
                  </div>

                  {/* 5 Automated Check Cards */}
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                    {/* Check 1: Required Fields */}
                    <div className="bg-slate-50 border border-slate-200/80 rounded-2xl p-3.5 space-y-1">
                      <div className="flex items-center justify-between">
                        <span className="text-xs font-bold text-slate-900">1. Required Fields</span>
                        <span className={`text-[10px] font-mono px-2 py-0.5 rounded font-bold uppercase ${
                          checksResult.checks?.required_fields ? "bg-emerald-50 text-emerald-700 border border-emerald-200" : "bg-rose-50 text-rose-700 border border-rose-200"
                        }`}>
                          {checksResult.checks?.required_fields ? "Pass" : "Fail"}
                        </span>
                      </div>
                      <p className="text-[11px] text-slate-500">
                        10-part short lesson format, definition, examples, practice drills, quick checks.
                      </p>
                    </div>

                    {/* Check 2: No External URLs */}
                    <div className="bg-slate-50 border border-slate-200/80 rounded-2xl p-3.5 space-y-1">
                      <div className="flex items-center justify-between">
                        <span className="text-xs font-bold text-slate-900">2. Zero External URLs</span>
                        <span className={`text-[10px] font-mono px-2 py-0.5 rounded font-bold uppercase ${
                          checksResult.checks?.no_urls ? "bg-emerald-50 text-emerald-700 border border-emerald-200" : "bg-rose-50 text-rose-700 border border-rose-200"
                        }`}>
                          {checksResult.checks?.no_urls ? "Pass" : "Fail"}
                        </span>
                      </div>
                      <p className="text-[11px] text-slate-500">
                        Self-contained textbook chapter without external links or promotional URLs.
                      </p>
                    </div>

                    {/* Check 3: Reading Time */}
                    <div className="bg-slate-50 border border-slate-200/80 rounded-2xl p-3.5 space-y-1">
                      <div className="flex items-center justify-between">
                        <span className="text-xs font-bold text-slate-900">3. Reading Duration</span>
                        <span className={`text-[10px] font-mono px-2 py-0.5 rounded font-bold uppercase ${
                          checksResult.checks?.reading_time_ok ? "bg-emerald-50 text-emerald-700 border border-emerald-200" : "bg-amber-50 text-amber-700 border border-amber-200"
                        }`}>
                          {checksResult.checks?.reading_time_ok ? "Pass" : "Warning"}
                        </span>
                      </div>
                      <p className="text-[11px] text-slate-500">
                        Target ~8-12m. Calculated: <strong className="text-slate-700">{checksResult.reading_time_minutes} min</strong> ({checksResult.word_count} words).
                      </p>
                    </div>

                    {/* Check 4: Visual Uniqueness */}
                    <div className="bg-slate-50 border border-slate-200/80 rounded-2xl p-3.5 space-y-1">
                      <div className="flex items-center justify-between">
                        <span className="text-xs font-bold text-slate-900">4. Visual Uniqueness</span>
                        <span className={`text-[10px] font-mono px-2 py-0.5 rounded font-bold uppercase ${
                          checksResult.checks?.visual_unique ? "bg-emerald-50 text-emerald-700 border border-emerald-200" : "bg-rose-50 text-rose-700 border border-rose-200"
                        }`}>
                          {checksResult.checks?.visual_unique ? "Unique" : "Duplicate"}
                        </span>
                      </div>
                      <p className="text-[11px] text-slate-500">
                        Diagram hash: {checksResult.visual_hash ? <code className="text-indigo-600 font-mono text-[10px]">{checksResult.visual_hash.slice(0, 12)}...</code> : "None (visual omitted)"}.
                      </p>
                    </div>

                    {/* Check 5: Code Execution Check */}
                    <div className="bg-slate-50 border border-slate-200/80 rounded-2xl p-3.5 space-y-1 sm:col-span-2">
                      <div className="flex items-center justify-between">
                        <span className="text-xs font-bold text-slate-900">5. Code Block Execution Flags</span>
                        <span className={`text-[10px] font-mono px-2 py-0.5 rounded font-bold uppercase ${
                          checksResult.checks?.code_execution_flagged ? "bg-emerald-50 text-emerald-700 border border-emerald-200" : "bg-slate-100 text-slate-600 border border-slate-200"
                        }`}>
                          {checksResult.checks?.code_execution_flagged ? "Flagged" : "No code blocks"}
                        </span>
                      </div>
                      <p className="text-[11px] text-slate-500">
                        Executable code snippets are flagged with <code className="text-amber-700 font-mono text-[10px]">needs_execution_check: true</code> for verification.
                      </p>
                    </div>
                  </div>

                  {/* Errors & Warnings Lists */}
                  {checksResult.errors?.length > 0 && (
                    <div className="p-3.5 rounded-2xl bg-rose-50 border border-rose-200 space-y-1 text-xs">
                      <span className="font-bold text-rose-700 uppercase tracking-wide block">Validation Errors:</span>
                      <ul className="list-disc list-inside text-rose-800 space-y-0.5">
                        {checksResult.errors.map((e, idx) => (
                          <li key={idx}>{e}</li>
                        ))}
                      </ul>
                    </div>
                  )}

                  {checksResult.warnings?.length > 0 && (
                    <div className="p-3.5 rounded-2xl bg-amber-50 border border-amber-200 space-y-1 text-xs">
                      <span className="font-bold text-amber-700 uppercase tracking-wide block">Warnings:</span>
                      <ul className="list-disc list-inside text-amber-800 space-y-0.5">
                        {checksResult.warnings.map((w, idx) => (
                          <li key={idx}>{w}</li>
                        ))}
                      </ul>
                    </div>
                  )}
                </div>
              ) : null}
            </div>

            {/* Modal Footer */}
            <div className="px-6 py-4 border-t border-slate-100 bg-white flex items-center justify-between">
              <button
                type="button"
                onClick={() => setIsChecksModalOpen(false)}
                className="px-4 py-2 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-700 font-semibold transition text-xs"
              >
                Close
              </button>

              <button
                type="button"
                disabled={regeneratingSingle}
                onClick={() => handleRegenerateSingleConcept(checksConcept.id)}
                className="px-5 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-700 disabled:opacity-50 text-white font-semibold transition flex items-center gap-2 shadow-sm shadow-indigo-600/20 text-xs sm:text-sm"
              >
                <RefreshCw className="w-4 h-4" />
                <span>{regeneratingSingle ? "Regenerating..." : "Regenerate Concept Now"}</span>
              </button>
            </div>
          </div>
        </div>
      )}

      {/* ------------------------------------------------------------- */}
      {/* Domain Builder Phase 3: Concept Review & Inline Edit Drawer */}
      {/* ------------------------------------------------------------- */}
      {reviewConcept && (
        <div className="fixed inset-0 z-50 overflow-y-auto bg-slate-900/40 backdrop-blur-sm flex justify-end p-0 sm:p-4 animate-in fade-in duration-200">
          <div className="bg-white border-l sm:border border-slate-200/80 w-full max-w-4xl h-full sm:h-auto sm:max-h-[96vh] flex flex-col shadow-2xl overflow-hidden sm:rounded-3xl my-auto">
            {/* Modal Header */}
            <div className="px-6 py-4 border-b border-slate-100 bg-white sticky top-0 z-20 flex flex-wrap items-center justify-between gap-3">
              <div className="space-y-1">
                <div className="flex items-center gap-2">
                  <span className="text-[10px] font-mono font-bold uppercase tracking-wider text-indigo-600">
                    Curriculum Review Queue &bull; 10-Part Lesson Format
                  </span>
                  <span className={`text-[10px] font-mono font-bold uppercase px-2 py-0.5 rounded-full ${
                    reviewConcept.status === "reviewed" ? "bg-purple-50 text-purple-700 border border-purple-200" :
                    reviewConcept.status === "drafted" ? "bg-sky-50 text-sky-700 border border-sky-200" :
                    reviewConcept.status === "needs_content" ? "bg-amber-50 text-amber-700 border border-amber-200" :
                    "bg-emerald-50 text-emerald-700 border border-emerald-200"
                  }`}>
                    {reviewConcept.status?.replace("_", " ") || "published"}
                  </span>
                  <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-slate-100 text-slate-600 border border-slate-200">
                    Tier: {reviewConcept.tier || "standard"}
                  </span>
                </div>
                <h3 className="text-lg sm:text-xl font-bold text-slate-900 truncate max-w-xl">
                  {reviewConcept.title}
                </h3>
              </div>

              <div className="flex items-center gap-2">
                <button
                  type="button"
                  onClick={() => setIsInlineEditing(!isInlineEditing)}
                  className={`px-3 py-1.5 rounded-xl text-xs font-semibold transition flex items-center gap-1.5 border ${
                    isInlineEditing
                      ? "bg-amber-600 hover:bg-amber-700 text-white border-amber-600 shadow-sm shadow-amber-600/20"
                      : "bg-slate-100 hover:bg-slate-200 text-slate-700 border-slate-200"
                  }`}
                >
                  {isInlineEditing ? <Eye className="w-3.5 h-3.5" /> : <Edit2 className="w-3.5 h-3.5" />}
                  <span>{isInlineEditing ? "Preview Mode" : "Inline Edit"}</span>
                </button>

                <button
                  type="button"
                  onClick={() => setReviewConcept(null)}
                  className="p-2 text-slate-400 hover:text-slate-600 rounded-xl hover:bg-slate-100 transition"
                >
                  <X className="w-5 h-5" />
                </button>
              </div>
            </div>

            {/* Quality Summary Bar */}
            {reviewQualityReport && (
              <div className="px-6 py-2.5 bg-slate-50 border-b border-slate-100 space-y-2 text-xs">
                <div className="flex flex-wrap items-center justify-between gap-3">
                  <div className="flex items-center gap-2">
                    <span className={`px-2 py-0.5 rounded font-mono font-bold text-[10px] uppercase ${
                      reviewQualityReport.passed ? "bg-emerald-50 text-emerald-700 border border-emerald-200" : "bg-rose-50 text-rose-700 border border-rose-200"
                    }`}>
                      {reviewQualityReport.passed ? "All Checks Passed" : "Quality Issues Detected"}
                    </span>
                    <span className="text-slate-500 text-[11px] font-mono">
                      ~{reviewQualityReport.reading_time_minutes} min read ({reviewQualityReport.word_count} words)
                    </span>
                  </div>

                  <div className="flex flex-wrap items-center gap-1.5 text-[10px] font-mono">
                    <span className={`inline-flex items-center gap-1 px-1.5 py-0.5 rounded ${reviewQualityReport.checks?.required_fields ? "bg-emerald-50 text-emerald-700 border border-emerald-200" : "bg-rose-50 text-rose-700 border border-rose-200"}`}>
                      <span>Req Fields</span>
                      {reviewQualityReport.checks?.required_fields ? <CheckCircle2 className="w-3 h-3 text-emerald-600 inline" /> : <XCircle className="w-3 h-3 text-rose-500 inline" />}
                    </span>
                    <span className={`inline-flex items-center gap-1 px-1.5 py-0.5 rounded ${reviewQualityReport.checks?.no_urls ? "bg-emerald-50 text-emerald-700 border border-emerald-200" : "bg-rose-50 text-rose-700 border border-rose-200"}`}>
                      <span>Zero URLs</span>
                      {reviewQualityReport.checks?.no_urls ? <CheckCircle2 className="w-3 h-3 text-emerald-600 inline" /> : <XCircle className="w-3 h-3 text-rose-500 inline" />}
                    </span>
                    <span className={`inline-flex items-center gap-1 px-1.5 py-0.5 rounded ${reviewQualityReport.checks?.reading_time_ok ? "bg-emerald-50 text-emerald-700 border border-emerald-200" : "bg-amber-50 text-amber-800 border border-amber-200"}`}>
                      <span>8-12m Time</span>
                      {reviewQualityReport.checks?.reading_time_ok ? <CheckCircle2 className="w-3 h-3 text-emerald-600 inline" /> : <AlertTriangle className="w-3 h-3 text-amber-600 inline" />}
                    </span>
                    <span className={`inline-flex items-center gap-1 px-1.5 py-0.5 rounded ${reviewQualityReport.checks?.visual_appropriate !== false ? "bg-emerald-50 text-emerald-700 border border-emerald-200" : "bg-rose-50 text-rose-700 border border-rose-200"}`}>
                      <span>Visual Req</span>
                      {reviewQualityReport.checks?.visual_appropriate !== false ? <CheckCircle2 className="w-3 h-3 text-emerald-600 inline" /> : <XCircle className="w-3 h-3 text-rose-500 inline" />}
                    </span>
                    <span className={`inline-flex items-center gap-1 px-1.5 py-0.5 rounded ${reviewQualityReport.checks?.visual_unique ? "bg-emerald-50 text-emerald-700 border border-emerald-200" : "bg-rose-50 text-rose-700 border border-rose-200"}`}>
                      <span>Visual Unique</span>
                      {reviewQualityReport.checks?.visual_unique ? <CheckCircle2 className="w-3 h-3 text-emerald-600 inline" /> : <XCircle className="w-3 h-3 text-rose-500 inline" />}
                    </span>
                    <span className={`inline-flex items-center gap-1 px-1.5 py-0.5 rounded ${reviewQualityReport.checks?.code_execution_flagged ? "bg-emerald-50 text-emerald-700 border border-emerald-200" : "bg-slate-100 text-slate-600 border border-slate-200"}`}>
                      <span>Exec Flagged</span>
                      {reviewQualityReport.checks?.code_execution_flagged ? <CheckCircle2 className="w-3 h-3 text-emerald-600 inline" /> : <Minus className="w-3 h-3 text-slate-400 inline" />}
                    </span>
                  </div>
                </div>

                {reviewQualityReport.errors && reviewQualityReport.errors.length > 0 && (
                  <div className="rounded-lg bg-rose-50 border border-rose-200 px-3 py-1.5 text-[11px] text-rose-800 space-y-0.5">
                    {reviewQualityReport.errors.map((err, eIdx) => (
                      <div key={eIdx}>• {err}</div>
                    ))}
                  </div>
                )}
              </div>
            )}

            {/* Modal Body */}
            <div className="flex-1 overflow-y-auto p-6 space-y-6 text-xs sm:text-sm">
              {reviewConcept.reviewer_note && (
                <div className="p-3.5 rounded-2xl bg-amber-50 border border-amber-200 space-y-1">
                  <span className="font-bold text-amber-800 uppercase text-[10px] tracking-wider block">
                    Previous Reviewer Note:
                  </span>
                  <p className="text-amber-900/90 italic">{reviewConcept.reviewer_note}</p>
                </div>
              )}

              {isInlineEditing ? (
                /* Dynamic Inline Editing Form */
                <div className="space-y-4">
                  <div className="p-3 bg-amber-50 border border-amber-200 rounded-xl text-xs text-amber-800 flex items-center gap-2">
                    <Edit2 className="w-4 h-4 text-amber-600 shrink-0" />
                    <span>Editing lesson content inline. You can add, reorder, or remove any block multiple times. Changes are re-evaluated against automated quality checks upon saving.</span>
                  </div>

                  <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                    <div className="sm:col-span-2 space-y-1">
                      <label className="text-[11px] font-bold uppercase text-slate-700 tracking-wider">Title</label>
                      <input
                        type="text"
                        value={inlineFormMeta.title || ""}
                        onChange={(e) => setInlineFormMeta({ ...inlineFormMeta, title: e.target.value })}
                        className="w-full bg-slate-50 border border-slate-200 text-slate-900 rounded-xl p-2.5 focus:bg-white focus:border-indigo-500 font-semibold text-xs"
                      />
                    </div>
                    <div className="space-y-1">
                      <label className="text-[11px] font-bold uppercase text-slate-700 tracking-wider">Estimated Minutes</label>
                      <input
                        type="number"
                        value={inlineFormMeta.estimated_minutes || 10}
                        onChange={(e) => setInlineFormMeta({ ...inlineFormMeta, estimated_minutes: Number(e.target.value) })}
                        className="w-full bg-slate-50 border border-slate-200 text-slate-900 rounded-xl p-2.5 focus:bg-white focus:border-indigo-500 font-mono text-xs"
                      />
                    </div>
                  </div>

                  {/* Add Content Block Action Bar */}
                  <div className="p-4 bg-slate-50 border border-slate-200 rounded-2xl space-y-2.5">
                    <div className="flex items-center justify-between">
                      <span className="text-[11px] font-bold uppercase tracking-wider text-slate-700">
                        Topic Content Blocks ({inlineBlocks.length} Total):
                      </span>
                      <span className="text-[10px] text-indigo-600 font-mono font-bold">
                        Add any block type multiple times in any order
                      </span>
                    </div>
                    <p className="text-[11px] text-slate-500">
                      Click any block below to append it to this topic. You can add multiple code blocks, notes, diagrams, etc.
                    </p>
                    <div className="flex flex-wrap gap-1.5 text-xs">
                      {[
                        { type: "notes", label: "+ Notes / Overview" },
                        { type: "subpoints", label: "+ Sub-Points" },
                        { type: "code", label: "+ Code Example" },
                        { type: "diagram", label: "+ Architecture Diagram" },
                        { type: "problem", label: "+ Worked Problem" },
                        { type: "failures", label: "+ Failures & Pitfalls" },
                        { type: "takeaways", label: "+ Takeaways" },
                        { type: "godeeper", label: "+ Go Deeper" },
                      ].map((b) => (
                        <button
                          key={b.type}
                          type="button"
                          onClick={() => setInlineBlocks((prev) => [...prev, createEmptyBlock(b.type as any)])}
                          className="px-3 py-1.5 rounded-xl font-semibold transition flex items-center gap-1 border text-xs bg-white text-slate-700 border-slate-200 hover:border-indigo-500 hover:text-indigo-600 hover:bg-indigo-50/30"
                        >
                          <span>{b.label}</span>
                        </button>
                      ))}
                    </div>
                  </div>

                  {/* Render Dynamic Block Cards */}
                  <div className="space-y-3">
                    {inlineBlocks.length === 0 ? (
                      <div className="p-6 text-center border border-dashed border-slate-200 rounded-2xl text-slate-500 text-xs">
                        No content blocks. Click any button above to add notes, code, diagrams, etc.
                      </div>
                    ) : (
                      inlineBlocks.map((block, idx) =>
                        renderBlockCard(block, idx, inlineBlocks, setInlineBlocks)
                      )
                    )}
                  </div>

                  <div className="flex items-center justify-end gap-2 pt-2">
                    <button
                      type="button"
                      onClick={() => setIsInlineEditing(false)}
                      className="px-4 py-2 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-700 font-semibold text-xs"
                    >
                      Cancel
                    </button>
                    <button
                      type="button"
                      disabled={savingInlineEdit}
                      onClick={handleSaveInlineEdit}
                      className="px-6 py-2 rounded-xl bg-emerald-600 hover:bg-emerald-700 disabled:opacity-50 text-white font-semibold text-xs transition shadow-sm shadow-emerald-600/20 flex items-center gap-1.5"
                    >
                      <Check className="w-3.5 h-3.5" />
                      <span>{savingInlineEdit ? "Saving..." : "Save Inline Edits"}</span>
                    </button>
                  </div>
                </div>
              ) : (
                /* Dynamic Textbook Lesson Preview */
                <div className="space-y-6">
                  {inlineBlocks.length === 0 ? (
                    <div className="p-6 rounded-2xl bg-slate-50 border border-dashed border-slate-200 text-center space-y-2">
                      <p className="text-sm font-semibold text-slate-800">No content blocks defined for this topic yet.</p>
                      <p className="text-xs text-slate-500">
                        Click <span className="text-amber-700 font-semibold">&quot;Inline Edit&quot;</span> above to add blocks (Notes, Sub-Points, Code, Diagrams, etc.) and save content.
                      </p>
                    </div>
                  ) : (
                    inlineBlocks.map((block, idx) => {
                      const blockNum = idx + 1;
                      if (block.type === "notes") {
                        const text = block.notesText || "";
                        if (!text.trim()) return null;
                        return (
                          <section key={block.id || idx} className="space-y-2">
                            <div className="flex items-center gap-2">
                              <span className="w-5 h-5 rounded-full bg-blue-100 border border-blue-200 text-blue-700 flex items-center justify-center text-[10px] font-bold font-mono">
                                {blockNum}
                              </span>
                              <h4 className="text-sm font-bold uppercase tracking-wider text-blue-700">
                                {block.title || "Formal Definition & Conceptual Foundation"}
                              </h4>
                            </div>
                            <div className="p-4 rounded-2xl bg-slate-50 border border-slate-200/80 space-y-3 leading-relaxed text-slate-800 text-xs sm:text-sm">
                              {text.split("\n\n").map((para, pIdx) => (
                                <p key={pIdx}>{para}</p>
                              ))}
                            </div>
                          </section>
                        );
                      }

                      if (block.type === "subpoints") {
                        const text = block.subpointsText || "";
                        if (!text.trim()) return null;
                        return (
                          <section key={block.id || idx} className="space-y-2">
                            <div className="flex items-center gap-2">
                              <span className="w-5 h-5 rounded-full bg-indigo-100 border border-indigo-200 text-indigo-700 flex items-center justify-center text-[10px] font-bold font-mono">
                                {blockNum}
                              </span>
                              <h4 className="text-sm font-bold uppercase tracking-wider text-indigo-700">
                                {block.title || "Core Sub-Points & Execution Mechanics"}
                              </h4>
                            </div>
                            <div className="p-4 rounded-2xl bg-slate-50 border border-slate-200/80 text-xs sm:text-sm">
                              <ul className="list-disc list-inside space-y-1.5 text-slate-700">
                                {text.split("\n").filter(Boolean).map((pt, pIdx) => (
                                  <li key={pIdx}>{pt}</li>
                                ))}
                              </ul>
                            </div>
                          </section>
                        );
                      }

                      if (block.type === "code") {
                        const snippet = block.codeSnippet || "";
                        if (!snippet.trim() || snippet.includes("function execute()")) return null;
                        return (
                          <section key={block.id || idx} className="space-y-2">
                            <div className="flex items-center gap-2">
                              <span className="w-5 h-5 rounded-full bg-emerald-100 border border-emerald-200 text-emerald-700 flex items-center justify-center text-[10px] font-bold font-mono">
                                {blockNum}
                              </span>
                              <h4 className="text-sm font-bold uppercase tracking-wider text-emerald-700">
                                {block.title || "Code Example & Expected Output"}
                              </h4>
                            </div>
                            <div className="p-4 rounded-2xl bg-slate-50 border border-slate-200 space-y-2.5">
                              <pre className="p-3.5 rounded-xl bg-white border border-slate-200 text-slate-900 font-mono text-[11px] overflow-x-auto whitespace-pre-wrap shadow-2xs">
                                {snippet}
                              </pre>
                              {block.codeOutput && (
                                <div className="text-[11px] font-mono text-slate-600">
                                  Output: <code className="text-slate-900 font-semibold">{block.codeOutput}</code>
                                </div>
                              )}
                            </div>
                          </section>
                        );
                      }

                      if (block.type === "diagram") {
                        const diagram = block.diagramText || "";
                        if (!diagram.trim() || diagram === "No diagram defined") return null;
                        return (
                          <section key={block.id || idx} className="space-y-2">
                            <div className="flex items-center gap-2">
                              <span className="w-5 h-5 rounded-full bg-cyan-100 border border-cyan-200 text-cyan-700 flex items-center justify-center text-[10px] font-bold font-mono">
                                {blockNum}
                              </span>
                              <h4 className="text-sm font-bold uppercase tracking-wider text-cyan-700">
                                {block.title || block.diagramCaption || "Architectural Diagram & Dataflow"}
                              </h4>
                            </div>
                            <div className="p-4 rounded-2xl bg-slate-50 border border-slate-200 font-mono text-xs text-slate-800 overflow-x-auto">
                              <pre className="whitespace-pre-wrap">{diagram}</pre>
                            </div>
                          </section>
                        );
                      }

                      if (block.type === "problem") {
                        const probCase = block.problemCase || "";
                        const probCode = block.problemCode || "";
                        if ((!probCase.trim() || probCase === "No case study provided") && !probCode.trim()) return null;
                        return (
                          <section key={block.id || idx} className="space-y-2">
                            <div className="flex items-center gap-2">
                              <span className="w-5 h-5 rounded-full bg-amber-100 border border-amber-200 text-amber-700 flex items-center justify-center text-[10px] font-bold font-mono">
                                {blockNum}
                              </span>
                              <h4 className="text-sm font-bold uppercase tracking-wider text-amber-700">
                                {block.title || "Worked Real-World Problem / Production Case Study"}
                              </h4>
                            </div>
                            <div className="p-4 rounded-2xl bg-slate-50 border border-slate-200 space-y-3 text-xs sm:text-sm">
                              {probCase && probCase !== "No case study provided" && (
                                <p className="text-slate-700 leading-relaxed">{probCase}</p>
                              )}
                              {probCode && (
                                <pre className="p-3 rounded-xl bg-white border border-slate-200 text-slate-900 font-mono text-[11px] overflow-x-auto whitespace-pre-wrap shadow-2xs">
                                  {probCode}
                                </pre>
                              )}
                            </div>
                          </section>
                        );
                      }

                      if (block.type === "failures") {
                        const failures = block.failuresText || "";
                        if (!failures.trim()) return null;
                        return (
                          <section key={block.id || idx} className="space-y-2">
                            <div className="flex items-center gap-2">
                              <span className="w-5 h-5 rounded-full bg-rose-100 border border-rose-200 text-rose-700 flex items-center justify-center text-[10px] font-bold font-mono">
                                {blockNum}
                              </span>
                              <h4 className="text-sm font-bold uppercase tracking-wider text-rose-700">
                                {block.title || "Common Failure Modes & Defensive Habits"}
                              </h4>
                            </div>
                            <div className="p-4 rounded-2xl bg-slate-50 border border-slate-200 text-xs sm:text-sm">
                              <ul className="list-disc list-inside space-y-1 text-slate-700">
                                {failures.split("\n").filter(Boolean).map((m, mIdx) => (
                                  <li key={mIdx}>{m}</li>
                                ))}
                              </ul>
                            </div>
                          </section>
                        );
                      }

                      if (block.type === "takeaways") {
                        const takeaways = block.takeawaysText || "";
                        if (!takeaways.trim()) return null;
                        return (
                          <section key={block.id || idx} className="space-y-2">
                            <div className="flex items-center gap-2">
                              <span className="w-5 h-5 rounded-full bg-purple-100 border border-purple-200 text-purple-700 flex items-center justify-center text-[10px] font-bold font-mono">
                                {blockNum}
                              </span>
                              <h4 className="text-sm font-bold uppercase tracking-wider text-purple-700">
                                {block.title || "Key Architectural Principles & Takeaways"}
                              </h4>
                            </div>
                            <div className="p-4 rounded-2xl bg-slate-50 border border-slate-200 text-xs sm:text-sm">
                              <ul className="list-disc list-inside space-y-1 text-slate-700">
                                {takeaways.split("\n").filter(Boolean).map((t, tIdx) => (
                                  <li key={tIdx}>{t}</li>
                                ))}
                              </ul>
                            </div>
                          </section>
                        );
                      }

                      if (block.type === "godeeper") {
                        const internals = block.goDeeperInternals || "";
                        const tradeoffs = block.goDeeperTradeoffs || "";
                        if (!internals.trim() && !tradeoffs.trim()) return null;
                        return (
                          <section key={block.id || idx} className="border border-indigo-200 rounded-2xl overflow-hidden bg-indigo-50/30">
                            <button
                              type="button"
                              onClick={() => setExpandedGoDeeper(!expandedGoDeeper)}
                              className="w-full p-4 flex items-center justify-between text-left hover:bg-indigo-50/60 transition cursor-pointer"
                            >
                              <div className="flex items-center gap-2.5">
                                <span className="w-6 h-6 rounded-lg bg-indigo-100 border border-indigo-200 text-indigo-700 flex items-center justify-center text-xs font-bold font-mono">
                                  {blockNum}
                                </span>
                                <div>
                                  <span className="text-xs font-bold uppercase text-indigo-700 block tracking-wider">
                                    {block.title || "Go Deeper: Under The Hood, Performance & Tradeoffs"}
                                  </span>
                                  <span className="text-[11px] text-slate-500">
                                    {expandedGoDeeper ? "Click to collapse deep architectural internals" : "Collapsed by default &bull; Click to inspect runtime internals"}
                                  </span>
                                </div>
                              </div>
                              <span className="text-indigo-600 font-semibold text-xs flex items-center gap-1">
                                {expandedGoDeeper ? (
                                  <>
                                    <span>Collapse</span>
                                    <ChevronUp className="w-3.5 h-3.5" />
                                  </>
                                ) : (
                                  <>
                                    <span>Expand</span>
                                    <ChevronDown className="w-3.5 h-3.5" />
                                  </>
                                )}
                              </span>
                            </button>

                            {expandedGoDeeper && (
                              <div className="p-4 border-t border-indigo-100 space-y-3 bg-white animate-in fade-in duration-200 text-xs sm:text-sm">
                                {Boolean(internals.trim()) && (
                                  <div className="space-y-1">
                                    <span className="text-[10px] font-mono font-bold uppercase text-indigo-600 block">Runtime Internals &amp; Memory Layout:</span>
                                    <p className="text-slate-700 leading-relaxed">{internals}</p>
                                  </div>
                                )}
                                {Boolean(tradeoffs.trim()) && (
                                  <div className="space-y-1 pt-2 border-t border-slate-100">
                                    <span className="text-[10px] font-mono font-bold uppercase text-indigo-600 block">Time &amp; Space Complexity Tradeoffs:</span>
                                    <p className="text-slate-700 leading-relaxed">{tradeoffs}</p>
                                  </div>
                                )}
                              </div>
                            )}
                          </section>
                        );
                      }

                      return null;
                    })
                  )}
                </div>
              )}
            </div>

            {/* Modal Footer Review Actions */}
            <div className="px-6 py-4 border-t border-slate-100 bg-white sticky bottom-0 z-20 flex flex-wrap items-center justify-between gap-3">
              <div className="flex items-center gap-2">
                <input
                  type="text"
                  placeholder="Optional review note..."
                  value={reviewApproveNote}
                  onChange={(e) => setReviewApproveNote(e.target.value)}
                  className="bg-slate-50 border border-slate-200 text-slate-900 rounded-xl px-3 py-2 text-xs w-64 focus:bg-white focus:border-indigo-500 font-sans"
                />
              </div>

              <div className="flex items-center gap-2.5">
                <button
                  type="button"
                  onClick={handleOpenRejectModal}
                  className="px-4 py-2 rounded-xl bg-rose-50 hover:bg-rose-100 text-rose-700 font-semibold transition flex items-center gap-1.5 border border-rose-200 text-xs"
                >
                  <X className="w-3.5 h-3.5" />
                  <span>Reject with note</span>
                </button>

                <button
                  type="button"
                  disabled={approvingConcept}
                  onClick={handleApproveConcept}
                  className="px-5 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 disabled:opacity-50 text-white font-semibold transition flex items-center gap-2 shadow-sm shadow-emerald-600/20 text-xs sm:text-sm"
                >
                  <Check className="w-4 h-4" />
                  <span>{approvingConcept ? "Approving..." : "Approve (Mark Reviewed)"}</span>
                </button>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* ------------------------------------------------------------- */}
      {/* Domain Builder Phase 3: Rejection with Note Modal */}
      {/* ------------------------------------------------------------- */}
      {isRejectModalOpen && reviewConcept && (
        <div className="fixed inset-0 z-50 overflow-y-auto bg-slate-900/40 backdrop-blur-sm flex items-center justify-center p-4 animate-in fade-in duration-150">
          <div className="bg-white border border-rose-200 rounded-3xl w-full max-w-lg p-6 space-y-4 shadow-2xl animate-in zoom-in-95 duration-150">
            <div className="flex items-center gap-2.5">
              <span className="w-9 h-9 rounded-xl bg-rose-50 text-rose-600 flex items-center justify-center font-bold text-sm border border-rose-200 shrink-0">
                <X className="w-5 h-5" />
              </span>
              <div>
                <h3 className="text-base font-bold text-slate-900">Reject Concept</h3>
                <p className="text-xs text-rose-600 font-medium">Requires revision: &quot;{reviewConcept.title}&quot;</p>
              </div>
            </div>

            {rejectError && (
              <AlertBanner variant="error" onDismiss={() => setRejectError(null)}>
                {rejectError}
              </AlertBanner>
            )}

            <div className="space-y-1.5">
              <label className="text-xs font-bold uppercase text-slate-700 tracking-wider">
                Defect or Revision Note <span className="text-rose-600">*</span>
              </label>
              <textarea
                rows={4}
                required
                placeholder="Explain what must be improved (e.g. 'Add 2 realistic database deadlock code examples; remove excessive theory')..."
                value={rejectNoteInput}
                onChange={(e) => setRejectNoteInput(e.target.value)}
                className="w-full bg-slate-50 border border-slate-200 text-slate-900 rounded-xl p-3 focus:bg-white focus:outline-none focus:border-rose-500 text-xs leading-relaxed placeholder:text-slate-400"
              />
              <p className="text-[11px] text-slate-500">
                This note will be recorded in the audit log and stored on the concept as feedback for the author or generator.
              </p>
            </div>

            <div className="flex items-center justify-end gap-2.5 pt-2">
              <button
                type="button"
                onClick={() => setIsRejectModalOpen(false)}
                className="px-4 py-2 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-700 font-semibold text-xs"
              >
                Cancel
              </button>
              <button
                type="button"
                disabled={rejectingConcept || !rejectNoteInput.trim()}
                onClick={handleConfirmReject}
                className="px-5 py-2.5 rounded-xl bg-rose-600 hover:bg-rose-700 disabled:opacity-50 text-white font-semibold text-xs transition shadow-sm shadow-rose-600/20"
              >
                {rejectingConcept ? "Rejecting..." : "Confirm Reject to Needs Content"}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* ------------------------------------------------------------- */}
      {/* Domain Builder Phase 3: Publish Validation Gating Modal */}
      {/* ------------------------------------------------------------- */}
      {isPublishModalOpen && publishTarget && (
        <div className="fixed inset-0 z-50 overflow-y-auto bg-slate-900/40 backdrop-blur-sm flex items-center justify-center p-4 animate-in fade-in duration-150">
          <div className="bg-white border border-slate-200/80 rounded-3xl w-full max-w-2xl p-6 space-y-5 shadow-2xl animate-in zoom-in-95 duration-150">
            {/* Header */}
            <div className="flex items-center justify-between border-b border-slate-100 pb-3">
              <div className="flex items-center gap-2.5">
                <span className="w-9 h-9 rounded-xl bg-emerald-50 text-emerald-600 flex items-center justify-center font-bold text-sm border border-emerald-200 shrink-0">
                  <Rocket className="w-5 h-5" />
                </span>
                <div>
                  <h3 className="text-base font-bold text-slate-900">
                    Publish Curriculum: {publishTarget.title}
                  </h3>
                  <span className="text-xs text-slate-500 font-mono">
                    Target: {publishTarget.type === "week" ? "Curriculum Week" : "Whole Domain"}
                  </span>
                </div>
              </div>
              <button
                type="button"
                onClick={() => setIsPublishModalOpen(false)}
                className="p-1.5 rounded-lg text-slate-400 hover:text-slate-600 hover:bg-slate-100 transition"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            {/* Validation State Display */}
            {loadingValidation ? (
              <div className="p-8 text-center space-y-3">
                <div className="w-8 h-8 border-2 border-indigo-600 border-t-transparent rounded-full animate-spin mx-auto" />
                <p className="text-xs text-slate-600 font-mono">
                  Evaluating publish validation gates (quality checks, status review, practice tasks)...
                </p>
              </div>
            ) : publishValidation ? (
              <div className="space-y-4">
                {/* Status Callout Banner */}
                {publishValidation.can_publish ? (
                  <div className="p-4 rounded-2xl bg-emerald-50 border border-emerald-200 space-y-1">
                    <div className="flex items-center gap-2 text-emerald-700 font-bold text-sm">
                      <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" />
                      <span>Ready to Publish! All Validation Gates Passed</span>
                    </div>
                    <p className="text-xs text-emerald-800">
                      All concepts are reviewed, meet automated quality checks, and satisfy practice problem requirements.
                    </p>
                  </div>
                ) : (
                  <div className="p-4 rounded-2xl bg-rose-50 border border-rose-200 space-y-1">
                    <div className="flex items-center gap-2 text-rose-700 font-bold text-sm">
                      <AlertCircle className="w-4 h-4 text-rose-600 shrink-0" />
                      <span>Publishing Blocked: {publishValidation.blocking_errors.length} Gate Violations Found</span>
                    </div>
                    <p className="text-xs text-rose-800">
                      Curriculum cannot be published until all gating criteria are satisfied. Click any item below to jump directly to it.
                    </p>
                  </div>
                )}

                {/* Progress Summary */}
                <div className="grid grid-cols-2 sm:grid-cols-3 gap-3 p-3 bg-slate-50 border border-slate-200 rounded-2xl text-xs font-mono">
                  <div>
                    <span className="text-slate-500 block text-[10px] uppercase">Total Concepts</span>
                    <span className="text-slate-900 font-bold">{publishValidation.total_concepts ?? 0}</span>
                  </div>
                  <div>
                    <span className="text-slate-500 block text-[10px] uppercase">Reviewed Concepts</span>
                    <span className="text-purple-700 font-bold">{publishValidation.reviewed_concepts ?? 0}</span>
                  </div>
                  <div>
                    <span className="text-slate-500 block text-[10px] uppercase">Review Rate</span>
                    <span className="text-emerald-700 font-bold">
                      {(publishValidation.total_concepts || 0) > 0
                        ? `${Math.round(((publishValidation.reviewed_concepts || 0) / (publishValidation.total_concepts || 1)) * 100)}%`
                        : "0%"}
                    </span>
                  </div>
                </div>

                {/* Blocking Errors List with Jump Links */}
                {!publishValidation.can_publish && publishValidation.blocking_errors.length > 0 && (
                  <div className="space-y-2">
                    <span className="text-[11px] font-bold uppercase tracking-wider text-rose-700 block">
                      Blocking Defect List ({publishValidation.blocking_errors.length})
                    </span>
                    <div className="max-h-56 overflow-y-auto space-y-2 pr-1">
                      {publishValidation.blocking_errors.map((err, idx) => (
                        <div
                          key={idx}
                          className="p-3 rounded-xl bg-rose-50/50 border border-rose-200 flex items-start justify-between gap-3 text-xs"
                        >
                          <div className="space-y-0.5 flex-1">
                            <div className="flex items-center gap-2">
                              <span className="px-1.5 py-0.5 rounded font-mono text-[9px] font-bold bg-rose-100 text-rose-700 border border-rose-200 uppercase">
                                {err.code}
                              </span>
                              {err.concept_title && (
                                <span className="font-bold text-slate-900 truncate max-w-xs">
                                  {err.concept_title}
                                </span>
                              )}
                              {err.week_number && (
                                <span className="text-[10px] font-mono text-slate-500">
                                  (Week {err.week_number})
                                </span>
                              )}
                            </div>
                            <p className="text-rose-900 text-[11px] mt-1">{err.message}</p>
                          </div>

                          {err.concept_id && (
                            <button
                              type="button"
                              onClick={() => handleJumpToBlockingConcept(err.concept_id, err.week_number)}
                              className="px-2.5 py-1 rounded-lg bg-indigo-50 hover:bg-indigo-100 text-indigo-700 border border-indigo-200 text-[10px] font-semibold whitespace-nowrap transition flex items-center gap-1"
                            >
                              <span>Jump to Review</span>
                              <ArrowRight className="w-3 h-3" />
                            </button>
                          )}
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {/* Domain Version Tag Input (only when can_publish for Domain) */}
                {publishValidation.can_publish && publishTarget.type === "domain" && (
                  <div className="space-y-1.5 p-3.5 bg-slate-50 border border-slate-200 rounded-2xl">
                    <label className="text-xs font-bold uppercase text-slate-700 tracking-wider block">
                      Syllabus Version Tag
                    </label>
                    <input
                      type="text"
                      value={domainVersionTagInput}
                      onChange={(e) => setDomainVersionTagInput(e.target.value)}
                      placeholder="e.g. v1.0, v1.1"
                      className="w-48 bg-white border border-slate-200 text-slate-900 font-mono rounded-xl p-2.5 text-xs focus:border-indigo-500 font-bold"
                    />
                    <p className="text-[11px] text-slate-500">
                      Tagging this syllabus version locks in curriculum snapshot for student cohort progress.
                    </p>
                  </div>
                )}
              </div>
            ) : null}

            {/* Footer */}
            <div className="flex items-center justify-between border-t border-slate-100 pt-3">
              <button
                type="button"
                onClick={() => setIsPublishModalOpen(false)}
                className="px-4 py-2 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-700 font-semibold text-xs"
              >
                Close
              </button>

              <button
                type="button"
                disabled={!publishValidation?.can_publish || publishingAction}
                onClick={handleExecutePublish}
                className="px-6 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 disabled:opacity-40 disabled:cursor-not-allowed text-white font-semibold text-xs sm:text-sm transition flex items-center gap-2 shadow-sm shadow-emerald-600/20"
              >
                <Rocket className="w-4 h-4" />
                <span>
                  {publishingAction
                    ? "Publishing..."
                    : publishTarget.type === "week"
                    ? "Confirm & Publish Week"
                    : "Confirm & Publish Domain"}
                </span>
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Batch Generation Cancellation Confirmation Modal */}
      <ConfirmModal
        isOpen={isCancelBatchConfirmOpen}
        onClose={() => setIsCancelBatchConfirmOpen(false)}
        onConfirm={handleConfirmCancelBatch}
        title="Cancel Active Batch Generation"
        intent="danger"
        isLoading={jobActionLoading}
        confirmLabel="Cancel Batch Job"
        cancelLabel="Continue Generation"
        description="Are you sure you want to cancel active batch generation? Progress completed up to this point has already been saved."
      />
    </div>
  );
}
