"use client";

import { useEffect, useState } from "react";
import {
  MessageSquare,
  CheckCircle2,
  AlertCircle,
  Sparkles,
  ChevronDown,
  ChevronUp,
  Send,
  Star,
  HelpCircle,
  Cpu,
  Layers,
  Award,
  Zap,
} from "lucide-react";
import { curriculumApi } from "@/lib/api";
import { StudentPilotFeedbackPayload, StudentPilotFeedbackItem } from "@/types";

interface StudentPilotFeedbackWidgetProps {
  dayId: number;
  dayNumber: number;
  onSubmitted?: () => void;
}

interface DimensionConfig {
  key: keyof Omit<StudentPilotFeedbackPayload, "technical_problems" | "suggestions">;
  label: string;
  description: string;
  lowLabel: string;
  highLabel: string;
}

const DIMENSIONS: DimensionConfig[] = [
  {
    key: "lesson_clarity",
    label: "Lesson Clarity",
    description: "How clear, intuitive, and easy-to-follow was today's conceptual explanation?",
    lowLabel: "1 - Unclear / Confusing",
    highLabel: "5 - Crystal Clear",
  },
  {
    key: "topic_difficulty",
    label: "Topic Difficulty",
    description: "How challenging was the conceptual content covered today?",
    lowLabel: "1 - Very Easy",
    highLabel: "5 - Very Demanding",
  },
  {
    key: "practical_usefulness",
    label: "Practical Usefulness",
    description: "How relevant and applicable is this material to real-world engineering?",
    lowLabel: "1 - Abstract / Low Value",
    highLabel: "5 - Highly Applicable",
  },
  {
    key: "task_difficulty",
    label: "Task Difficulty",
    description: "How challenging was today's hands-on coding task?",
    lowLabel: "1 - Trivial",
    highLabel: "5 - Extremely Difficult",
  },
  {
    key: "hints_quality",
    label: "Progressive Hints Quality",
    description: "Did the 3-tier hints provide helpful scaffolding without spoiling the answer?",
    lowLabel: "1 - Unhelpful / Spoiled",
    highLabel: "5 - Perfect Guidance",
  },
  {
    key: "evaluation_feedback_quality",
    label: "Auto-Grader Feedback",
    description: "How actionable and accurate was the automated test feedback on submissions?",
    lowLabel: "1 - Vague / Unhelpful",
    highLabel: "5 - Precise & Actionable",
  },
  {
    key: "concept_confidence",
    label: "Concept Confidence",
    description: "How confident do you feel applying today's concepts independently?",
    lowLabel: "1 - Shaky / Need Help",
    highLabel: "5 - Highly Confident",
  },
];

export default function StudentPilotFeedbackWidget({
  dayId,
  dayNumber,
  onSubmitted,
}: StudentPilotFeedbackWidgetProps) {
  const [isOpen, setIsOpen] = useState(true);
  const [loadingInitial, setLoadingInitial] = useState(true);
  const [priorFeedback, setPriorFeedback] = useState<StudentPilotFeedbackItem | null>(null);

  // Form ratings (1-5)
  const [ratings, setRatings] = useState<Record<string, number>>({});
  const [technicalProblems, setTechnicalProblems] = useState("");
  const [suggestions, setSuggestions] = useState("");

  const [submitting, setSubmitting] = useState(false);
  const [submitSuccess, setSubmitSuccess] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [fieldErrors, setFieldErrors] = useState<Record<string, string>>({});

  useEffect(() => {
    let isMounted = true;
    const fetchExistingFeedback = async () => {
      try {
        setLoadingInitial(true);
        const fb = await curriculumApi.getPilotFeedback(dayId);
        if (isMounted && fb) {
          setPriorFeedback(fb);
          setRatings({
            lesson_clarity: fb.lesson_clarity,
            topic_difficulty: fb.topic_difficulty,
            practical_usefulness: fb.practical_usefulness,
            task_difficulty: fb.task_difficulty,
            hints_quality: fb.hints_quality,
            evaluation_feedback_quality: fb.evaluation_feedback_quality,
            concept_confidence: fb.concept_confidence,
          });
          setTechnicalProblems(fb.technical_problems || "");
          setSuggestions(fb.suggestions || "");
        }
      } catch (err: any) {
        // Ignored if 404
      } finally {
        if (isMounted) setLoadingInitial(false);
      }
    };

    fetchExistingFeedback();
    return () => {
      isMounted = false;
    };
  }, [dayId]);

  const handleSelectRating = (dimension: string, value: number) => {
    setRatings((prev) => ({ ...prev, [dimension]: value }));
    setFieldErrors((prev) => {
      const next = { ...prev };
      delete next[dimension];
      return next;
    });
    setErrorMessage(null);
  };

  const validate = (): boolean => {
    const errors: Record<string, string> = {};
    for (const dim of DIMENSIONS) {
      const val = ratings[dim.key];
      if (!val || val < 1 || val > 5) {
        errors[dim.key] = `Please select a rating for ${dim.label}.`;
      }
    }
    setFieldErrors(errors);
    if (Object.keys(errors).length > 0) {
      setErrorMessage("Please complete all 7 rating dimensions before submitting.");
      return false;
    }
    return true;
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!validate()) return;

    try {
      setSubmitting(true);
      setErrorMessage(null);

      const payload: StudentPilotFeedbackPayload = {
        lesson_clarity: ratings.lesson_clarity,
        topic_difficulty: ratings.topic_difficulty,
        practical_usefulness: ratings.practical_usefulness,
        task_difficulty: ratings.task_difficulty,
        hints_quality: ratings.hints_quality,
        evaluation_feedback_quality: ratings.evaluation_feedback_quality,
        concept_confidence: ratings.concept_confidence,
        technical_problems: technicalProblems.trim() || null,
        suggestions: suggestions.trim() || null,
      };

      const result = await curriculumApi.submitPilotFeedback(dayId, payload);
      setPriorFeedback(result);
      setSubmitSuccess(true);
      if (onSubmitted) onSubmitted();
    } catch (err: any) {
      const detail = err.message || "Failed to submit feedback. Please check required fields.";
      setErrorMessage(detail);
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="bg-white rounded-2xl border border-slate-200/80 shadow-xs overflow-hidden transition-all">
      {/* Header */}
      <div
        onClick={() => setIsOpen(!isOpen)}
        className="px-6 py-4 bg-gradient-to-r from-indigo-50/50 via-slate-50 to-white border-b border-slate-100 flex items-center justify-between cursor-pointer select-none hover:bg-slate-50/80 transition"
      >
        <div className="flex items-center gap-3">
          <div className="w-9 h-9 rounded-xl bg-indigo-600/10 border border-indigo-200 flex items-center justify-center text-indigo-600">
            <MessageSquare className="w-4 h-4" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h3 className="text-sm font-bold text-slate-900">
                14-Day Pilot Feedback: Day {dayNumber}
              </h3>
              {priorFeedback && (
                <span className="px-2 py-0.5 bg-emerald-50 text-emerald-700 border border-emerald-200/80 text-[10px] font-semibold rounded-full flex items-center gap-1">
                  <CheckCircle2 className="w-3 h-3 text-emerald-600" />
                  Recorded
                </span>
              )}
            </div>
            <p className="text-xs text-slate-500">
              Your feedback directly shapes daily curriculum quality and problem adjustments.
            </p>
          </div>
        </div>
        <button
          type="button"
          aria-label={isOpen ? "Collapse feedback" : "Expand feedback"}
          className="text-slate-400 hover:text-slate-600 p-1 rounded-lg transition"
        >
          {isOpen ? <ChevronUp className="w-5 h-5" /> : <ChevronDown className="w-5 h-5" />}
        </button>
      </div>

      {/* Body */}
      {isOpen && (
        <div className="p-6">
          {loadingInitial ? (
            <div className="py-8 text-center text-xs text-slate-500">
              <div className="w-6 h-6 border-2 border-indigo-200 border-t-indigo-600 rounded-full animate-spin mx-auto mb-2" />
              Loading feedback status...
            </div>
          ) : (
            <form onSubmit={handleSubmit} className="space-y-6">
              {/* Alert / Errors */}
              {errorMessage && (
                <div className="p-3.5 bg-rose-50 border border-rose-200/80 rounded-xl text-xs text-rose-800 flex items-start gap-2.5">
                  <AlertCircle className="w-4 h-4 text-rose-600 shrink-0 mt-0.5" />
                  <div>
                    <p className="font-semibold">{errorMessage}</p>
                    {Object.keys(fieldErrors).length > 0 && (
                      <ul className="mt-1 list-disc list-inside space-y-0.5 text-rose-700">
                        {Object.values(fieldErrors).map((msg, i) => (
                          <li key={i}>{msg}</li>
                        ))}
                      </ul>
                    )}
                  </div>
                </div>
              )}

              {submitSuccess && (
                <div className="p-3.5 bg-emerald-50 border border-emerald-200/80 rounded-xl text-xs text-emerald-800 flex items-center gap-2">
                  <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" />
                  <span>Your pilot feedback for Day {dayNumber} has been successfully recorded! Thank you.</span>
                </div>
              )}

              {/* 7 Likert Dimensions */}
              <div className="space-y-4 divide-y divide-slate-100">
                {DIMENSIONS.map((dim) => {
                  const currentValue = ratings[dim.key] || 0;
                  const hasError = !!fieldErrors[dim.key];

                  return (
                    <div key={dim.key} className="pt-4 first:pt-0">
                      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-1 mb-2">
                        <div>
                          <label className="text-xs font-bold text-slate-800">
                            {dim.label} <span className="text-rose-500">*</span>
                          </label>
                          <p className="text-[11px] text-slate-500">{dim.description}</p>
                        </div>
                        {currentValue > 0 && (
                          <span className="text-xs font-semibold text-indigo-600 self-start sm:self-auto">
                            Rating: {currentValue} / 5
                          </span>
                        )}
                      </div>

                      {/* 1-5 Button Row */}
                      <div className="grid grid-cols-5 gap-2 max-w-md">
                        {[1, 2, 3, 4, 5].map((val) => {
                          const isSelected = currentValue === val;
                          return (
                            <button
                              key={val}
                              type="button"
                              onClick={() => handleSelectRating(dim.key, val)}
                              className={`py-2 px-3 rounded-xl text-xs font-bold transition flex flex-col items-center justify-center gap-1 border ${
                                isSelected
                                  ? "bg-indigo-600 text-white border-indigo-600 shadow-xs"
                                  : hasError
                                  ? "bg-rose-50/50 text-slate-700 border-rose-300 hover:border-indigo-400"
                                  : "bg-slate-50 text-slate-700 border-slate-200 hover:bg-indigo-50/50 hover:border-indigo-300"
                              }`}
                            >
                              <span>{val}</span>
                            </button>
                          );
                        })}
                      </div>

                      {/* Low/High Scale Labels */}
                      <div className="flex items-center justify-between text-[10px] text-slate-400 mt-1 max-w-md px-1">
                        <span>{dim.lowLabel}</span>
                        <span>{dim.highLabel}</span>
                      </div>

                      {hasError && (
                        <p className="text-[11px] text-rose-600 mt-1">{fieldErrors[dim.key]}</p>
                      )}
                    </div>
                  );
                })}
              </div>

              {/* Qualitative Text Fields */}
              <div className="pt-4 border-t border-slate-100 space-y-4">
                <div>
                  <label className="block text-xs font-bold text-slate-800 mb-1">
                    Technical or Platform Issues (Optional)
                  </label>
                  <textarea
                    value={technicalProblems}
                    onChange={(e) => setTechnicalProblems(e.target.value)}
                    placeholder="e.g. Code runner took longer than usual, layout glitch on small screen, error feedback unclear..."
                    className="w-full text-xs p-3 rounded-xl border border-slate-200 focus:outline-hidden focus:ring-2 focus:ring-indigo-500 text-slate-800"
                    rows={2}
                  />
                </div>

                <div>
                  <label className="block text-xs font-bold text-slate-800 mb-1">
                    Curriculum Suggestions or Improvements (Optional)
                  </label>
                  <textarea
                    value={suggestions}
                    onChange={(e) => setSuggestions(e.target.value)}
                    placeholder="e.g. Would love an additional visualization on how closures store frame scopes..."
                    className="w-full text-xs p-3 rounded-xl border border-slate-200 focus:outline-hidden focus:ring-2 focus:ring-indigo-500 text-slate-800"
                    rows={2}
                  />
                </div>
              </div>

              {/* Submit Button */}
              <div className="flex items-center justify-end pt-2">
                <button
                  type="submit"
                  disabled={submitting}
                  className="w-full sm:w-auto px-6 py-2.5 bg-indigo-600 hover:bg-indigo-700 text-white rounded-xl font-bold text-xs shadow-xs transition disabled:opacity-50 flex items-center justify-center gap-2"
                >
                  {submitting ? (
                    <>
                      <span className="w-3.5 h-3.5 border-2 border-white border-t-transparent rounded-full animate-spin" />
                      <span>Recording Feedback...</span>
                    </>
                  ) : (
                    <>
                      <Send className="w-3.5 h-3.5" />
                      <span>{priorFeedback ? "Update Feedback" : "Submit Pilot Feedback"}</span>
                    </>
                  )}
                </button>
              </div>
            </form>
          )}
        </div>
      )}
    </div>
  );
}
