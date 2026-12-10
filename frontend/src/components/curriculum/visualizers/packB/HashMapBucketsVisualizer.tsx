"use client";

import { useState } from "react";
import { AlertTriangle, Zap } from "lucide-react";

interface BucketNode {
  key: string;
  value: string;
  hash: number;
}

interface HashMapBucketsVisualizerProps {
  params?: Record<string, any>;
  activeStep?: number;
  reducedMotion?: boolean;
  onParamChange?: (k: string, v: any) => void;
}

// Simple deterministic hash for visualization
function computeHash(str: string): number {
  let hash = 0;
  for (let i = 0; i < str.length; i++) {
    hash = (hash << 5) - hash + str.charCodeAt(i);
    hash |= 0;
  }
  return Math.abs(hash);
}

export default function HashMapBucketsVisualizer({
  params = {},
  activeStep = 0,
  reducedMotion = false,
  onParamChange,
}: HashMapBucketsVisualizerProps) {
  const [capacity, setCapacity] = useState(params.capacity || 8);
  const treeifyThreshold = params.treeify_threshold || 8;

  // Single Source of Truth: derive active bucket and trace step directly from activeStep prop
  const effectiveStep = Math.min(Math.max(activeStep ?? 0, 0), 3);
  const stepConfigs = [
    { bucket: 2, key: "user_id", log: "Step 1: Hash calculation: hash('user_id') = 18 -> Index: 18 % 8 = Bucket 2." },
    { bucket: 4, key: "role", log: "Step 2: Key 'role' placed in Bucket 4 via hash remainder indexing." },
    { bucket: 6, key: "status", log: "Step 3: Key 'status' placed in Bucket 6 with collision-free O(1) slot allocation." },
    { bucket: 1, key: "points", log: "Step 4: Key 'points' resolved in Bucket 1. Collision resolution via linked chaining." },
  ];
  const cfg = stepConfigs[effectiveStep];

  const [inputKey, setInputKey] = useState("apple");
  const [inputValue, setInputValue] = useState("100");

  // Buckets array: array of arrays of nodes
  const [buckets, setBuckets] = useState<BucketNode[][]>(() => {
    const b: BucketNode[][] = Array.from({ length: 8 }, () => []);
    // Initial entries
    const initialPairs = [
      { k: "user_id", v: "402" },
      { k: "role", v: '"admin"' },
      { k: "status", v: '"active"' },
      { k: "points", v: "95" },
    ];
    for (const p of initialPairs) {
      const h = computeHash(p.k);
      const idx = h % 8;
      b[idx].push({ key: p.k, value: p.v, hash: h });
    }
    return b;
  });

  const [highlightBucket, setHighlightBucket] = useState<number | null>(null);
  const [highlightKey, setHighlightKey] = useState<string | null>(null);
  const [searchStatus, setSearchStatus] = useState<string | null>(null);
  const [logMessage, setLogMessage] = useState(
    "HashMap initialized. Insert key-value pairs or query existing keys to trace bucket index calculation."
  );

  const activeBucket = highlightBucket !== null ? highlightBucket : cfg.bucket;
  const activeKey = highlightKey !== null ? highlightKey : cfg.key;
  const activeLog = logMessage !== "HashMap initialized. Insert key-value pairs or query existing keys to trace bucket index calculation." ? logMessage : cfg.log;

  const totalEntries = buckets.reduce((acc, b) => acc + b.length, 0);
  const loadFactor = (totalEntries / capacity).toFixed(2);

  const handlePut = () => {
    if (!inputKey.trim()) return;
    const h = computeHash(inputKey);
    const idx = h % capacity;

    setBuckets((prev) => {
      const next = prev.map((arr) => [...arr]);
      const existingIdx = next[idx].findIndex((n) => n.key === inputKey);
      if (existingIdx >= 0) {
        next[idx][existingIdx].value = inputValue;
      } else {
        next[idx].push({ key: inputKey, value: inputValue, hash: h });
      }
      return next;
    });

    setHighlightBucket(idx);
    setHighlightKey(inputKey);
    setSearchStatus(`Inserted "${inputKey}": "${inputValue}" at Bucket [${idx}]`);
    setLogMessage(
      `hash("${inputKey}") = ${h} -> index = ${h} % ${capacity} = ${idx}. ${
        buckets[idx].length >= treeifyThreshold - 1
          ? "TREEIFICATION WARNING: Bucket length reached threshold!"
          : "Node appended to collision chain."
      }`
    );
  };

  const handleGet = () => {
    if (!inputKey.trim()) return;
    const h = computeHash(inputKey);
    const idx = h % capacity;
    const bucket = buckets[idx];
    const match = bucket.find((n) => n.key === inputKey);

    setHighlightBucket(idx);
    setHighlightKey(inputKey);

    if (match) {
      setSearchStatus(`FOUND: key="${match.key}", value="${match.value}" (Bucket ${idx})`);
      setLogMessage(`Key found! Direct jump to Bucket [${idx}], traversed ${bucket.indexOf(match) + 1} node(s) with .equals().`);
    } else {
      setSearchStatus(`NOT FOUND: key="${inputKey}" in Bucket [${idx}]`);
      setLogMessage(`Key "${inputKey}" not present in Bucket [${idx}].`);
    }
  };

  const handleForceCollisions = () => {
    const targetIdx = 3;
    const dummyKeys = ["omega", "delta", "sigma", "theta", "alpha", "beta", "gamma", "lambda"];
    setBuckets((prev) => {
      const next = prev.map((arr, i) => (i === targetIdx ? [...arr] : [...arr]));
      for (const k of dummyKeys) {
        if (!next[targetIdx].find((n) => n.key === k)) {
          next[targetIdx].push({ key: k, value: `${Math.floor(Math.random() * 50)}`, hash: 103 + targetIdx });
        }
      }
      return next;
    });
    setHighlightBucket(targetIdx);
    setLogMessage(`Forced 8 collisions into Bucket [${targetIdx}]. Chain exceeds TREEIFY_THRESHOLD (8), triggering Red-Black Tree conversion.`);
  };

  const handleResize = () => {
    const newCap = capacity * 2;
    const newBuckets: BucketNode[][] = Array.from({ length: newCap }, () => []);
    for (const b of buckets) {
      for (const n of b) {
        const newIdx = n.hash % newCap;
        newBuckets[newIdx].push(n);
      }
    }
    setCapacity(newCap);
    setBuckets(newBuckets);
    setHighlightBucket(null);
    setLogMessage(`HashMap rehashed: Capacity doubled from ${capacity} to ${newCap}. Collision chains dispersed.`);
  };

  const handleReset = () => {
    setCapacity(8);
    const b: BucketNode[][] = Array.from({ length: 8 }, () => []);
    const initialPairs = [
      { k: "user_id", v: "402" },
      { k: "role", v: '"admin"' },
      { k: "status", v: '"active"' },
      { k: "points", v: "95" },
    ];
    for (const p of initialPairs) {
      const h = computeHash(p.k);
      const idx = h % 8;
      b[idx].push({ key: p.k, value: p.v, hash: h });
    }
    setBuckets(b);
    setHighlightBucket(null);
    setHighlightKey(null);
    setSearchStatus(null);
    setLogMessage("HashMap reset.");
  };

  return (
    <div className="space-y-4 text-slate-800">
      {/* Top Input & Action Bar */}
      <div className="flex flex-wrap items-center justify-between gap-3 bg-white p-3 rounded-xl border border-slate-200">
        <div className="flex flex-wrap items-center gap-2">
          <input
            type="text"
            value={inputKey}
            onChange={(e) => setInputKey(e.target.value)}
            placeholder="Key"
            className="bg-slate-50 border border-slate-300 rounded-lg px-2.5 py-1 text-xs font-mono text-cyan-700 w-28 focus:outline-none focus:ring-1 focus:ring-cyan-500"
          />
          <input
            type="text"
            value={inputValue}
            onChange={(e) => setInputValue(e.target.value)}
            placeholder="Value"
            className="bg-slate-50 border border-slate-300 rounded-lg px-2.5 py-1 text-xs font-mono text-emerald-700 w-24 focus:outline-none focus:ring-1 focus:ring-emerald-500"
          />
          <button
            onClick={handlePut}
            className="px-3 py-1 bg-cyan-600 hover:bg-cyan-500 text-white text-xs font-semibold rounded-lg shadow transition"
          >
            put(k, v)
          </button>
          <button
            onClick={handleGet}
            className="px-3 py-1 bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-semibold rounded-lg shadow transition"
          >
            get(k)
          </button>
          <button
            onClick={handleForceCollisions}
            className="px-2.5 py-1 bg-amber-600 hover:bg-amber-700 text-white text-xs font-semibold rounded-lg transition inline-flex items-center gap-1"
          >
            <Zap className="w-3.5 h-3.5" />
            <span>Force Collisions</span>
          </button>
          {parseFloat(loadFactor) >= 0.75 && (
            <button
              onClick={handleResize}
              className="px-2.5 py-1 bg-rose-600 hover:bg-rose-700 text-white text-xs font-bold rounded-lg animate-pulse inline-flex items-center gap-1"
            >
              <AlertTriangle className="w-3.5 h-3.5" />
              <span>Rehash (2x)</span>
            </button>
          )}
        </div>

        <button
          onClick={handleReset}
          className="px-2.5 py-1 bg-slate-100 hover:bg-slate-200 text-slate-700 text-xs rounded-lg border border-slate-300"
        >
          Reset
        </button>
      </div>

      {/* Metrics Header */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-2 text-xs font-mono">
        <div className="bg-white border border-slate-200 p-2.5 rounded-lg">
          <span className="text-slate-600 block text-[10px]">Bucket Capacity</span>
          <span className="text-cyan-700 font-bold text-sm">{capacity}</span>
        </div>
        <div className="bg-white border border-slate-200 p-2.5 rounded-lg">
          <span className="text-slate-600 block text-[10px]">Total Key-Values</span>
          <span className="text-emerald-700 font-bold text-sm">{totalEntries}</span>
        </div>
        <div className="bg-white border border-slate-200 p-2.5 rounded-lg">
          <span className="text-slate-600 block text-[10px]">Load Factor</span>
          <span className={`font-bold text-sm ${parseFloat(loadFactor) >= 0.75 ? "text-rose-700" : "text-amber-700"}`}>
            {loadFactor} / 0.75
          </span>
        </div>
        <div className="bg-white border border-slate-200 p-2.5 rounded-lg">
          <span className="text-slate-600 block text-[10px]">Hash Index Formula</span>
          <span className="text-purple-700 font-bold text-xs">hash(k) % {capacity}</span>
        </div>
      </div>

      {/* Buckets Array & Collision Chains */}
      <div className="bg-white border border-slate-200 rounded-xl p-4 space-y-2.5 overflow-x-auto">
        <div className="text-xs font-bold text-slate-700 uppercase tracking-wider mb-2">
          Node&lt;K,V&gt;[] table (Buckets Array)
        </div>

        <div className="space-y-2">
          {buckets.map((bucket, bIdx) => {
            const isTarget = activeBucket === bIdx;
            const isTreeified = bucket.length >= treeifyThreshold;

            return (
              <div
                key={bIdx}
                onClick={() => onParamChange?.("activeStep", bIdx % 4)}
                className={`flex items-center gap-2 p-2 rounded-lg border transition cursor-pointer ${
                  isTarget
                    ? "border-cyan-500 bg-cyan-50"
                    : "border-slate-200 bg-slate-50 hover:border-slate-300"
                }`}
              >
                {/* Bucket Slot */}
                <div className="w-20 min-w-[80px] font-mono text-xs flex items-center justify-between px-2 py-1 bg-white rounded border border-slate-300">
                  <span className="text-cyan-700 font-bold">[{bIdx}]</span>
                  <span className="text-[10px] text-slate-500">{bucket.length}</span>
                </div>

                {/* Arrow pointer */}
                <span className="text-slate-500 text-xs select-none">➔</span>

                {/* Nodes chain */}
                {bucket.length === 0 ? (
                  <span className="text-[11px] font-mono text-slate-600 italic">null</span>
                ) : isTreeified ? (
                  <div className="flex items-center gap-1.5 bg-rose-50 border border-rose-300 px-3 py-1 rounded text-xs font-mono text-rose-800">
                    <span>🌳 TreeNode (Red-Black Tree, count={bucket.length})</span>
                  </div>
                ) : (
                  <div className="flex items-center gap-2 flex-wrap">
                    {bucket.map((node, nIdx) => {
                      const isMatch = highlightKey === node.key;
                      return (
                        <div key={nIdx} className="flex items-center gap-1">
                          <div
                            className={`px-2 py-1 rounded text-xs font-mono border transition ${
                              isMatch
                                ? "border-emerald-500 bg-emerald-50 text-emerald-800 font-bold shadow-md shadow-xs"
                                : "border-slate-300 bg-white text-slate-700"
                            }`}
                          >
                            <span className="text-cyan-700">{node.key}</span>:{" "}
                            <span className="text-emerald-700">{node.value}</span>
                          </div>
                          {nIdx < bucket.length - 1 && (
                            <span className="text-slate-600 font-mono text-xs">➔</span>
                          )}
                        </div>
                      );
                    })}
                    <span className="text-[10px] font-mono text-slate-600">➔ null</span>
                  </div>
                )}
              </div>
            );
          })}
        </div>
      </div>

      {searchStatus && (
        <div className="p-2.5 bg-emerald-50 border border-emerald-300 rounded-lg text-xs font-mono text-emerald-700">
          ✓ {searchStatus}
        </div>
      )}

      {/* Info / Log Footer */}
      <div className="p-2.5 bg-slate-50 border border-slate-200 rounded-lg text-xs font-mono text-slate-600 flex items-center gap-2">
        <span className="text-cyan-700">ℹ</span>
        <span>{activeLog}</span>
      </div>
    </div>
  );
}
