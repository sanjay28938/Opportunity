"use client";

import { useState } from "react";

interface DOMNode {
  id: string;
  tag: string;
  className?: string;
  domId?: string;
  text?: string;
  children?: DOMNode[];
}

interface DOMTreeVisualizerProps {
  params?: Record<string, any>;
  activeStep?: number;
  reducedMotion?: boolean;
  onParamChange?: (k: string, v: any) => void;
}

export default function DOMTreeVisualizer({
  params = {},
  activeStep = 0,
  reducedMotion = false,
  onParamChange,
}: DOMTreeVisualizerProps) {
  const [domTree, setDomTree] = useState<DOMNode>({
    id: "node-doc",
    tag: "document",
    children: [
      {
        id: "node-html",
        tag: "html",
        children: [
          {
            id: "node-body",
            tag: "body",
            className: "dark-mode",
            children: [
              {
                id: "node-header",
                tag: "header",
                text: "My App",
              },
              {
                id: "node-main",
                tag: "main",
                domId: "content",
                children: [
                  {
                    id: "node-ul",
                    tag: "ul",
                    className: "item-list",
                    children: [
                      { id: "node-li-1", tag: "li", text: "Dashboard" },
                      { id: "node-li-2", tag: "li", text: "Settings" },
                    ],
                  },
                  {
                    id: "node-btn",
                    tag: "button",
                    domId: "submit-btn",
                    text: "Save Changes",
                  },
                ],
              },
            ],
          },
        ],
      },
    ],
  });

  // Single Source of Truth: derive active step directly from activeStep prop
  const effectiveStep = Math.min(Math.max(activeStep ?? 0, 0), 3);

  const stepConfigs = [
    {
      selector: "#submit-btn",
      highlightId: "node-btn",
      bubbling: [] as string[],
      log: "Step 1: document.querySelector('#submit-btn') queries DOM and targets button.",
    },
    {
      selector: ".item-list",
      highlightId: "node-ul",
      bubbling: [] as string[],
      log: "Step 2: document.querySelectorAll('.item-list') scans child nodes and retrieves all matching elements.",
    },
    {
      selector: "li",
      highlightId: "node-li-2",
      bubbling: [] as string[],
      log: "Step 3: ul.appendChild(document.createElement('li')) mutates live DOM tree by injecting a new dynamic node.",
    },
    {
      selector: "click",
      highlightId: "node-btn",
      bubbling: ["node-btn", "node-main", "node-body", "node-html", "node-doc"],
      log: "Step 4: Event Bubbling: Clicking button dispatches event bubbling upward: button -> main -> body -> html -> document.",
    },
  ];

  const cfg = stepConfigs[effectiveStep];
  const selectedSelector = cfg.selector;
  const highlightedNodeId = cfg.highlightId;
  const bubblingPath = cfg.bubbling;
  const logMessage = cfg.log;

  const handleQuerySelect = (selector: string) => {
    const idx = selector === "#submit-btn" ? 0 : selector === ".item-list" ? 1 : 2;
    onParamChange?.("activeStep", idx);
  };

  const handleAppendChild = () => {
    onParamChange?.("activeStep", 2);
  };

  const handleSimulateBubbling = () => {
    onParamChange?.("activeStep", 3);
  };

  const handleReset = () => {
    onParamChange?.("activeStep", 0);
  };

  // Recursive tree renderer
  const renderTree = (node: DOMNode, depth: number = 0) => {
    const isHighlighted = highlightedNodeId === node.id;
    const isBubbling = bubblingPath.includes(node.id);

    return (
      <div key={node.id} className="relative space-y-1.5" style={{ marginLeft: `${depth * 18}px` }}>
        <div
          onClick={() => {
            const step = node.id === "node-btn" ? 0 : node.id === "node-ul" ? 1 : 2;
            onParamChange?.("activeStep", step);
          }}
          className={`flex items-center gap-2 p-1.5 rounded-lg border text-xs font-mono cursor-pointer transition ${
            isHighlighted
              ? "border-cyan-400 bg-cyan-50 text-slate-900 font-bold ring-1 ring-cyan-500 shadow-md shadow-xs"
              : isBubbling
              ? "border-amber-400 bg-amber-50 text-amber-800 animate-pulse"
              : "border-slate-200 bg-slate-50 text-slate-700 hover:border-slate-300 hover:bg-white"
          }`}
        >
          <span className="text-cyan-700">&lt;{node.tag}</span>
          {node.domId && <span className="text-amber-700 text-[10px]">id=&quot;{node.domId}&quot;</span>}
          {node.className && <span className="text-purple-700 text-[10px]">class=&quot;{node.className}&quot;</span>}
          <span className="text-cyan-700">&gt;</span>
          {node.text && <span className="text-slate-600 text-[11px] truncate">&quot;{node.text}&quot;</span>}
          {isBubbling && (
            <span className="ml-auto text-[9px] uppercase font-sans font-bold bg-amber-100 text-amber-800 px-1.5 py-0.2 rounded">
              Event Bubbles ⬆
            </span>
          )}
        </div>

        {node.children && (
          <div className="border-l border-slate-200 ml-3 pl-1 space-y-1.5">
            {node.children.map((child) => renderTree(child, depth + 1))}
          </div>
        )}
      </div>
    );
  };

  return (
    <div className="space-y-4 text-slate-800">
      {/* Action Bar */}
      <div className="flex flex-wrap items-center justify-between gap-3 bg-white p-3 rounded-xl border border-slate-200">
        <div className="flex flex-wrap items-center gap-2">
          <span className="text-xs text-slate-600 font-semibold uppercase tracking-wider">Selector:</span>
          {(["#submit-btn", "#content", ".item-list", "li", "header"] as const).map((sel) => (
            <button
              key={sel}
              onClick={() => handleQuerySelect(sel)}
              className={`px-2.5 py-1 text-xs rounded-lg font-mono transition ${
                selectedSelector === sel
                  ? "bg-cyan-600 text-white font-bold shadow"
                  : "bg-slate-100 text-slate-600 hover:text-slate-900"
              }`}
            >
              {sel}
            </button>
          ))}
          <button
            onClick={handleAppendChild}
            className="px-2.5 py-1 bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-semibold rounded-lg shadow transition"
          >
            + appendChild(li)
          </button>
          <button
            onClick={handleSimulateBubbling}
            className="px-2.5 py-1 bg-amber-600 hover:bg-amber-500 text-white text-xs font-semibold rounded-lg shadow transition"
          >
            🫧 Bubble Event
          </button>
        </div>

        <button
          onClick={handleReset}
          className="px-2.5 py-1 bg-slate-100 hover:bg-slate-200 text-slate-700 text-xs rounded-lg border border-slate-300"
        >
          Reset
        </button>
      </div>

      {/* DOM Tree View */}
      <div className="bg-white border border-slate-200 rounded-xl p-4 space-y-2 overflow-x-auto">
        <div className="flex items-center justify-between border-b border-slate-200 pb-2 mb-2">
          <span className="text-xs font-bold text-cyan-700 uppercase tracking-wider">
            Document Object Model (DOM) Tree
          </span>
          <span className="text-[10px] text-slate-600 font-mono">Click any node to inspect</span>
        </div>

        <div className="py-1">{renderTree(domTree)}</div>
      </div>

      {/* Info / Log Footer */}
      <div className="p-2.5 bg-slate-50 border border-slate-200 rounded-lg text-xs font-mono text-slate-600 flex items-center gap-2">
        <span className="text-cyan-700">ℹ</span>
        <span>{logMessage}</span>
      </div>
    </div>
  );
}
