"use client";

import { useState } from "react";
import { Clock, Send } from "lucide-react";

interface APISimulatorProps {
  starterEndpoint?: string;
  params?: Record<string, any>;
}

export default function APISimulator({
  starterEndpoint = "/api/v1/users",
  params = {},
}: APISimulatorProps) {
  const [method, setMethod] = useState<"GET" | "POST" | "PUT" | "DELETE">("GET");
  const [endpoint, setEndpoint] = useState(starterEndpoint);
  const [requestHeaders, setRequestHeaders] = useState("Authorization: Bearer dev-jwt-token\nContent-Type: application/json");
  const [requestBody, setRequestBody] = useState('{\n  "name": "Alex",\n  "role": "student"\n}');

  const [loading, setLoading] = useState(false);
  const [responseStatus, setResponseStatus] = useState<number | null>(null);
  const [responseHeaders, setResponseHeaders] = useState<string>("");
  const [responseBody, setResponseBody] = useState<string>("");
  const [responseTimeMs, setResponseTimeMs] = useState<number | null>(null);

  const handleSend = () => {
    setLoading(true);
    setResponseStatus(null);

    setTimeout(() => {
      let status = 200;
      let body: any = {};

      const lower = endpoint.toLowerCase();

      if (lower.includes("notfound") || lower.includes("missing")) {
        status = 404;
        body = { error: "Resource not found", code: "NOT_FOUND", path: endpoint };
      } else if (method === "POST") {
        status = 201;
        try {
          const parsed = JSON.parse(requestBody);
          body = {
            id: Math.floor(Math.random() * 9000) + 1000,
            ...parsed,
            created_at: new Date().toISOString(),
          };
        } catch {
          body = { message: "Created", id: 101, created_at: new Date().toISOString() };
        }
      } else if (method === "DELETE") {
        status = 204;
        body = null;
      } else if (method === "PUT") {
        status = 200;
        try {
          body = { message: "Updated", ...JSON.parse(requestBody), updated_at: new Date().toISOString() };
        } catch {
          body = { message: "Updated", updated_at: new Date().toISOString() };
        }
      } else {
        // GET
        if (lower.includes("user")) {
          body = {
            data: [
              { id: 1, name: "Alice Smith", role: "developer", active: true },
              { id: 2, name: "Bob Johnson", role: "designer", active: false },
            ],
            total: 2,
          };
        } else if (lower.includes("course") || lower.includes("student")) {
          body = {
            domain: "Python Developer",
            total_students: 142,
            current_week: 1,
            pacing: "on_track",
          };
        } else {
          body = { message: "Success", endpoint, timestamp: Date.now() };
        }
      }

      setResponseStatus(status);
      setResponseHeaders(
        `content-type: application/json\nx-request-id: req_${Math.random().toString(36).substring(2, 9)}\nx-response-time: ${Math.floor(Math.random() * 20) + 12}ms`
      );
      setResponseBody(body ? JSON.stringify(body, null, 2) : "<204 No Content>");
      setResponseTimeMs(Math.floor(Math.random() * 25) + 15);
      setLoading(false);
    }, 250);
  };

  const getStatusBadge = (code: number) => {
    if (code >= 200 && code < 300) return "bg-emerald-50 text-emerald-800 border-emerald-200";
    if (code >= 400 && code < 500) return "bg-amber-50 text-amber-800 border-amber-200";
    return "bg-rose-50 text-rose-800 border-rose-200";
  };

  return (
    <div className="space-y-4 bg-white border border-slate-200 rounded-xl p-4 text-slate-800 shadow-2xs">
      {/* Request Bar */}
      <div className="flex flex-wrap items-center gap-2">
        <select
          value={method}
          onChange={(e) => setMethod(e.target.value as any)}
          className="bg-slate-50 text-indigo-700 text-xs px-2.5 py-1.5 rounded-lg border border-slate-300 font-mono font-bold focus:outline-none focus:ring-2 focus:ring-indigo-500/20"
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
          placeholder="/api/v1/..."
          className="flex-1 min-w-[200px] bg-white border border-slate-300 rounded-lg px-3 py-1.5 text-xs font-mono text-slate-900 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-500"
        />
        <button
          onClick={handleSend}
          disabled={loading}
          className="px-4 py-1.5 bg-indigo-600 hover:bg-indigo-700 disabled:opacity-50 text-white text-xs font-bold rounded-lg shadow-xs transition inline-flex items-center gap-1.5"
        >
          <span>{loading ? "Sending..." : "Send Request"}</span>
          <Send className="w-3.5 h-3.5" />
        </button>
      </div>

      {/* Request Details Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs font-mono">
        <div>
          <span className="text-[10px] text-slate-500 block mb-1 uppercase font-semibold">Request Headers:</span>
          <textarea
            value={requestHeaders}
            onChange={(e) => setRequestHeaders(e.target.value)}
            rows={2}
            className="w-full bg-slate-50 border border-slate-200 rounded p-2 text-slate-800 text-[11px] focus:outline-none focus:border-indigo-500"
          />
        </div>
        {(method === "POST" || method === "PUT") && (
          <div>
            <span className="text-[10px] text-slate-500 block mb-1 uppercase font-semibold">Request Body (JSON):</span>
            <textarea
              value={requestBody}
              onChange={(e) => setRequestBody(e.target.value)}
              rows={2}
              className="w-full bg-slate-50 border border-slate-200 rounded p-2 text-indigo-800 text-[11px] focus:outline-none focus:border-indigo-500"
            />
          </div>
        )}
      </div>

      {/* Response Panel */}
      {responseStatus !== null && (
        <div className="space-y-2 pt-2 border-t border-slate-200">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <span className={`px-2 py-0.5 rounded text-xs font-mono font-bold border ${getStatusBadge(responseStatus)}`}>
                {responseStatus} {responseStatus === 200 ? "OK" : responseStatus === 201 ? "Created" : responseStatus === 204 ? "No Content" : "Not Found"}
              </span>
              <span className="text-[11px] font-mono text-slate-600 inline-flex items-center gap-1">
                <Clock className="w-3 h-3 text-slate-500" />
                {responseTimeMs}ms
              </span>
            </div>
            <span className="text-[10px] font-mono text-emerald-700 font-medium">Zero external calls (Mock In-Memory)</span>
          </div>

          <pre className="bg-slate-50 border border-slate-200 rounded-lg p-3 text-xs font-mono text-slate-800 max-h-52 overflow-y-auto">
            {responseBody}
          </pre>
        </div>
      )}
    </div>
  );
}
