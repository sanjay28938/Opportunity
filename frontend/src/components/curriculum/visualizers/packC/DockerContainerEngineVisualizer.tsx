"use client";



interface DockerContainerEngineVisualizerProps {
  params?: Record<string, any>;
  activeStep?: number;
  reducedMotion?: boolean;
  onParamChange?: (k: string, v: any) => void;
}

export default function DockerContainerEngineVisualizer({
  params = {},
  activeStep = 0,
  reducedMotion = false,
  onParamChange,
}: DockerContainerEngineVisualizerProps) {
  const containers = [
    {
      id: "app",
      name: "frontend-nextjs:v1",
      port: "3000 -> 80 (Host)",
      ram: "128 MB / 512 MB",
      status: "Running (Healthy)",
      color: "border-cyan-500",
    },
    {
      id: "api",
      name: "node-express-api:v2",
      port: "4000 -> 4000 (Host)",
      ram: "256 MB / 1 GB",
      status: "Running (Healthy)",
      color: "border-indigo-500",
    },
    {
      id: "db",
      name: "postgres:16-alpine",
      port: "5432 -> 5432 (Isolated)",
      ram: "512 MB / 2 GB",
      status: "Running (Healthy)",
      color: "border-emerald-500",
    },
  ];

  const containerIndex = Math.abs(activeStep ?? 0) % containers.length;
  const activeContainer = containers[containerIndex].id;

  return (
    <div className="space-y-4 text-slate-800 select-none">
      {/* Top Presets */}
      <div className="flex flex-wrap items-center justify-between gap-3 bg-white p-3 rounded-xl border border-slate-200">
        <div className="flex items-center gap-2">
          <span className="text-xs text-indigo-700 font-bold uppercase tracking-wider">
            🐳 Docker Container Engine &amp; Kernel Isolation
          </span>
          <span className="text-[10px] bg-indigo-100 text-indigo-700 px-2 py-0.5 rounded-full border border-indigo-500/30">
            Namespaces &amp; cgroups
          </span>
        </div>

        <div className="flex items-center gap-2 text-xs font-mono">
          <span className="text-emerald-700 font-bold">● 3 Containers Active</span>
        </div>
      </div>

      {/* 3D Stack Architecture */}
      <div className="bg-slate-50 p-6 rounded-2xl border border-slate-200 min-h-[360px] flex flex-col justify-center items-center gap-6">
        {/* TOP LAYER: CONTAINERS */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 w-full max-w-2xl">
          {containers.map((c, idx) => (
            <div
              key={c.id}
              onClick={() => onParamChange?.("activeStep", idx)}
              className={`cursor-pointer p-4 rounded-xl border transition-all ${
                activeContainer === c.id
                  ? `bg-white ${c.color} ring-4 ring-indigo-500/30 scale-105 shadow-xl`
                  : "bg-white border-slate-200 hover:border-slate-300"
              }`}
            >
              <div className="flex items-center justify-between mb-2">
                <span className="text-xs font-bold text-slate-900 truncate">{c.name}</span>
                <span className="w-2 h-2 rounded-full bg-emerald-400" />
              </div>
              <div className="space-y-1 font-mono text-[10px] text-slate-700">
                <div className="flex justify-between">
                  <span className="text-slate-500">Port:</span>
                  <span className="text-cyan-700 font-bold">{c.port}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-500">cgroups RAM:</span>
                  <span className="text-amber-700">{c.ram}</span>
                </div>
              </div>
            </div>
          ))}
        </div>

        {/* MIDDLE LAYER: DOCKER ENGINE DAEMON */}
        <div className="w-full max-w-2xl bg-indigo-50 border border-indigo-500/40 p-3 rounded-xl flex items-center justify-between text-xs font-mono text-indigo-700">
          <div className="flex items-center gap-2">
            <span className="text-lg">🐳</span>
            <span className="font-bold">Docker Engine Daemon (dockerd / containerd)</span>
          </div>
          <span className="text-[10px] bg-indigo-100 px-2 py-0.5 rounded text-slate-900">Bridge Network 172.17.0.1</span>
        </div>

        {/* BASE LAYER: HOST LINUX KERNEL */}
        <div className="w-full max-w-2xl bg-white border border-slate-200 p-3 rounded-xl flex items-center justify-between text-xs text-slate-600 font-mono">
          <div className="flex items-center gap-2">
            <span className="text-lg">🐧</span>
            <span>Host Linux Kernel (cgroups v2, namespaces: pid, net, ipc, mnt, uts)</span>
          </div>
          <span className="text-emerald-700">Hardware Host OK</span>
        </div>
      </div>

      {/* Info Callout */}
      <div className="bg-white p-4 rounded-xl border border-slate-200 text-xs text-slate-700 leading-relaxed">
        <span className="font-bold text-indigo-700 uppercase text-[10px] tracking-wider block mb-1">
          Kernel Namespace Isolation
        </span>
        Unlike Virtual Machines that emulate an entire hardware stack and guest OS, Docker containers share the host Linux kernel while strictly isolating process trees, network sockets, and filesystem mounts. This achieves sub-second startup times and minimal memory footprint.
      </div>
    </div>
  );
}
