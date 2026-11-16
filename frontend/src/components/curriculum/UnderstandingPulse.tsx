"use client";

import { useState } from "react";
import {
  Sparkles,
  CheckCircle2,
  HelpCircle,
  Lightbulb,
  ArrowRight,
  Layers,
  Code2,
  RefreshCw,
} from "lucide-react";
import { curriculumApi } from "@/lib/api";

interface UnderstandingPulseProps {
  conceptId: string;
  conceptTitle?: string;
  currentTier?: "beginner" | "intermediate" | "advanced" | "master";
  onTierChangeRequested?: (tier: "beginner" | "intermediate" | "advanced" | "master") => void;
  onSubmitted?: () => void;
  inline?: boolean;
}

export default function UnderstandingPulse({
  conceptId,
  conceptTitle,
  currentTier = "beginner",
  onTierChangeRequested,
  onSubmitted,
  inline = false,
}: UnderstandingPulseProps) {
  const [rating, setRating] = useState<number | null>(null);
  const [selectedAssistance, setSelectedAssistance] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const [submitted, setSubmitted] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const assistanceOptions = [
    { id: "simpler_analogy", label: "Simpler Analogy", icon: Lightbulb, suggestedTier: "beginner" },
    { id: "visual_diagram", label: "Visual Animation", icon: Layers, suggestedTier: "beginner" },
    { id: "step_by_step_code", label: "More Step-by-Step Code", icon: Code2, suggestedTier: "intermediate" },
    { id: "deeper_internals", label: "Deeper Engine Mechanics", icon: RefreshCw, suggestedTier: "advanced" },
  ];

  const handleSelectRating = async (stars: number) => {
    setRating(stars);
    setError(null);

    // If rated 4 or 5 stars, submit immediately with 1 click
    if (stars >= 4) {
      try {
        setSubmitting(true);
        await curriculumApi.submitUnderstandingFeedback({
          concept_id: conceptId,
          clarity_rating: stars,
          feedback_choice: stars === 5 ? "clicked" : "mostly_clear",
          preferred_tier: currentTier,
        });
        setSubmitted(true);
        onSubmitted?.();
      } catch (err: any) {
        setError(err.message || "Failed to record feedback.");
      } finally {
        setSubmitting(false);
      }
    }
  };

  const handleCompleteAssistance = async (optionId: string, suggestedTier?: string) => {
    setSelectedAssistance(optionId);
    try {
      setSubmitting(true);
      await curriculumApi.submitUnderstandingFeedback({
        concept_id: conceptId,
        clarity_rating: rating || 2,
        feedback_choice: optionId,
        preferred_tier: (suggestedTier as any) || currentTier,
      });
      setSubmitted(true);
      if (suggestedTier && onTierChangeRequested) {
        onTierChangeRequested(suggestedTier as any);
      }
      onSubmitted?.();
    } catch (err: any) {
      setError(err.message || "Failed to record feedback.");
    } finally {
      setSubmitting(false);
    }
  };

  if (submitted) {
    return (
      <div
        className={`p-4 rounded-xl border border-emerald-200 bg-emerald-50/70 text-emerald-950 flex items-center justify-between gap-3 text-xs sm:text-sm animate-in fade-in duration-200 ${
          inline ? "my-2" : "my-4"
        }`}
      >
        <div className="flex items-center gap-2.5">
          <CheckCircle2 className="w-5 h-5 text-emerald-600 shrink-0" />
          <div>
            <span className="font-bold block text-emerald-900">
              Understanding feedback recorded!
            </span>
            <span className="text-emerald-800 text-xs">
              {rating && rating >= 4
                ? "Great to hear this concept resonated! Your learning progress is tracked."
                : "Thanks for letting us know. The adaptive engine will personalize future drills."}
            </span>
          </div>
        </div>
        <span className="text-[11px] font-semibold text-emerald-700 bg-emerald-100/80 px-2.5 py-1 rounded-md shrink-0">
          Saved
        </span>
      </div>
    );
  }

  return (
    <div
      className={`rounded-2xl border border-indigo-100 bg-gradient-to-br from-indigo-50/50 via-white to-slate-50/60 p-5 shadow-xs transition-all ${
        inline ? "my-3" : "my-5"
      }`}
    >
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 mb-3.5">
        <div className="flex items-center gap-2">
          <div className="w-7 h-7 rounded-lg bg-indigo-100 text-indigo-700 flex items-center justify-center font-bold text-xs">
            <Sparkles className="w-4 h-4 text-indigo-600" />
          </div>
          <div>
            <h4 className="text-xs sm:text-sm font-extrabold text-slate-900 tracking-tight">
              Did this lesson help you genuinely understand?
            </h4>
            <p className="text-[11px] text-slate-500">
              {conceptTitle
                ? `Concept: ${conceptTitle}`
                : "1-click feedback helps our adaptive engine tune explanations for you"}
            </p>
          </div>
        </div>
        <span className="text-[10px] font-bold uppercase tracking-wider text-indigo-700 bg-indigo-50 border border-indigo-200/80 px-2 py-0.5 rounded-md self-start sm:self-auto">
          Understanding Pulse
        </span>
      </div>

      {error && (
        <div className="mb-3 p-2.5 rounded-lg bg-rose-50 border border-rose-200 text-rose-800 text-xs">
          {error}
        </div>
      )}

      {/* Primary 1-Click Buttons */}
      {(!rating || rating >= 4) && (
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-2.5">
          <button
            type="button"
            disabled={submitting}
            onClick={() => handleSelectRating(5)}
            className="p-3 rounded-xl border border-emerald-200 bg-white hover:bg-emerald-50/60 hover:border-emerald-300 text-slate-800 transition flex items-center gap-2.5 text-xs font-semibold shadow-2xs group text-left cursor-pointer"
          >
            <span className="text-base group-hover:scale-110 transition-transform">🎉</span>
            <div>
              <span className="block font-bold text-emerald-950">Yes, it clicked!</span>
              <span className="text-[11px] text-slate-500 font-normal">Clear mental model</span>
            </div>
          </button>

          <button
            type="button"
            disabled={submitting}
            onClick={() => handleSelectRating(4)}
            className="p-3 rounded-xl border border-indigo-200 bg-white hover:bg-indigo-50/60 hover:border-indigo-300 text-slate-800 transition flex items-center gap-2.5 text-xs font-semibold shadow-2xs group text-left cursor-pointer"
          >
            <span className="text-base group-hover:scale-110 transition-transform">👍</span>
            <div>
              <span className="block font-bold text-indigo-950">Mostly clear</span>
              <span className="text-[11px] text-slate-500 font-normal">Understood core ideas</span>
            </div>
          </button>

          <button
            type="button"
            disabled={submitting}
            onClick={() => handleSelectRating(2)}
            className="p-3 rounded-xl border border-amber-200 bg-white hover:bg-amber-50/60 hover:border-amber-300 text-slate-800 transition flex items-center gap-2.5 text-xs font-semibold shadow-2xs group text-left cursor-pointer"
          >
            <span className="text-base group-hover:scale-110 transition-transform">🤔</span>
            <div>
              <span className="block font-bold text-amber-950">Still confused</span>
              <span className="text-[11px] text-slate-500 font-normal">Need different angle</span>
            </div>
          </button>
        </div>
      )}

      {/* Follow-up if student is confused */}
      {rating && rating <= 3 && !submitted && (
        <div className="mt-3.5 pt-3.5 border-t border-indigo-100/80 animate-in fade-in duration-150 space-y-2.5">
          <p className="text-xs font-bold text-slate-800 flex items-center gap-1.5">
            <HelpCircle className="w-3.5 h-3.5 text-amber-600" />
            <span>What would make this concept click best for you?</span>
          </p>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
            {assistanceOptions.map((opt) => {
              const Icon = opt.icon;
              return (
                <button
                  key={opt.id}
                  type="button"
                  disabled={submitting}
                  onClick={() => handleCompleteAssistance(opt.id, opt.suggestedTier)}
                  className="p-2.5 rounded-xl border border-slate-200 bg-white hover:bg-indigo-50/60 hover:border-indigo-200 text-left transition flex items-center gap-2.5 text-xs font-medium text-slate-700 shadow-2xs group cursor-pointer"
                >
                  <Icon className="w-4 h-4 text-indigo-600 shrink-0 group-hover:scale-110 transition-transform" />
                  <div className="flex-1 min-w-0">
                    <span className="font-semibold text-slate-900 block truncate">{opt.label}</span>
                    <span className="text-[10px] text-slate-500">
                      Adapt to {opt.suggestedTier} mode
                    </span>
                  </div>
                  <ArrowRight className="w-3.5 h-3.5 text-slate-400 group-hover:text-indigo-600 group-hover:translate-x-0.5 transition" />
                </button>
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
}
