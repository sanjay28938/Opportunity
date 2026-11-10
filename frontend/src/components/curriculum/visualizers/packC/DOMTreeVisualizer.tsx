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

  const [selectedSelector, setSelectedSelector] = useState("#submit-btn");
  const [highlightedNodeId, setHighlightedNodeId] = useState<string>("node-btn");
  const [bubblingPath, setBubblingPath] = useState<string[]>([]);
  const [logMessage, setLogMessage] = useState(
    "Interactive DOM Tree loaded. Run querySelector, append/remove nodes, or simulate event bubbling."
  );

  const handleQuerySelect = (selector: string) => {
    setSelectedSelector(selector);
    let matchedId = "";
    if (selector === "#submit-btn") matchedId = "node-btn";
    else if (selector === "#content") matchedId = "node-main";
    else if (selector === ".item-list") matchedId = "node-ul";
    else if (selector === "li") matchedId = "node-li-1";
    else if (selector === "header") matchedId = "node-header";

    setHighlightedNodeId(matchedId);
    setBubblingPath([]);
    setLogMessage(`document.querySelector("${selector}") -> Matched <${matchedId}> node.`);
  };

  const handleAppendChild = () => {
    const newItemId = `node-li-${Date.now()}`;
    const newItem: DOMNode = {
      id: newItemId,
      tag: "li",
      text: `Item ${Math.floor(Math.random() * 100)}`,
    };

    const addRecursive = (node: DOMNode): DOMNode => {
      if (node.id === "node-ul") {
        return { ...node, children: [...(node.children || []), newItem] };
      }
      if (node.children) {
        return { ...node, children: node.children.map(addRecursive) };
      }
      return node;
    };

    setDomTree((prev) => addRecursive(prev));
    setHighlightedNodeId(newItemId);
    setLogMessage(`ul.appendChild(document.createElement("li")): Attached new node.`);
  };

  const handleSimulateBubbling = () => {
    // Bubble from button -> main -> body -> html -> document
    const path = ["node-btn", "node-main", "node-body", "node-html", "node-doc"];
    setBubblingPath(path);
    setLogMessage("Event Bubbling: click on <button> bubbles up to <main> -> <body> -> <html> -> document!");
  };

  const handleReset = () => {
    setDomTree({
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
                { id: "node-header", tag: "header", text: "My App" },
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
                    { id: "node-btn", tag: "button", domId: "submit-btn", text: "Save Changes" },
                  ],
                },
              ],
            },
          ],
        },
      ],
    });
    setHighlightedNodeId("node-btn");
    setBubblingPath([]);
    setLogMessage("DOM Tree reset to standard baseline.");
  };

  // Recursive tree renderer
  const renderTree = (node: DOMNode, depth: number = 0) => {
    const isHighlighted = highlightedNodeId === node.id;
    const isBubbling = bubblingPath.includes(node.id);

    return (
      <div key={node.id} className="relative space-y-1.5" style={{ marginLeft: `${depth * 18}px` }}>
        <div
          onClick={() => {
            setHighlightedNodeId(node.id);
            setBubblingPath([]);
            setLogMessage(`Selected <${node.tag}> node.`);
          }}
          className={`flex items-center gap-2 p-1.5 rounded-lg border text-xs font-mono cursor-pointer transition ${
            isHighlighted
              ? "border-cyan-400 bg-cyan-950/60 text-white font-bold ring-1 ring-cyan-500 shadow-md shadow-cyan-950"
              : isBubbling
              ? "border-amber-400 bg-amber-950/60 text-amber-200 animate-pulse"
              : "border-slate-800 bg-slate-950/60 text-slate-300 hover:border-slate-700 hover:bg-slate-900"
          }`}
        >
          <span className="text-cyan-400">&lt;{node.tag}</span>
          {node.domId && <span className="text-amber-300 text-[10px]">id=&quot;{node.domId}&quot;</span>}
          {node.className && <span className="text-purple-300 text-[10px]">class=&quot;{node.className}&quot;</span>}
          <span className="text-cyan-400">&gt;</span>
          {node.text && <span className="text-slate-400 text-[11px] truncate">&quot;{node.text}&quot;</span>}
          {isBubbling && (
            <span className="ml-auto text-[9px] uppercase font-sans font-bold bg-amber-900/80 text-amber-200 px-1.5 py-0.2 rounded">
              Event Bubbles ⬆
            </span>
          )}
        </div>

        {node.children && (
          <div className="border-l border-slate-800 ml-3 pl-1 space-y-1.5">
            {node.children.map((child) => renderTree(child, depth + 1))}
          </div>
        )}
      </div>
    );
  };

  return (
    <div className="space-y-4 text-slate-200">
      {/* Action Bar */}
      <div className="flex flex-wrap items-center justify-between gap-3 bg-slate-900/80 p-3 rounded-xl border border-slate-800">
        <div className="flex flex-wrap items-center gap-2">
          <span className="text-xs text-slate-400 font-semibold uppercase tracking-wider">Selector:</span>
          {(["#submit-btn", "#content", ".item-list", "li", "header"] as const).map((sel) => (
            <button
              key={sel}
              onClick={() => handleQuerySelect(sel)}
              className={`px-2.5 py-1 text-xs rounded-lg font-mono transition ${
                selectedSelector === sel
                  ? "bg-cyan-600 text-white font-bold shadow"
                  : "bg-slate-800 text-slate-400 hover:text-white"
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
          className="px-2.5 py-1 bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs rounded-lg border border-slate-700"
        >
          Reset
        </button>
      </div>

      {/* DOM Tree View */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-4 space-y-2 overflow-x-auto">
        <div className="flex items-center justify-between border-b border-slate-800 pb-2 mb-2">
          <span className="text-xs font-bold text-cyan-400 uppercase tracking-wider">
            Document Object Model (DOM) Tree
          </span>
          <span className="text-[10px] text-slate-400 font-mono">Click any node to inspect</span>
        </div>

        <div className="py-1">{renderTree(domTree)}</div>
      </div>

      {/* Info / Log Footer */}
      <div className="p-2.5 bg-slate-950 border border-slate-800 rounded-lg text-xs font-mono text-slate-400 flex items-center gap-2">
        <span className="text-cyan-400">ℹ</span>
        <span>{logMessage}</span>
      </div>
    </div>
  );
}
