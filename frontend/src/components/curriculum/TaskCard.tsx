"use client";

import { useState, useMemo } from "react";
import { DayTask, TaskAttemptResponse, CodeRunResult, TaskGradeResult } from "@/types/curriculum";
import { curriculumApi } from "@/lib/api";

interface TaskCardProps {
  task: DayTask;
  isUnlocked: boolean;
  taskNumber?: number;
  onAttemptSubmitted?: (taskId: number, res: TaskAttemptResponse) => void;
}

export default function TaskCard({ task, isUnlocked, taskNumber, onAttemptSubmitted }: TaskCardProps) {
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

  // Multi-Language Sandbox Detection
  const defaultLang = useMemo<"python" | "javascript" | "sql">(() => {
    const text = ((task.starter_code || "") + " " + (task.statement || "")).toLowerCase();
    if (
      text.includes("select ") ||
      text.includes("create table") ||
      text.includes("insert into") ||
      text.includes("create index") ||
      text.includes("from customers")
    ) {
      return "sql";
    }
    if (
      text.includes("console.log") ||
      text.includes("function ") ||
      text.includes("const ") ||
      text.includes("let ") ||
      text.includes("export ")
    ) {
      return "javascript";
    }
    return "python";
  }, [task.starter_code, task.statement]);

  const [activeLanguage, setActiveLanguage] = useState<"python" | "javascript" | "sql">(defaultLang);

  // Sandboxed CodeRunner & Auto-Grader State
  const [runResult, setRunResult] = useState<CodeRunResult | null>(null);
  const [gradeResult, setGradeResult] = useState<TaskGradeResult | null>(null);
  const [activeConsoleTab, setActiveConsoleTab] = useState<"stdout" | "stderr" | "feedback">("stdout");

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
      const res: CodeRunResult = await curriculumApi.runCode(task.id, attemptText, activeLanguage);
      setRunResult(res);
      if (res.status === "error" || (res.stderr && !res.stdout)) {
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
      const res: TaskGradeResult = await curriculumApi.gradeTask(task.id, attemptText, activeLanguage);
      setGradeResult(res);
      setActiveConsoleTab("feedback");

      if (res.passed) {
        setSuccessMessage("🎉 Drill Passed! 100% Score awarded. Reference solution is unlocked below.");
      } else {
        setErrorMessage("Test assertions did not pass. Check the feedback below for details.");
      }

      if (res.reference_solution) {
        setReferenceSolution(res.reference_solution);
      }

      if (onAttemptSubmitted) {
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

  const isNotepad =
    task.task_type === "short_explanation" ||
    task.task_type === "notepad" ||
    task.task_type === "written" ||
    (!task.expected_output &&
      !task.starter_code?.includes("def ") &&
      !task.starter_code?.includes("function") &&
      !task.starter_code?.includes("return"));

  const getTaskBadgeStyle = (type: string) => {
    switch (type) {
      case "predict_output":
        return "bg-purple-950/80 border-purple-800 text-purple-300";
      case "debug":
        return "bg-rose-950/80 border-rose-800 text-rose-300";
      case "write_code":
        return "bg-blue-950/80 border-blue-800 text-blue-300";
      case "mini_build":
        return "bg-emerald-950/80 border-emerald-800 text-emerald-300";
      case "short_explanation":
      case "notepad":
      case "written":
        return "bg-amber-950/80 border-amber-800 text-amber-300";
      default:
        return isNotepad
          ? "bg-amber-950/80 border-amber-800 text-amber-300"
          : "bg-slate-800 border-slate-700 text-slate-300";
    }
  };

  return (
    <div
      className={`border rounded-2xl p-5 sm:p-6 transition-all duration-200 ${
        isUnlocked
          ? "bg-slate-900 border-slate-800 shadow-lg"
          : "bg-slate-950/40 border-slate-800/50 opacity-60 pointer-events-none"
      }`}
    >
      {/* Top Header */}
      <div className="flex flex-wrap items-center justify-between gap-2 mb-3">
        <div className="flex items-center gap-2">
          <span
            className={`text-[11px] uppercase tracking-wider font-bold px-2.5 py-0.5 rounded-full border ${getTaskBadgeStyle(
              task.task_type
            )}`}
          >
            {isNotepad ? "📝 Written Notepad Challenge" : task.task_type.replace("_", " ")}
          </span>
          <span className="text-xs text-slate-400 font-mono">#{task.task_key}</span>
        </div>
        <div className="flex items-center gap-2">
          {gradeResult?.passed && (
            <span className="text-xs font-semibold text-emerald-400 bg-emerald-950/80 border border-emerald-800 px-2.5 py-0.5 rounded-full flex items-center gap-1">
              ✓ Auto-Grade: 100%
            </span>
          )}
          {referenceSolution && (
            <span className="text-xs font-semibold text-emerald-400 bg-emerald-950/80 border border-emerald-800 px-2 py-0.5 rounded-full flex items-center gap-1">
              ✓ Solved & Unlocked
            </span>
          )}
        </div>
      </div>

      {/* Title & Statement */}
      <h3 className="text-lg font-bold text-white mb-2">{task.title}</h3>
      <p className="text-slate-300 text-sm leading-relaxed mb-4 whitespace-pre-line">{task.statement}</p>

      {/* Verification Criteria & Expected Output */}
      <div className={`grid grid-cols-1 ${task.expected_output ? "md:grid-cols-2" : "md:grid-cols-1"} gap-3 mb-5`}>
        <div className="bg-blue-950/20 border border-blue-900/40 rounded-xl p-3.5 space-y-1 text-xs">
          <div className="font-semibold text-blue-300 flex items-center gap-1.5">
            <span>🎯</span>
            <span>{isNotepad ? "Evaluation & Self-Check Criteria:" : "Verification Criteria:"}</span>
          </div>
          <p className="text-slate-300 leading-normal">{task.verification_criteria}</p>
        </div>

        {task.expected_output && (
          <div className="bg-slate-950/70 border border-slate-800 rounded-xl p-3.5 space-y-1 text-xs">
            <div className="font-semibold text-slate-300 flex items-center justify-between">
              <span className="flex items-center gap-1.5">
                <span>📋</span> Expected Output:
              </span>
              <span className="text-[10px] uppercase font-mono text-slate-500">Exact Match</span>
            </div>
            <pre className="text-emerald-400 font-mono text-[11px] bg-slate-900/60 p-2 rounded border border-slate-800/80 overflow-x-auto">
              {task.expected_output}
            </pre>
          </div>
        )}
      </div>

      {/* Error / Success Alerts */}
      {errorMessage && (
        <div className="bg-rose-950/50 border border-rose-800 text-rose-300 text-xs p-3 rounded-lg mb-4 flex items-start gap-2">
          <span>⚠️</span>
          <span className="whitespace-pre-line">{errorMessage}</span>
        </div>
      )}
      {successMessage && (
        <div className="bg-emerald-950/50 border border-emerald-800 text-emerald-300 text-xs p-3 rounded-lg mb-4 flex items-start gap-2">
          <span>✅</span>
          <span>{successMessage}</span>
        </div>
      )}

      {/* Student Work Area / Code Editor or Written Notepad */}
      <div className="space-y-3 mb-4">
        <div className="flex flex-wrap items-center justify-between gap-2 text-xs">
          <div className="flex flex-wrap items-center gap-2">
            <label className="font-semibold text-slate-300">
              {isNotepad ? "📝 Notepad Response / Written Solution:" : "💻 Code Solution / Editor:"}
            </label>
            {!isNotepad && (
              <div className="flex items-center gap-1 bg-slate-950 border border-slate-800 rounded-lg p-0.5 text-[11px]">
                <button
                  type="button"
                  onClick={() => setActiveLanguage("python")}
                  className={`px-2 py-0.5 rounded transition font-medium ${
                    activeLanguage === "python"
                      ? "bg-blue-600 text-white shadow-sm"
                      : "text-slate-400 hover:text-slate-200"
                  }`}
                >
                  🐍 Python
                </button>
                <button
                  type="button"
                  onClick={() => setActiveLanguage("javascript")}
                  className={`px-2 py-0.5 rounded transition font-medium ${
                    activeLanguage === "javascript"
                      ? "bg-amber-600 text-white shadow-sm"
                      : "text-slate-400 hover:text-slate-200"
                  }`}
                >
                  ⚡ JavaScript
                </button>
                <button
                  type="button"
                  onClick={() => setActiveLanguage("sql")}
                  className={`px-2 py-0.5 rounded transition font-medium ${
                    activeLanguage === "sql"
                      ? "bg-emerald-600 text-white shadow-sm"
                      : "text-slate-400 hover:text-slate-200"
                  }`}
                >
                  🗄️ SQL
                </button>
              </div>
            )}
            {task.starter_code && (
              <button
                onClick={handleResetStarter}
                className="text-[10px] text-slate-400 hover:text-slate-200 underline"
                title={isNotepad ? "Reset notepad to starter prompt" : "Reset editor to starter template"}
              >
                {isNotepad ? "Reset Prompt" : "Reset Starter Code"}
              </button>
            )}
          </div>
          <span className={`font-mono ${charCount >= 30 ? "text-emerald-400" : "text-amber-400"}`}>
            {charCount}/30 chars {charCount < 30 ? "(needed to unlock Hint 1)" : "✓"}
          </span>
        </div>

        <div className="relative">
          <textarea
            rows={isNotepad ? 8 : 7}
            value={attemptText}
            onChange={(e) => setAttemptText(e.target.value)}
            placeholder={
              isNotepad
                ? "Write your analysis, architectural design, failure mode diagnosis, or solution explanation here..."
                : activeLanguage === "sql"
                ? "-- Write your SQL query here (e.g. SELECT * FROM customers;)"
                : activeLanguage === "javascript"
                ? "// Write your JavaScript solution here (e.g. console.log(...))"
                : "# Write your Python solution code here..."
            }
            className={`w-full bg-slate-950 border border-slate-800 rounded-xl p-3.5 text-xs sm:text-sm text-slate-200 placeholder-slate-600 transition ${
              isNotepad
                ? "font-sans leading-relaxed focus:border-amber-500 focus:ring-1 focus:ring-amber-500"
                : "font-mono focus:border-blue-500 focus:ring-1 focus:ring-blue-500"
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
                className="px-3.5 py-1.5 rounded-lg border border-amber-600/60 bg-amber-950/30 hover:bg-amber-950/60 disabled:opacity-40 text-amber-300 text-xs font-semibold transition flex items-center gap-1.5"
              >
                <span>💡</span>
                <span>
                  {loadingHintLevel ? "Unlocking..." : `Unlock Hint ${currentHintLevel + 1}`}
                </span>
              </button>
            ) : (
              <span className="text-xs text-slate-400 font-medium">All 3 hints unlocked</span>
            )}
          </div>

          {/* Action Buttons: Notepad Submit vs CodeRunner & Auto-Grader */}
          {isNotepad ? (
            <div className="flex items-center gap-2.5">
              <button
                disabled={charCount === 0 || submittingAttempt}
                onClick={handleSubmitManualAttempt}
                className="px-5 py-2 rounded-xl bg-amber-600 hover:bg-amber-500 disabled:opacity-50 text-white text-xs font-bold transition flex items-center gap-1.5 shadow-md shadow-amber-600/30"
              >
                <span>📝</span>
                <span>{submittingAttempt ? "Submitting Solution..." : "Submit Written Solution"}</span>
              </button>
            </div>
          ) : (
            <div className="flex items-center gap-2.5">
              <button
                disabled={charCount === 0 || runningCode || gradingCode}
                onClick={handleRunCode}
                className="px-4 py-2 rounded-lg border border-slate-700 bg-slate-800 hover:bg-slate-700 disabled:opacity-50 text-slate-200 text-xs font-semibold transition flex items-center gap-1.5"
              >
                <span>▶</span>
                <span>{runningCode ? "Running..." : "Run Code"}</span>
              </button>

              <button
                disabled={charCount === 0 || runningCode || gradingCode}
                onClick={handleGradeTask}
                className="px-5 py-2 rounded-lg bg-blue-600 hover:bg-blue-500 disabled:opacity-50 text-white text-xs font-bold transition flex items-center gap-1.5 shadow-sm"
              >
                <span>⚡</span>
                <span>{gradingCode ? "Grading..." : "Auto-Grade & Submit"}</span>
              </button>
            </div>
          )}
        </div>
      </div>

      {/* Live Sandbox Terminal Console (Coding Drills Only) */}
      {!isNotepad && (runResult || gradeResult) && (
        <div className="mb-5 bg-slate-950 border border-slate-800 rounded-xl overflow-hidden text-xs font-mono">
          {/* Console Header Bar */}
          <div className="bg-slate-900/90 border-b border-slate-800 px-3.5 py-2 flex items-center justify-between">
            <div className="flex items-center gap-2">
              <span className="text-slate-400 font-bold uppercase tracking-wider text-[10px]">
                {activeLanguage === "sql"
                  ? "SQLite In-Memory Sandbox"
                  : activeLanguage === "javascript"
                  ? "Node.js v22 Sandbox"
                  : "Python 3.13 Sandbox"}
              </span>
              {gradeResult ? (
                <span
                  className={`px-2 py-0.5 rounded text-[10px] font-bold ${
                    gradeResult.passed
                      ? "bg-emerald-950 text-emerald-300 border border-emerald-800"
                      : "bg-rose-950 text-rose-300 border border-rose-800"
                  }`}
                >
                  {gradeResult.passed ? "✓ PASSED (100%)" : "✗ FAILED (0%)"}
                </span>
              ) : runResult ? (
                <span
                  className={`px-2 py-0.5 rounded text-[10px] font-bold ${
                    runResult.status === "success"
                      ? "bg-emerald-950 text-emerald-300 border border-emerald-800"
                      : runResult.status === "timeout"
                      ? "bg-purple-950 text-purple-300 border border-purple-800"
                      : "bg-rose-950 text-rose-300 border border-rose-800"
                  }`}
                >
                  {runResult.status.toUpperCase()} (Exit {runResult.exit_code})
                </span>
              ) : null}
            </div>

            <div className="flex items-center gap-3">
              <span className="text-[10px] text-slate-500 font-mono">
                {gradeResult?.execution_time_ms ?? runResult?.execution_time_ms ?? 0}ms
              </span>
              <button
                onClick={() => {
                  setRunResult(null);
                  setGradeResult(null);
                }}
                className="text-slate-500 hover:text-slate-300 text-[11px]"
                title="Dismiss Console"
              >
                ✕
              </button>
            </div>
          </div>

          {/* Console Navigation Tabs */}
          <div className="flex border-b border-slate-800/80 bg-slate-950 px-2 pt-1 text-[11px]">
            {gradeResult && (
              <button
                onClick={() => setActiveConsoleTab("feedback")}
                className={`px-3 py-1.5 border-b-2 font-semibold transition ${
                  activeConsoleTab === "feedback"
                    ? "border-blue-500 text-blue-400"
                    : "border-transparent text-slate-400 hover:text-slate-200"
                }`}
              >
                Auto-Grader Feedback
              </button>
            )}
            <button
              onClick={() => setActiveConsoleTab("stdout")}
              className={`px-3 py-1.5 border-b-2 font-semibold transition ${
                activeConsoleTab === "stdout"
                  ? "border-blue-500 text-blue-400"
                  : "border-transparent text-slate-400 hover:text-slate-200"
              }`}
            >
              Standard Output (stdout)
            </button>
            <button
              onClick={() => setActiveConsoleTab("stderr")}
              className={`px-3 py-1.5 border-b-2 font-semibold transition ${
                activeConsoleTab === "stderr"
                  ? "border-blue-500 text-blue-400"
                  : "border-transparent text-slate-400 hover:text-slate-200"
              }`}
            >
              Error Output (stderr)
              {(runResult?.stderr || gradeResult?.stderr) ? (
                <span className="ml-1.5 w-1.5 h-1.5 rounded-full bg-rose-500 inline-block"></span>
              ) : null}
            </button>
          </div>

          {/* Console Body Content */}
          <div className="p-3.5 max-h-56 overflow-y-auto leading-relaxed">
            {activeConsoleTab === "feedback" && gradeResult && (
              <div className="space-y-2">
                <p className={`font-semibold ${gradeResult.passed ? "text-emerald-300" : "text-amber-300"}`}>
                  {gradeResult.feedback}
                </p>
                {gradeResult.expected_output && !gradeResult.passed && (
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-2 pt-1">
                    <div className="bg-slate-900 p-2 rounded border border-slate-800">
                      <span className="text-[10px] text-slate-400 font-bold block mb-1">Your Output:</span>
                      <pre className="text-slate-200 text-[11px] whitespace-pre-wrap">
                        {gradeResult.actual_output || "(no output)"}
                      </pre>
                    </div>
                    <div className="bg-slate-900 p-2 rounded border border-slate-800">
                      <span className="text-[10px] text-emerald-400 font-bold block mb-1">Expected Output:</span>
                      <pre className="text-emerald-300 text-[11px] whitespace-pre-wrap">
                        {gradeResult.expected_output}
                      </pre>
                    </div>
                  </div>
                )}
              </div>
            )}

            {activeConsoleTab === "stdout" && (
              <pre className="text-slate-200 whitespace-pre-wrap">
                {(gradeResult?.stdout ?? runResult?.stdout) || <span className="text-slate-600">(no output produced)</span>}
              </pre>
            )}

            {activeConsoleTab === "stderr" && (
              <pre className="text-rose-400 whitespace-pre-wrap">
                {(gradeResult?.stderr ?? runResult?.stderr) || <span className="text-slate-600">(clean run, no errors)</span>}
              </pre>
            )}
          </div>
        </div>
      )}

      {/* Progressive Hints Display */}
      {unlockedHints.length > 0 && (
        <div className="space-y-2 mb-5">
          <span className="text-xs font-bold text-amber-400 uppercase tracking-wider block">
            Unlocked Progressive Hints:
          </span>
          <div className="space-y-2">
            {unlockedHints.map((h) => (
              <div
                key={h.hint_level}
                className="bg-amber-950/20 border border-amber-800/40 rounded-lg p-3 text-xs space-y-1"
              >
                <span className="font-bold text-amber-300 uppercase tracking-wider text-[10px]">
                  Hint {h.hint_level}{" "}
                  {h.hint_level === 1 ? "(Nudge)" : h.hint_level === 2 ? "(Approach)" : "(Near-Solution)"}:
                </span>
                <p className="text-slate-200">{h.content}</p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Reference Solution (Revealed Only After Attempt Submitted) */}
      {referenceSolution && (
        <div className="border border-emerald-800/80 bg-emerald-950/20 rounded-xl p-4 space-y-3 mb-4 animate-in fade-in duration-300">
          <div className="flex items-center justify-between">
            <span className="text-xs font-bold text-emerald-300 uppercase tracking-wider flex items-center gap-1">
              <span>🔓</span> Reference Solution &amp; Model Rubric:
            </span>
          </div>
          <div className="bg-slate-950 border border-slate-800 rounded-lg p-3 text-xs sm:text-sm text-emerald-300 overflow-x-auto">
            <pre className={isNotepad ? "font-sans whitespace-pre-wrap leading-relaxed" : "font-mono"}>
              {referenceSolution}
            </pre>
          </div>
          <div className="flex items-center gap-2 pt-1">
            <input
              type="checkbox"
              id={`self-check-${task.id}`}
              checked={selfChecked}
              onChange={(e) => setSelfChecked(e.target.checked)}
              className="rounded bg-slate-900 border-slate-700 text-emerald-600 focus:ring-emerald-500"
            />
            <label htmlFor={`self-check-${task.id}`} className="text-xs text-slate-300 cursor-pointer">
              I have reviewed my solution against the reference solution and verification criteria.
            </label>
          </div>
        </div>
      )}

      {/* Footer Status & Fallback Submission */}
      {!referenceSolution && (
        <div className="border-t border-slate-800/80 pt-3 flex items-center justify-between text-[11px] text-slate-500">
          <span className="flex items-center gap-1">
            {isNotepad ? (
              <>
                <span>📝</span> Written Analysis &amp; Reasoning Drill • Self-Check against verified reference criteria
              </>
            ) : (
              <>
                <span>⚙️</span> Sandboxed Python Runner: 3.0s Timeout &amp; AST Security Shield
              </>
            )}
          </span>
          {!isNotepad && (
            <button
              onClick={handleSubmitManualAttempt}
              disabled={submittingAttempt || charCount === 0}
              className="text-slate-400 hover:text-slate-200 underline disabled:opacity-40"
            >
              {submittingAttempt ? "Submitting..." : "Manual Self-Check Submit"}
            </button>
          )}
        </div>
      )}
    </div>
  );
}
