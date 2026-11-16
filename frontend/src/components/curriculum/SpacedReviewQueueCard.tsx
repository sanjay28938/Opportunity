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

  const handleOpenReview = (item: SpacedReviewItem) => {
    setActiveReview(item);
    setRecallConfidence(0.85);
    setRecallNotes("");
    setSubmitResult(null);
  };

  const handleSubmitReview = async () => {
    if (!activeReview) return;
    try {
      setSubmittingReview(true);
      const res = await curriculumApi.submitSpacedReview(
        activeReview.id,
        recallConfidence,
        { recall_notes: recallNotes },
        recallNotes
      );
      setSubmitResult({
        message: res.message || "Review submitted successfully.",
        passed: res.passed,
      });
      // Refresh list
      fetchDueReviews();
    } catch (err: any) {
      setError(err.message || "Failed to submit review.");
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
                    className="px-4 py-1.5 rounded-lg bg-slate-900 hover:bg-slate-800 text-white text-xs font-bold"
                  >
                    Done
                  </button>
                </div>
              </div>
            ) : (
              <div className="space-y-4 text-xs">
                <div className="p-3 bg-purple-50/70 border border-purple-100 rounded-xl text-purple-950">
                  <p className="font-bold mb-1">Active Retrieval Prompt:</p>
                  <p className="text-slate-700 leading-relaxed">
                    Without looking at previous notes, recall the core mental model and operational invariants for{" "}
                    <strong>{activeReview.concept_id}</strong>. What are the common failure modes?
                  </p>
                </div>

                <div>
                  <label className="block font-bold text-slate-700 mb-1">
                    Your Retrieval Notes / Answer Summary:
                  </label>
                  <textarea
                    value={recallNotes}
                    onChange={(e) => setRecallNotes(e.target.value)}
                    placeholder="Write key takeaways or code syntax from memory..."
                    className="w-full text-xs p-3 rounded-xl border border-slate-200 focus:outline-hidden focus:ring-2 focus:ring-indigo-500 text-slate-800"
                    rows={3}
                  />
                </div>

                <div>
                  <label className="block font-bold text-slate-700 mb-1.5">
                    Rate Your Recall Quality:
                  </label>
                  <div className="grid grid-cols-3 gap-2">
                    <button
                      type="button"
                      onClick={() => setRecallConfidence(0.95)}
                      className={`p-2.5 rounded-xl border text-center transition ${
                        recallConfidence >= 0.9
                          ? "bg-emerald-50 border-emerald-300 text-emerald-900 font-bold"
                          : "border-slate-200 bg-white text-slate-600 hover:bg-slate-50"
                      }`}
                    >
                      <span className="block text-sm">🎉</span>
                      <span className="text-[11px]">Instant / 100%</span>
                    </button>
                    <button
                      type="button"
                      onClick={() => setRecallConfidence(0.75)}
                      className={`p-2.5 rounded-xl border text-center transition ${
                        recallConfidence >= 0.7 && recallConfidence < 0.9
                          ? "bg-indigo-50 border-indigo-300 text-indigo-900 font-bold"
                          : "border-slate-200 bg-white text-slate-600 hover:bg-slate-50"
                      }`}
                    >
                      <span className="block text-sm">👍</span>
                      <span className="text-[11px]">Mostly Clear (75%)</span>
                    </button>
                    <button
                      type="button"
                      onClick={() => setRecallConfidence(0.50)}
                      className={`p-2.5 rounded-xl border text-center transition ${
                        recallConfidence < 0.7
                          ? "bg-amber-50 border-amber-300 text-amber-900 font-bold"
                          : "border-slate-200 bg-white text-slate-600 hover:bg-slate-50"
                      }`}
                    >
                      <span className="block text-sm">🤔</span>
                      <span className="text-[11px]">Struggled (50%)</span>
                    </button>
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
                    {submittingReview ? "Evaluating..." : "Submit Recall Verification"}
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
