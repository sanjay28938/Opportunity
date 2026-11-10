"use client";

import { useState, useEffect } from "react";

interface MiddlewarePipelineVisualizerProps {
  params?: Record<string, any>;
  activeStep?: number;
  reducedMotion?: boolean;
  onParamChange?: (k: string, v: any) => void;
}

export default function MiddlewarePipelineVisualizer({
  params = {},
  activeStep = 0,
  reducedMotion = false,
}: MiddlewarePipelineVisualizerProps) {
  const [currentStation, setCurrentStation] = useState<number>(0);
  const [authHeader, setAuthHeader] = useState<string>("Bearer eyJhbGciOi...");
  const [requestMethod, setRequestMethod] = useState<"GET" | "POST">("GET");

  const stations = [
    {
      id: 0,
      name: "1. Ingress & CORS",
      fn: "cors({ origin: '*' })",
      desc: "Validates Origin headers, injects Access-Control-Allow-Origin, handles preflight OPTIONS.",
      color: "border-cyan-500",
      tag: "CORS_PASS",
    },
    {
      id: 1,
      name: "2. Body Parser",
      fn: "express.json()",
      desc: "Buffers TCP byte stream, parses Content-Type: application/json into req.body.",
      color: "border-blue-500",
      tag: "BODY_BUFFERED",
    },
    {
      id: 2,
      name: "3. Auth Guard",
      fn: "authenticateJWT(req, res, next)",
      desc: "Extracts Bearer token from req.headers.authorization, verifies signature, assigns req.user.",
      color: "border-indigo-500",
      tag: "USER_AUTHENTICATED",
    },
    {
      id: 3,
      name: "4. Route Controller",
      fn: "userController.getProfile(req, res)",
      desc: "Executes business logic, queries database service, prepares serialized response envelope.",
      color: "border-emerald-500",
      tag: "CONTROLLER_RESOLVED",
    },
    {
      id: 4,
      name: "5. Response Egress",
      fn: "res.status(200).json(data)",
      desc: "Serializes JSON body, flushes HTTP status code 200 OK and Content-Type back across socket.",
      color: "border-purple-500",
      tag: "HTTP_200_OK",
    },
  ];

  // Sync with activeStep
  useEffect(() => {
    const stepNormalized = (activeStep || 0) % 5;
    setCurrentStation(stepNormalized);
  }, [activeStep]);

  return (
    <div className="space-y-4 text-slate-200 select-none">
      {/* Top Controls Bar */}
      <div className="flex flex-wrap items-center justify-between gap-3 bg-slate-900/90 p-3 rounded-xl border border-slate-800">
        <div className="flex items-center gap-2">
          <span className="text-xs text-indigo-400 font-bold uppercase tracking-wider">
            🚦 Express Middleware Pipeline
          </span>
          <span className="text-[10px] bg-indigo-500/20 text-indigo-300 px-2 py-0.5 rounded-full border border-indigo-500/30">
            next() Execution Chain
          </span>
        </div>

        <div className="flex items-center gap-2">
          <span className="text-xs text-slate-400 font-mono">Method:</span>
          <button
            onClick={() => setRequestMethod(requestMethod === "GET" ? "POST" : "GET")}
            className="px-2.5 py-1 rounded bg-slate-800 hover:bg-slate-700 text-xs font-mono font-bold text-cyan-300 border border-slate-700 transition"
          >
            {requestMethod} /api/v1/profile
          </button>
        </div>
      </div>

      {/* 3D Pipeline Visual Track */}
      <div className="bg-slate-950 p-6 rounded-2xl border border-slate-800 min-h-[360px] flex flex-col justify-center relative overflow-hidden">
        {/* Track Line */}
        <div className="absolute left-10 right-10 top-1/2 h-1 bg-slate-800 -translate-y-1/2 z-0" />
        
        {/* Animated Progress Bar */}
        <div
          className="absolute left-10 top-1/2 h-1 bg-gradient-to-r from-cyan-500 via-indigo-500 to-emerald-500 -translate-y-1/2 z-0 transition-all duration-500"
          style={{ width: `${(currentStation / 4) * 82}%` }}
        />

        {/* Stations Row */}
        <div className="grid grid-cols-1 sm:grid-cols-5 gap-3 relative z-10">
          {stations.map((st, idx) => {
            const isCompleted = idx < currentStation;
            const isCurrent = idx === currentStation;
            return (
              <div
                key={st.id}
                onClick={() => setCurrentStation(idx)}
                className={`cursor-pointer p-3.5 rounded-xl border transition-all duration-300 flex flex-col justify-between min-h-[140px] shadow-lg ${
                  isCurrent
                    ? `bg-slate-900 ${st.color} ring-4 ring-indigo-500/30 scale-105 shadow-indigo-500/20`
                    : isCompleted
                    ? "bg-slate-900/90 border-emerald-500/60 text-slate-300"
                    : "bg-slate-900/50 border-slate-800 text-slate-500 hover:border-slate-700"
                }`}
              >
                <div>
                  <div className="flex items-center justify-between mb-1.5">
                    <span className="text-[10px] font-mono font-bold text-slate-400">
                      #{idx + 1}
                    </span>
                    <span
                      className={`w-2 h-2 rounded-full ${
                        isCurrent
                          ? "bg-cyan-400 animate-ping"
                          : isCompleted
                          ? "bg-emerald-400"
                          : "bg-slate-700"
                      }`}
                    />
                  </div>
                  <h4 className="text-xs font-bold text-white leading-tight mb-1">{st.name}</h4>
                  <p className="font-mono text-[10px] text-indigo-300 truncate">{st.fn}</p>
                </div>

                <div className="mt-2 pt-2 border-t border-slate-800/80 flex items-center justify-between text-[10px]">
                  <span className="font-mono text-slate-400">{st.tag}</span>
                  {isCurrent && (
                    <span className="bg-indigo-600 text-white font-bold px-1.5 py-0.5 rounded text-[9px]">
                      next()
                    </span>
                  )}
                  {isCompleted && <span className="text-emerald-400 font-bold">✓ PASS</span>}
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* Station Inspector & Request Object Lifecycle */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4 bg-slate-900/80 p-4 rounded-xl border border-slate-800 text-xs">
        <div className="space-y-1.5">
          <span className="text-slate-400 font-bold uppercase text-[10px] tracking-wider block">
            Active Station Details: {stations[currentStation].name}
          </span>
          <p className="text-slate-300 text-xs leading-relaxed">{stations[currentStation].desc}</p>
          <div className="bg-slate-950 p-2.5 rounded-lg border border-slate-800 font-mono text-[11px] text-cyan-300">
            <code>app.use((req, res, next) =&gt; &#123; /* {stations[currentStation].fn} */ next(); &#125;)</code>
          </div>
        </div>

        <div className="space-y-1.5">
          <span className="text-slate-400 font-bold uppercase text-[10px] tracking-wider block">
            Accumulated req State at Station #{currentStation + 1}
          </span>
          <div className="bg-slate-950 p-2.5 rounded-lg border border-slate-800 font-mono text-[11px] space-y-1 text-slate-300">
            <div className="flex justify-between">
              <span className="text-slate-500">req.method:</span>
              <span className="text-cyan-400 font-bold">{requestMethod}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-slate-500">req.headers.authorization:</span>
              <span className="text-indigo-300 font-bold">
                {currentStation >= 2 ? '"Bearer ..."' : 'undefined'}
              </span>
            </div>
            <div className="flex justify-between">
              <span className="text-slate-500">req.user:</span>
              <span className="text-emerald-300 font-bold">
                {currentStation >= 2 ? '{ id: 42, role: "admin" }' : 'undefined'}
              </span>
            </div>
            <div className="flex justify-between">
              <span className="text-slate-500">res.statusCode:</span>
              <span className="text-amber-300 font-bold">
                {currentStation === 4 ? '200 OK' : 'Pending'}
              </span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
