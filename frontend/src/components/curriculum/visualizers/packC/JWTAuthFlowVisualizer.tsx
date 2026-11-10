"use client";

import { useState, useEffect } from "react";

interface JWTAuthFlowVisualizerProps {
  params?: Record<string, any>;
  activeStep?: number;
  reducedMotion?: boolean;
  onParamChange?: (k: string, v: any) => void;
}

export default function JWTAuthFlowVisualizer({
  params = {},
  activeStep = 0,
  reducedMotion = false,
}: JWTAuthFlowVisualizerProps) {
  const [currentStep, setCurrentStep] = useState<number>(0);
  const [activeSegment, setActiveSegment] = useState<"header" | "payload" | "sig">("payload");

  useEffect(() => {
    const stepNormalized = (activeStep || 0) % 4;
    setCurrentStep(stepNormalized);
  }, [activeStep]);

  return (
    <div className="space-y-4 text-slate-200 select-none">
      {/* Top Presets */}
      <div className="flex flex-wrap items-center justify-between gap-3 bg-slate-900/90 p-3 rounded-xl border border-slate-800">
        <div className="flex items-center gap-2">
          <span className="text-xs text-indigo-400 font-bold uppercase tracking-wider">
            🔐 JWT Token &amp; Stateless Authentication Handshake
          </span>
          <span className="text-[10px] bg-indigo-500/20 text-indigo-300 px-2 py-0.5 rounded-full border border-indigo-500/30">
            RFC 7519 Standard
          </span>
        </div>

        <div className="flex items-center gap-1.5 font-mono text-xs">
          <span className="text-rose-400 font-bold">Header</span>
          <span className="text-slate-500">.</span>
          <span className="text-purple-400 font-bold">Payload</span>
          <span className="text-slate-500">.</span>
          <span className="text-cyan-400 font-bold">Signature</span>
        </div>
      </div>

      {/* Exploded 3D JWT Token Card */}
      <div className="bg-slate-950 p-6 rounded-2xl border border-slate-800 min-h-[350px] flex flex-col justify-center items-center gap-6">
        {/* The 3 Segment Pills */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 w-full max-w-2xl">
          {/* 1. HEADER */}
          <div
            onClick={() => setActiveSegment("header")}
            className={`cursor-pointer p-4 rounded-xl border transition-all ${
              activeSegment === "header"
                ? "bg-rose-950/70 border-rose-500 ring-2 ring-rose-500/30 scale-105"
                : "bg-slate-900 border-slate-800 hover:border-slate-700"
            }`}
          >
            <div className="flex items-center justify-between mb-2">
              <span className="text-xs font-bold text-rose-300">1. Header</span>
              <span className="text-[10px] font-mono text-slate-400">alg: HS256</span>
            </div>
            <pre className="font-mono text-[11px] text-rose-200 bg-slate-950 p-2 rounded">
              &#123; "alg": "HS256", "typ": "JWT" &#125;
            </pre>
          </div>

          {/* 2. PAYLOAD */}
          <div
            onClick={() => setActiveSegment("payload")}
            className={`cursor-pointer p-4 rounded-xl border transition-all ${
              activeSegment === "payload"
                ? "bg-purple-950/70 border-purple-500 ring-2 ring-purple-500/30 scale-105"
                : "bg-slate-900 border-slate-800 hover:border-slate-700"
            }`}
          >
            <div className="flex items-center justify-between mb-2">
              <span className="text-xs font-bold text-purple-300">2. Payload (Claims)</span>
              <span className="text-[10px] font-mono text-emerald-400">Base64Url</span>
            </div>
            <pre className="font-mono text-[11px] text-purple-200 bg-slate-950 p-2 rounded">
              &#123; "sub": "usr_42", "role": "admin", "exp": 1731050000 &#125;
            </pre>
          </div>

          {/* 3. SIGNATURE */}
          <div
            onClick={() => setActiveSegment("sig")}
            className={`cursor-pointer p-4 rounded-xl border transition-all ${
              activeSegment === "sig"
                ? "bg-cyan-950/70 border-cyan-500 ring-2 ring-cyan-500/30 scale-105"
                : "bg-slate-900 border-slate-800 hover:border-slate-700"
            }`}
          >
            <div className="flex items-center justify-between mb-2">
              <span className="text-xs font-bold text-cyan-300">3. Signature</span>
              <span className="text-[10px] font-mono text-amber-400">HMAC-SHA256</span>
            </div>
            <pre className="font-mono text-[10px] text-cyan-200 bg-slate-950 p-2 rounded break-all">
              HMACSHA256(
                header + "." + payload,
                SECRET_KEY
              )
            </pre>
          </div>
        </div>

        {/* 3-Actor Exchange Timeline */}
        <div className="grid grid-cols-3 gap-6 w-full max-w-2xl text-center text-xs">
          <div className="bg-slate-900 p-3 rounded-xl border border-slate-800">
            <span className="text-2xl block mb-1">💻</span>
            <span className="font-bold text-white block">Client Browser</span>
            <span className="text-[10px] text-slate-400">Bearer Token Storage</span>
          </div>

          <div className="bg-slate-900 p-3 rounded-xl border border-slate-800">
            <span className="text-2xl block mb-1">🛡️</span>
            <span className="font-bold text-white block">Auth Gateway</span>
            <span className="text-[10px] text-slate-400">Issues Cryptographic JWT</span>
          </div>

          <div className="bg-slate-900 p-3 rounded-xl border border-slate-800">
            <span className="text-2xl block mb-1">⚡</span>
            <span className="font-bold text-white block">Resource Microservice</span>
            <span className="text-[10px] text-emerald-400">O(1) Local Verification</span>
          </div>
        </div>
      </div>

      {/* Explanatory Takeaway Card */}
      <div className="bg-slate-900/80 p-4 rounded-xl border border-slate-800 text-xs">
        <span className="text-slate-400 font-bold uppercase text-[10px] tracking-wider block mb-1">
          Stateless Security Principle
        </span>
        <p className="text-slate-300 leading-relaxed">
          Because the JWT contains a cryptographic signature verified via the shared secret key, the backend service never needs to query a database session table for each inbound request. If a malicious client tampers with any claim (e.g. changing <code>role: "user"</code> to <code>role: "admin"</code>), the signature mathematically invalidates immediately!
        </p>
      </div>
    </div>
  );
}
