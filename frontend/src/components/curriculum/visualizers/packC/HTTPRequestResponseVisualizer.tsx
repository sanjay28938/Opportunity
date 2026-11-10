"use client";

import { useState, useEffect } from "react";

type HttpMethod = "GET" | "POST" | "PUT" | "DELETE";

interface HTTPRequestResponseVisualizerProps {
  params?: Record<string, any>;
  activeStep?: number;
  reducedMotion?: boolean;
  onParamChange?: (k: string, v: any) => void;
}

export default function HTTPRequestResponseVisualizer({
  params = {},
  activeStep = 0,
  reducedMotion = false,
  onParamChange,
}: HTTPRequestResponseVisualizerProps) {
  const [method, setMethod] = useState<HttpMethod>(params.method || "GET");
  const [endpoint, setEndpoint] = useState<string>(params.endpoint || "/api/v1/students");
  const [requestBody, setRequestBody] = useState<string>('{\n  "name": "Jane Doe",\n  "course": "CSE"\n}');
  const [isSending, setIsSending] = useState(false);
  const [stage, setStage] = useState<"handshake" | "request" | "processing" | "response">("handshake");

  const [responseStatus, setResponseStatus] = useState<number>(params.status_code || 200);
  const [responseBody, setResponseBody] = useState<string>(
    '{\n  "status": "success",\n  "data": [\n    { "id": 101, "name": "Jane Doe", "role": "Full-Stack Dev" },\n    { "id": 102, "name": "Alex Smith", "role": "Backend Architect" }\n  ]\n}'
  );
  const [logMessage, setLogMessage] = useState(
    "1/4: TCP 3-Way Handshake established (SYN → SYN-ACK → ACK) with TLS 1.3 cryptographic session."
  );

  // Compute response based on current endpoint and method
  const computeResponse = (m: HttpMethod, ep: string) => {
    let code = 200;
    let body = "";

    if (ep.includes("unknown") || ep.includes("missing") || ep.includes("404")) {
      code = 404;
      body = '{\n  "error": "Not Found",\n  "message": "Resource \'' + ep + '\' does not exist on server",\n  "statusCode": 404\n}';
    } else if (m === "POST") {
      code = 201;
      body = '{\n  "status": "created",\n  "message": "Resource created successfully in database",\n  "recordId": 2048,\n  "createdAt": "2026-11-07T18:30:00Z"\n}';
    } else if (m === "DELETE") {
      code = 204;
      body = "// 204 No Content: Entity deleted successfully. Empty response payload.";
    } else if (m === "PUT") {
      code = 200;
      body = '{\n  "status": "updated",\n  "message": "Resource mutated and validated",\n  "updatedAt": "2026-11-07T18:30:00Z"\n}';
    } else {
      code = 200;
      body = '{\n  "status": "success",\n  "total": 2,\n  "data": [\n    { "id": 101, "name": "Jane Doe", "role": "Full-Stack Dev" },\n    { "id": 102, "name": "Alex Smith", "role": "Backend Architect" }\n  ]\n}';
    }

    return { code, body };
  };

  // Synchronize internal animation with activeStep prop from VisualizerHost
  useEffect(() => {
    const stepNormalized = (activeStep || 0) % 4;

    if (stepNormalized === 0) {
      setStage("handshake");
      setLogMessage(
        "Step 1/4: TCP 3-Way Handshake established (SYN → SYN-ACK → ACK). TLS 1.3 ECDHE cipher negotiated on port 443."
      );
    } else if (stepNormalized === 1) {
      setStage("request");
      setLogMessage(
        `Step 2/4: Serializing and transmitting HTTP ${method} packet to ${endpoint} across network bridge.`
      );
    } else if (stepNormalized === 2) {
      setStage("processing");
      setLogMessage(
        "Step 3/4: API Gateway parsed Authorization Bearer JWT. Router invoked controller logic & queried PostgreSQL database."
      );
    } else if (stepNormalized === 3) {
      const { code, body } = computeResponse(method, endpoint);
      setResponseStatus(code);
      setResponseBody(body);
      setStage("response");
      setLogMessage(
        `Step 4/4: Server streamed HTTP ${code} OK response stream. Client browser received packet, parsed JSON, and mounted UI state.`
      );
    }
  }, [activeStep, method, endpoint]);

  // Manual Trigger: Step through sequence if user clicks "Send HTTP Request"
  const handleSend = () => {
    if (isSending) return;
    setIsSending(true);

    if (onParamChange) {
      onParamChange("activeStep", 0);
      setTimeout(() => {
        onParamChange("activeStep", 1);
        setTimeout(() => {
          onParamChange("activeStep", 2);
          setTimeout(() => {
            onParamChange("activeStep", 3);
            setIsSending(false);
          }, 800);
        }, 800);
      }, 700);
    } else {
      setStage("handshake");
      setLogMessage("1/4: TCP 3-Way Handshake established (SYN → SYN-ACK → ACK) with TLS 1.3 negotiation.");
      setTimeout(() => {
        setStage("request");
        setLogMessage(`2/4: Transmitting HTTP ${method} request packet over wire to server.`);
        setTimeout(() => {
          setStage("processing");
          setLogMessage("3/4: Server received request: validating Auth headers, routing controller, querying DB.");
          setTimeout(() => {
            const { code, body } = computeResponse(method, endpoint);
            setResponseStatus(code);
            setResponseBody(body);
            setStage("response");
            setIsSending(false);
            setLogMessage(`4/4: Response packet returned with HTTP ${code}. Browser parses JSON.`);
          }, 800);
        }, 700);
      }, 600);
    }
  };

  const getStatusBadge = (code: number) => {
    if (code >= 200 && code < 300) return "bg-emerald-950 text-emerald-300 border-emerald-600";
    if (code >= 300 && code < 400) return "bg-cyan-950 text-cyan-300 border-cyan-600";
    if (code >= 400 && code < 500) return "bg-amber-950 text-amber-300 border-amber-600";
    return "bg-rose-950 text-rose-300 border-rose-600";
  };

  // Packet position percentage along track
  const packetPositions = {
    handshake: 12,
    request: 40,
    processing: 72,
    response: 95,
  };
  const currentPacketLeft = packetPositions[stage];

  return (
    <div className="space-y-4 text-slate-200">
      {/* 1. Request Configuration Bar */}
      <div className="flex flex-wrap items-center justify-between gap-3 bg-slate-900/80 p-3 rounded-xl border border-slate-800">
        <div className="flex flex-wrap items-center gap-2 flex-1">
          <select
            value={method}
            onChange={(e) => setMethod(e.target.value as HttpMethod)}
            className="bg-slate-950 text-cyan-400 text-xs px-2.5 py-1.5 rounded-lg border border-slate-700 font-mono font-bold focus:outline-none focus:border-cyan-500"
          >
            <option value="GET">GET</option>
            <option value="POST">POST</option>
            <option value="PUT">PUT</option>
            <option value="DELETE">DELETE</option>
          </select>
          <input
            type="text"
            value={endpoint}
            onChange={(e) => setEndpoint(e.target.value)}
            placeholder="/api/v1/resource"
            className="flex-1 min-w-[200px] bg-slate-950 border border-slate-700 rounded-lg px-2.5 py-1.5 text-xs font-mono text-white focus:outline-none focus:ring-1 focus:ring-cyan-500"
          />
          <button
            onClick={handleSend}
            disabled={isSending}
            className="px-4 py-1.5 bg-gradient-to-r from-cyan-600 to-blue-600 hover:from-cyan-500 hover:to-blue-500 disabled:opacity-50 text-white text-xs font-bold rounded-lg shadow-md transition flex items-center gap-1.5"
          >
            <span>{isSending ? "Transmitting..." : "Send HTTP Request"}</span>
            <span>➔</span>
          </button>
        </div>
      </div>

      {/* 2. Interactive Network Bridge & Animated Packet Track */}
      <div className="bg-slate-900 border border-slate-800 rounded-2xl p-4 sm:p-5 space-y-4 shadow-xl">
        <div className="flex flex-col sm:flex-row items-stretch sm:items-center justify-between gap-4">
          {/* Client Node */}
          <div
            className={`flex items-center gap-3 p-3 rounded-xl border transition-all duration-300 ${
              stage === "handshake" || stage === "response"
                ? "bg-cyan-950/40 border-cyan-500/70 shadow-lg shadow-cyan-950/50"
                : "bg-slate-950/60 border-slate-800"
            }`}
          >
            <div className="w-10 h-10 rounded-xl bg-cyan-950 border border-cyan-800/80 flex items-center justify-center text-xl shrink-0">
              💻
            </div>
            <div>
              <div className="flex items-center gap-1.5">
                <span className="text-xs font-bold text-white">Client Browser</span>
                {stage === "response" && (
                  <span className="w-2 h-2 rounded-full bg-emerald-400 animate-ping" />
                )}
              </div>
              <span className="text-[10px] text-cyan-400 font-mono block">192.168.1.45:5173</span>
              <span className="text-[10px] text-slate-400">Presentation Layer</span>
            </div>
          </div>

          {/* Network Wire Track & Animated Glider */}
          <div className="flex-1 mx-2 sm:mx-4 flex flex-col justify-center relative py-2">
            <div className="flex items-center justify-between text-[10px] font-mono text-slate-400 uppercase tracking-wider mb-2">
              <span className="text-cyan-400 font-bold">Network Wire (TCP/IP &amp; TLS 1.3)</span>
              <span className="text-slate-500">Latency: ~24ms</span>
            </div>

            {/* Glowing Wire Channel */}
            <div className="relative w-full h-4 bg-slate-950 rounded-full border border-slate-800 p-0.5 flex items-center overflow-hidden">
              {/* Active Progress Bar Fill */}
              <div
                className={`h-full rounded-full transition-all ${
                  reducedMotion ? "duration-150" : "duration-700 ease-in-out"
                } ${
                  stage === "handshake"
                    ? "w-1/4 bg-amber-500 shadow-amber-500/50 shadow-md"
                    : stage === "request"
                    ? "w-2/4 bg-cyan-500 shadow-cyan-500/50 shadow-md"
                    : stage === "processing"
                    ? "w-3/4 bg-purple-500 shadow-purple-500/50 shadow-md"
                    : "w-full bg-emerald-500 shadow-emerald-500/50 shadow-md"
                }`}
              />

              {/* Animated Floating Packet Glider */}
              <div
                style={{ left: `${currentPacketLeft}%` }}
                className={`absolute top-1/2 -translate-y-1/2 -translate-x-1/2 pointer-events-none transition-all ${
                  reducedMotion ? "duration-150" : "duration-700 ease-in-out"
                }`}
              >
                <div className="px-2 py-0.5 rounded-full text-[10px] font-mono font-black uppercase tracking-wider shadow-xl flex items-center gap-1 whitespace-nowrap bg-indigo-500 text-white ring-2 ring-indigo-300 animate-pulse">
                  <span>
                    {stage === "handshake"
                      ? "🤝 SYN/ACK"
                      : stage === "request"
                      ? `✉️ ${method}`
                      : stage === "processing"
                      ? "⚡ DB QUERY"
                      : `📦 HTTP ${responseStatus}`}
                  </span>
                </div>
              </div>
            </div>

            {/* Stage Checkpoints */}
            <div className="flex justify-between w-full text-[10px] text-slate-400 font-mono mt-2">
              <button
                onClick={() => onParamChange?.("activeStep", 0)}
                className={`flex items-center gap-1 transition ${
                  stage === "handshake" ? "text-amber-400 font-bold" : "hover:text-slate-200"
                }`}
              >
                <span className="w-1.5 h-1.5 rounded-full bg-amber-500" />
                <span>1. Handshake</span>
              </button>
              <button
                onClick={() => onParamChange?.("activeStep", 1)}
                className={`flex items-center gap-1 transition ${
                  stage === "request" ? "text-cyan-400 font-bold" : "hover:text-slate-200"
                }`}
              >
                <span className="w-1.5 h-1.5 rounded-full bg-cyan-500" />
                <span>2. HTTP Req</span>
              </button>
              <button
                onClick={() => onParamChange?.("activeStep", 2)}
                className={`flex items-center gap-1 transition ${
                  stage === "processing" ? "text-purple-400 font-bold" : "hover:text-slate-200"
                }`}
              >
                <span className="w-1.5 h-1.5 rounded-full bg-purple-500" />
                <span>3. Server/DB</span>
              </button>
              <button
                onClick={() => onParamChange?.("activeStep", 3)}
                className={`flex items-center gap-1 transition ${
                  stage === "response" ? "text-emerald-400 font-bold" : "hover:text-slate-200"
                }`}
              >
                <span className="w-1.5 h-1.5 rounded-full bg-emerald-500" />
                <span>4. HTTP Resp</span>
              </button>
            </div>
          </div>

          {/* Server Node */}
          <div
            className={`flex items-center gap-3 p-3 rounded-xl border transition-all duration-300 ${
              stage === "processing"
                ? "bg-purple-950/40 border-purple-500/70 shadow-lg shadow-purple-950/50"
                : "bg-slate-950/60 border-slate-800"
            }`}
          >
            <div className="w-10 h-10 rounded-xl bg-purple-950 border border-purple-800/80 flex items-center justify-center text-xl shrink-0">
              🖧
            </div>
            <div>
              <div className="flex items-center gap-1.5">
                <span className="text-xs font-bold text-white">API Gateway &amp; DB</span>
                {stage === "processing" && (
                  <span className="w-2 h-2 rounded-full bg-purple-400 animate-ping" />
                )}
              </div>
              <span className="text-[10px] text-purple-400 font-mono block">api.opportunity.internal:443</span>
              <span className="text-[10px] text-slate-400">Node / FastAPI + Postgres</span>
            </div>
          </div>
        </div>
      </div>

      {/* 3. Split View: Outgoing Request vs Incoming Response Packet Inspector */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {/* Outgoing Request Packet */}
        <div
          className={`bg-slate-900 border rounded-2xl p-4 space-y-3 transition-all duration-300 ${
            stage === "request" || stage === "handshake"
              ? "border-cyan-500/60 shadow-lg shadow-cyan-950/30"
              : "border-slate-800"
          }`}
        >
          <div className="flex items-center justify-between border-b border-slate-800 pb-2">
            <span className="text-xs font-bold text-cyan-400 uppercase tracking-wider flex items-center gap-2">
              <span className="w-2 h-2 rounded-full bg-cyan-500" />
              Outgoing Request Packet
            </span>
            <span className="text-[10px] font-mono text-cyan-300 bg-cyan-950/80 px-2 py-0.5 rounded border border-cyan-800">
              TLS 1.3 ENCRYPTED
            </span>
          </div>

          <div className="font-mono text-xs text-slate-300 space-y-1.5 bg-slate-950 p-3 rounded-xl border border-slate-850">
            <div>
              <span className="text-cyan-400 font-bold">{method}</span>{" "}
              <span className="text-white font-semibold">{endpoint}</span>{" "}
              <span className="text-slate-500">HTTP/1.1</span>
            </div>
            <div>
              <span className="text-slate-500">Host:</span> api.opportunity.internal
            </div>
            <div>
              <span className="text-slate-500">User-Agent:</span> OpportunityBrowser/2.0 (x86_64)
            </div>
            <div>
              <span className="text-slate-500">Authorization:</span> Bearer eyJhbGciOiJIUzI1Ni...
            </div>
            <div>
              <span className="text-slate-500">Accept:</span> application/json
            </div>
          </div>

          {(method === "POST" || method === "PUT") && (
            <div className="space-y-1 pt-1">
              <span className="text-[10px] text-slate-400 font-mono uppercase tracking-wider">
                Payload Body (JSON):
              </span>
              <textarea
                value={requestBody}
                onChange={(e) => setRequestBody(e.target.value)}
                rows={3}
                className="w-full bg-slate-950 border border-slate-800 rounded-xl p-2.5 text-xs font-mono text-cyan-300 focus:outline-none focus:border-cyan-500"
              />
            </div>
          )}
        </div>

        {/* Incoming Response Packet */}
        <div
          className={`bg-slate-900 border rounded-2xl p-4 space-y-3 transition-all duration-300 ${
            stage === "response"
              ? "border-emerald-500/60 shadow-lg shadow-emerald-950/30"
              : "border-slate-800"
          }`}
        >
          <div className="flex items-center justify-between border-b border-slate-800 pb-2">
            <span className="text-xs font-bold text-emerald-400 uppercase tracking-wider flex items-center gap-2">
              <span className="w-2 h-2 rounded-full bg-emerald-500" />
              Incoming Response Packet
            </span>
            <span
              className={`px-2 py-0.5 rounded text-xs font-mono font-bold border ${getStatusBadge(
                responseStatus
              )}`}
            >
              HTTP {responseStatus}
            </span>
          </div>

          <div className="font-mono text-xs text-slate-300 space-y-1.5 bg-slate-950 p-3 rounded-xl border border-slate-850">
            <div>
              <span className="text-slate-500">Content-Type:</span> application/json; charset=utf-8
            </div>
            <div>
              <span className="text-slate-500">Server:</span> uvicorn / fastapi (Linux-x86_64)
            </div>
            <div>
              <span className="text-slate-500">X-Response-Time:</span> 24.3ms
            </div>
          </div>

          <div className="space-y-1 pt-1">
            <span className="text-[10px] text-slate-400 font-mono uppercase tracking-wider">
              Response Payload:
            </span>
            <pre className="bg-slate-950 p-3 rounded-xl border border-slate-850 font-mono text-xs text-emerald-300 overflow-x-auto max-h-[140px] leading-relaxed">
              {responseBody || "<Waiting for response packet...>"}
            </pre>
          </div>
        </div>
      </div>

      {/* 4. Terminal Lifecycle Log Banner */}
      <div className="p-3 bg-slate-950 border border-slate-800 rounded-xl text-xs font-mono text-slate-300 flex items-start gap-2.5 shadow-inner">
        <span className="text-cyan-400 font-bold shrink-0 mt-0.5">❯</span>
        <div className="flex-1">
          <span className="text-[10px] uppercase font-bold text-slate-500 block">
            Lifecycle Telemetry Trace
          </span>
          <p className="text-slate-300 mt-0.5 leading-relaxed">{logMessage}</p>
        </div>
      </div>
    </div>
  );
}
