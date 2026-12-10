"use client";

import { useEffect, useRef, useState, useCallback } from "react";
import { getClientVisualizer } from "./registry";
import {
  BarChart3,
  Film,
  Maximize2,
  Minimize2,
  Pause,
  Play,
  RotateCcw,
  SkipBack,
  SkipForward,
  Zap,
} from "lucide-react";

interface VisualStep {
  caption: string;
  op?: string;
  value?: any;
}

interface VisualizerHostProps {
  visualizerId: string;
  params?: Record<string, any>;
  steps?: VisualStep[];
  altText?: string;
  title?: string;
}

export default function VisualizerHost({
  visualizerId,
  params = {},
  steps = [],
  altText = "Interactive visualization diagram",
  title,
}: VisualizerHostProps) {
  const containerRef = useRef<HTMLDivElement>(null);

  // Parameter state and visualizer metadata
  const meta = getClientVisualizer(visualizerId);
  const displayTitle = title || meta?.title || visualizerId.replace(/_/g, " ").toUpperCase();

  // Effective steps: use explicit steps, or fallback to visualizer's dedicated defaultSteps
  const effectiveSteps =
    steps && steps.length > 0
      ? steps
      : meta?.defaultSteps || [
          { caption: `Step 1: Runtime initializes state for ${displayTitle}.` },
          { caption: `Step 2: Memory pointers and execution frames are allocated.` },
          { caption: `Step 3: Instructions execute, updating variables and registers.` },
          { caption: `Step 4: Stack frame resolves and returns result.` },
        ];

  // Playback state
  const totalSteps = Math.max(1, effectiveSteps.length);
  const [currentStepIndex, setCurrentStepIndex] = useState(0);
  const [isPlaying, setIsPlaying] = useState(false);
  const [speedMultiplier, setSpeedMultiplier] = useState<number>(1);
  const [reducedMotion, setReducedMotion] = useState(false);
  const [isFullscreen, setIsFullscreen] = useState(false);
  const [showTranscript, setShowTranscript] = useState(false);
  const [webGLAvailable, setWebGLAvailable] = useState<boolean>(true);

  const [mergedParams, setMergedParams] = useState<Record<string, any>>({
    ...(meta?.defaultParams || {}),
    ...params,
  });

  // Detect WebGL support safely
  useEffect(() => {
    try {
      const canvas = document.createElement("canvas");
      const gl = canvas.getContext("webgl") || canvas.getContext("experimental-webgl");
      setWebGLAvailable(Boolean(gl));
    } catch {
      setWebGLAvailable(false);
    }
  }, []);

  // Detect user's OS preference for reduced motion
  useEffect(() => {
    if (typeof window !== "undefined" && window.matchMedia) {
      const mediaQuery = window.matchMedia("(prefers-reduced-motion: reduce)");
      setReducedMotion(mediaQuery.matches);
      const listener = (e: MediaQueryListEvent) => setReducedMotion(e.matches);
      mediaQuery.addEventListener("change", listener);
      return () => mediaQuery.removeEventListener("change", listener);
    }
  }, []);

  // Step advancement helper
  const handleStepForward = useCallback(() => {
    setCurrentStepIndex((prev) => (prev + 1 < totalSteps ? prev + 1 : 0));
  }, [totalSteps]);

  const handleStepBack = useCallback(() => {
    setCurrentStepIndex((prev) => (prev > 0 ? prev - 1 : totalSteps - 1));
  }, [totalSteps]);

  const handleReset = useCallback(() => {
    setIsPlaying(false);
    setCurrentStepIndex(0);
  }, []);

  const handleTogglePlay = useCallback(() => {
    setIsPlaying((prev) => {
      const next = !prev;
      if (next && currentStepIndex >= totalSteps - 1) {
        setCurrentStepIndex(0);
      }
      return next;
    });
  }, [currentStepIndex, totalSteps]);

  const handleToggleFullscreen = useCallback(() => {
    if (!containerRef.current) return;
    if (!document.fullscreenElement) {
      containerRef.current.requestFullscreen?.().then(() => setIsFullscreen(true)).catch(() => {
        setIsFullscreen((prev) => !prev);
      });
    } else {
      document.exitFullscreen?.().then(() => setIsFullscreen(false)).catch(() => {
        setIsFullscreen(false);
      });
    }
  }, []);

  // Autoplay timer
  useEffect(() => {
    if (!isPlaying) return;
    const intervalMs = (reducedMotion ? 1200 : 2000) / speedMultiplier;
    const timer = setInterval(() => {
      setCurrentStepIndex((prev) => {
        if (prev + 1 >= totalSteps) {
          setIsPlaying(false);
          return prev;
        }
        return prev + 1;
      });
    }, intervalMs);
    return () => clearInterval(timer);
  }, [isPlaying, totalSteps, speedMultiplier, reducedMotion]);

  // Keyboard navigation
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      // Only handle if active element is inside container or body
      if (
        e.target instanceof HTMLInputElement ||
        e.target instanceof HTMLTextAreaElement ||
        e.target instanceof HTMLSelectElement
      ) {
        return;
      }

      if (e.code === "Space") {
        e.preventDefault();
        handleTogglePlay();
      } else if (e.code === "ArrowRight") {
        e.preventDefault();
        handleStepForward();
      } else if (e.code === "ArrowLeft") {
        e.preventDefault();
        handleStepBack();
      } else if (e.key === "r" || e.key === "R") {
        e.preventDefault();
        handleReset();
      } else if (e.key === "f" || e.key === "F") {
        e.preventDefault();
        handleToggleFullscreen();
      }
    };

    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [handleTogglePlay, handleStepForward, handleStepBack, handleReset, handleToggleFullscreen]);

  // Active step narration
  const activeStepItem = effectiveSteps[currentStepIndex] || null;
  const activeCaption = activeStepItem?.caption || altText;

  // Selected Visualizer Component
  const Component = meta?.component;

  return (
    <div
      ref={containerRef}
      className={`rounded-2xl border border-slate-200 bg-white text-slate-900 overflow-hidden shadow-sm flex flex-col min-w-0 max-w-full transition-all ${
        isFullscreen ? "fixed inset-0 z-50 rounded-none" : "w-full my-1"
      }`}
      aria-label={altText}
    >
      {/* 1. HEADER BAR */}
      <div className="bg-slate-50 border-b border-slate-200 px-5 py-3.5 flex flex-col sm:flex-row sm:items-center justify-between gap-3 select-none">
        <div>
          <div className="flex items-center gap-2">
            <span className="px-2 py-0.5 rounded text-[10px] font-black uppercase tracking-wider bg-indigo-50 text-indigo-700 border border-indigo-200">
              Interactive 3D / Runtime Simulation
            </span>
            {!webGLAvailable && (
              <span className="px-2 py-0.5 rounded text-[10px] font-bold uppercase tracking-wider bg-amber-50 text-amber-800 border border-amber-200">
                2D / SVG Fallback Active
              </span>
            )}
          </div>
          <h3 className="text-base font-extrabold text-slate-900 tracking-tight mt-1">
            {displayTitle}
          </h3>
          <p className="text-xs text-slate-600">
            {meta?.description || "Step through memory and control execution visually."}
          </p>
        </div>

        {/* Top Control Buttons */}
        <div className="flex items-center gap-2 shrink-0">
          <button
            onClick={() => setReducedMotion((prev) => !prev)}
            title="Toggle Reduced Motion"
            className={`px-2.5 py-1.5 rounded-lg text-xs font-semibold border transition inline-flex items-center gap-1.5 ${
              reducedMotion
                ? "bg-amber-50 border-amber-300 text-amber-800"
                : "bg-white border-slate-300 text-slate-700 hover:bg-slate-100 hover:text-slate-900"
            }`}
          >
            {reducedMotion ? (
              <>
                <Zap className="w-3.5 h-3.5 text-amber-600" />
                <span>Reduced Motion</span>
              </>
            ) : (
              <>
                <Film className="w-3.5 h-3.5 text-indigo-600" />
                <span>Smooth Animation</span>
              </>
            )}
          </button>
          <button
            onClick={handleToggleFullscreen}
            title="Toggle Fullscreen (F)"
            className="px-2.5 py-1.5 rounded-lg bg-white hover:bg-slate-100 border border-slate-300 text-xs font-semibold text-slate-700 hover:text-slate-900 transition inline-flex items-center gap-1.5"
          >
            {isFullscreen ? (
              <>
                <Minimize2 className="w-3.5 h-3.5" />
                <span>Exit Fullscreen</span>
              </>
            ) : (
              <>
                <Maximize2 className="w-3.5 h-3.5" />
                <span>Fullscreen</span>
              </>
            )}
          </button>
        </div>
      </div>

      {/* 2. MAIN VIEWPORT */}
      <div className="p-4 sm:p-6 bg-white flex-1 relative flex flex-col justify-center min-w-0 max-w-full overflow-x-auto">
        {Component ? (
          <Component
            params={mergedParams}
            activeStep={currentStepIndex}
            reducedMotion={reducedMotion}
            onParamChange={(k, v) => {
              if (k === "activeStep") {
                setCurrentStepIndex(Number(v));
              } else {
                setMergedParams((prev) => ({ ...prev, [k]: v }));
              }
            }}
          />
        ) : (
          <div className="p-8 text-center bg-slate-50 rounded-xl border border-dashed border-slate-300">
            <BarChart3 className="w-8 h-8 text-indigo-600 mx-auto mb-2" />
            <h4 className="text-sm font-bold text-slate-900">Visualizer: {visualizerId}</h4>
            <p className="text-xs text-slate-600 mt-1">{altText}</p>
          </div>
        )}
      </div>

      {/* 3. STEP NARRATION CALLOUT */}
      <div className="bg-slate-50 border-t border-slate-200 px-5 py-3">
        <div className="flex items-start gap-3">
          <span className="w-5 h-5 rounded-full bg-indigo-100 text-indigo-700 flex items-center justify-center text-xs font-bold shrink-0 mt-0.5 border border-indigo-200">
            {currentStepIndex + 1}
          </span>
          <div className="flex-1">
            <span className="text-[10px] uppercase font-bold text-indigo-700 tracking-wider">
              Step {currentStepIndex + 1} of {totalSteps}
            </span>
            <p className="text-xs text-slate-800 mt-0.5 font-medium leading-relaxed">
              {activeCaption}
            </p>
          </div>
        </div>

        {/* Hidden aria-live region for screen readers */}
        <div className="sr-only" aria-live="polite">
          {`Step ${currentStepIndex + 1} of ${totalSteps}: ${activeCaption}`}
        </div>
      </div>

      {/* 4. PLAYBACK CONTROLS BAR */}
      <div className="bg-slate-50 border-t border-slate-200 px-5 py-3 flex flex-wrap items-center justify-between gap-4 select-none">
        {/* Play/Pause & Step Buttons */}
        <div className="flex items-center gap-2">
          <button
            onClick={handleStepBack}
            title="Previous Step (Left Arrow)"
            className="px-2.5 py-2 rounded-lg bg-white hover:bg-slate-100 border border-slate-300 text-slate-700 transition text-xs font-bold inline-flex items-center gap-1"
          >
            <SkipBack className="w-3.5 h-3.5" />
            <span>Step</span>
          </button>
          <button
            onClick={handleTogglePlay}
            title="Play / Pause (Space)"
            className={`px-4 py-2 rounded-lg text-xs font-bold transition flex items-center gap-1.5 shadow-xs ${
              isPlaying
                ? "bg-amber-600 hover:bg-amber-700 text-white"
                : "bg-indigo-600 hover:bg-indigo-700 text-white"
            }`}
          >
            {isPlaying ? <Pause className="w-3.5 h-3.5" /> : <Play className="w-3.5 h-3.5" />}
            <span>{isPlaying ? "Pause" : "Play"}</span>
          </button>
          <button
            onClick={handleStepForward}
            title="Next Step (Right Arrow)"
            className="px-2.5 py-2 rounded-lg bg-white hover:bg-slate-100 border border-slate-300 text-slate-700 transition text-xs font-bold inline-flex items-center gap-1"
          >
            <span>Step</span>
            <SkipForward className="w-3.5 h-3.5" />
          </button>
          <button
            onClick={handleReset}
            title="Reset (R)"
            className="px-2.5 py-2 rounded-lg bg-white hover:bg-slate-100 border border-slate-300 text-slate-700 hover:text-slate-900 transition text-xs font-semibold inline-flex items-center gap-1"
          >
            <RotateCcw className="w-3.5 h-3.5" />
            <span>Reset</span>
          </button>
        </div>

        {/* Step Scrubber Slider */}
        <div className="flex-1 min-w-[140px] max-w-xs flex items-center gap-2">
          <input
            type="range"
            min={0}
            max={totalSteps - 1}
            value={currentStepIndex}
            onChange={(e) => {
              setIsPlaying(false);
              setCurrentStepIndex(Number(e.target.value));
            }}
            className="w-full accent-indigo-600 cursor-pointer"
          />
        </div>

        {/* Speed Selector & Transcript Button */}
        <div className="flex items-center gap-2">
          <div className="flex items-center bg-white p-1 rounded-lg border border-slate-300 text-[10px]">
            {[0.5, 1, 2].map((s) => (
              <button
                key={s}
                onClick={() => setSpeedMultiplier(s)}
                className={`px-2 py-0.5 rounded font-bold transition ${
                  speedMultiplier === s ? "bg-indigo-600 text-white" : "text-slate-600 hover:text-slate-900"
                }`}
              >
                {s}x
              </button>
            ))}
          </div>

          <button
            onClick={() => setShowTranscript((prev) => !prev)}
            className="px-2.5 py-1.5 bg-white hover:bg-slate-100 rounded-lg text-xs font-semibold text-slate-700 border border-slate-300 transition"
          >
            {showTranscript ? "Hide Transcript" : "Transcript"}
          </button>
        </div>
      </div>

      {/* 5. ACCESSIBLE TRANSCRIPT (Expandable) */}
      {showTranscript && (
        <div className="bg-white border-t border-slate-200 p-5 space-y-3">
          <h4 className="text-xs font-bold text-slate-600 uppercase tracking-wider">
            Full Simulation Transcript (All Steps)
          </h4>
          <ol className="list-decimal list-inside space-y-1.5 text-xs text-slate-700">
            {effectiveSteps.length > 0 ? (
              effectiveSteps.map((st, i) => (
                <li
                  key={i}
                  className={`p-1.5 rounded cursor-pointer transition ${
                    i === currentStepIndex
                      ? "bg-indigo-50 text-indigo-800 font-bold border-l-2 border-indigo-600"
                      : "hover:bg-slate-50 hover:text-slate-900"
                  }`}
                  onClick={() => {
                    setIsPlaying(false);
                    setCurrentStepIndex(i);
                  }}
                >
                  {st.caption}
                </li>
              ))
            ) : (
              <li>{altText}</li>
            )}
          </ol>
        </div>
      )}
    </div>
  );
}
