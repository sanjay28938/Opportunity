"use client";

import { useState, useRef, useEffect } from "react";
import { Model3DType, ArchitectureLayer } from "@/lib/syllabusConcepts";

interface Concept3DViewerProps {
  modelType: Model3DType;
  modelLabel: string;
  layers: ArchitectureLayer[];
  selectedLayerIndex: number;
  onSelectLayer: (index: number) => void;
}

export default function Concept3DViewer({
  modelType,
  modelLabel,
  layers,
  selectedLayerIndex,
  onSelectLayer,
}: Concept3DViewerProps) {
  // 3D Orbit state
  const [rotX, setRotX] = useState<number>(20);
  const [rotY, setRotY] = useState<number>(-25);
  const [zoom, setZoom] = useState<number>(1);
  const [isDragging, setIsDragging] = useState<boolean>(false);
  const [autoRotate, setAutoRotate] = useState<boolean>(true);
  const [exploded, setExploded] = useState<boolean>(false);
  const [dragStart, setDragStart] = useState<{ x: number; y: number }>({ x: 0, y: 0 });

  const containerRef = useRef<HTMLDivElement>(null);

  // Auto-rotation loop
  useEffect(() => {
    if (!autoRotate || isDragging) return;
    const interval = setInterval(() => {
      setRotY((prev) => (prev + 0.4) % 360);
    }, 30);
    return () => clearInterval(interval);
  }, [autoRotate, isDragging]);

  // Mouse drag handlers
  const handleMouseDown = (e: React.MouseEvent) => {
    setIsDragging(true);
    setDragStart({ x: e.clientX, y: e.clientY });
  };

  const handleMouseMove = (e: React.MouseEvent) => {
    if (!isDragging) return;
    const dx = e.clientX - dragStart.x;
    const dy = e.clientY - dragStart.y;
    setRotY((prev) => prev + dx * 0.6);
    setRotX((prev) => Math.max(-65, Math.min(65, prev - dy * 0.6)));
    setDragStart({ x: e.clientX, y: e.clientY });
  };

  const handleMouseUp = () => {
    setIsDragging(false);
  };

  // Touch drag handlers
  const handleTouchStart = (e: React.TouchEvent) => {
    if (e.touches.length === 1) {
      setIsDragging(true);
      setDragStart({ x: e.touches[0].clientX, y: e.touches[0].clientY });
    }
  };

  const handleTouchMove = (e: React.TouchEvent) => {
    if (!isDragging || e.touches.length !== 1) return;
    const dx = e.touches[0].clientX - dragStart.x;
    const dy = e.touches[0].clientY - dragStart.y;
    setRotY((prev) => prev + dx * 0.6);
    setRotX((prev) => Math.max(-65, Math.min(65, prev - dy * 0.6)));
    setDragStart({ x: e.touches[0].clientX, y: e.touches[0].clientY });
  };

  const handleTouchEnd = () => {
    setIsDragging(false);
  };

  const resetView = () => {
    setRotX(20);
    setRotY(-25);
    setZoom(1);
    setExploded(false);
  };

  return (
    <div className="relative w-full h-[430px] sm:h-[490px] bg-slate-950 rounded-3xl overflow-hidden border border-slate-800 shadow-2xl flex flex-col select-none">
      {/* 3D Top Controls & Legend */}
      <div className="absolute top-4 left-4 right-4 z-20 flex items-center justify-between pointer-events-none">
        <div className="flex items-center gap-2 pointer-events-auto bg-slate-900/85 backdrop-blur-md px-3.5 py-1.5 rounded-xl border border-slate-700/60 shadow-lg text-xs">
          <span className="w-2.5 h-2.5 rounded-full bg-indigo-500 animate-pulse" />
          <span className="font-mono font-bold text-slate-100">{modelLabel}</span>
        </div>

        {/* Action Pills */}
        <div className="flex items-center gap-2 pointer-events-auto">
          <button
            onClick={() => setExploded((prev) => !prev)}
            className={`px-3 py-1.5 rounded-xl text-xs font-bold transition border shadow-md flex items-center gap-1.5 ${
              exploded
                ? "bg-indigo-600 text-white border-indigo-400"
                : "bg-slate-900/80 backdrop-blur-md text-slate-300 border-slate-700/60 hover:bg-slate-800"
            }`}
          >
            <span>💥</span>
            <span>{exploded ? "Collapse" : "Explode 3D"}</span>
          </button>

          <button
            onClick={() => setAutoRotate((prev) => !prev)}
            className={`px-3 py-1.5 rounded-xl text-xs font-bold transition border shadow-md flex items-center gap-1.5 ${
              autoRotate
                ? "bg-emerald-600 text-white border-emerald-400"
                : "bg-slate-900/80 backdrop-blur-md text-slate-300 border-slate-700/60 hover:bg-slate-800"
            }`}
          >
            <span>🔄</span>
            <span>{autoRotate ? "Pause" : "Orbit"}</span>
          </button>
        </div>
      </div>

      {/* Orbit Canvas Area */}
      <div
        ref={containerRef}
        onMouseDown={handleMouseDown}
        onMouseMove={handleMouseMove}
        onMouseUp={handleMouseUp}
        onMouseLeave={handleMouseUp}
        onTouchStart={handleTouchStart}
        onTouchMove={handleTouchMove}
        onTouchEnd={handleTouchEnd}
        className="w-full flex-1 flex items-center justify-center cursor-grab active:cursor-grabbing relative overflow-hidden"
        style={{ perspective: "1100px" }}
      >
        {/* Subtle 3D Grid Floor */}
        <div
          className="absolute w-[620px] h-[620px] rounded-full pointer-events-none opacity-25"
          style={{
            background: "radial-gradient(circle, rgba(99,102,241,0.35) 0%, rgba(15,23,42,0) 70%)",
            transform: `rotateX(75deg) translateZ(-160px) scale(${zoom})`,
          }}
        />

        {/* 3D Scene Root */}
        <div
          className="relative transition-transform duration-75"
          style={{
            transformStyle: "preserve-3d",
            transform: `scale(${zoom}) rotateX(${rotX}deg) rotateY(${rotY}deg)`,
          }}
        >
          {/* =========================================================================
              MODEL 1: CSS 3D CONCENTRIC BOX MODEL (MARGIN -> BORDER -> PADDING -> CONTENT)
              ========================================================================= */}
          {modelType === "box_model_css" && (
            <div className="relative w-64 h-64 flex items-center justify-center" style={{ transformStyle: "preserve-3d" }}>
              {/* Outer Margin Box */}
              <div
                onClick={() => onSelectLayer(0)}
                className={`absolute w-64 h-64 rounded-3xl border-2 border-dashed transition-all duration-300 cursor-pointer flex flex-col justify-between p-2.5 ${
                  selectedLayerIndex === 0
                    ? "bg-amber-500/20 border-amber-400 shadow-[0_0_30px_rgba(245,158,11,0.5)]"
                    : "bg-amber-950/20 border-amber-600/40 hover:border-amber-400"
                }`}
                style={{
                  transformStyle: "preserve-3d",
                  transform: `translateZ(${exploded ? "90px" : "30px"})`,
                }}
              >
                <div className="flex justify-between items-center text-[10px] font-mono font-bold text-amber-300">
                  <span>MARGIN BOX</span>
                  <span>margin: 16px</span>
                </div>
                <div className="flex justify-between items-center text-[9px] font-mono text-amber-400/80">
                  <span>Outer Space</span>
                  <span>Collapsible</span>
                </div>
              </div>

              {/* Border Box */}
              <div
                onClick={() => onSelectLayer(1)}
                className={`absolute w-52 h-52 rounded-2xl border-2 transition-all duration-300 cursor-pointer flex flex-col justify-between p-2.5 ${
                  selectedLayerIndex === 1
                    ? "bg-purple-600/30 border-purple-300 shadow-[0_0_25px_rgba(168,85,247,0.6)]"
                    : "bg-purple-950/30 border-purple-500/50 hover:border-purple-300"
                }`}
                style={{
                  transformStyle: "preserve-3d",
                  transform: `translateZ(${exploded ? "40px" : "15px"})`,
                }}
              >
                <div className="flex justify-between items-center text-[10px] font-mono font-bold text-purple-300">
                  <span>BORDER BOX</span>
                  <span>border: 2px solid</span>
                </div>
                <div className="flex justify-between items-center text-[9px] font-mono text-purple-400/80">
                  <span>Stroke Boundary</span>
                  <span>radius: 16px</span>
                </div>
              </div>

              {/* Padding Box */}
              <div
                onClick={() => onSelectLayer(2)}
                className={`absolute w-40 h-40 rounded-xl border transition-all duration-300 cursor-pointer flex flex-col justify-between p-2 ${
                  selectedLayerIndex === 2
                    ? "bg-teal-600/35 border-teal-300 shadow-[0_0_25px_rgba(20,184,166,0.6)]"
                    : "bg-teal-950/30 border-teal-500/50 hover:border-teal-300"
                }`}
                style={{
                  transformStyle: "preserve-3d",
                  transform: `translateZ(${exploded ? "-20px" : "-5px"})`,
                }}
              >
                <div className="flex justify-between items-center text-[9px] font-mono font-bold text-teal-300">
                  <span>PADDING</span>
                  <span>24px</span>
                </div>
                <div className="text-[8px] font-mono text-teal-400/80 text-center">
                  Inner Clearance
                </div>
              </div>

              {/* Content Core */}
              <div
                onClick={() => onSelectLayer(3)}
                className={`absolute w-28 h-28 rounded-lg border transition-all duration-300 cursor-pointer flex flex-col items-center justify-center p-2 text-center ${
                  selectedLayerIndex === 3
                    ? "bg-sky-600/80 border-sky-300 shadow-[0_0_30px_rgba(14,165,233,0.7)]"
                    : "bg-sky-950/70 border-sky-500/60 hover:border-sky-300"
                }`}
                style={{
                  transformStyle: "preserve-3d",
                  transform: `translateZ(${exploded ? "-70px" : "-20px"})`,
                }}
              >
                <span className="text-xl mb-1">📦</span>
                <span className="text-[10px] font-bold text-white leading-tight">CONTENT</span>
                <span className="text-[8px] font-mono text-sky-200 mt-0.5">380px × auto</span>
              </div>
            </div>
          )}

          {/* =========================================================================
              MODEL 2: GIT 3D BRANCH TREE (MAIN, FEATURE, COMMITS, PR MERGE)
              ========================================================================= */}
          {modelType === "git_branches" && (
            <div className="relative w-80 h-64" style={{ transformStyle: "preserve-3d" }}>
              {/* Main Trunk Line (Back) */}
              <div
                className="absolute left-8 top-12 bottom-12 w-1.5 bg-indigo-500/60 rounded-full"
                style={{ transform: "translateZ(10px)" }}
              />

              {/* Main Commits */}
              {[
                { hash: "c1", label: "Initial", y: 16, lIdx: 0 },
                { hash: "c2", label: "v1.0", y: 80, lIdx: 0 },
                { hash: "c3", label: "Hotfix", y: 144, lIdx: 0 },
                { hash: "m1", label: "Merge PR", y: 208, lIdx: 3 },
              ].map((c) => (
                <div
                  key={c.hash}
                  onClick={() => onSelectLayer(c.lIdx)}
                  className={`absolute left-5 w-8 h-8 rounded-full border-2 flex items-center justify-center cursor-pointer transition text-[9px] font-mono font-bold ${
                    selectedLayerIndex === c.lIdx
                      ? "bg-indigo-600 border-indigo-300 text-white shadow-[0_0_20px_#818cf8]"
                      : "bg-slate-900 border-indigo-500 text-indigo-300 hover:border-indigo-300"
                  }`}
                  style={{
                    top: `${c.y}px`,
                    transform: `translateZ(${exploded ? "40px" : "20px"})`,
                  }}
                >
                  {c.hash}
                </div>
              ))}

              {/* Feature Branch Curved Divergence */}
              <div
                className="absolute left-9 top-24 w-40 h-28 border-l-2 border-t-2 border-purple-500/70 rounded-tl-3xl pointer-events-none"
                style={{
                  transform: `translateZ(${exploded ? "70px" : "35px"})`,
                }}
              />

              {/* Feature Branch Commits */}
              {[
                { hash: "f1", label: "feat: auth", x: 140, y: 50, lIdx: 1 },
                { hash: "f2", label: "feat: tabs", x: 220, y: 75, lIdx: 2 },
              ].map((f) => (
                <div
                  key={f.hash}
                  onClick={() => onSelectLayer(f.lIdx)}
                  className={`absolute w-9 h-9 rounded-full border-2 flex flex-col items-center justify-center cursor-pointer transition text-[9px] font-mono font-bold ${
                    selectedLayerIndex === f.lIdx
                      ? "bg-purple-600 border-purple-300 text-white shadow-[0_0_20px_#c084fc]"
                      : "bg-slate-900 border-purple-500 text-purple-300 hover:border-purple-300"
                  }`}
                  style={{
                    left: `${f.x}px`,
                    top: `${f.y}px`,
                    transform: `translateZ(${exploded ? "80px" : "40px"})`,
                  }}
                >
                  <span>{f.hash}</span>
                </div>
              ))}

              {/* Merge Convergence Line back to Main */}
              <div
                className="absolute left-10 top-36 w-52 h-20 border-r-2 border-b-2 border-emerald-500/70 rounded-br-3xl pointer-events-none"
                style={{
                  transform: `translateZ(${exploded ? "50px" : "25px"})`,
                }}
              />

              {/* Glowing HEAD Pointer */}
              <div
                className="absolute left-3 top-0 px-2 py-0.5 rounded bg-amber-500/30 text-amber-300 border border-amber-400 text-[9px] font-mono font-bold animate-bounce shadow-md"
                style={{ transform: "translateZ(50px)" }}
              >
                HEAD -&gt; main
              </div>
            </div>
          )}

          {/* =========================================================================
              MODEL 3: REACT VIRTUAL DOM DUAL-PLANE DIFFING
              ========================================================================= */}
          {modelType === "react_vdom" && (
            <div className="relative w-80 h-64" style={{ transformStyle: "preserve-3d" }}>
              {/* Top Plane: Virtual DOM Tree */}
              <div
                onClick={() => onSelectLayer(1)}
                className={`absolute inset-x-0 top-0 h-24 rounded-2xl border transition-all p-3 cursor-pointer ${
                  selectedLayerIndex === 1
                    ? "bg-purple-900/40 border-purple-300 shadow-[0_0_30px_rgba(168,85,247,0.5)]"
                    : "bg-slate-900/80 border-purple-500/40 hover:border-purple-400"
                }`}
                style={{
                  transformStyle: "preserve-3d",
                  transform: `translateZ(${exploded ? "80px" : "40px"}) translateY(-20px)`,
                }}
              >
                <div className="flex justify-between items-center mb-2">
                  <span className="text-[10px] font-bold text-purple-300 uppercase">Virtual DOM (Fiber Tree)</span>
                  <span className="text-[9px] font-mono bg-purple-500/20 text-purple-200 px-1.5 py-0.5 rounded">In-Memory JSX</span>
                </div>
                <div className="flex justify-around items-center pt-1">
                  <div className="px-2 py-1 rounded bg-purple-600/60 border border-purple-400 text-[10px] text-white font-mono">&lt;App /&gt;</div>
                  <span className="text-purple-400">&rarr;</span>
                  <div className="px-2 py-1 rounded bg-amber-500/50 border border-amber-300 text-[10px] text-amber-100 font-mono animate-pulse">&lt;Row dirty /&gt;</div>
                  <span className="text-purple-400">&rarr;</span>
                  <div className="px-2 py-1 rounded bg-purple-600/60 border border-purple-400 text-[10px] text-white font-mono">&lt;Button /&gt;</div>
                </div>
              </div>

              {/* Diffing / Laser Beam in Between */}
              <div
                onClick={() => onSelectLayer(2)}
                className="absolute inset-x-8 top-28 h-8 flex items-center justify-between cursor-pointer"
                style={{
                  transformStyle: "preserve-3d",
                  transform: "translateZ(10px)",
                }}
              >
                <div className="flex-1 h-0.5 bg-gradient-to-r from-purple-500 via-amber-400 to-emerald-400 shadow-[0_0_12px_#fbbf24]" />
                <span className="mx-2 text-[9px] font-mono font-bold text-amber-300 bg-slate-900 px-2 py-0.5 rounded-full border border-amber-400/50">
                  ⚡ O(N) Diffing Engine
                </span>
                <div className="flex-1 h-0.5 bg-gradient-to-r from-emerald-400 via-amber-400 to-purple-500 shadow-[0_0_12px_#fbbf24]" />
              </div>

              {/* Bottom Plane: Real Browser DOM Paint */}
              <div
                onClick={() => onSelectLayer(3)}
                className={`absolute inset-x-0 bottom-0 h-24 rounded-2xl border transition-all p-3 cursor-pointer ${
                  selectedLayerIndex === 3
                    ? "bg-emerald-900/40 border-emerald-300 shadow-[0_0_30px_rgba(16,185,129,0.5)]"
                    : "bg-slate-900/80 border-emerald-500/40 hover:border-emerald-400"
                }`}
                style={{
                  transformStyle: "preserve-3d",
                  transform: `translateZ(${exploded ? "-70px" : "-30px"}) translateY(20px)`,
                }}
              >
                <div className="flex justify-between items-center mb-2">
                  <span className="text-[10px] font-bold text-emerald-300 uppercase">Real Browser DOM (Screen Paint)</span>
                  <span className="text-[9px] font-mono bg-emerald-500/20 text-emerald-200 px-1.5 py-0.5 rounded">60 FPS Paint</span>
                </div>
                <div className="flex justify-around items-center pt-1">
                  <div className="px-2 py-1 rounded bg-slate-800 border border-slate-700 text-[10px] text-slate-300 font-mono">&lt;div#root&gt;</div>
                  <span className="text-emerald-400">&rarr;</span>
                  <div className="px-2 py-1 rounded bg-emerald-600/70 border border-emerald-300 text-[10px] text-white font-mono shadow-md">&lt;div class=&quot;updated&quot;&gt;</div>
                  <span className="text-emerald-400">&rarr;</span>
                  <div className="px-2 py-1 rounded bg-slate-800 border border-slate-700 text-[10px] text-slate-300 font-mono">&lt;button&gt;</div>
                </div>
              </div>
            </div>
          )}

          {/* =========================================================================
              MODEL 4: FULL-STACK 3-TIER WEB ARCHITECTURE
              ========================================================================= */}
          {modelType === "full_stack_architecture" && (
            <div className="relative w-64 h-64" style={{ transformStyle: "preserve-3d" }}>
              {/* Layer 1: Presentation Tier */}
              <div
                onClick={() => onSelectLayer(0)}
                className={`absolute inset-x-0 h-16 rounded-2xl border transition-all duration-300 cursor-pointer flex items-center justify-between px-5 ${
                  selectedLayerIndex === 0
                    ? "bg-indigo-600/90 border-indigo-300 shadow-[0_0_30px_rgba(99,102,241,0.6)]"
                    : "bg-slate-900/80 border-indigo-500/40 hover:border-indigo-400"
                }`}
                style={{
                  transformStyle: "preserve-3d",
                  transform: `translateZ(${exploded ? "120px" : "60px"}) translateY(-70px)`,
                }}
              >
                <div className="flex items-center gap-3">
                  <span className="text-2xl">💻</span>
                  <div>
                    <p className="text-xs font-bold text-white">Presentation Tier</p>
                    <p className="text-[10px] text-indigo-200">React • Next.js Client</p>
                  </div>
                </div>
                <span className="text-[10px] font-mono font-bold px-2 py-0.5 rounded bg-indigo-500/30 text-indigo-200 border border-indigo-400/40">Tier 1</span>
              </div>

              {/* Data packet pulse */}
              <div
                className="absolute left-1/2 w-2 h-2 rounded-full bg-emerald-400 shadow-[0_0_12px_#34d399] animate-ping"
                style={{ transform: `translateZ(${exploded ? "60px" : "30px"}) translateY(-15px) translateX(-4px)` }}
              />

              {/* Layer 2: API Gateway */}
              <div
                onClick={() => onSelectLayer(1)}
                className={`absolute inset-x-0 h-16 rounded-2xl border transition-all duration-300 cursor-pointer flex items-center justify-between px-5 ${
                  selectedLayerIndex === 1
                    ? "bg-purple-600/90 border-purple-300 shadow-[0_0_30px_rgba(168,85,247,0.6)]"
                    : "bg-slate-900/80 border-purple-500/40 hover:border-purple-400"
                }`}
                style={{
                  transformStyle: "preserve-3d",
                  transform: `translateZ(${exploded ? "40px" : "20px"}) translateY(0px)`,
                }}
              >
                <div className="flex items-center gap-3">
                  <span className="text-2xl">🛡️</span>
                  <div>
                    <p className="text-xs font-bold text-white">API Gateway &amp; Auth</p>
                    <p className="text-[10px] text-purple-200">JWT • Rate Limit</p>
                  </div>
                </div>
                <span className="text-[10px] font-mono font-bold px-2 py-0.5 rounded bg-purple-500/30 text-purple-200 border border-purple-400/40">Tier 2</span>
              </div>

              {/* Layer 3: Application Server */}
              <div
                onClick={() => onSelectLayer(2)}
                className={`absolute inset-x-0 h-16 rounded-2xl border transition-all duration-300 cursor-pointer flex items-center justify-between px-5 ${
                  selectedLayerIndex === 2
                    ? "bg-blue-600/90 border-blue-300 shadow-[0_0_30px_rgba(59,130,246,0.6)]"
                    : "bg-slate-900/80 border-blue-500/40 hover:border-blue-400"
                }`}
                style={{
                  transformStyle: "preserve-3d",
                  transform: `translateZ(${exploded ? "-40px" : "-20px"}) translateY(70px)`,
                }}
              >
                <div className="flex items-center gap-3">
                  <span className="text-2xl">⚡</span>
                  <div>
                    <p className="text-xs font-bold text-white">Application Logic</p>
                    <p className="text-[10px] text-blue-200">FastAPI • Business Rules</p>
                  </div>
                </div>
                <span className="text-[10px] font-mono font-bold px-2 py-0.5 rounded bg-blue-500/30 text-blue-200 border border-blue-400/40">Tier 3</span>
              </div>

              {/* Layer 4: Persistence Tier */}
              <div
                onClick={() => onSelectLayer(3)}
                className={`absolute inset-x-0 h-16 rounded-2xl border transition-all duration-300 cursor-pointer flex items-center justify-between px-5 ${
                  selectedLayerIndex === 3
                    ? "bg-emerald-600/90 border-emerald-300 shadow-[0_0_30px_rgba(16,185,129,0.6)]"
                    : "bg-slate-900/80 border-emerald-500/40 hover:border-emerald-400"
                }`}
                style={{
                  transformStyle: "preserve-3d",
                  transform: `translateZ(${exploded ? "-120px" : "-60px"}) translateY(140px)`,
                }}
              >
                <div className="flex items-center gap-3">
                  <span className="text-2xl">🗄️</span>
                  <div>
                    <p className="text-xs font-bold text-white">Database &amp; Storage</p>
                    <p className="text-[10px] text-emerald-200">PostgreSQL • ACID Store</p>
                  </div>
                </div>
                <span className="text-[10px] font-mono font-bold px-2 py-0.5 rounded bg-emerald-500/30 text-emerald-200 border border-emerald-400/40">Tier 4</span>
              </div>
            </div>
          )}

          {/* =========================================================================
              MODEL 5: JAVA SPRING BOOT LAYERED ARCHITECTURE & IOC
              ========================================================================= */}
          {modelType === "spring_boot_layers" && (
            <div className="relative w-72 h-64 flex flex-col justify-between py-1" style={{ transformStyle: "preserve-3d" }}>
              {/* Controller Tier */}
              <div
                onClick={() => onSelectLayer(0)}
                className={`p-3.5 rounded-2xl border transition-all cursor-pointer flex items-center justify-between ${
                  selectedLayerIndex === 0
                    ? "bg-emerald-600/90 border-emerald-300 shadow-[0_0_25px_#34d399]"
                    : "bg-slate-900/80 border-emerald-500/40 hover:border-emerald-400"
                }`}
                style={{
                  transformStyle: "preserve-3d",
                  transform: `translateZ(${exploded ? "90px" : "45px"})`,
                }}
              >
                <div className="flex items-center gap-2.5">
                  <span className="text-xl">🌐</span>
                  <div>
                    <p className="text-xs font-bold text-white">@RestController</p>
                    <p className="text-[9px] text-emerald-200">DispatcherServlet • DTO Mapping</p>
                  </div>
                </div>
                <span className="text-[9px] font-mono px-2 py-0.5 rounded bg-emerald-500/20 text-emerald-200 border border-emerald-400/30">Tier 1</span>
              </div>

              {/* Service Tier (Inversion of Control) */}
              <div
                onClick={() => onSelectLayer(1)}
                className={`p-3.5 rounded-2xl border transition-all cursor-pointer flex items-center justify-between ${
                  selectedLayerIndex === 1
                    ? "bg-blue-600/90 border-blue-300 shadow-[0_0_25px_#60a5fa]"
                    : "bg-slate-900/80 border-blue-500/40 hover:border-blue-400"
                }`}
                style={{
                  transformStyle: "preserve-3d",
                  transform: `translateZ(${exploded ? "30px" : "15px"})`,
                }}
              >
                <div className="flex items-center gap-2.5">
                  <span className="text-xl">⚙️</span>
                  <div>
                    <p className="text-xs font-bold text-white">@Service (Spring IoC)</p>
                    <p className="text-[9px] text-blue-200">@Transactional • Business Rules</p>
                  </div>
                </div>
                <span className="text-[9px] font-mono px-2 py-0.5 rounded bg-blue-500/20 text-blue-200 border border-blue-400/30">Tier 2</span>
              </div>

              {/* Repository Tier */}
              <div
                onClick={() => onSelectLayer(2)}
                className={`p-3.5 rounded-2xl border transition-all cursor-pointer flex items-center justify-between ${
                  selectedLayerIndex === 2
                    ? "bg-purple-600/90 border-purple-300 shadow-[0_0_25px_#c084fc]"
                    : "bg-slate-900/80 border-purple-500/40 hover:border-purple-400"
                }`}
                style={{
                  transformStyle: "preserve-3d",
                  transform: `translateZ(${exploded ? "-30px" : "-15px"})`,
                }}
              >
                <div className="flex items-center gap-2.5">
                  <span className="text-xl">📦</span>
                  <div>
                    <p className="text-xs font-bold text-white">@Repository (Spring Data JPA)</p>
                    <p className="text-[9px] text-purple-200">Hibernate • JpaRepository Query</p>
                  </div>
                </div>
                <span className="text-[9px] font-mono px-2 py-0.5 rounded bg-purple-500/20 text-purple-200 border border-purple-400/30">Tier 3</span>
              </div>

              {/* Database Entity Tier */}
              <div
                onClick={() => onSelectLayer(3)}
                className={`p-3.5 rounded-2xl border transition-all cursor-pointer flex items-center justify-between ${
                  selectedLayerIndex === 3
                    ? "bg-amber-600/90 border-amber-300 shadow-[0_0_25px_#fbbf24]"
                    : "bg-slate-900/80 border-amber-500/40 hover:border-amber-400"
                }`}
                style={{
                  transformStyle: "preserve-3d",
                  transform: `translateZ(${exploded ? "-90px" : "-45px"})`,
                }}
              >
                <div className="flex items-center gap-2.5">
                  <span className="text-xl">🗄️</span>
                  <div>
                    <p className="text-xs font-bold text-white">@Entity Database Schema</p>
                    <p className="text-[9px] text-amber-200">PostgreSQL • ACID Relational State</p>
                  </div>
                </div>
                <span className="text-[9px] font-mono px-2 py-0.5 rounded bg-amber-500/20 text-amber-200 border border-amber-400/30">Tier 4</span>
              </div>
            </div>
          )}

          {/* =========================================================================
              MODEL 6: JVM MEMORY MODEL & GARBAGE COLLECTION SWEEP
              ========================================================================= */}
          {modelType === "jvm_memory_gc" && (
            <div className="relative w-80 h-64" style={{ transformStyle: "preserve-3d" }}>
              {/* Young Generation Block */}
              <div
                onClick={() => onSelectLayer(0)}
                className={`absolute left-0 top-2 w-36 h-28 rounded-2xl border p-2.5 cursor-pointer transition ${
                  selectedLayerIndex === 0
                    ? "bg-emerald-600/80 border-emerald-300 shadow-[0_0_25px_#34d399]"
                    : "bg-emerald-950/40 border-emerald-500/50 hover:border-emerald-300"
                }`}
                style={{ transformStyle: "preserve-3d", transform: `translateZ(${exploded ? "60px" : "25px"})` }}
              >
                <div className="flex justify-between items-center text-[9px] font-bold text-emerald-300">
                  <span>EDEN SPACE</span>
                  <span>Young Gen</span>
                </div>
                <p className="text-[8px] text-emerald-200 mt-1 font-mono">New Objects (Bump ptr)</p>
                <div className="mt-3 flex gap-1">
                  <span className="h-3 flex-1 bg-emerald-500/40 rounded animate-pulse" />
                  <span className="h-3 flex-1 bg-emerald-500/40 rounded animate-pulse" />
                  <span className="h-3 flex-1 bg-emerald-500/40 rounded" />
                </div>
                <span className="text-[8px] text-emerald-300 block mt-2 text-center font-bold">Minor GC Sweep</span>
              </div>

              {/* Survivor Spaces S0 / S1 */}
              <div
                onClick={() => onSelectLayer(1)}
                className={`absolute right-0 top-2 w-36 h-28 rounded-2xl border p-2.5 cursor-pointer transition ${
                  selectedLayerIndex === 1
                    ? "bg-teal-600/80 border-teal-300 shadow-[0_0_25px_#2dd4bf]"
                    : "bg-teal-950/40 border-teal-500/50 hover:border-teal-300"
                }`}
                style={{ transformStyle: "preserve-3d", transform: `translateZ(${exploded ? "60px" : "25px"})` }}
              >
                <div className="flex justify-between items-center text-[9px] font-bold text-teal-300">
                  <span>SURVIVOR SPACES</span>
                  <span>S0 &amp; S1</span>
                </div>
                <p className="text-[8px] text-teal-200 mt-1 font-mono">Aging Objects (Age bits)</p>
                <div className="mt-3 flex gap-1.5 text-center text-[8px] font-mono font-bold text-teal-200">
                  <div className="flex-1 py-1 rounded bg-teal-500/30 border border-teal-400/40">From: S0</div>
                  <div className="flex-1 py-1 rounded bg-teal-500/10 border border-teal-500/20 text-slate-500">To: S1</div>
                </div>
              </div>

              {/* Old Generation (Tenured) */}
              <div
                onClick={() => onSelectLayer(2)}
                className={`absolute inset-x-0 top-34 h-16 rounded-2xl border p-2.5 cursor-pointer transition flex items-center justify-between ${
                  selectedLayerIndex === 2
                    ? "bg-indigo-600/80 border-indigo-300 shadow-[0_0_25px_#818cf8]"
                    : "bg-indigo-950/40 border-indigo-500/50 hover:border-indigo-300"
                }`}
                style={{ transformStyle: "preserve-3d", transform: `translateZ(${exploded ? "-20px" : "-10px"})` }}
              >
                <div>
                  <span className="text-[10px] font-bold text-indigo-200 block">OLD GENERATION (TENURED SPACE)</span>
                  <span className="text-[8px] font-mono text-indigo-300">Long-lived singletons &amp; application caches (Major GC / G1)</span>
                </div>
                <span className="text-[9px] font-mono bg-indigo-500/30 text-indigo-200 px-2 py-1 rounded">Promotion &gt; 15</span>
              </div>

              {/* Metaspace (Native RAM) */}
              <div
                onClick={() => onSelectLayer(3)}
                className={`absolute inset-x-0 bottom-0 h-10 rounded-xl border px-3 cursor-pointer transition flex items-center justify-between ${
                  selectedLayerIndex === 3
                    ? "bg-purple-600/80 border-purple-300 text-white shadow-lg"
                    : "bg-slate-900/70 border-slate-700 text-slate-300 hover:border-purple-400"
                }`}
                style={{ transformStyle: "preserve-3d", transform: `translateZ(${exploded ? "-70px" : "-35px"})` }}
              >
                <span className="text-[9px] font-bold">METASPACE (Native Memory)</span>
                <span className="text-[8px] font-mono text-purple-300">Class Bytecode • Method Tables</span>
              </div>
            </div>
          )}

          {/* =========================================================================
              MODEL 7: PYTHON ASYNCIO EVENT LOOP & THE GIL
              ========================================================================= */}
          {modelType === "python_asyncio_gil" && (
            <div className="relative w-80 h-64 flex items-center justify-center" style={{ transformStyle: "preserve-3d" }}>
              {/* Central Rotating Event Loop Ring */}
              <div
                onClick={() => onSelectLayer(1)}
                className={`w-44 h-44 rounded-full border-4 border-dashed flex flex-col items-center justify-center cursor-pointer transition-all duration-300 ${
                  selectedLayerIndex === 1
                    ? "border-sky-400 bg-sky-950/40 shadow-[0_0_35px_rgba(56,189,248,0.6)]"
                    : "border-sky-600/60 bg-sky-950/20 hover:border-sky-400"
                }`}
                style={{
                  transformStyle: "preserve-3d",
                  transform: `translateZ(${exploded ? "40px" : "15px"})`,
                }}
              >
                <span className="text-2xl animate-spin" style={{ animationDuration: "6s" }}>🔄</span>
                <span className="text-[11px] font-black text-sky-200 mt-1 font-mono">EVENT LOOP</span>
                <span className="text-[8px] text-sky-300 font-mono">select() / epoll</span>
              </div>

              {/* Task Queue Ingestion (Left) */}
              <div
                onClick={() => onSelectLayer(0)}
                className={`absolute left-0 top-6 w-24 p-2 rounded-xl border cursor-pointer transition ${
                  selectedLayerIndex === 0
                    ? "bg-indigo-600/90 border-indigo-300 text-white shadow-lg"
                    : "bg-slate-900/80 border-indigo-500/40 text-slate-300 hover:border-indigo-400"
                }`}
                style={{
                  transformStyle: "preserve-3d",
                  transform: `translateX(${exploded ? "-30px" : "0px"}) translateZ(30px)`,
                }}
              >
                <span className="text-[9px] font-bold block text-indigo-300">Task Queue</span>
                <span className="text-[8px] font-mono block mt-1 text-slate-400">task_1 [ready]</span>
                <span className="text-[8px] font-mono block text-slate-400">task_2 [ready]</span>
              </div>

              {/* GIL Lock Padlock (Right) */}
              <div
                onClick={() => onSelectLayer(3)}
                className={`absolute right-0 bottom-6 w-28 p-2 rounded-xl border cursor-pointer transition text-center ${
                  selectedLayerIndex === 3
                    ? "bg-amber-600/90 border-amber-300 text-white shadow-[0_0_25px_#fbbf24]"
                    : "bg-slate-900/80 border-amber-500/40 text-amber-200 hover:border-amber-400"
                }`}
                style={{
                  transformStyle: "preserve-3d",
                  transform: `translateX(${exploded ? "30px" : "0px"}) translateZ(30px)`,
                }}
              >
                <span className="text-lg">🔒</span>
                <span className="text-[9px] font-bold block mt-0.5">THE GIL</span>
                <span className="text-[7px] font-mono text-amber-300">1 Thread / Core</span>
              </div>
            </div>
          )}

          {/* =========================================================================
              MODEL 8: EXECUTION MEMORY (STACK VS HEAP)
              ========================================================================= */}
          {modelType === "memory_stack_heap" && (
            <div className="relative w-80 h-64" style={{ transformStyle: "preserve-3d" }}>
              {/* Left Column: Call Stack Frames */}
              <div
                className="absolute left-0 top-0 w-36 space-y-3"
                style={{
                  transformStyle: "preserve-3d",
                  transform: `translateX(${exploded ? "-40px" : "0px"})`,
                }}
              >
                <span className="text-[10px] font-bold text-amber-400 uppercase tracking-wider block text-center">
                  Call Stack (LIFO)
                </span>

                <div
                  onClick={() => onSelectLayer(0)}
                  className={`p-3 rounded-xl border cursor-pointer transition ${
                    selectedLayerIndex === 0
                      ? "bg-amber-600/90 border-amber-300 shadow-lg"
                      : "bg-slate-900/80 border-amber-500/40 hover:border-amber-400"
                  }`}
                  style={{ transformStyle: "preserve-3d", transform: "translateZ(40px)" }}
                >
                  <p className="text-[11px] font-bold text-white">Frame 3: calculate()</p>
                  <p className="text-[9px] text-amber-200 font-mono mt-0.5">base_score = 25</p>
                  <p className="text-[9px] text-amber-200 font-mono">ptr -&gt; 0x7FFE</p>
                </div>

                <div
                  className="p-3 rounded-xl border bg-slate-900/60 border-slate-700 text-slate-400"
                  style={{ transformStyle: "preserve-3d", transform: "translateZ(10px)" }}
                >
                  <p className="text-[11px] font-semibold">Frame 2: handle_request()</p>
                  <p className="text-[9px] font-mono mt-0.5">user_id = 42</p>
                </div>
              </div>

              {/* Glowing Pointer Bridge Arrow */}
              <div
                onClick={() => onSelectLayer(1)}
                className="absolute left-36 top-12 w-16 h-0.5 bg-gradient-to-r from-amber-400 via-indigo-400 to-emerald-400 shadow-[0_0_10px_#818cf8] cursor-pointer"
                style={{
                  transformStyle: "preserve-3d",
                  transform: "translateZ(30px) rotateY(15deg)",
                }}
              />

              {/* Right Column: Dynamic Heap Allocation */}
              <div
                className="absolute right-0 top-0 w-36 space-y-3"
                style={{
                  transformStyle: "preserve-3d",
                  transform: `translateX(${exploded ? "40px" : "0px"})`,
                }}
              >
                <span className="text-[10px] font-bold text-emerald-400 uppercase tracking-wider block text-center">
                  Managed Heap
                </span>

                <div
                  onClick={() => onSelectLayer(2)}
                  className={`p-3 rounded-xl border cursor-pointer transition ${
                    selectedLayerIndex === 2
                      ? "bg-emerald-600/90 border-emerald-300 shadow-lg"
                      : "bg-slate-900/80 border-emerald-500/40 hover:border-emerald-400"
                  }`}
                  style={{ transformStyle: "preserve-3d", transform: "translateZ(30px)" }}
                >
                  <div className="flex items-center justify-between">
                    <p className="text-[11px] font-bold text-white">List Object</p>
                    <span className="text-[9px] font-mono text-emerald-200">0x7FFE</span>
                  </div>
                  <p className="text-[9px] text-emerald-200 font-mono mt-1">[10, 20, 30, 50]</p>
                </div>

                <div
                  className="p-3 rounded-xl border bg-slate-900/60 border-slate-700 text-slate-400"
                  style={{ transformStyle: "preserve-3d", transform: "translateZ(0px)" }}
                >
                  <p className="text-[11px] font-semibold">User Profile Dict</p>
                  <p className="text-[9px] font-mono text-slate-500">0x8B1A</p>
                </div>
              </div>
            </div>
          )}

          {/* =========================================================================
              MODEL 9: SQL RELATIONAL JOINS & SET OPERATION PLANES
              ========================================================================= */}
          {modelType === "sql_relational_joins" && (
            <div className="relative w-80 h-64 flex items-center justify-between" style={{ transformStyle: "preserve-3d" }}>
              {/* Left Table Slab: Students */}
              <div
                onClick={() => onSelectLayer(0)}
                className={`w-32 h-44 rounded-2xl border p-2.5 cursor-pointer transition ${
                  selectedLayerIndex === 0
                    ? "bg-blue-600/80 border-blue-300 shadow-[0_0_25px_#60a5fa]"
                    : "bg-blue-950/40 border-blue-500/50 hover:border-blue-300"
                }`}
                style={{
                  transformStyle: "preserve-3d",
                  transform: `translateX(${exploded ? "-25px" : "0px"}) rotateY(20deg) translateZ(20px)`,
                }}
              >
                <span className="text-[10px] font-bold text-white block">Table: students</span>
                <span className="text-[8px] font-mono text-blue-200">PK: id</span>
                <div className="mt-2 space-y-1 text-[8px] font-mono text-blue-100 border-t border-blue-400/30 pt-1.5">
                  <div className="flex justify-between"><span>101</span><span>Priya</span></div>
                  <div className="flex justify-between"><span>102</span><span>Rahul</span></div>
                  <div className="flex justify-between"><span>103</span><span>Aman</span></div>
                </div>
              </div>

              {/* Central Join Operator Intersection */}
              <div
                onClick={() => onSelectLayer(2)}
                className={`w-20 h-32 rounded-xl border flex flex-col items-center justify-center cursor-pointer transition text-center px-1 z-10 ${
                  selectedLayerIndex === 2
                    ? "bg-purple-600/90 border-purple-300 text-white shadow-[0_0_25px_#c084fc]"
                    : "bg-purple-950/60 border-purple-500/60 text-purple-200 hover:border-purple-300"
                }`}
                style={{
                  transformStyle: "preserve-3d",
                  transform: `translateZ(${exploded ? "60px" : "30px"})`,
                }}
              >
                <span className="text-base">⋈</span>
                <span className="text-[9px] font-bold block">INNER / LEFT JOIN</span>
                <span className="text-[7px] font-mono mt-0.5 text-purple-200">ON s.id = e.student_id</span>
              </div>

              {/* Right Table Slab: Enrollments */}
              <div
                onClick={() => onSelectLayer(1)}
                className={`w-32 h-44 rounded-2xl border p-2.5 cursor-pointer transition ${
                  selectedLayerIndex === 1
                    ? "bg-emerald-600/80 border-emerald-300 shadow-[0_0_25px_#34d399]"
                    : "bg-emerald-950/40 border-emerald-500/50 hover:border-emerald-300"
                }`}
                style={{
                  transformStyle: "preserve-3d",
                  transform: `translateX(${exploded ? "25px" : "0px"}) rotateY(-20deg) translateZ(20px)`,
                }}
              >
                <span className="text-[10px] font-bold text-white block">Table: enrollments</span>
                <span className="text-[8px] font-mono text-emerald-200">FK: student_id</span>
                <div className="mt-2 space-y-1 text-[8px] font-mono text-emerald-100 border-t border-emerald-400/30 pt-1.5">
                  <div className="flex justify-between"><span>101</span><span>Score: 88</span></div>
                  <div className="flex justify-between"><span>102</span><span>Score: 72</span></div>
                  <div className="flex justify-between text-slate-500"><span>105</span><span>(Unmatched)</span></div>
                </div>
              </div>
            </div>
          )}

          {/* =========================================================================
              MODEL 10: HIERARCHICAL BINARY SEARCH TREE
              ========================================================================= */}
          {modelType === "binary_tree" && (
            <div className="relative w-72 h-64 flex flex-col items-center" style={{ transformStyle: "preserve-3d" }}>
              {/* Root Node */}
              <div
                onClick={() => onSelectLayer(0)}
                className={`w-14 h-14 rounded-full border-2 flex flex-col items-center justify-center cursor-pointer transition ${
                  selectedLayerIndex === 0
                    ? "bg-indigo-600 border-indigo-300 shadow-[0_0_25px_#818cf8]"
                    : "bg-slate-900/90 border-indigo-500 hover:border-indigo-300"
                }`}
                style={{ transformStyle: "preserve-3d", transform: "translateZ(50px)" }}
              >
                <span className="text-xs font-black text-white">50</span>
                <span className="text-[8px] text-indigo-200 font-mono">Root</span>
              </div>

              {/* Connecting branches to Depth 1 */}
              <div className="w-40 flex justify-between mt-8 relative" style={{ transformStyle: "preserve-3d" }}>
                <div
                  onClick={() => onSelectLayer(1)}
                  className={`w-12 h-12 rounded-full border-2 flex flex-col items-center justify-center cursor-pointer transition ${
                    selectedLayerIndex === 1
                      ? "bg-purple-600 border-purple-300 shadow-[0_0_20px_#c084fc]"
                      : "bg-slate-900/90 border-purple-500 hover:border-purple-300"
                  }`}
                  style={{ transformStyle: "preserve-3d", transform: "translateZ(20px)" }}
                >
                  <span className="text-xs font-bold text-white">30</span>
                  <span className="text-[8px] text-purple-200">&lt; Root</span>
                </div>

                <div
                  onClick={() => onSelectLayer(1)}
                  className="w-12 h-12 rounded-full border-2 bg-slate-900/90 border-purple-500 hover:border-purple-300 flex flex-col items-center justify-center cursor-pointer transition"
                  style={{ transformStyle: "preserve-3d", transform: "translateZ(20px)" }}
                >
                  <span className="text-xs font-bold text-white">70</span>
                  <span className="text-[8px] text-purple-200">&gt; Root</span>
                </div>
              </div>

              {/* Leaves: Depth 2 */}
              <div className="w-64 flex justify-between mt-8" style={{ transformStyle: "preserve-3d" }}>
                {[20, 40, 60, 80].map((val) => (
                  <div
                    key={val}
                    onClick={() => onSelectLayer(2)}
                    className={`w-10 h-10 rounded-full border flex items-center justify-center cursor-pointer text-xs font-bold transition ${
                      selectedLayerIndex === 2
                        ? "bg-emerald-600 border-emerald-300 text-white shadow-lg"
                        : "bg-slate-900/80 border-slate-700 text-slate-300 hover:border-slate-500"
                    }`}
                    style={{
                      transformStyle: "preserve-3d",
                      transform: `translateZ(${exploded ? "-30px" : "-10px"})`,
                    }}
                  >
                    {val}
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* =========================================================================
              MODEL 11: 3D GRAPH NETWORK & DIJKSTRA SHORTEST PATH
              ========================================================================= */}
          {modelType === "graph_network" && (
            <div className="relative w-80 h-64" style={{ transformStyle: "preserve-3d" }}>
              {/* Nodes: A, B, C, D, E */}
              {[
                { id: "A", x: 40, y: 110, z: 40, label: "Start: 0" },
                { id: "B", x: 120, y: 30, z: 20, label: "Dist: 3" },
                { id: "C", x: 130, y: 180, z: 20, label: "Dist: 2" },
                { id: "D", x: 210, y: 50, z: 0, label: "Dist: 8" },
                { id: "E", x: 230, y: 160, z: -20, label: "Target: 10" },
              ].map((node) => (
                <div
                  key={node.id}
                  onClick={() => onSelectLayer(0)}
                  className={`absolute w-12 h-12 rounded-full border-2 flex flex-col items-center justify-center cursor-pointer transition ${
                    selectedLayerIndex === 0
                      ? "bg-indigo-600 border-indigo-300 text-white shadow-[0_0_20px_#818cf8]"
                      : "bg-slate-900 border-indigo-500 text-indigo-200 hover:border-indigo-300"
                  }`}
                  style={{
                    left: `${node.x}px`,
                    top: `${node.y}px`,
                    transformStyle: "preserve-3d",
                    transform: `translateZ(${node.z + (exploded ? 40 : 0)}px)`,
                  }}
                >
                  <span className="text-xs font-black">{node.id}</span>
                  <span className="text-[7px] font-mono text-indigo-300">{node.label}</span>
                </div>
              ))}

              {/* Shortest Path Overlay Glow Line (A -> C -> B -> D -> E) */}
              <div
                onClick={() => onSelectLayer(3)}
                className="absolute inset-x-12 top-28 h-1 bg-amber-400 shadow-[0_0_15px_#fbbf24] rounded-full cursor-pointer opacity-80 animate-pulse pointer-events-auto"
                style={{ transform: "translateZ(25px) rotate(15deg)" }}
              />
            </div>
          )}

          {/* =========================================================================
              MODEL 12: DYNAMIC PROGRAMMING 2D MEMOIZATION MATRIX
              ========================================================================= */}
          {modelType === "dynamic_programming" && (
            <div
              className="relative w-80 h-64 p-3 bg-slate-900/90 rounded-2xl border border-slate-800 shadow-2xl flex flex-col justify-between"
              style={{
                transformStyle: "preserve-3d",
                transform: `rotateX(15deg) translateZ(${exploded ? "40px" : "15px"})`,
              }}
            >
              <div className="flex justify-between items-center text-[10px] font-mono font-bold text-slate-300">
                <span>DP STATE MATRIX [i][w]</span>
                <span className="text-amber-400 font-mono">0/1 Knapsack</span>
              </div>

              {/* 2D Grid Cells */}
              <div className="grid grid-cols-5 gap-1.5 pt-2">
                {/* Row 0: Base Cases */}
                {[0, 0, 0, 0, 0].map((v, idx) => (
                  <div
                    key={`r0-${idx}`}
                    onClick={() => onSelectLayer(0)}
                    className="p-1.5 rounded bg-slate-800/80 border border-slate-700 text-center text-[9px] font-mono text-slate-400 cursor-pointer"
                  >
                    0
                  </div>
                ))}
                {/* Row 1 */}
                {[0, 3, 3, 3, 3].map((v, idx) => (
                  <div
                    key={`r1-${idx}`}
                    onClick={() => onSelectLayer(1)}
                    className="p-1.5 rounded bg-purple-900/30 border border-purple-500/40 text-center text-[9px] font-mono text-purple-200 cursor-pointer"
                  >
                    {v}
                  </div>
                ))}
                {/* Row 2: Computing Cell */}
                {[0, 3, 4, 7, 7].map((v, idx) => (
                  <div
                    key={`r2-${idx}`}
                    onClick={() => onSelectLayer(2)}
                    className={`p-1.5 rounded border text-center text-[9px] font-mono cursor-pointer ${
                      idx === 3
                        ? "bg-amber-500 text-slate-950 font-black border-amber-300 shadow-[0_0_15px_#fbbf24] animate-pulse"
                        : "bg-slate-800/80 border-slate-700 text-slate-300"
                    }`}
                  >
                    {v}
                  </div>
                ))}
                {/* Row 3: Final Target */}
                {[0, 3, 4, 7, 12].map((v, idx) => (
                  <div
                    key={`r3-${idx}`}
                    onClick={() => onSelectLayer(3)}
                    className={`p-1.5 rounded border text-center text-[9px] font-mono cursor-pointer ${
                      idx === 4
                        ? "bg-emerald-600 text-white font-black border-emerald-300 shadow-[0_0_20px_#34d399]"
                        : "bg-slate-800/80 border-slate-700 text-slate-300"
                    }`}
                  >
                    {v}
                  </div>
                ))}
              </div>

              <div className="flex justify-between items-center text-[8px] font-mono text-slate-400 pt-2 border-t border-slate-800">
                <span>Base: dp[0][w] = 0</span>
                <span className="text-emerald-300 font-bold">Optimal dp[N][W] = 12</span>
              </div>
            </div>
          )}

          {/* =========================================================================
              MODEL 13: DATA ANALYTICS OLAP CUBE & CONVERSION FUNNEL
              ========================================================================= */}
          {modelType === "data_analytics_cube" && (
            <div className="relative w-80 h-64 flex items-center justify-between" style={{ transformStyle: "preserve-3d" }}>
              {/* 3D OLAP Cube */}
              <div
                onClick={() => onSelectLayer(0)}
                className="relative w-36 h-36 rounded-2xl border-2 border-indigo-400 bg-indigo-950/40 p-2 cursor-pointer shadow-[0_0_25px_rgba(99,102,241,0.4)]"
                style={{
                  transformStyle: "preserve-3d",
                  transform: `rotateX(25deg) rotateY(-25deg) translateZ(${exploded ? "40px" : "15px"})`,
                }}
              >
                <div className="grid grid-cols-2 gap-1.5 h-full">
                  <div className="rounded bg-indigo-600/50 border border-indigo-400 flex items-center justify-center text-[8px] font-mono text-white">Q1 • Apex</div>
                  <div className="rounded bg-indigo-600/30 border border-indigo-400/50 flex items-center justify-center text-[8px] font-mono text-indigo-200">Q2 • Apex</div>
                  <div className="rounded bg-indigo-600/30 border border-indigo-400/50 flex items-center justify-center text-[8px] font-mono text-indigo-200">Q1 • City</div>
                  <div className="rounded bg-emerald-600/70 border border-emerald-300 flex items-center justify-center text-[8px] font-mono text-white shadow-md">Sliced</div>
                </div>
              </div>

              {/* Conversion Funnel Stages (Right) */}
              <div
                onClick={() => onSelectLayer(3)}
                className="w-36 space-y-1.5 cursor-pointer"
                style={{
                  transformStyle: "preserve-3d",
                  transform: `translateZ(${exploded ? "30px" : "10px"})`,
                }}
              >
                <div className="p-1.5 rounded-lg bg-indigo-600 border border-indigo-400 text-center text-[9px] font-bold text-white shadow-md">
                  100% Registered
                </div>
                <div className="p-1.5 rounded-lg bg-purple-600 border border-purple-400 text-center text-[9px] font-bold text-white shadow-md mx-2">
                  80% Diagnostic
                </div>
                <div className="p-1.5 rounded-lg bg-teal-600 border border-teal-400 text-center text-[9px] font-bold text-white shadow-md mx-4">
                  50% Checkpoint 1
                </div>
                <div className="p-1.5 rounded-lg bg-emerald-600 border border-emerald-400 text-center text-[9px] font-bold text-white shadow-md mx-6 animate-pulse">
                  30% Campus Placed
                </div>
              </div>
            </div>
          )}

          {/* =========================================================================
              MODEL 14: NEURAL NETWORK & TRANSFORMER SELF-ATTENTION
              ========================================================================= */}
          {modelType === "neural_network_ai" && (
            <div className="relative w-80 h-64 flex items-center justify-between px-2" style={{ transformStyle: "preserve-3d" }}>
              {/* Input Layer Nodes */}
              <div
                onClick={() => onSelectLayer(0)}
                className="flex flex-col justify-between h-48 cursor-pointer"
                style={{ transformStyle: "preserve-3d", transform: `translateZ(${exploded ? "40px" : "15px"})` }}
              >
                {[1, 2, 3, 4].map((i) => (
                  <div
                    key={i}
                    className="w-8 h-8 rounded-full border-2 bg-emerald-600 border-emerald-300 flex items-center justify-center text-[9px] font-mono font-bold text-white shadow-[0_0_12px_#34d399]"
                  >
                    x{i}
                  </div>
                ))}
              </div>

              {/* Hidden Layer / Transformer Attention Matrix */}
              <div
                onClick={() => onSelectLayer(2)}
                className="flex flex-col justify-between h-56 cursor-pointer"
                style={{ transformStyle: "preserve-3d", transform: "translateZ(0px)" }}
              >
                {[1, 2, 3, 4, 5].map((i) => (
                  <div
                    key={i}
                    className="w-8 h-8 rounded-full border-2 bg-purple-600 border-purple-300 flex items-center justify-center text-[9px] font-mono font-bold text-white shadow-[0_0_15px_#c084fc] animate-pulse"
                  >
                    h{i}
                  </div>
                ))}
              </div>

              {/* Attention Heatmap Plane Floating Alongside */}
              <div
                onClick={() => onSelectLayer(2)}
                className="w-16 h-16 rounded-xl border border-amber-400 bg-amber-950/40 p-1 grid grid-cols-3 gap-0.5 cursor-pointer"
                style={{
                  transformStyle: "preserve-3d",
                  transform: `translateZ(${exploded ? "60px" : "30px"}) rotateY(-20deg)`,
                }}
              >
                <div className="bg-amber-400 rounded-xs" />
                <div className="bg-amber-600/50 rounded-xs" />
                <div className="bg-amber-800/30 rounded-xs" />
                <div className="bg-amber-600/50 rounded-xs" />
                <div className="bg-amber-400 rounded-xs" />
                <div className="bg-amber-700/40 rounded-xs" />
                <div className="bg-amber-800/30 rounded-xs" />
                <div className="bg-amber-600/50 rounded-xs" />
                <div className="bg-amber-400 rounded-xs" />
              </div>

              {/* Output Layer Nodes */}
              <div
                onClick={() => onSelectLayer(3)}
                className="flex flex-col justify-between h-36 cursor-pointer"
                style={{ transformStyle: "preserve-3d", transform: `translateZ(${exploded ? "-40px" : "-15px"})` }}
              >
                {[1, 2].map((i) => (
                  <div
                    key={i}
                    className="w-9 h-9 rounded-full border-2 bg-blue-600 border-blue-300 flex items-center justify-center text-[9px] font-mono font-bold text-white shadow-[0_0_15px_#60a5fa]"
                  >
                    y{i}
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* =========================================================================
              MODEL 15: CLOUD CONTAINERS & KUBERNETES PODS
              ========================================================================= */}
          {modelType === "cloud_containers" && (
            <div className="relative w-72 h-64" style={{ transformStyle: "preserve-3d" }}>
              {/* Ingress Gateway Slab */}
              <div
                onClick={() => onSelectLayer(0)}
                className={`absolute inset-x-0 h-14 rounded-2xl border transition cursor-pointer flex items-center justify-between px-5 ${
                  selectedLayerIndex === 0
                    ? "bg-sky-600/90 border-sky-300 shadow-[0_0_25px_#38bdf8]"
                    : "bg-slate-900/80 border-sky-500/40 hover:border-sky-400"
                }`}
                style={{
                  transformStyle: "preserve-3d",
                  transform: `translateZ(${exploded ? "90px" : "40px"}) translateY(-50px)`,
                }}
              >
                <div className="flex items-center gap-2.5">
                  <span className="text-xl">🌐</span>
                  <span className="text-xs font-bold text-white">Cloud Ingress &amp; ALB</span>
                </div>
                <span className="text-[10px] font-mono text-sky-200">Port 443</span>
              </div>

              {/* Microservice Pods Grid */}
              <div
                className="absolute inset-x-0 top-16 grid grid-cols-2 gap-3"
                style={{
                  transformStyle: "preserve-3d",
                  transform: `translateZ(${exploded ? "20px" : "0px"})`,
                }}
              >
                {[1, 2].map((podIdx) => (
                  <div
                    key={podIdx}
                    onClick={() => onSelectLayer(1)}
                    className={`p-3 rounded-2xl border cursor-pointer transition ${
                      selectedLayerIndex === 1
                        ? "bg-indigo-600/90 border-indigo-300 shadow-[0_0_25px_#818cf8]"
                        : "bg-slate-900/80 border-indigo-500/40 hover:border-indigo-400"
                    }`}
                  >
                    <div className="flex items-center gap-2">
                      <span className="text-lg">📦</span>
                      <div>
                        <p className="text-xs font-bold text-white">Pod #{podIdx}</p>
                        <p className="text-[9px] text-indigo-200">Docker App Replica</p>
                      </div>
                    </div>
                  </div>
                ))}
              </div>

              {/* Persistent Storage Volume */}
              <div
                onClick={() => onSelectLayer(2)}
                className={`absolute inset-x-0 bottom-0 h-14 rounded-2xl border transition cursor-pointer flex items-center justify-between px-5 ${
                  selectedLayerIndex === 2
                    ? "bg-emerald-600/90 border-emerald-300 shadow-[0_0_25px_#34d399]"
                    : "bg-slate-900/80 border-emerald-500/40 hover:border-emerald-400"
                }`}
                style={{
                  transformStyle: "preserve-3d",
                  transform: `translateZ(${exploded ? "-70px" : "-30px"}) translateY(40px)`,
                }}
              >
                <div className="flex items-center gap-2.5">
                  <span className="text-xl">💾</span>
                  <span className="text-xs font-bold text-white">Persistent Volume Claim</span>
                </div>
                <span className="text-[10px] font-mono text-emerald-200">NFS / EBS</span>
              </div>
            </div>
          )}

          {/* =========================================================================
              MODEL 16: DATA PIPELINE & ETL FLOW
              ========================================================================= */}
          {modelType === "data_pipeline" && (
            <div className="relative w-72 h-64 flex flex-col justify-between py-2" style={{ transformStyle: "preserve-3d" }}>
              {/* Stage 1: Ingestion Stream */}
              <div
                onClick={() => onSelectLayer(0)}
                className={`p-3.5 rounded-2xl border transition cursor-pointer flex items-center justify-between ${
                  selectedLayerIndex === 0
                    ? "bg-amber-600/90 border-amber-300 shadow-[0_0_25px_#fbbf24]"
                    : "bg-slate-900/80 border-amber-500/40 hover:border-amber-400"
                }`}
                style={{
                  transformStyle: "preserve-3d",
                  transform: `translateZ(${exploded ? "70px" : "30px"})`,
                }}
              >
                <div className="flex items-center gap-2.5">
                  <span className="text-xl">🌊</span>
                  <div>
                    <p className="text-xs font-bold text-white">Ingestion Queue</p>
                    <p className="text-[9px] text-amber-200">Kafka / CDC Event Logs</p>
                  </div>
                </div>
                <span className="text-[9px] font-mono text-amber-200">Raw JSON</span>
              </div>

              {/* Stage 2: Transformation Engine */}
              <div
                onClick={() => onSelectLayer(1)}
                className={`p-3.5 rounded-2xl border transition cursor-pointer flex items-center justify-between ${
                  selectedLayerIndex === 1
                    ? "bg-purple-600/90 border-purple-300 shadow-[0_0_25px_#c084fc]"
                    : "bg-slate-900/80 border-purple-500/40 hover:border-purple-400"
                }`}
                style={{
                  transformStyle: "preserve-3d",
                  transform: `translateZ(${exploded ? "0px" : "0px"})`,
                }}
              >
                <div className="flex items-center gap-2.5">
                  <span className="text-xl">⚙️</span>
                  <div>
                    <p className="text-xs font-bold text-white">ETL Engine</p>
                    <p className="text-[9px] text-purple-200">Pandas • Spark Cleaning</p>
                  </div>
                </div>
                <span className="text-[9px] font-mono text-purple-200">Deduplicate</span>
              </div>

              {/* Stage 3: Columnar Warehouse */}
              <div
                onClick={() => onSelectLayer(2)}
                className={`p-3.5 rounded-2xl border transition cursor-pointer flex items-center justify-between ${
                  selectedLayerIndex === 2
                    ? "bg-emerald-600/90 border-emerald-300 shadow-[0_0_25px_#34d399]"
                    : "bg-slate-900/80 border-emerald-500/40 hover:border-emerald-400"
                }`}
                style={{
                  transformStyle: "preserve-3d",
                  transform: `translateZ(${exploded ? "-70px" : "-30px"})`,
                }}
              >
                <div className="flex items-center gap-2.5">
                  <span className="text-xl">📊</span>
                  <div>
                    <p className="text-xs font-bold text-white">Columnar Warehouse</p>
                    <p className="text-[9px] text-emerald-200">OLAP • Parquet • BigQuery</p>
                  </div>
                </div>
                <span className="text-[9px] font-mono text-emerald-200">Aggregations</span>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Bottom Orbit Bar & Instructions */}
      <div className="p-3 bg-slate-900/90 border-t border-slate-800 flex items-center justify-between text-xs z-20">
        <div className="flex items-center gap-2 text-slate-400 text-[11px]">
          <span>🖱️</span>
          <span>Click &amp; drag mouse to orbit 360° • Click any 3D layer to inspect</span>
        </div>

        <div className="flex items-center gap-1.5">
          <button
            onClick={() => setZoom((prev) => Math.min(1.5, prev + 0.1))}
            className="w-7 h-7 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 font-bold flex items-center justify-center transition border border-slate-700"
            title="Zoom In"
          >
            +
          </button>
          <button
            onClick={() => setZoom((prev) => Math.max(0.6, prev - 0.1))}
            className="w-7 h-7 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 font-bold flex items-center justify-center transition border border-slate-700"
            title="Zoom Out"
          >
            -
          </button>
          <button
            onClick={resetView}
            className="px-2.5 h-7 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 font-medium text-[11px] flex items-center justify-center transition border border-slate-700"
          >
            Reset
          </button>
        </div>
      </div>
    </div>
  );
}
