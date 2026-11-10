"use client";

import { useState, useEffect } from "react";

interface LayeredArchitectureVisualizerProps {
  params?: Record<string, any>;
  activeStep?: number;
  reducedMotion?: boolean;
  onParamChange?: (k: string, v: any) => void;
}

export default function LayeredArchitectureVisualizer({
  params = {},
  activeStep = 0,
  reducedMotion = false,
}: LayeredArchitectureVisualizerProps) {
  const [activeTier, setActiveTier] = useState<number>(2);

  const tiers = [
    { name: "1. Presentation / Router", fn: "app.get('/users/:id')", desc: "Receives raw HTTP request and extracts route parameters." },
    { name: "2. Controller & DTO Validation", fn: "UserSchema.parse(req.body)", desc: "Validates payload invariants via Zod before business logic." },
    { name: "3. Domain Service Layer", fn: "userService.calculateEligibility()", desc: "Pure business rules and domain logic decoupled from HTTP/DB." },
    { name: "4. Repository / Data Access", fn: "userRepo.findById(id)", desc: "Manages database connections, ORM queries, and transactions." },
    { name: "5. PostgreSQL Persistence", fn: "SELECT * FROM users WHERE id = $1", desc: "ACID storage engine writing changes to disk & WAL log." },
  ];

  useEffect(() => {
    const stepNormalized = (activeStep || 0) % 5;
    setActiveTier(stepNormalized);
  }, [activeStep]);

  return (
    <div className="space-y-4 text-slate-200 select-none">
      {/* Top Presets */}
      <div className="flex flex-wrap items-center justify-between gap-3 bg-slate-900/90 p-3 rounded-xl border border-slate-800">
        <div className="flex items-center gap-2">
          <span className="text-xs text-indigo-400 font-bold uppercase tracking-wider">
            🏛️ Clean Layered Architecture &amp; Separation of Concerns
          </span>
          <span className="text-[10px] bg-indigo-500/20 text-indigo-300 px-2 py-0.5 rounded-full border border-indigo-500/30">
            Router → Controller → Service → Repository
          </span>
        </div>
      </div>

      {/* 3D Tiered Stack */}
      <div className="bg-slate-950 p-6 rounded-2xl border border-slate-800 min-h-[360px] flex flex-col justify-center items-center gap-3">
        {tiers.map((t, idx) => {
          const isSelected = idx === activeTier;
          return (
            <div
              key={idx}
              onClick={() => setActiveTier(idx)}
              className={`cursor-pointer w-full max-w-2xl p-3.5 rounded-xl border transition-all duration-300 flex items-center justify-between ${
                isSelected
                  ? "bg-indigo-950/90 border-indigo-400 ring-4 ring-indigo-500/30 scale-102 shadow-xl"
                  : "bg-slate-900/70 border-slate-800 hover:border-slate-700"
              }`}
            >
              <div className="flex items-center gap-3">
                <span className={`w-3 h-3 rounded-full ${isSelected ? "bg-cyan-400 animate-ping" : "bg-slate-700"}`} />
                <div>
                  <h4 className="text-xs font-bold text-white">{t.name}</h4>
                  <p className="font-mono text-[10px] text-indigo-300">{t.fn}</p>
                </div>
              </div>
              <span className="text-[10px] text-slate-400 font-mono hidden sm:inline">{t.desc}</span>
            </div>
          );
        })}
      </div>

      {/* Dependency Rule Card */}
      <div className="bg-slate-900/80 p-4 rounded-xl border border-slate-800 text-xs text-slate-300 leading-relaxed">
        <span className="font-bold text-indigo-400 uppercase text-[10px] tracking-wider block mb-1">
          The Dependency Inversion Principle
        </span>
        High-level business logic (Domain Service) never directly imports low-level database queries or HTTP headers. Controllers parse inputs into typed DTOs, Services enforce business invariants, and Repositories safely encapsulate database connections. Secrets (.env) are parsed upon startup via Zod schemas and never leak to client code!
      </div>
    </div>
  );
}
