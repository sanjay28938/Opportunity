"use client";

import { useEffect, useState } from "react";
import {
  RotateCcw,
  CheckCircle2,
  Clock,
  Sparkles,
  ArrowRight,
  Brain,
  X,
  AlertCircle,
  HelpCircle,
} from "lucide-react";
import { curriculumApi } from "@/lib/api";

interface SpacedReviewItem {
  id: number;
  concept_id: string;
  due_date: string;
  interval_days: number;
  repetition_number: number;
  status: string;
  last_score?: number | null;
}

export default function SpacedReviewQueueCard() {
  const [reviews, setReviews] = useState<SpacedReviewItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Active Review Modal state
  const [activeReview, setActiveReview] = useState<SpacedReviewItem | null>(null);
  const [challengeLoading, setChallengeLoading] = useState(false);
  const [challenge, setChallenge] = useState<{
    challenge_token?: string | null;
    can_take: boolean;
    reason?: string | null;
    message?: string | null;
    questions: Array<{ id: number; question: string; options: string[]; order_index: number }>;
  } | null>(null);
  const [selectedAnswers, setSelectedAnswers] = useState<Record<number, number>>({});
  const [formError, setFormError] = useState<string | null>(null);
  const [recallConfidence, setRecallConfidence] = useState<number>(0.85);
  const [recallNotes, setRecallNotes] = useState("");
  const [submittingReview, setSubmittingReview] = useState(false);
  const [submitResult, setSubmitResult] = useState<{ message: string; passed: boolean } | null>(null);

  const fetchDueReviews = async () => {
    try {
      setLoading(true);
      setError(null);
      const data = await curriculumApi.getSpacedReviewsDue();
      setReviews(Array.isArray(data) ? data : []);
    } catch (err: any) {
      setError(err.message || "Failed to load due spaced reviews.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchDueReviews();
  }, []);

  const handleOpenReview = async (item: SpacedReviewItem) => {
    setActiveReview(item);
    setRecallConfidence(0.85);
    setRecallNotes("");
    setSelectedAnswers({});
    setFormError(null);
    setSubmitResult(null);
    setChallengeLoading(true);

    try {
      const ch = await curriculumApi.getSpacedReviewChallenge(item.id);
      setChallenge(ch);
    } catch (err: any) {
      setFormError(err.message || "Failed to load recall challenge questions.");
    } finally {
      setChallengeLoading(false);
    }
  };

  const handleSelectOption = (questionId: number, optionIndex: number) => {
    setSelectedAnswers((prev) => ({
      ...prev,
      [questionId]: optionIndex,
    }));
    setFormError(null);
  };

  const handleSubmitReview = async () => {
    if (!activeReview || !challenge) return;
    if (!challenge.can_take || challenge.questions.length === 0) {
      setFormError("No objective questions available for this review.");
      return;
    }

    // Verify all questions answered
    const unanswered = challenge.questions.some((q) => selectedAnswers[q.id] === undefined);
    if (unanswered) {
      setFormError("Please answer all objective recall questions before submitting.");
      return;
    }

    const answers = challenge.questions.map((q) => ({
      question_id: q.id,
      selected_option_index: selectedAnswers[q.id],
    }));

    try {
      setSubmittingReview(true);
      setFormError(null);
      const res = await curriculumApi.submitSpacedReview(activeReview.id, {
        challenge_token: challenge.challenge_token || undefined,
        answers,
        confidence_rating: recallConfidence,
        feedback_notes: recallNotes,
      });
      setSubmitResult({
        message: res.message || "Review submitted successfully.",
        passed: res.passed,
      });
      // Refresh due list
      fetchDueReviews();
    } catch (err: any) {
      setFormError(err.message || "Failed to submit review.");
    } finally {
      setSubmittingReview(false);
    }
  };

  if (loading) {
    return (
      <div className="bg-white rounded-2xl border border-slate-200/80 p-5 shadow-xs flex items-center justify-center gap-2.5 text-xs text-slate-500">
        <span className="w-3.5 h-3.5 border-2 border-indigo-600 border-t-transparent rounded-full animate-spin" />
        <span>Checking spaced repetition queue...</span>
      </div>
    );
  }

  return (
    <div className="bg-white rounded-2xl border border-slate-200/80 p-5 sm:p-6 shadow-xs space-y-4">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-slate-100 pb-3.5">
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 rounded-xl bg-purple-100 text-purple-700 flex items-center justify-center font-bold text-xs shrink-0">
            <RotateCcw className="w-4 h-4 text-purple-600" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h3 className="text-sm font-bold text-slate-900 uppercase tracking-wide">
                Spaced Retention Reviews
              </h3>
              {reviews.length > 0 && (
                <span className="px-2 py-0.5 rounded-full text-[10px] font-bold bg-amber-50 text-amber-700 border border-amber-200">
                  {reviews.length} Due Today
                </span>
              )}
            </div>
            <p className="text-xs text-slate-500 mt-0.5">
              Scheduled retrieval drills to turn provisional knowledge into verified permanent mastery.
            </p>
          </div>
        </div>

        <button
          onClick={fetchDueReviews}
          className="text-xs text-indigo-600 hover:text-indigo-800 font-semibold self-start sm:self-auto"
        >
          Refresh Queue
        </button>
      </div>

      {error && (
        <div className="p-3 bg-rose-50 border border-rose-200 rounded-xl text-xs text-rose-800 flex items-start gap-2">
          <AlertCircle className="w-4 h-4 text-rose-600 shrink-0 mt-0.5" />
          <span>{error}</span>
        </div>
      )}

      {reviews.length === 0 ? (
        <div className="p-5 rounded-xl bg-emerald-50/50 border border-emerald-100 text-center space-y-1">
          <div className="w-7 h-7 rounded-full bg-emerald-100 text-emerald-600 flex items-center justify-center mx-auto mb-1.5">
            <CheckCircle2 className="w-4 h-4" />
          </div>
          <p className="text-xs font-bold text-emerald-900">All caught up!</p>
          <p className="text-[11px] text-emerald-700 max-w-sm mx-auto">
            No retention reviews due right now. New review items are automatically scheduled as you complete core concepts.
          </p>
        </div>
      ) : (
        <div className="space-y-2.5">
          {reviews.map((item) => (
            <div
              key={item.id}
              className="p-3.5 rounded-xl border border-slate-200 bg-slate-50/60 hover:bg-white hover:border-indigo-200 transition flex flex-col sm:flex-row sm:items-center justify-between gap-3"
            >
              <div className="space-y-1">
                <div className="flex items-center gap-2">
                  <span className="font-bold text-slate-900 text-xs sm:text-sm">
                    {item.concept_id.replace(/_/g, " ").toUpperCase()}
                  </span>
                  <span className="text-[10px] font-semibold text-purple-700 bg-purple-50 border border-purple-200 px-2 py-0.2 rounded-md">
                    Repetition {item.repetition_number}
                  </span>
                </div>
                <div className="text-[11px] text-slate-500 flex items-center gap-3">
                  <span className="flex items-center gap-1">
                    <Clock className="w-3 h-3 text-slate-400" />
                    Due: {new Date(item.due_date).toLocaleDateString()}
                  </span>
                  <span>Interval: {item.interval_days} days</span>
                </div>
              </div>

              <button
                onClick={() => handleOpenReview(item)}
                className="px-4 py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-700 text-white text-xs font-bold transition flex items-center gap-1.5 shadow-2xs self-start sm:self-auto cursor-pointer"
              >
                <span>Start Review</span>
                <ArrowRight className="w-3.5 h-3.5" />
              </button>
            </div>
          ))}
        </div>
      )}

      {/* Spaced Review Interactive Modal */}
      {activeReview && (
        <div className="fixed inset-0 z-50 bg-slate-900/40 backdrop-blur-xs flex items-center justify-center p-3 sm:p-4 animate-in fade-in duration-150">
          <div className="bg-white border border-slate-200 rounded-2xl w-full max-w-lg shadow-2xl p-5 sm:p-6 space-y-4">
            <div className="flex items-center justify-between border-b border-slate-100 pb-3">
              <div className="flex items-center gap-2">
                <Brain className="w-5 h-5 text-purple-600" />
                <h4 className="font-bold text-slate-900 text-sm sm:text-base">
                  Retention Recall: {activeReview.concept_id.replace(/_/g, " ").toUpperCase()}
                </h4>
              </div>
              <button
                onClick={() => setActiveReview(null)}
                className="text-slate-400 hover:text-slate-600 p-1 rounded-lg"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            {submitResult ? (
              <div
                className={`p-4 rounded-xl border space-y-2 ${
                  submitResult.passed
                    ? "bg-emerald-50 border-emerald-200 text-emerald-950"
                    : "bg-amber-50 border-amber-200 text-amber-950"
                }`}
              >
                <div className="flex items-center gap-2 font-bold text-xs uppercase tracking-wide">
                  <CheckCircle2 className="w-4 h-4" />
                  <span>{submitResult.passed ? "Recall Confirmed!" : "Review Logged"}</span>
                </div>
                <p className="text-xs leading-relaxed">{submitResult.message}</p>
                <div className="pt-2 flex justify-end">
                  <button
                    onClick={() => setActiveReview(null)}
                    className="px-4 py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-700 text-white text-xs font-bold"
                  >
                    Done
                  </button>
                </div>
              </div>
            ) : challengeLoading ? (
              <div className="py-8 flex flex-col items-center justify-center gap-2 text-xs text-slate-500">
                <span className="w-5 h-5 border-2 border-indigo-600 border-t-transparent rounded-full animate-spin" />
                <span>Loading objective recall questions...</span>
              </div>
            ) : !challenge?.can_take || challenge?.questions.length === 0 ? (
              <div className="p-4 bg-amber-50 border border-amber-200 rounded-xl space-y-2 text-xs text-amber-900">
                <div className="flex items-center gap-2 font-bold">
                  <AlertCircle className="w-4 h-4 text-amber-600 shrink-0" />
                  <span>Objective Questions Pending</span>
                </div>
                <p className="leading-relaxed">
                  {challenge?.message ||
                    "No objective recall questions are currently registered for this concept. Retention evidence cannot be granted without verified questions."}
                </p>
                <div className="pt-2 flex justify-end">
                  <button
                    onClick={() => setActiveReview(null)}
                    className="px-4 py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-700 text-white text-xs font-bold"
                  >
                    Close
                  </button>
                </div>
              </div>
            ) : (
              <div className="space-y-4 text-xs max-h-[70vh] overflow-y-auto pr-1">
                {formError && (
                  <div className="p-2.5 bg-red-50 border border-red-200 rounded-xl text-red-700 text-xs flex items-center gap-2">
                    <AlertCircle className="w-4 h-4 shrink-0" />
                    <span>{formError}</span>
                  </div>
                )}

                <div className="p-3 bg-purple-50/70 border border-purple-100 rounded-xl text-purple-950">
                  <p className="font-bold mb-0.5">Objective Retrieval Challenge:</p>
                  <p className="text-slate-600 leading-relaxed text-[11px]">
                    Answer each recall question below from memory to verify your retention for{" "}
                    <strong>{activeReview.concept_id}</strong>. Pass threshold is 70%.
                  </p>
                </div>

                {/* Question List */}
                <div className="space-y-4">
                  {challenge.questions.map((q, qIdx) => (
                    <div
                      key={q.id}
                      className="p-3.5 border border-slate-200 rounded-xl bg-slate-50/50 space-y-2.5"
                    >
                      <div className="flex items-start justify-between gap-2">
                        <span className="font-bold text-slate-800 text-xs">
                          {qIdx + 1}. {q.question}
                        </span>
                        {selectedAnswers[q.id] !== undefined && (
                          <span className="text-[10px] font-bold text-emerald-600 bg-emerald-50 px-2 py-0.5 rounded-full border border-emerald-200 shrink-0">
                            Answered
                          </span>
                        )}
                      </div>

                      <div className="space-y-1.5 pt-1">
                        {q.options.map((opt, optIdx) => {
                          const isSelected = selectedAnswers[q.id] === optIdx;
                          return (
                            <button
                              key={optIdx}
                              type="button"
                              onClick={() => handleSelectOption(q.id, optIdx)}
                              className={`w-full text-left p-2.5 rounded-lg border text-xs transition flex items-center justify-between ${
                                isSelected
                                  ? "bg-indigo-50 border-indigo-400 text-indigo-950 font-semibold"
                                  : "bg-white border-slate-200 text-slate-700 hover:bg-slate-100/70"
                              }`}
                            >
                              <span>{opt}</span>
                              <span
                                className={`w-3.5 h-3.5 rounded-full border flex items-center justify-center shrink-0 ml-2 ${
                                  isSelected
                                    ? "border-indigo-600 bg-indigo-600 text-white text-[10px]"
                                    : "border-slate-300 bg-white"
                                }`}
                              >
                                {isSelected && <CheckCircle2 className="w-3 h-3 text-white" />}
                              </span>
                            </button>
                          );
                        })}
                      </div>
                    </div>
                  ))}
                </div>

                {/* Self-Reflection & Notes */}
                <div className="pt-2 border-t border-slate-100 space-y-3">
                  <div>
                    <label className="block font-bold text-slate-700 mb-1 text-[11px]">
                      Your Retrieval Notes (Optional):
                    </label>
                    <textarea
                      value={recallNotes}
                      onChange={(e) => setRecallNotes(e.target.value)}
                      placeholder="Notes on what you remembered or key takeaways..."
                      className="w-full text-xs p-2.5 rounded-xl border border-slate-200 focus:outline-hidden focus:ring-2 focus:ring-indigo-500 text-slate-800"
                      rows={2}
                    />
                  </div>

                  <div>
                    <div className="flex items-center justify-between mb-1">
                      <label className="block font-bold text-slate-700 text-[11px]">
                        Self-Reflection (Optional):
                      </label>
                      <span className="text-[10px] text-slate-400">
                        Does not affect grade
                      </span>
                    </div>
                    <div className="grid grid-cols-3 gap-2">
                      <button
                        type="button"
                        onClick={() => setRecallConfidence(0.95)}
                        className={`p-2 rounded-xl border text-center transition ${
                          recallConfidence >= 0.9
                            ? "bg-emerald-50 border-emerald-300 text-emerald-900 font-bold"
                            : "border-slate-200 bg-white text-slate-600 hover:bg-slate-50"
                        }`}
                      >
                        <span className="block text-sm">🎉</span>
                        <span className="text-[10px]">Instant (100%)</span>
                      </button>
                      <button
                        type="button"
                        onClick={() => setRecallConfidence(0.75)}
                        className={`p-2 rounded-xl border text-center transition ${
                          recallConfidence >= 0.7 && recallConfidence < 0.9
                            ? "bg-indigo-50 border-indigo-300 text-indigo-900 font-bold"
                            : "border-slate-200 bg-white text-slate-600 hover:bg-slate-50"
                        }`}
                      >
                        <span className="block text-sm">👍</span>
                        <span className="text-[10px]">Mostly Clear</span>
                      </button>
                      <button
                        type="button"
                        onClick={() => setRecallConfidence(0.50)}
                        className={`p-2 rounded-xl border text-center transition ${
                          recallConfidence < 0.7
                            ? "bg-amber-50 border-amber-300 text-amber-900 font-bold"
                            : "border-slate-200 bg-white text-slate-600 hover:bg-slate-50"
                        }`}
                      >
                        <span className="block text-sm">🤔</span>
                        <span className="text-[10px]">Struggled</span>
                      </button>
                    </div>
                  </div>
                </div>

                <div className="flex items-center justify-end gap-2 pt-2 border-t border-slate-100">
                  <button
                    type="button"
                    onClick={() => setActiveReview(null)}
                    className="px-4 py-2 rounded-xl border border-slate-200 text-slate-600 hover:bg-slate-50 font-semibold text-xs"
                  >
                    Cancel
                  </button>
                  <button
                    type="button"
                    disabled={submittingReview}
                    onClick={handleSubmitReview}
                    className="px-5 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-700 disabled:opacity-50 text-white font-bold text-xs shadow-xs transition"
                  >
                    {submittingReview ? "Grading Recall..." : "Submit Graded Recall Drill"}
                  </button>
                </div>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
