"use client";

import { useState, useEffect } from "react";

type ThreadState = "NEW" | "RUNNABLE" | "BLOCKED" | "TIMED_WAITING" | "TERMINATED";

interface TimelineSnapshot {
  tick: number;
  thread1: { state: ThreadState; line: string };
  thread2: { state: ThreadState; line: string };
  lockOwner: "Thread-1" | "Thread-2" | "None";
  sharedCounter: number;
  event: string;
}

interface ThreadTimelineVisualizerProps {
  params?: Record<string, any>;
  activeStep?: number;
  reducedMotion?: boolean;
  onParamChange?: (k: string, v: any) => void;
}

export default function ThreadTimelineVisualizer({
  params = {},
  activeStep = 0,
  reducedMotion = false,
}: ThreadTimelineVisualizerProps) {
  const [isSynchronized, setIsSynchronized] = useState(params.synchronized !== false);
  const [currentTick, setCurrentTick] = useState(0);
  const [isPlaying, setIsPlaying] = useState(false);

  // Synchronized timeline sequence
  const synchronizedSnapshots: TimelineSnapshot[] = [
    {
      tick: 0,
      thread1: { state: "RUNNABLE", line: "thread1.start()" },
      thread2: { state: "RUNNABLE", line: "thread2.start()" },
      lockOwner: "None",
      sharedCounter: 0,
      event: "Both threads spawned and scheduled into RUNNABLE pool.",
    },
    {
      tick: 1,
      thread1: { state: "RUNNABLE", line: "acquire lock(mutex)" },
      thread2: { state: "RUNNABLE", line: "sleep(50ms)" },
      lockOwner: "Thread-1",
      sharedCounter: 0,
      event: "Thread-1 acquires lock(mutex). Thread-2 enters TIMED_WAITING sleep.",
    },
    {
      tick: 2,
      thread1: { state: "RUNNABLE", line: "critical section: count = 0 + 10" },
      thread2: { state: "BLOCKED", line: "try acquire lock(mutex)" },
      lockOwner: "Thread-1",
      sharedCounter: 10,
      event: "Thread-1 updates counter in critical section. Thread-2 wakes up, tries to acquire held lock -> BLOCKED!",
    },
    {
      tick: 3,
      thread1: { state: "RUNNABLE", line: "release lock(mutex)" },
      thread2: { state: "BLOCKED", line: "waiting for monitor lock" },
      lockOwner: "None",
      sharedCounter: 10,
      event: "Thread-1 finishes critical section and releases mutex lock.",
    },
    {
      tick: 4,
      thread1: { state: "TERMINATED", line: "thread finished" },
      thread2: { state: "RUNNABLE", line: "acquired lock(mutex)" },
      lockOwner: "Thread-2",
      sharedCounter: 10,
      event: "Thread-2 is unblocked, transitions to RUNNABLE and acquires lock(mutex).",
    },
    {
      tick: 5,
      thread1: { state: "TERMINATED", line: "done" },
      thread2: { state: "RUNNABLE", line: "critical section: count = 10 + 10" },
      lockOwner: "Thread-2",
      sharedCounter: 20,
      event: "Thread-2 safely updates sharedCounter to 20.",
    },
    {
      tick: 6,
      thread1: { state: "TERMINATED", line: "done" },
      thread2: { state: "TERMINATED", line: "release lock & terminate" },
      lockOwner: "None",
      sharedCounter: 20,
      event: "SUCCESS: Synchronized execution prevents race conditions. Final Counter: 20.",
    },
  ];

  // Race condition timeline sequence
  const raceSnapshots: TimelineSnapshot[] = [
    {
      tick: 0,
      thread1: { state: "RUNNABLE", line: "thread1.start()" },
      thread2: { state: "RUNNABLE", line: "thread2.start()" },
      lockOwner: "None",
      sharedCounter: 0,
      event: "Threads running WITHOUT synchronization locks.",
    },
    {
      tick: 1,
      thread1: { state: "RUNNABLE", line: "read sharedCounter (0)" },
      thread2: { state: "RUNNABLE", line: "read sharedCounter (0)" },
      lockOwner: "None",
      sharedCounter: 0,
      event: "RACE: Both Thread-1 and Thread-2 read counter = 0 concurrently into local CPU registers!",
    },
    {
      tick: 2,
      thread1: { state: "RUNNABLE", line: "local1 = 0 + 10" },
      thread2: { state: "RUNNABLE", line: "local2 = 0 + 10" },
      lockOwner: "None",
      sharedCounter: 0,
      event: "Both compute 0 + 10 = 10 independently.",
    },
    {
      tick: 3,
      thread1: { state: "RUNNABLE", line: "write sharedCounter = 10" },
      thread2: { state: "RUNNABLE", line: "interrupted prior to write" },
      lockOwner: "None",
      sharedCounter: 10,
      event: "Thread-1 writes 10 back to shared memory.",
    },
    {
      tick: 4,
      thread1: { state: "TERMINATED", line: "done" },
      thread2: { state: "RUNNABLE", line: "write sharedCounter = 10 (overwriting!)" },
      lockOwner: "None",
      sharedCounter: 10,
      event: "Thread-2 writes its stale local copy (10) back to memory, overwriting Thread-1's addition!",
    },
    {
      tick: 5,
      thread1: { state: "TERMINATED", line: "done" },
      thread2: { state: "TERMINATED", line: "done" },
      lockOwner: "None",
      sharedCounter: 10,
      event: "RACE HAZARD: Expected 20, but actual counter is 10! Lost update bug occurred.",
    },
  ];

  const snapshots = isSynchronized ? synchronizedSnapshots : raceSnapshots;
  const current = snapshots[Math.min(currentTick, snapshots.length - 1)];

  useEffect(() => {
    if (!isPlaying) return;
    const timer = setInterval(() => {
      setCurrentTick((t) => {
        if (t >= snapshots.length - 1) {
          setIsPlaying(false);
          return t;
        }
        return t + 1;
      });
    }, 1200);
    return () => clearInterval(timer);
  }, [isPlaying, snapshots.length]);

  const getStateBadge = (state: ThreadState) => {
    switch (state) {
      case "RUNNABLE":
        return "bg-emerald-950 text-emerald-300 border-emerald-700";
      case "BLOCKED":
        return "bg-rose-950 text-rose-300 border-rose-700 font-bold animate-pulse";
      case "TIMED_WAITING":
        return "bg-amber-950 text-amber-300 border-amber-700";
      case "TERMINATED":
        return "bg-slate-900 text-slate-500 border-slate-800";
      default:
        return "bg-slate-800 text-slate-400 border-slate-700";
    }
  };

  return (
    <div className="space-y-4 text-slate-200">
      {/* Top action controls */}
      <div className="flex flex-wrap items-center justify-between gap-3 bg-slate-900/80 p-3 rounded-xl border border-slate-800">
        <div className="flex items-center gap-2">
          <span className="text-xs text-slate-400 font-semibold uppercase tracking-wider">Mode:</span>
          <button
            onClick={() => {
              setIsSynchronized(true);
              setCurrentTick(0);
              setIsPlaying(false);
            }}
            className={`px-3 py-1 text-xs rounded-lg font-mono transition ${
              isSynchronized
                ? "bg-emerald-600 text-white font-bold shadow"
                : "bg-slate-800 text-slate-400 hover:text-white"
            }`}
          >
            🔒 Synchronized (Mutex Lock)
          </button>
          <button
            onClick={() => {
              setIsSynchronized(false);
              setCurrentTick(0);
              setIsPlaying(false);
            }}
            className={`px-3 py-1 text-xs rounded-lg font-mono transition ${
              !isSynchronized
                ? "bg-rose-600 text-white font-bold shadow"
                : "bg-slate-800 text-slate-400 hover:text-white"
            }`}
          >
            ⚡ Unsynchronized (Race Hazard)
          </button>
        </div>

        {/* Playback Controls */}
        <div className="flex items-center gap-2">
          <button
            onClick={() => setIsPlaying(!isPlaying)}
            className="px-3 py-1 bg-cyan-600 hover:bg-cyan-500 text-white text-xs font-semibold rounded-lg shadow transition"
          >
            {isPlaying ? "Pause ⏸" : "Play ▶"}
          </button>
          <button
            disabled={currentTick === 0}
            onClick={() => setCurrentTick((t) => Math.max(0, t - 1))}
            className="px-2.5 py-1 bg-slate-800 hover:bg-slate-700 disabled:opacity-40 text-xs rounded border border-slate-700"
          >
            ◀
          </button>
          <span className="text-xs font-mono text-cyan-400">
            Tick {current.tick} / {snapshots.length - 1}
          </span>
          <button
            disabled={currentTick >= snapshots.length - 1}
            onClick={() => setCurrentTick((t) => Math.min(snapshots.length - 1, t + 1))}
            className="px-2.5 py-1 bg-slate-800 hover:bg-slate-700 disabled:opacity-40 text-xs rounded border border-slate-700"
          >
            ▶
          </button>
          <button
            onClick={() => {
              setCurrentTick(0);
              setIsPlaying(false);
            }}
            className="px-2 py-1 bg-slate-800 hover:bg-slate-700 text-slate-400 text-xs rounded border border-slate-700"
          >
            Reset
          </button>
        </div>
      </div>

      {/* Shared Resource Status Bar */}
      <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
        <div className="bg-slate-900 border border-slate-800 p-3 rounded-xl flex items-center justify-between">
          <div>
            <span className="text-[10px] text-slate-400 block uppercase tracking-wider font-semibold">Shared Resource</span>
            <span className="text-cyan-300 font-mono text-xs">volatile int counter</span>
          </div>
          <span className="text-xl font-bold font-mono text-emerald-400">{current.sharedCounter}</span>
        </div>

        <div className="bg-slate-900 border border-slate-800 p-3 rounded-xl flex items-center justify-between">
          <div>
            <span className="text-[10px] text-slate-400 block uppercase tracking-wider font-semibold">Monitor Lock Owner</span>
            <span className="text-amber-400 font-mono text-xs font-bold">{current.lockOwner}</span>
          </div>
          <span className="text-xl">{current.lockOwner !== "None" ? "🔒" : "🔓"}</span>
        </div>

        <div className="col-span-2 sm:col-span-1 bg-slate-900 border border-slate-800 p-3 rounded-xl flex items-center justify-between">
          <div>
            <span className="text-[10px] text-slate-400 block uppercase tracking-wider font-semibold">Expected Final</span>
            <span className="text-purple-300 font-mono text-xs">10 + 10 = 20</span>
          </div>
          <span className={`text-xs font-bold px-2 py-0.5 rounded border ${
            current.tick === snapshots.length - 1
              ? current.sharedCounter === 20
                ? "bg-emerald-950 text-emerald-300 border-emerald-700"
                : "bg-rose-950 text-rose-300 border-rose-700"
              : "bg-slate-800 text-slate-400 border-slate-700"
          }`}>
            {current.tick === snapshots.length - 1
              ? current.sharedCounter === 20 ? "CORRECT" : "CORRUPTED"
              : "RUNNING"}
          </span>
        </div>
      </div>

      {/* Concurrent Threads Timeline Tracks */}
      <div className="space-y-3 bg-slate-900 border border-slate-800 rounded-xl p-4">
        {/* Track 1: Thread-1 */}
        <div className="space-y-1.5 bg-slate-950/70 p-3 rounded-lg border border-slate-800">
          <div className="flex items-center justify-between text-xs">
            <div className="flex items-center gap-2">
              <span className="font-bold text-cyan-400 font-mono">Thread-1</span>
              <span className={`px-2 py-0.2 rounded text-[10px] font-mono border ${getStateBadge(current.thread1.state)}`}>
                {current.thread1.state}
              </span>
            </div>
            <span className="text-slate-400 font-mono text-[11px]">{current.thread1.line}</span>
          </div>
          {/* Timeline bar with current tick needle */}
          <div className="relative h-3 bg-slate-800 rounded-full overflow-hidden flex">
            {snapshots.map((s, idx) => (
              <div
                key={idx}
                className={`flex-1 border-r border-slate-900 ${
                  idx <= currentTick
                    ? s.thread1.state === "RUNNABLE"
                      ? "bg-emerald-500"
                      : s.thread1.state === "BLOCKED"
                      ? "bg-rose-500"
                      : "bg-amber-500"
                    : "bg-slate-800"
                }`}
              />
            ))}
          </div>
        </div>

        {/* Track 2: Thread-2 */}
        <div className="space-y-1.5 bg-slate-950/70 p-3 rounded-lg border border-slate-800">
          <div className="flex items-center justify-between text-xs">
            <div className="flex items-center gap-2">
              <span className="font-bold text-indigo-400 font-mono">Thread-2</span>
              <span className={`px-2 py-0.2 rounded text-[10px] font-mono border ${getStateBadge(current.thread2.state)}`}>
                {current.thread2.state}
              </span>
            </div>
            <span className="text-slate-400 font-mono text-[11px]">{current.thread2.line}</span>
          </div>
          {/* Timeline bar with current tick needle */}
          <div className="relative h-3 bg-slate-800 rounded-full overflow-hidden flex">
            {snapshots.map((s, idx) => (
              <div
                key={idx}
                className={`flex-1 border-r border-slate-900 ${
                  idx <= currentTick
                    ? s.thread2.state === "RUNNABLE"
                      ? "bg-indigo-500"
                      : s.thread2.state === "BLOCKED"
                      ? "bg-rose-500"
                      : "bg-amber-500"
                    : "bg-slate-800"
                }`}
              />
            ))}
          </div>
        </div>
      </div>

      {/* Real-time event ticker */}
      <div className="p-3 bg-slate-950 border border-slate-800 rounded-xl space-y-1">
        <div className="flex items-center gap-2 text-xs font-semibold text-cyan-300">
          <span>⚡ Execution Event [Tick {current.tick}]:</span>
        </div>
        <p className="text-xs text-slate-300 leading-relaxed font-mono">{current.event}</p>
      </div>
    </div>
  );
}
