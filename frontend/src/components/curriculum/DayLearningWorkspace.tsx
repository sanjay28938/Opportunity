"use client";

import { useEffect, useMemo, useRef, useState } from "react";
import {
  AlertCircle,
  ArrowLeft,
  BookOpen,
  CheckCircle2,
  ChevronLeft,
  ChevronRight,
  Clock,
  Code2,
  Lock,
  PanelLeft,
  Sparkles,
  X,
} from "lucide-react";
import {
  Concept,
  CurriculumDay,
  DayTask,
  TaskAttemptResponse,
} from "@/types/curriculum";
import ConceptReader from "./ConceptReader";
import TaskCard from "./TaskCard";
import UnderstandingPulse from "./UnderstandingPulse";

export type WorkspaceSelection =
  | { type: "concept"; conceptId: string }
  | { type: "task"; taskId: number }
  | { type: "reflection" };

interface DayLearningWorkspaceProps {
  dayData: CurriculumDay;
  weekNum: number;
  dayNum: number;
  domainId?: number;
  initialSelection?: WorkspaceSelection;
  onExit: () => void;
  onConceptCompleted: (conceptId: string, status: string) => Promise<void> | void;
  learned: string;
  confused: string;
  onLearnedChange: (value: string) => void;
  onConfusedChange: (value: string) => void;
  onSubmitReflection: () => Promise<void> | void;
  reflectionBusy: boolean;
  reflectionDone: boolean;
}

type OrderedItem =
  | { type: "concept"; key: string; label: string; concept: Concept }
  | { type: "task"; key: string; label: string; task: DayTask; index: number }
  | { type: "reflection"; key: string; label: string };

export default function DayLearningWorkspace({
  dayData,
  weekNum,
  dayNum,
  domainId,
  initialSelection,
  onExit,
  onConceptCompleted,
  learned,
  confused,
  onLearnedChange,
  onConfusedChange,
  onSubmitReflection,
  reflectionBusy,
  reflectionDone,
}: DayLearningWorkspaceProps) {
  const concepts = dayData.concepts || [];
  const tasks = dayData.tasks || [];

  const defaultSelection = useMemo<WorkspaceSelection>(() => {
    if (initialSelection) return initialSelection;
    const firstIncomplete = concepts.find(
      (c) => c.user_status !== "completed" && c.user_status !== "needs_revision"
    );
    if (firstIncomplete) {
      return { type: "concept", conceptId: firstIncomplete.id };
    }
    if (concepts[0]) {
      return { type: "concept", conceptId: concepts[0].id };
    }
    if (tasks[0]) {
      return { type: "task", taskId: tasks[0].id };
    }
    return { type: "reflection" };
  }, [initialSelection, concepts, tasks]);

  const [selection, setSelection] = useState<WorkspaceSelection>(defaultSelection);
  const [mobileSidebarOpen, setMobileSidebarOpen] = useState(false);
  const [completedTaskIds, setCompletedTaskIds] = useState<Set<number>>(() => new Set());
  const contentScrollRef = useRef<HTMLDivElement | null>(null);

  // Keep selection synced if caller explicitly updates initialSelection (e.g. clicking a concept)
  useEffect(() => {
    if (initialSelection) {
      setSelection(initialSelection);
    }
  }, [initialSelection]);

  // Scroll right pane to top whenever the selected item changes
  useEffect(() => {
    contentScrollRef.current?.scrollTo({ top: 0, behavior: "smooth" });
  }, [selection]);

  const allConceptsReady =
    concepts.length > 0 &&
    concepts.every(
      (c) => c.user_status === "completed" || c.user_status === "needs_revision"
    );

  const completedConceptsCount = concepts.filter(
    (c) => c.user_status === "completed" || c.user_status === "needs_revision"
  ).length;

  const orderedItems = useMemo<OrderedItem[]>(() => {
    const list: OrderedItem[] = [
      ...concepts.map((c, idx) => ({
        type: "concept" as const,
        key: `concept-${c.id}`,
        label: `Concept ${idx + 1}: ${c.title}`,
        concept: c,
      })),
      ...tasks.map((t, idx) => ({
        type: "task" as const,
        key: `task-${t.id}`,
        label: `Task ${idx + 1}: ${t.title}`,
        task: t,
        index: idx,
      })),
      {
        type: "reflection" as const,
        key: "reflection",
        label: "Daily Reflection & Complete Day",
      },
    ];
    return list;
  }, [concepts, tasks]);

  const currentItemIndex = useMemo(() => {
    return orderedItems.findIndex((item) => {
      if (item.type !== selection.type) return false;
      if (item.type === "concept" && selection.type === "concept") {
        return item.concept.id === selection.conceptId;
      }
      if (item.type === "task" && selection.type === "task") {
        return item.task.id === selection.taskId;
      }
      return item.type === "reflection";
    });
  }, [orderedItems, selection]);

  const prevItem = currentItemIndex > 0 ? orderedItems[currentItemIndex - 1] : null;
  const nextItem =
    currentItemIndex >= 0 && currentItemIndex < orderedItems.length - 1
      ? orderedItems[currentItemIndex + 1]
      : null;

  const selectOrderedItem = (item: OrderedItem) => {
    if (item.type === "concept") {
      setSelection({ type: "concept", conceptId: item.concept.id });
    } else if (item.type === "task") {
      setSelection({ type: "task", taskId: item.task.id });
    } else {
      setSelection({ type: "reflection" });
    }
    setMobileSidebarOpen(false);
  };

  const selectedConcept =
    selection.type === "concept"
      ? concepts.find((c) => c.id === selection.conceptId) || concepts[0] || null
      : null;

  const selectedTaskIndex =
    selection.type === "task"
      ? tasks.findIndex((t) => t.id === selection.taskId)
      : -1;
  const selectedTask =
    selectedTaskIndex >= 0 ? tasks[selectedTaskIndex] : null;

  const firstPendingConcept = concepts.find(
    (c) => c.user_status !== "completed" && c.user_status !== "needs_revision"
  );

  const handleTaskAttemptSubmitted = (taskId: number, res: TaskAttemptResponse) => {
    if (res.self_check_passed || res.is_submitted) {
      setCompletedTaskIds((prev) => {
        const next = new Set(prev);
        next.add(taskId);
        return next;
      });
    }
  };

  const progressTotal = concepts.length + tasks.length + 1;
  const completedTasksCount = tasks.filter(
    (t) => Boolean(t.reference_solution) || completedTaskIds.has(t.id)
  ).length;
  const progressDone =
    completedConceptsCount + completedTasksCount + (reflectionDone ? 1 : 0);
  const progressPct = progressTotal
    ? Math.round((progressDone / progressTotal) * 100)
    : 0;

  const sidebarContent = (
    <div className="flex flex-col h-full bg-white">
      {/* Sidebar Header & Day Progress */}
      <div className="px-4 py-3.5 border-b border-slate-200 space-y-2.5 shrink-0">
        <div className="flex items-center justify-between gap-2">
          <span className="text-xs font-bold uppercase tracking-wider text-slate-500">
            Lesson Outline
          </span>
          <span className="text-xs font-semibold text-indigo-700 bg-indigo-50 border border-indigo-200/80 px-2 py-0.5 rounded-full">
            {progressPct}%
          </span>
        </div>
        <div className="h-1.5 w-full rounded-full bg-slate-100 overflow-hidden">
          <div
            className="h-full rounded-full bg-indigo-600 transition-all duration-300"
            style={{ width: `${progressPct}%` }}
          />
        </div>
        <p className="text-[11px] text-slate-500">
          {completedConceptsCount}/{concepts.length} concepts · {completedTasksCount}/
          {tasks.length} tasks
        </p>
      </div>

      {/* Sidebar Items List */}
      <div className="flex-1 overflow-y-auto p-3 space-y-5">
        {dayData.prepare_items && dayData.prepare_items.length > 0 && (
          <div className="rounded-xl border border-slate-200 bg-slate-50 p-3">
            <p className="text-[11px] font-bold uppercase tracking-wider text-slate-600">
              Prepare First
            </p>
            <ul className="mt-1.5 space-y-1 text-xs text-slate-600 list-disc pl-4">
              {dayData.prepare_items.map((item, idx) => (
                <li key={idx}>{item}</li>
              ))}
            </ul>
          </div>
        )}

        {/* Concepts List */}
        <div>
          <div className="px-1 mb-2 flex items-center justify-between">
            <span className="text-[11px] font-bold uppercase tracking-wider text-slate-500 flex items-center gap-1.5">
              <BookOpen className="w-3.5 h-3.5 text-indigo-600" />
              Learn · {concepts.length} Concepts
            </span>
          </div>
          <div className="space-y-1.5">
            {concepts.map((c, idx) => {
              const isSelected =
                selection.type === "concept" && selectedConcept?.id === c.id;
              const isCompleted = c.user_status === "completed";
              const needsRevision = c.user_status === "needs_revision";

              return (
                <button
                  key={c.id}
                  type="button"
                  onClick={() => {
                    setSelection({ type: "concept", conceptId: c.id });
                    setMobileSidebarOpen(false);
                  }}
                  aria-current={isSelected ? "step" : undefined}
                  className={`w-full text-left rounded-xl border px-3 py-2.5 transition flex items-start gap-2.5 focus:outline-none focus:ring-2 focus:ring-indigo-400 cursor-pointer ${
                    isSelected
                      ? "bg-indigo-50 border-indigo-300 text-indigo-950 shadow-2xs ring-1 ring-indigo-200"
                      : "bg-white border-slate-200/80 text-slate-800 hover:bg-slate-50 hover:border-slate-300"
                  }`}
                >
                  <span className="mt-0.5 shrink-0">
                    {isCompleted ? (
                      <CheckCircle2 className="w-4 h-4 text-emerald-600" />
                    ) : needsRevision ? (
                      <AlertCircle className="w-4 h-4 text-amber-600" />
                    ) : (
                      <span
                        className={`w-5 h-5 rounded-full text-[11px] font-bold flex items-center justify-center border ${
                          isSelected
                            ? "bg-indigo-600 border-indigo-600 text-white"
                            : "bg-slate-100 border-slate-300 text-slate-600"
                        }`}
                      >
                        {idx + 1}
                      </span>
                    )}
                  </span>
                  <div className="min-w-0 flex-1">
                    <p
                      className={`text-xs sm:text-sm leading-snug break-words ${
                        isSelected ? "font-semibold text-indigo-950" : "font-medium text-slate-800"
                      }`}
                    >
                      {c.title}
                    </p>
                    <div className="mt-1 flex items-center gap-2 text-[11px] text-slate-500">
                      <span>{c.estimated_minutes} min</span>
                      {c.is_core && (
                        <span className="text-[10px] font-semibold text-emerald-700 bg-emerald-50 border border-emerald-200/80 px-1.5 py-0.2 rounded">
                          Core
                        </span>
                      )}
                    </div>
                  </div>
                </button>
              );
            })}
          </div>
        </div>

        {/* Tasks List */}
        <div>
          <div className="px-1 mb-2 flex items-center justify-between gap-2">
            <span className="text-[11px] font-bold uppercase tracking-wider text-slate-500 flex items-center gap-1.5">
              <Code2 className="w-3.5 h-3.5 text-violet-600" />
              Practice · {tasks.length} Tasks
            </span>
            {!allConceptsReady && (
              <span className="inline-flex items-center gap-1 text-[10px] font-semibold text-amber-700 bg-amber-50 border border-amber-200 px-1.5 py-0.5 rounded-full">
                <Lock className="w-2.5 h-2.5" /> Locked
              </span>
            )}
          </div>
          <div className="space-y-1.5">
            {tasks.map((t, idx) => {
              const isSelected =
                selection.type === "task" && selectedTask?.id === t.id;
              const isTaskDone =
                Boolean(t.reference_solution) || completedTaskIds.has(t.id);

              return (
                <button
                  key={t.id}
                  type="button"
                  onClick={() => {
                    setSelection({ type: "task", taskId: t.id });
                    setMobileSidebarOpen(false);
                  }}
                  aria-current={isSelected ? "step" : undefined}
                  className={`w-full text-left rounded-xl border px-3 py-2.5 transition flex items-start gap-2.5 focus:outline-none focus:ring-2 focus:ring-indigo-400 cursor-pointer ${
                    isSelected
                      ? "bg-indigo-50 border-indigo-300 text-indigo-950 shadow-2xs ring-1 ring-indigo-200"
                      : "bg-white border-slate-200/80 text-slate-800 hover:bg-slate-50 hover:border-slate-300"
                  }`}
                >
                  <span className="mt-0.5 shrink-0">
                    {!allConceptsReady ? (
                      <Lock className="w-4 h-4 text-amber-500" />
                    ) : isTaskDone ? (
                      <CheckCircle2 className="w-4 h-4 text-emerald-600" />
                    ) : (
                      <span
                        className={`w-5 h-5 rounded-full text-[11px] font-bold flex items-center justify-center border ${
                          isSelected
                            ? "bg-indigo-600 border-indigo-600 text-white"
                            : "bg-slate-100 border-slate-300 text-slate-600"
                        }`}
                      >
                        T{idx + 1}
                      </span>
                    )}
                  </span>
                  <div className="min-w-0 flex-1">
                    <p
                      className={`text-xs sm:text-sm leading-snug break-words ${
                        isSelected ? "font-semibold text-indigo-950" : "font-medium text-slate-800"
                      }`}
                    >
                      {t.title}
                    </p>
                    <p className="mt-1 text-[11px] text-slate-500 capitalize">
                      {t.task_type.replace(/_/g, " ")}
                    </p>
                  </div>
                </button>
              );
            })}
          </div>
        </div>

        {/* Reflection */}
        <div>
          <div className="px-1 mb-2">
            <span className="text-[11px] font-bold uppercase tracking-wider text-slate-500 flex items-center gap-1.5">
              <Sparkles className="w-3.5 h-3.5 text-emerald-600" />
              Wrap Up
            </span>
          </div>
          <button
            type="button"
            onClick={() => {
              setSelection({ type: "reflection" });
              setMobileSidebarOpen(false);
            }}
            aria-current={selection.type === "reflection" ? "step" : undefined}
            className={`w-full text-left rounded-xl border px-3 py-2.5 transition flex items-center gap-2.5 focus:outline-none focus:ring-2 focus:ring-indigo-400 cursor-pointer ${
              selection.type === "reflection"
                ? "bg-indigo-50 border-indigo-300 text-indigo-950 shadow-2xs ring-1 ring-indigo-200"
                : "bg-white border-slate-200/80 text-slate-800 hover:bg-slate-50 hover:border-slate-300"
            }`}
          >
            {reflectionDone ? (
              <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" />
            ) : (
              <Sparkles className="w-4 h-4 text-indigo-600 shrink-0" />
            )}
            <div className="min-w-0 flex-1">
              <p className="text-xs sm:text-sm font-medium">
                Reflection &amp; Complete Day
              </p>
              <p className="text-[11px] text-slate-500">
                {reflectionDone ? "Completed" : "Final check-in"}
              </p>
            </div>
          </button>
        </div>
      </div>
    </div>
  );

  return (
    <div
      className="fixed top-16 inset-x-0 bottom-0 z-30 bg-slate-50 flex flex-col"
      aria-label={`Week ${weekNum} Day ${dayNum} Learning Workspace`}
    >
      {/* Top Workspace Header Bar */}
      <div className="shrink-0 bg-white border-b border-slate-200 px-4 sm:px-6 py-2.5 flex items-center justify-between gap-3">
        <div className="flex items-center gap-2.5 min-w-0">
          <button
            type="button"
            onClick={() => setMobileSidebarOpen((prev) => !prev)}
            className="lg:hidden inline-flex items-center gap-1.5 rounded-lg border border-slate-200 bg-white px-2.5 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-50 focus:outline-none focus:ring-2 focus:ring-indigo-400"
            aria-label="Toggle concepts and tasks menu"
          >
            <PanelLeft className="w-4 h-4 text-indigo-600" />
            <span>Outline</span>
          </button>

          <button
            type="button"
            onClick={onExit}
            className="inline-flex items-center gap-1.5 rounded-lg border border-slate-200 bg-white px-3 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-50 hover:text-slate-900 transition focus:outline-none focus:ring-2 focus:ring-indigo-400 shrink-0 cursor-pointer"
          >
            <ArrowLeft className="w-3.5 h-3.5" />
            <span className="hidden sm:inline">Day Overview</span>
          </button>

          <div className="h-5 w-px bg-slate-200 hidden sm:block shrink-0" />

          <div className="min-w-0">
            <div className="flex items-center gap-2">
              <span className="text-[11px] font-bold uppercase tracking-wider text-indigo-700 bg-indigo-50 border border-indigo-200/80 px-2 py-0.5 rounded-full shrink-0">
                Week {weekNum} · Day {dayNum}
              </span>
              <span className="hidden md:inline-flex items-center gap-1 text-xs text-slate-500 shrink-0">
                <Clock className="w-3.5 h-3.5 text-slate-400" />
                {dayData.estimated_minutes} min
              </span>
            </div>
            <h1 className="text-sm sm:text-base font-bold text-slate-900 truncate mt-0.5">
              {dayData.title}
            </h1>
          </div>
        </div>

        {/* Prev / Next Quick Stepper */}
        <div className="flex items-center gap-1.5 shrink-0">
          <button
            type="button"
            disabled={!prevItem}
            onClick={() => prevItem && selectOrderedItem(prevItem)}
            className="inline-flex items-center gap-1 rounded-lg border border-slate-200 bg-white px-2.5 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-50 disabled:opacity-40 disabled:cursor-not-allowed transition focus:outline-none focus:ring-2 focus:ring-indigo-400 cursor-pointer"
            aria-label="Previous item"
          >
            <ChevronLeft className="w-4 h-4" />
            <span className="hidden md:inline">Previous</span>
          </button>
          <button
            type="button"
            disabled={!nextItem}
            onClick={() => nextItem && selectOrderedItem(nextItem)}
            className="inline-flex items-center gap-1 rounded-lg bg-indigo-600 hover:bg-indigo-700 px-3 py-1.5 text-xs font-semibold text-white disabled:opacity-40 disabled:cursor-not-allowed transition shadow-2xs focus:outline-none focus:ring-2 focus:ring-indigo-400 cursor-pointer"
            aria-label="Next item"
          >
            <span className="hidden md:inline">Next</span>
            <ChevronRight className="w-4 h-4" />
          </button>
        </div>
      </div>

      {/* Main Split Workspace Body */}
      <div className="flex-1 min-h-0 flex relative">
        {/* Desktop Left Sidebar */}
        <aside className="hidden lg:block w-80 xl:w-96 shrink-0 border-r border-slate-200 bg-white h-full overflow-hidden">
          {sidebarContent}
        </aside>

        {/* Mobile/Tablet Drawer Sidebar */}
        {mobileSidebarOpen && (
          <div className="lg:hidden fixed top-16 inset-x-0 bottom-0 z-40 flex">
            <div className="w-80 max-w-[85vw] h-full bg-white border-r border-slate-200 shadow-xl flex flex-col">
              <div className="px-4 py-2.5 border-b border-slate-200 flex items-center justify-between">
                <span className="text-xs font-bold uppercase tracking-wider text-slate-600">
                  Concepts &amp; Tasks
                </span>
                <button
                  type="button"
                  onClick={() => setMobileSidebarOpen(false)}
                  className="p-1.5 rounded-lg text-slate-500 hover:bg-slate-100"
                  aria-label="Close outline"
                >
                  <X className="w-4 h-4" />
                </button>
              </div>
              <div className="flex-1 min-h-0 overflow-hidden">{sidebarContent}</div>
            </div>
            <button
              type="button"
              aria-label="Dismiss outline"
              className="flex-1 bg-slate-900/20"
              onClick={() => setMobileSidebarOpen(false)}
            />
          </div>
        )}

        {/* Right Main Content Pane */}
        <div
          ref={contentScrollRef}
          className="flex-1 min-w-0 h-full overflow-y-auto bg-slate-50/70 p-4 sm:p-6 lg:p-8"
        >
          <div className="max-w-5xl mx-auto space-y-6 pb-20">
            {selection.type === "concept" && selectedConcept && (
              <ConceptReader
                key={selectedConcept.id}
                concept={selectedConcept}
                embedded
                onClose={onExit}
                onCompleted={onConceptCompleted}
                nextAction={
                  nextItem
                    ? {
                        label:
                          nextItem.type === "concept"
                            ? `Next Concept: ${nextItem.concept.title.split(":").pop()?.trim() || "Continue"}`
                            : nextItem.type === "task"
                            ? `Go to Practice: Task ${nextItem.index + 1}`
                            : "Go to Daily Reflection",
                        onClick: () => selectOrderedItem(nextItem),
                      }
                    : null
                }
              />
            )}

            {selection.type === "task" && selectedTask && (
              <div className="space-y-4">
                {!allConceptsReady && (
                  <div className="rounded-xl border border-amber-200 bg-amber-50 px-4 py-3 flex flex-wrap items-center justify-between gap-3 text-sm text-amber-900">
                    <div className="flex items-center gap-2">
                      <Lock className="w-4 h-4 text-amber-600 shrink-0" />
                      <span>
                        Complete or review every concept in the left sidebar to unlock this practice task.
                      </span>
                    </div>
                    {firstPendingConcept && (
                      <button
                        type="button"
                        onClick={() =>
                          setSelection({
                            type: "concept",
                            conceptId: firstPendingConcept.id,
                          })
                        }
                        className="px-3 py-1.5 rounded-lg bg-amber-600 hover:bg-amber-700 text-white text-xs font-semibold transition cursor-pointer"
                      >
                        Resume Next Concept
                      </button>
                    )}
                  </div>
                )}

                <TaskCard
                  key={selectedTask.id}
                  task={selectedTask}
                  isUnlocked={allConceptsReady}
                  taskNumber={selectedTaskIndex + 1}
                  domainId={domainId}
                  onAttemptSubmitted={handleTaskAttemptSubmitted}
                />

                {nextItem && (
                  <div className="flex justify-end">
                    <button
                      type="button"
                      onClick={() => selectOrderedItem(nextItem)}
                      className="inline-flex items-center gap-1.5 rounded-xl bg-indigo-600 hover:bg-indigo-700 px-4 py-2 text-xs font-bold text-white shadow-xs transition cursor-pointer"
                    >
                      <span>
                        {nextItem.type === "task"
                          ? `Next: Task ${nextItem.index + 1}`
                          : "Continue to Daily Reflection"}
                      </span>
                      <ChevronRight className="w-4 h-4" />
                    </button>
                  </div>
                )}
              </div>
            )}

            {selection.type === "reflection" && (
              <div className="bg-white border border-slate-200/80 rounded-2xl p-5 sm:p-7 shadow-xs space-y-5">
                <div>
                  <span className="text-xs font-bold uppercase tracking-wider text-indigo-700">
                    Daily Wrap Up
                  </span>
                  <h2 className="mt-1 text-xl font-bold text-slate-900">
                    Reflection &amp; Mastery Check-in
                  </h2>
                  <p className="mt-1 text-sm text-slate-600">
                    Summarize what you learned today and note anything that still feels unclear before marking Day {dayNum} complete.
                  </p>
                </div>

                <div className="grid gap-4 md:grid-cols-2">
                  <div>
                    <label
                      htmlFor="workspace-learned"
                      className="block text-xs font-semibold text-slate-700 mb-1.5"
                    >
                      What did you learn today?
                    </label>
                    <textarea
                      id="workspace-learned"
                      value={learned}
                      onChange={(e) => onLearnedChange(e.target.value)}
                      rows={4}
                      placeholder="Summarize the key concepts and implementation details..."
                      className="w-full rounded-xl border border-slate-300 bg-white p-3 text-sm text-slate-800 focus:outline-none focus:ring-2 focus:ring-indigo-400"
                    />
                  </div>
                  <div>
                    <label
                      htmlFor="workspace-confused"
                      className="block text-xs font-semibold text-slate-700 mb-1.5"
                    >
                      What is still confusing?
                    </label>
                    <textarea
                      id="workspace-confused"
                      value={confused}
                      onChange={(e) => onConfusedChange(e.target.value)}
                      rows={4}
                      placeholder="Note any edge cases, syntax questions, or areas to revisit..."
                      className="w-full rounded-xl border border-slate-300 bg-white p-3 text-sm text-slate-800 focus:outline-none focus:ring-2 focus:ring-indigo-400"
                    />
                  </div>
                </div>

                <div className="flex flex-wrap items-center justify-between gap-3 pt-2 border-t border-slate-100">
                  <div className="flex flex-wrap items-center gap-3">
                    <button
                      type="button"
                      onClick={onSubmitReflection}
                      disabled={reflectionBusy || reflectionDone}
                      className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 hover:bg-indigo-700 px-5 py-2.5 text-sm font-semibold text-white disabled:opacity-50 transition shadow-xs cursor-pointer"
                    >
                      <CheckCircle2 className="h-4 w-4" />
                      {reflectionDone ? "Day Completed" : reflectionBusy ? "Saving..." : "Complete Day"}
                    </button>
                    {concepts[0] && (
                      <UnderstandingPulse
                        conceptId={concepts[0].id}
                        conceptTitle={concepts[0].title}
                        inline
                      />
                    )}
                  </div>
                  <button
                    type="button"
                    onClick={onExit}
                    className="rounded-xl border border-slate-200 bg-slate-50 hover:bg-slate-100 px-4 py-2 text-xs font-semibold text-slate-700 transition cursor-pointer"
                  >
                    Back to Day Overview
                  </button>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
