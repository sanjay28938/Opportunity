"use client";

import { useState, useMemo, useEffect } from "react";
import { DayTask, TaskAttemptResponse, CodeRunResult, TaskGradeResult } from "@/types/curriculum";
import { curriculumApi } from "@/lib/api";
import { resolveTaskLanguage, getTaskRuntimeLabel, TaskRuntimeLanguage } from "@/lib/taskLanguage";
import MarkdownRenderer from "@/components/MarkdownRenderer";
import {
  FileText,
  CheckCircle2,
  Check,
  X,
  Lightbulb,
  Play,
  Send,
  RotateCcw,
  Code2,
  FileCode2,
  Database,
  Terminal,
  AlertCircle,
  Clock,
  Unlock,
  ShieldCheck,
  AlertTriangle,
} from "lucide-react";

interface TaskCardProps {
  task: DayTask;
  isUnlocked: boolean;
  taskNumber?: number;
  domainId?: number;
  onAttemptSubmitted?: (taskId: number, res: TaskAttemptResponse) => void;
}

export default function TaskCard({ task, isUnlocked, taskNumber, domainId, onAttemptSubmitted }: TaskCardProps) {
  const [attemptText, setAttemptText] = useState(task.starter_code || "");
  const [unlockedHints, setUnlockedHints] = useState(task.unlocked_hints || []);
  const [referenceSolution, setReferenceSolution] = useState<string | null>(task.reference_solution || null);
  const [loadingHintLevel, setLoadingHintLevel] = useState<number | null>(null);
  const [submittingAttempt, setSubmittingAttempt] = useState(false);
  const [runningCode, setRunningCode] = useState(false);
  const [gradingCode, setGradingCode] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [successMessage, setSuccessMessage] = useState<string | null>(null);
  const [selfChecked, setSelfChecked] = useState(false);

  // Explicit task runtime resolution (never matches prose substrings in task.statement)
  const defaultLang = useMemo<TaskRuntimeLanguage>(
    () => resolveTaskLanguage(task, domainId),
    [task, domainId]
  );

  const [activeLanguage, setActiveLanguage] = useState<TaskRuntimeLanguage>(defaultLang);

  useEffect(() => {
    setActiveLanguage(defaultLang);
  }, [task.id, defaultLang]);

  // Sandboxed CodeRunner & Auto-Grader State
  const [runResult, setRunResult] = useState<CodeRunResult | null>(null);
  const [gradeResult, setGradeResult] = useState<TaskGradeResult | null>(null);
  const [activeConsoleTab, setActiveConsoleTab] = useState<"stdout" | "stderr" | "feedback">("stdout");
  const [detectedMisconceptions, setDetectedMisconceptions] = useState<any[]>([]);

  const checkCodeForMisconceptions = async (codeToInspect: string) => {
    const conceptId = task.requires_concepts?.[0];
    if (!conceptId || !codeToInspect.trim() || activeLanguage === "spreadsheet") return;
    try {
      const res = await curriculumApi.checkMisconceptions({
        concept_id: conceptId,
        code_snippet: codeToInspect,
        language: activeLanguage,
      });
      if (res && res.has_misconception && res.detections) {
        setDetectedMisconceptions(res.detections);
      } else {
        setDetectedMisconceptions([]);
      }
    } catch {
      // Non-fatal background diagnostic
    }
  };

  const charCount = attemptText.trim().length;
  const canUnlockHint1 = charCount >= 30 || unlockedHints.length >= 1;
  const currentHintLevel = unlockedHints.length;

  const handleUnlockNextHint = async () => {
    const nextLevel = currentHintLevel + 1;
    if (nextLevel > 3) return;

    try {
      setLoadingHintLevel(nextLevel);
      setErrorMessage(null);
      const res = await curriculumApi.unlockHint(task.id, nextLevel, attemptText);
      setUnlockedHints((prev) => [...prev.filter((h) => h.hint_level !== res.hint_level), res]);
    } catch (err: any) {
      setErrorMessage(err.message || "Failed to unlock hint. Make sure your attempt has at least 30 characters.");
    } finally {
      setLoadingHintLevel(null);
    }
  };

  const handleRunCode = async () => {
    if (!attemptText.trim()) {
      setErrorMessage("Please enter some code to run.");
      return;
    }

    try {
      setRunningCode(true);
      setErrorMessage(null);
      setSuccessMessage(null);
      checkCodeForMisconceptions(attemptText);
      const res: CodeRunResult = await curriculumApi.runCode(task.id, attemptText, activeLanguage);
      setRunResult(res);
      if (res.status === "environment_unavailable") {
        setErrorMessage(
          res.stderr ||
            "Secure execution environment is currently unavailable. Docker container isolation is required to run code safely. Your code is preserved."
        );
        setActiveConsoleTab("stderr");
      } else if (res.status === "error" || (res.stderr && !res.stdout)) {
        setActiveConsoleTab("stderr");
      } else {
        setActiveConsoleTab("stdout");
      }
    } catch (err: any) {
      setErrorMessage(err.message || "Failed to execute code in sandbox.");
    } finally {
      setRunningCode(false);
    }
  };

  const handleGradeTask = async () => {
    if (!attemptText.trim()) {
      setErrorMessage("Please write your code solution before running the auto-grader.");
      return;
    }

    try {
      setGradingCode(true);
      setErrorMessage(null);
      setSuccessMessage(null);
      checkCodeForMisconceptions(attemptText);
      const res: TaskGradeResult = await curriculumApi.gradeTask(task.id, attemptText, activeLanguage);
      setGradeResult(res);
      setActiveConsoleTab("feedback");

      if (res.status === "environment_unavailable") {
        setErrorMessage(
          res.feedback ||
            "Evaluation unavailable: Secure code execution requires containerized isolation (Docker). Your code is safely saved. You can continue reviewing concepts and hints, and retry execution when container services are online."
        );
      } else if (res.passed) {
        setSuccessMessage("Drill Passed! 100% Score awarded. Reference solution is unlocked below.");
      } else {
        setErrorMessage("Test assertions did not pass. Check the feedback below for details.");
      }

      if (res.reference_solution) {
        setReferenceSolution(res.reference_solution);
      }

      // Server-side gradeTask records verified CUI understanding evidence directly.
      const isPedagogicEvaluation = res.status === "passed" || res.status === "failed";

      if (onAttemptSubmitted && isPedagogicEvaluation) {
        onAttemptSubmitted(task.id, {
          task_id: task.id,
          attempt_text: attemptText,
          unlocked_hint_level: currentHintLevel,
          is_submitted: true,
          reference_solution: res.reference_solution,
          auto_grade_score: res.score,
          self_check_passed: res.passed,
        });
      }
    } catch (err: any) {
      setErrorMessage(err.message || "Auto-grader evaluation failed.");
    } finally {
      setGradingCode(false);
    }
  };

  const handleSubmitManualAttempt = async () => {
    if (!attemptText.trim()) {
      setErrorMessage("Please enter your solution or thought process before submitting.");
      return;
    }

    try {
      setSubmittingAttempt(true);
      setErrorMessage(null);
      const res: TaskAttemptResponse = await curriculumApi.submitTaskAttempt(task.id, attemptText);
      setReferenceSolution(res.reference_solution || null);
      setSuccessMessage("Attempt submitted successfully! Reference solution is now unlocked.");
      if (onAttemptSubmitted) {
        onAttemptSubmitted(task.id, res);
      }
    } catch (err: any) {
      setErrorMessage(err.message || "Failed to submit attempt.");
    } finally {
      setSubmittingAttempt(false);
    }
  };

  const handleResetStarter = () => {
    if (task.starter_code) {
      setAttemptText(task.starter_code);
      setRunResult(null);
      setGradeResult(null);
    }
  };

  const isSpreadsheetGuided =
    task.task_type === "spreadsheet_analysis" || activeLanguage === "spreadsheet";

  const isNotepad =
    !isSpreadsheetGuided &&
    (task.task_type === "short_explanation" ||
      task.task_type === "notepad" ||
      task.task_type === "written" ||
      (!task.expected_output &&
        !task.starter_code?.includes("def ") &&
        !task.starter_code?.includes("function") &&
        !task.starter_code?.includes("return")));

  const getTaskBadgeStyle = (type: string) => {
    switch (type) {
      case "predict_output":
        return "bg-purple-50 border-purple-200 text-purple-700";
      case "debug":
        return "bg-rose-50 border-rose-200 text-rose-700";
      case "write_code":
        return "bg-blue-50 border-blue-200 text-blue-700";
      case "sql_query":
        return "bg-cyan-50 border-cyan-200 text-cyan-700";
      case "spreadsheet_analysis":
        return "bg-emerald-50 border-emerald-200 text-emerald-800";
      case "data_analysis":
        return "bg-teal-50 border-teal-200 text-teal-700";
      case "dashboard_design":
        return "bg-violet-50 border-violet-200 text-violet-700";
      case "systems_integration":
        return "bg-indigo-50 border-indigo-200 text-indigo-700";
      case "full_stack_build":
      case "mini_build":
        return "bg-emerald-50 border-emerald-200 text-emerald-700";
      case "short_explanation":
      case "notepad":
      case "written":
        return "bg-amber-50 border-amber-200 text-amber-800";
      default:
        return isNotepad
          ? "bg-amber-50 border-amber-200 text-amber-800"
          : "bg-slate-100 border-slate-200 text-slate-700";
    }
  };

  return (
    <div
      className={`border rounded-2xl p-5 sm:p-6 transition-all duration-200 ${
        isUnlocked
          ? "bg-white border-slate-200/90 shadow-2xs hover:shadow-xs"
          : "bg-slate-50 border-slate-200 opacity-60 pointer-events-none"
      }`}
    >
      {/* Top Header */}
      <div className="flex flex-wrap items-center justify-between gap-2 mb-3">
        <div className="flex items-center gap-2">
          <span
            className={`text-[11px] uppercase tracking-wider font-bold px-2.5 py-0.5 rounded-full border inline-flex items-center gap-1.5 ${getTaskBadgeStyle(
              task.task_type
            )}`}
          >
            {isNotepad ? (
              <>
                <FileText className="w-3.5 h-3.5 text-amber-600" />
                <span>Written Notepad Challenge</span>
              </>
            ) : isSpreadsheetGuided ? (
              <>
                <FileText className="w-3.5 h-3.5 text-emerald-700" />
                <span>Spreadsheet Guided Exercise</span>
              </>
            ) : (
              <>
                <Code2 className="w-3.5 h-3.5 text-indigo-600" />
                <span>{task.task_type.replace("_", " ")}</span>
              </>
            )}
          </span>
          <span className="text-xs text-slate-500 font-mono">#{task.task_key}</span>
        </div>
        <div className="flex items-center gap-2">
          {gradeResult?.passed && (
            <span className="text-xs font-semibold text-emerald-800 bg-emerald-50 border border-emerald-200 px-2.5 py-0.5 rounded-full flex items-center gap-1">
              <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600" />
              <span>Auto-Grade: 100%</span>
            </span>
          )}
          {referenceSolution && (
            <span className="text-xs font-semibold text-emerald-800 bg-emerald-50 border border-emerald-200 px-2 py-0.5 rounded-full flex items-center gap-1">
              <Check className="w-3.5 h-3.5 text-emerald-600" />
              <span>Solved &amp; Unlocked</span>
            </span>
          )}
        </div>
      </div>

      {/* Title & Statement */}
      <h3 className="text-lg font-bold text-slate-900 mb-2">{task.title}</h3>
      <div className="mb-4">
        <MarkdownRenderer content={task.statement} />
      </div>

      {/* Verification Criteria & Expected Output */}
      <div className={`grid grid-cols-1 ${task.expected_output ? "md:grid-cols-2" : "md:grid-cols-1"} gap-3 mb-5`}>
        <div className="bg-blue-50/60 border border-blue-200/80 rounded-xl p-3.5 space-y-1 text-xs text-slate-700">
          <div className="font-semibold text-blue-900 flex items-center gap-1.5">
            <CheckCircle2 className="w-3.5 h-3.5 text-blue-600 shrink-0" />
            <span>{isNotepad ? "Evaluation & Self-Check Criteria:" : "Verification Criteria:"}</span>
          </div>
          <p className="text-slate-600 leading-normal">{task.verification_criteria}</p>
        </div>

        {task.expected_output && (
          <div className="bg-slate-50 border border-slate-200 rounded-xl p-3.5 space-y-1 text-xs text-slate-700">
            <div className="font-semibold text-slate-800 flex items-center justify-between">
              <span className="flex items-center gap-1.5">
                <FileText className="w-3.5 h-3.5 text-slate-500" />
                <span>Expected Output:</span>
              </span>
              <span className="text-[10px] uppercase font-mono text-slate-500">Exact Match</span>
            </div>
            <pre className="text-emerald-700 font-mono text-[11px] bg-white p-2 rounded-lg border border-slate-200 shadow-2xs overflow-x-auto">
              {task.expected_output}
            </pre>
          </div>
        )}
      </div>

      {/* Error / Success Alerts */}
      {errorMessage && (
        <div className="bg-rose-50 border border-rose-200 text-rose-800 text-xs p-3 rounded-xl mb-4 flex items-start gap-2">
          <AlertCircle className="w-4 h-4 text-rose-600 shrink-0 mt-0.5" />
          <span className="whitespace-pre-line">{errorMessage}</span>
        </div>
      )}
      {successMessage && (
        <div className="bg-emerald-50 border border-emerald-200 text-emerald-800 text-xs p-3 rounded-xl mb-4 flex items-start gap-2">
          <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0 mt-0.5" />
          <span>{successMessage}</span>
        </div>
      )}

      {/* Student Work Area / Bright Light Code Editor or Written Notepad */}
      <div className="space-y-3 mb-4">
        <div className="flex flex-wrap items-center justify-between gap-2 text-xs">
          <div className="flex flex-wrap items-center gap-2">
            <label className="font-semibold text-slate-800 flex items-center gap-1.5">
              {isNotepad ? (
                <>
                  <FileText className="w-3.5 h-3.5 text-amber-600" />
                  <span>Notepad Response / Written Solution:</span>
                </>
              ) : isSpreadsheetGuided ? (
                <>
                  <FileText className="w-3.5 h-3.5 text-emerald-700" />
                  <span>Spreadsheet Formula Draft (Guided Self-Check):</span>
                </>
              ) : (
                <>
                  <Code2 className="w-3.5 h-3.5 text-indigo-600" />
                  <span>Code Solution / Editor:</span>
                </>
              )}
            </label>
            {isSpreadsheetGuided ? (
              <span className="text-[11px] font-bold text-emerald-800 bg-emerald-50 border border-emerald-200 rounded-lg px-2.5 py-0.5">
                Excel / Spreadsheet Formulas (Non-Executable Guided Mode)
              </span>
            ) : !isNotepad ? (
              <div className="flex items-center gap-1 bg-slate-100 border border-slate-200 rounded-lg p-0.5 text-[11px]">
                <button
                  type="button"
                  onClick={() => setActiveLanguage("python")}
                  className={`px-2.5 py-0.5 rounded transition font-medium inline-flex items-center gap-1 ${
                    activeLanguage === "python"
                      ? "bg-white text-indigo-700 shadow-2xs border border-slate-200/80 font-bold"
                      : "text-slate-600 hover:text-slate-900"
                  }`}
                >
                  <Code2 className="w-3 h-3 text-blue-600" />
                  <span>Python</span>
                </button>
                <button
                  type="button"
                  onClick={() => setActiveLanguage("javascript")}
                  className={`px-2.5 py-0.5 rounded transition font-medium inline-flex items-center gap-1 ${
                    activeLanguage === "javascript"
                      ? "bg-white text-indigo-700 shadow-2xs border border-slate-200/80 font-bold"
                      : "text-slate-600 hover:text-slate-900"
                  }`}
                >
                  <FileCode2 className="w-3 h-3 text-amber-600" />
                  <span>JavaScript</span>
                </button>
                <button
                  type="button"
                  onClick={() => setActiveLanguage("sql")}
                  className={`px-2.5 py-0.5 rounded transition font-medium inline-flex items-center gap-1 ${
                    activeLanguage === "sql"
                      ? "bg-white text-indigo-700 shadow-2xs border border-slate-200/80 font-bold"
                      : "text-slate-600 hover:text-slate-900"
                  }`}
                >
                  <Database className="w-3 h-3 text-teal-600" />
                  <span>SQL</span>
                </button>
                <button
                  type="button"
                  onClick={() => setActiveLanguage("java")}
                  className={`px-2.5 py-0.5 rounded transition font-medium inline-flex items-center gap-1 ${
                    activeLanguage === "java"
                      ? "bg-white text-indigo-700 shadow-2xs border border-slate-200/80 font-bold"
                      : "text-slate-600 hover:text-slate-900"
                  }`}
                >
                  <Code2 className="w-3 h-3 text-red-600" />
                  <span>Java</span>
                </button>
              </div>
            ) : null}
            {task.starter_code && (
              <button
                onClick={handleResetStarter}
                className="text-[10px] text-slate-500 hover:text-slate-800 underline inline-flex items-center gap-1"
                title={isNotepad ? "Reset notepad to starter prompt" : "Reset editor to starter template"}
              >
                <RotateCcw className="w-2.5 h-2.5 text-slate-400" />
                <span>{isNotepad ? "Reset Prompt" : "Reset Starter Code"}</span>
              </button>
            )}
          </div>
          <span className={`font-mono font-medium inline-flex items-center gap-1 ${charCount >= 30 ? "text-emerald-700" : "text-amber-700"}`}>
            <span>{charCount}/30 chars</span>
            {charCount < 30 ? (
              <span>(needed to unlock Hint 1)</span>
            ) : (
              <Check className="w-3.5 h-3.5 text-emerald-600 inline" />
            )}
          </span>
        </div>

        {/* Universal Bright Light Code Editor Textarea */}
        {isSpreadsheetGuided && (
          <div className="p-3 rounded-xl bg-emerald-50/70 border border-emerald-200 text-xs text-emerald-950 leading-relaxed">
            Automated Excel formula execution is not available in the code sandbox. Draft your spreadsheet formulas below (unlock progressive hints above if needed), then save your draft to unlock and compare against the reference formulas.
          </div>
        )}
        <div className="relative">
          <textarea
            rows={isNotepad ? 8 : 7}
            value={attemptText}
            onChange={(e) => setAttemptText(e.target.value)}
            placeholder={
              isNotepad
                ? "Write your analysis, architectural design, failure mode diagnosis, or solution explanation here..."
                : isSpreadsheetGuided
                ? "=IF(B2>100000, 0.12, ...) — Write your spreadsheet formulas below"
                : activeLanguage === "sql"
                ? "-- Write your SQL query here (e.g. SELECT * FROM customers;)"
                : activeLanguage === "javascript"
                ? "// Write your JavaScript solution here (e.g. console.log(...))"
                : activeLanguage === "java"
                ? "// Write your Java solution here (e.g. public class Solution { ... })"
                : "# Write your Python solution code here..."
            }
            className={`w-full bg-white border border-slate-300 rounded-xl p-3.5 text-xs sm:text-sm text-slate-900 placeholder-slate-400 shadow-2xs transition ${
              isNotepad
                ? "font-sans leading-relaxed focus:border-amber-500 focus:ring-1 focus:ring-amber-500"
                : "font-mono focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500"
            }`}
          />
        </div>

        {/* Action Controls: Hints, Live Run / Submit */}
        <div className="flex flex-wrap items-center justify-between gap-3 pt-1">
          {/* Progressive Hint Button */}
          <div className="flex items-center gap-2">
            {currentHintLevel < 3 ? (
              <button
                disabled={!canUnlockHint1 || loadingHintLevel !== null}
                onClick={handleUnlockNextHint}
                className="px-3.5 py-1.5 rounded-lg border border-amber-300 bg-amber-50 hover:bg-amber-100 disabled:opacity-40 text-amber-800 text-xs font-semibold transition flex items-center gap-1.5 shadow-2xs"
              >
                <Lightbulb className="w-3.5 h-3.5 text-amber-600" />
                <span>
                  {loadingHintLevel ? "Unlocking..." : `Unlock Hint ${currentHintLevel + 1}`}
                </span>
              </button>
            ) : (
              <span className="text-xs text-slate-500 font-medium">All 3 hints unlocked</span>
            )}
          </div>

          {/* Action Buttons: Notepad / Spreadsheet Guided Submit vs CodeRunner & Auto-Grader */}
          {isNotepad ? (
            <div className="flex items-center gap-2.5">
              <button
                disabled={charCount === 0 || submittingAttempt}
                onClick={handleSubmitManualAttempt}
                className="px-5 py-2 rounded-xl bg-amber-600 hover:bg-amber-700 disabled:opacity-50 text-white text-xs font-bold transition flex items-center gap-1.5 shadow-xs"
              >
                <FileText className="w-3.5 h-3.5 text-white" />
                <span>{submittingAttempt ? "Submitting Solution..." : "Submit Written Solution"}</span>
              </button>
            </div>
          ) : isSpreadsheetGuided ? (
            <div className="flex items-center gap-2.5">
              <button
                disabled={charCount === 0 || submittingAttempt}
                onClick={handleSubmitManualAttempt}
                className="px-5 py-2 rounded-xl bg-emerald-600 hover:bg-emerald-700 disabled:opacity-50 text-white text-xs font-bold transition flex items-center gap-1.5 shadow-xs cursor-pointer"
              >
                <FileText className="w-3.5 h-3.5 text-white" />
                <span>{submittingAttempt ? "Saving Formulas..." : "Save Formula Draft & Compare Reference"}</span>
              </button>
            </div>
          ) : (
            <div className="flex items-center gap-2.5">
              <button
                disabled={charCount === 0 || runningCode || gradingCode}
                onClick={handleRunCode}
                className="px-4 py-2 rounded-lg border border-slate-300 bg-white hover:bg-slate-50 disabled:opacity-50 text-slate-700 text-xs font-semibold transition flex items-center gap-1.5 shadow-2xs"
              >
                <Play className="w-3.5 h-3.5 text-slate-600" />
                <span>{runningCode ? "Running..." : "Run Code"}</span>
              </button>

              <button
                disabled={charCount === 0 || runningCode || gradingCode}
                onClick={handleGradeTask}
                className="px-5 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-700 disabled:opacity-50 text-white text-xs font-bold transition flex items-center gap-1.5 shadow-xs"
              >
                <Send className="w-3.5 h-3.5 text-white" />
                <span>{gradingCode ? "Grading..." : "Auto-Grade & Submit"}</span>
              </button>
            </div>
          )}
        </div>
      </div>

      {/* Dynamic Misconception Alert Banner */}
      {detectedMisconceptions.length > 0 && (
        <div className="mb-4 p-4 rounded-xl border border-amber-300 bg-amber-50/90 text-amber-950 text-xs space-y-2 animate-in fade-in duration-200">
          <div className="flex items-center gap-2 font-bold uppercase tracking-wider text-amber-900 text-[11px]">
            <AlertTriangle className="w-4 h-4 text-amber-600 shrink-0" />
            <span>Targeted Misconception Insight</span>
          </div>
          {detectedMisconceptions.map((m: any, idx: number) => (
            <div key={idx} className="bg-white/90 p-3 rounded-lg border border-amber-200 space-y-1.5">
              <div className="flex items-center justify-between">
                <span className="font-bold text-amber-900">{m.misconception_code}</span>
                <span className="text-[10px] uppercase font-bold text-amber-700 bg-amber-100 px-2 py-0.5 rounded">
                  {m.certainty} certainty
                </span>
              </div>
              <p className="text-slate-700 text-xs leading-relaxed">{m.likely_incorrect_mental_model}</p>
              <div className="pt-1.5 text-xs bg-slate-50 p-2.5 rounded border border-slate-200 font-mono">
                <span className="text-emerald-700 font-bold block mb-1 text-[11px] uppercase">Correct Pattern &amp; Remediation:</span>
                <pre className="text-slate-800 overflow-x-auto whitespace-pre-wrap">{m.targeted_corrective_example}</pre>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Live Bright Light Sandbox Terminal Console (Executable Coding Drills Only) */}
      {!isNotepad && !isSpreadsheetGuided && (runResult || gradeResult) && (
        <div className="mb-5 bg-slate-50 border border-slate-200/90 rounded-xl overflow-hidden text-xs font-mono shadow-2xs">
          {/* Console Header Bar */}
          <div className="bg-slate-100/90 border-b border-slate-200 px-3.5 py-2 flex items-center justify-between text-slate-700">
            <div className="flex items-center gap-2">
              <Terminal className="w-3.5 h-3.5 text-slate-500" />
              <span className="text-slate-600 font-bold uppercase tracking-wider text-[10px]">
                {activeLanguage === "sql"
                  ? "SQLite In-Memory Sandbox"
                  : activeLanguage === "javascript"
                  ? "Node.js v22 Sandbox"
                  : activeLanguage === "java"
                  ? "Java 21 Secure Docker Sandbox"
                  : "Python 3.13 Sandbox"}
              </span>
              {gradeResult ? (
                <span
                  className={`px-2 py-0.5 rounded text-[10px] font-bold ${
                    gradeResult.status === "environment_unavailable"
                      ? "bg-amber-50 text-amber-800 border border-amber-300"
                      : gradeResult.passed
                      ? "bg-emerald-50 text-emerald-800 border border-emerald-300"
                      : "bg-rose-50 text-rose-800 border border-rose-300"
                  }`}
                >
                  {gradeResult.status === "environment_unavailable"
                    ? "ENV UNAVAILABLE"
                    : gradeResult.passed
                    ? "PASSED (100%)"
                    : "FAILED (0%)"}
                </span>
              ) : runResult ? (
                <span
                  className={`px-2 py-0.5 rounded text-[10px] font-bold ${
                    runResult.status === "environment_unavailable"
                      ? "bg-amber-50 text-amber-800 border border-amber-300"
                      : runResult.status === "success"
                      ? "bg-emerald-50 text-emerald-800 border border-emerald-300"
                      : runResult.status === "timeout"
                      ? "bg-purple-50 text-purple-800 border border-purple-300"
                      : "bg-rose-50 text-rose-800 border border-rose-300"
                  }`}
                >
                  {runResult.status === "environment_unavailable"
                    ? "ENV UNAVAILABLE"
                    : `${runResult.status.toUpperCase()} (Exit ${runResult.exit_code})`}
                </span>
              ) : null}
            </div>

            <div className="flex items-center gap-3">
              <span className="text-[10px] text-slate-500 font-mono flex items-center gap-1">
                <Clock className="w-3 h-3 text-slate-400" />
                <span>{gradeResult?.execution_time_ms ?? runResult?.execution_time_ms ?? 0}ms</span>
              </span>
              <button
                onClick={() => {
                  setRunResult(null);
                  setGradeResult(null);
                }}
                className="text-slate-400 hover:text-slate-700 text-[11px] p-0.5"
                title="Dismiss Console"
              >
                <X className="w-3.5 h-3.5" />
              </button>
            </div>
          </div>

          {(runResult?.status === "environment_unavailable" || gradeResult?.status === "environment_unavailable") && (
            <div className="bg-amber-50 border-b border-amber-200 px-3.5 py-3 text-amber-900 text-xs flex items-start gap-2.5">
              <AlertTriangle className="w-4 h-4 text-amber-600 shrink-0 mt-0.5" />
              <div className="flex-1">
                <span className="font-bold block">Sandbox Isolation Unavailable</span>
                <p className="text-[11px] text-amber-800 mt-0.5 leading-normal">
                  Secure code execution requires containerized isolation (Docker) to ensure platform security. Your code and learning progress are safely preserved. You can continue studying concepts, reviewing hints, and practicing your logic, and retry execution when container services are online.
                </p>
                <div className="mt-2 flex items-center gap-2">
                  <button
                    onClick={handleRunCode}
                    disabled={runningCode || gradingCode}
                    className="inline-flex items-center gap-1.5 px-2.5 py-1 text-xs font-semibold bg-amber-100 hover:bg-amber-200 text-amber-900 border border-amber-300 rounded-md transition"
                  >
                    <RotateCcw className="w-3 h-3" />
                    <span>Retry Execution</span>
                  </button>
                  <button
                    onClick={handleGradeTask}
                    disabled={runningCode || gradingCode}
                    className="inline-flex items-center gap-1.5 px-2.5 py-1 text-xs font-semibold bg-white hover:bg-amber-50 text-amber-900 border border-amber-300 rounded-md transition"
                  >
                    <Play className="w-3 h-3" />
                    <span>Retry Auto-Grade</span>
                  </button>
                </div>
              </div>
            </div>
          )}

          {/* Console Navigation Tabs */}
          <div className="flex border-b border-slate-200 bg-slate-50 px-2 pt-1 text-[11px]">
            {gradeResult && (
              <button
                onClick={() => setActiveConsoleTab("feedback")}
                className={`px-3 py-1.5 border-b-2 font-semibold transition ${
                  activeConsoleTab === "feedback"
                    ? "border-indigo-600 text-indigo-700 font-bold bg-white rounded-t-md shadow-2xs"
                    : "border-transparent text-slate-600 hover:text-slate-900"
                }`}
              >
                Auto-Grader Feedback
              </button>
            )}
            <button
              onClick={() => setActiveConsoleTab("stdout")}
              className={`px-3 py-1.5 border-b-2 font-semibold transition ${
                activeConsoleTab === "stdout"
                  ? "border-indigo-600 text-indigo-700 font-bold bg-white rounded-t-md shadow-2xs"
                  : "border-transparent text-slate-600 hover:text-slate-900"
              }`}
            >
              Standard Output (stdout)
            </button>
            <button
              onClick={() => setActiveConsoleTab("stderr")}
              className={`px-3 py-1.5 border-b-2 font-semibold transition flex items-center gap-1.5 ${
                activeConsoleTab === "stderr"
                  ? "border-indigo-600 text-indigo-700 font-bold bg-white rounded-t-md shadow-2xs"
                  : "border-transparent text-slate-600 hover:text-slate-900"
              }`}
            >
              <span>Error Output (stderr)</span>
              {(runResult?.stderr || gradeResult?.stderr) ? (
                <span className="w-1.5 h-1.5 rounded-full bg-rose-500 inline-block"></span>
              ) : null}
            </button>
          </div>

          {/* Console Body Content */}
          <div className="p-3.5 max-h-56 overflow-y-auto leading-relaxed bg-white border-t border-slate-100 font-mono">
            {activeConsoleTab === "feedback" && gradeResult && (
              <div className="space-y-2">
                <p className={`font-semibold ${gradeResult.passed ? "text-emerald-800" : "text-amber-900"}`}>
                  {gradeResult.feedback}
                </p>
                {gradeResult.expected_output && !gradeResult.passed && (
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-2 pt-1">
                    <div className="bg-slate-50 p-2.5 rounded-lg border border-slate-200">
                      <span className="text-[10px] text-slate-500 font-bold block mb-1">Your Output:</span>
                      <pre className="text-slate-900 text-[11px] whitespace-pre-wrap">
                        {gradeResult.actual_output || "(no output)"}
                      </pre>
                    </div>
                    <div className="bg-emerald-50/70 p-2.5 rounded-lg border border-emerald-200">
                      <span className="text-[10px] text-emerald-800 font-bold block mb-1">Expected Output:</span>
                      <pre className="text-emerald-900 text-[11px] whitespace-pre-wrap">
                        {gradeResult.expected_output}
                      </pre>
                    </div>
                  </div>
                )}
              </div>
            )}

            {activeConsoleTab === "stdout" && (
              <pre className="text-slate-900 whitespace-pre-wrap">
                {(gradeResult?.stdout ?? runResult?.stdout) || <span className="text-slate-400 italic">(no output produced)</span>}
              </pre>
            )}

            {activeConsoleTab === "stderr" && (
              <pre className="text-rose-700 whitespace-pre-wrap">
                {(gradeResult?.stderr ?? runResult?.stderr) ? (
                  <span className="bg-rose-50 p-2 rounded block border border-rose-200">
                    {gradeResult?.stderr ?? runResult?.stderr}
                  </span>
                ) : (
                  <span className="text-slate-400 italic">(clean run, no errors)</span>
                )}
              </pre>
            )}
          </div>
        </div>
      )}

      {/* Progressive Hints Display */}
      {unlockedHints.length > 0 && (
        <div className="space-y-2 mb-5">
          <span className="text-xs font-bold text-amber-800 uppercase tracking-wider block flex items-center gap-1.5">
            <Lightbulb className="w-3.5 h-3.5 text-amber-600" />
            <span>Unlocked Progressive Hints:</span>
          </span>
          <div className="space-y-2">
            {unlockedHints.map((h) => (
              <div
                key={h.hint_level}
                className="bg-amber-50/70 border border-amber-200 rounded-xl p-3 text-xs space-y-1"
              >
                <span className="font-bold text-amber-900 uppercase tracking-wider text-[10px]">
                  Hint {h.hint_level}{" "}
                  {h.hint_level === 1 ? "(Nudge)" : h.hint_level === 2 ? "(Approach)" : "(Near-Solution)"}:
                </span>
                <p className="text-slate-700 leading-relaxed">{h.content}</p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Reference Solution (Revealed Only After Attempt Submitted) */}
      {referenceSolution && (
        <div className="border border-emerald-200 bg-emerald-50/60 rounded-xl p-4 space-y-3 mb-4 animate-in fade-in duration-300">
          <div className="flex items-center justify-between">
            <span className="text-xs font-bold text-emerald-900 uppercase tracking-wider flex items-center gap-1.5">
              <Unlock className="w-3.5 h-3.5 text-emerald-600" />
              <span>Reference Solution &amp; Model Rubric:</span>
            </span>
          </div>
          <div className="bg-white border border-emerald-200 rounded-lg p-3.5 text-xs sm:text-sm text-slate-900 overflow-x-auto shadow-2xs">
            <pre className={isNotepad ? "font-sans whitespace-pre-wrap leading-relaxed text-slate-800" : "font-mono text-slate-900"}>
              {referenceSolution}
            </pre>
          </div>
          <div className="flex items-center gap-2 pt-1">
            <input
              type="checkbox"
              id={`self-check-${task.id}`}
              checked={selfChecked}
              onChange={(e) => setSelfChecked(e.target.checked)}
              className="rounded bg-white border-slate-300 text-emerald-600 focus:ring-emerald-500"
            />
            <label htmlFor={`self-check-${task.id}`} className="text-xs text-slate-700 cursor-pointer">
              I have reviewed my solution against the reference solution and verification criteria.
            </label>
          </div>
        </div>
      )}

      {/* Footer Status & Fallback Submission */}
      {!referenceSolution && (
        <div className="border-t border-slate-100 pt-3 flex items-center justify-between text-[11px] text-slate-500">
          <span className="flex items-center gap-1.5">
            {isNotepad ? (
              <>
                <FileText className="w-3 h-3 text-slate-400" />
                <span>Written Analysis &amp; Reasoning Drill • Self-Check against verified reference criteria</span>
              </>
            ) : (
              <>
                <ShieldCheck className="w-3 h-3 text-indigo-500" />
                <span>{getTaskRuntimeLabel(activeLanguage)}</span>
              </>
            )}
          </span>
          {!isNotepad && !isSpreadsheetGuided && (
            <button
              onClick={handleSubmitManualAttempt}
              disabled={submittingAttempt || charCount === 0}
              className="text-slate-500 hover:text-slate-800 underline disabled:opacity-40"
            >
              {submittingAttempt ? "Submitting..." : "Manual Self-Check Submit"}
            </button>
          )}
        </div>
      )}
    </div>
  );
}
