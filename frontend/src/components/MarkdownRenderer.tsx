"use client";

import React from "react";
import { sanitizeHref, isExternalHttpUrl } from "@/lib/safeUrl";

interface MarkdownRendererProps {
  content: string;
  className?: string;
  compact?: boolean;
}

function renderInlineNodes(text: string): React.ReactNode[] {
  // Match inline code (`...`), image links (![alt](url)), markdown links ([label](url)), bold (**...**), or italic (*...*) cleanly without HTML injection
  const tokenRegex = /(`[^`\n]+`|!\[[^\]\n]*\]\([^)\n]+\)|\[[^\]\n]+\]\([^)\n]+\)|\*\*[^*\n]+\*\*|\*[^*\n]+\*)/g;
  const nodes: React.ReactNode[] = [];
  let lastIndex = 0;
  let match: RegExpExecArray | null;
  let keyIdx = 0;

  while ((match = tokenRegex.exec(text)) !== null) {
    if (match.index > lastIndex) {
      nodes.push(text.slice(lastIndex, match.index));
    }
    const token = match[0];
    if (token.startsWith("`") && token.endsWith("`")) {
      nodes.push(
        <code
          key={`md-code-${keyIdx++}`}
          className="px-1.5 py-0.5 mx-0.5 rounded bg-slate-100 border border-slate-200/80 font-mono text-[0.9em] text-indigo-800"
        >
          {token.slice(1, -1)}
        </code>
      );
    } else if (token.startsWith("![")) {
      const imgMatch = token.match(/^!\[([^\]\n]*)\]\(([^)\n]+)\)$/);
      if (imgMatch) {
        const [, altText, rawUrl] = imgMatch;
        const safeSrc = sanitizeHref(rawUrl, { allowRelative: true });
        if (safeSrc) {
          nodes.push(
            <img
              key={`md-img-${keyIdx++}`}
              src={safeSrc}
              alt={altText}
              loading="lazy"
              referrerPolicy="no-referrer"
              className="inline-block max-w-full rounded-lg border border-slate-200 my-1"
            />
          );
        } else {
          nodes.push(
            <span
              key={`md-img-blocked-${keyIdx++}`}
              className="text-xs italic text-slate-500"
            >
              [Blocked unsafe image{altText ? `: ${altText}` : ""}]
            </span>
          );
        }
      } else {
        nodes.push(token);
      }
    } else if (token.startsWith("[")) {
      const linkMatch = token.match(/^\[([^\]\n]+)\]\(([^)\n]+)\)$/);
      if (linkMatch) {
        const [, label, rawUrl] = linkMatch;
        const safeUrl = sanitizeHref(rawUrl, { allowRelative: true });
        if (safeUrl) {
          const external = isExternalHttpUrl(safeUrl);
          nodes.push(
            <a
              key={`md-link-${keyIdx++}`}
              href={safeUrl}
              {...(external ? { target: "_blank", rel: "noopener noreferrer" } : {})}
              className="text-indigo-600 underline hover:text-indigo-800 font-medium"
            >
              {renderInlineNodes(label)}
            </a>
          );
        } else {
          nodes.push(
            <span key={`md-link-blocked-${keyIdx++}`} className="text-slate-600">
              {renderInlineNodes(label)}
            </span>
          );
        }
      } else {
        nodes.push(token);
      }
    } else if (token.startsWith("**") && token.endsWith("**")) {
      nodes.push(
        <strong key={`md-bold-${keyIdx++}`} className="font-bold text-slate-900">
          {renderInlineNodes(token.slice(2, -2))}
        </strong>
      );
    } else if (token.startsWith("*") && token.endsWith("*")) {
      nodes.push(
        <em key={`md-em-${keyIdx++}`} className="italic text-slate-800">
          {renderInlineNodes(token.slice(1, -1))}
        </em>
      );
    }
    lastIndex = match.index + token.length;
  }

  if (lastIndex < text.length) {
    nodes.push(text.slice(lastIndex));
  }
  return nodes;
}

export default function MarkdownRenderer({ content, className = "", compact = false }: MarkdownRendererProps) {
  if (!content || !content.trim()) {
    return null;
  }

  const lines = content.replace(/\r\n/g, "\n").split("\n");
  const blocks: React.ReactNode[] = [];
  let i = 0;
  let blockKey = 0;

  while (i < lines.length) {
    const rawLine = lines[i];
    const trimmed = rawLine.trim();

    if (!trimmed) {
      i++;
      continue;
    }

    // 1. Fenced code block (```lang ... ```)
    if (trimmed.startsWith("```")) {
      const lang = trimmed.slice(3).trim();
      const codeLines: string[] = [];
      i++;
      while (i < lines.length && !lines[i].trim().startsWith("```")) {
        codeLines.push(lines[i]);
        i++;
      }
      if (i < lines.length && lines[i].trim().startsWith("```")) {
        i++;
      }
      blocks.push(
        <div
          key={`md-pre-${blockKey++}`}
          className="rounded-xl border border-slate-200 bg-slate-50 overflow-hidden my-2"
        >
          {lang && (
            <div className="px-3 py-1 bg-slate-100 border-b border-slate-200 text-[10px] font-mono font-bold uppercase text-slate-600">
              {lang}
            </div>
          )}
          <pre className="p-3 font-mono text-xs text-slate-900 overflow-x-auto whitespace-pre">
            <code>{codeLines.join("\n")}</code>
          </pre>
        </div>
      );
      continue;
    }

    // 2. Headings (# .. ####)
    const headingMatch = trimmed.match(/^(#{1,4})\s+(.+)$/);
    if (headingMatch) {
      const level = headingMatch[1].length;
      const headingText = headingMatch[2];
      const headingStyle =
        level === 1
          ? "text-base font-extrabold text-slate-900 mt-3 first:mt-0"
          : level === 2
          ? "text-sm font-bold text-slate-900 mt-3 first:mt-0"
          : "text-xs sm:text-sm font-bold uppercase tracking-wide text-indigo-800 mt-2.5 first:mt-0";
      blocks.push(
        <h4 key={`md-h-${blockKey++}`} className={headingStyle}>
          {renderInlineNodes(headingText)}
        </h4>
      );
      i++;
      continue;
    }

    // 3. Unordered list (- item / * item)
    if (/^[-*]\s+/.test(trimmed)) {
      const listItems: string[] = [];
      while (i < lines.length && /^\s*[-*]\s+/.test(lines[i])) {
        listItems.push(lines[i].trim().replace(/^[-*]\s+/, ""));
        i++;
      }
      blocks.push(
        <ul
          key={`md-ul-${blockKey++}`}
          className={`list-disc pl-5 space-y-1 text-slate-700 ${compact ? "text-xs" : "text-sm"}`}
        >
          {listItems.map((item, idx) => (
            <li key={idx} className="leading-relaxed">
              {renderInlineNodes(item)}
            </li>
          ))}
        </ul>
      );
      continue;
    }

    // 4. Ordered list (1. item)
    if (/^\d+\.\s+/.test(trimmed)) {
      const listItems: string[] = [];
      while (i < lines.length && /^\s*\d+\.\s+/.test(lines[i])) {
        listItems.push(lines[i].trim().replace(/^\d+\.\s+/, ""));
        i++;
      }
      blocks.push(
        <ol
          key={`md-ol-${blockKey++}`}
          className={`list-decimal pl-5 space-y-1 text-slate-700 ${compact ? "text-xs" : "text-sm"}`}
        >
          {listItems.map((item, idx) => (
            <li key={idx} className="leading-relaxed">
              {renderInlineNodes(item)}
            </li>
          ))}
        </ol>
      );
      continue;
    }

    // 5. Paragraph (collect consecutive non-block lines)
    const paraLines: string[] = [];
    while (
      i < lines.length &&
      lines[i].trim() !== "" &&
      !lines[i].trim().startsWith("```") &&
      !/^(#{1,4})\s+/.test(lines[i].trim()) &&
      !/^\s*[-*]\s+/.test(lines[i]) &&
      !/^\s*\d+\.\s+/.test(lines[i])
    ) {
      paraLines.push(lines[i].trim());
      i++;
    }
    if (paraLines.length > 0) {
      blocks.push(
        <p
          key={`md-p-${blockKey++}`}
          className={`text-slate-700 leading-relaxed ${compact ? "text-xs" : "text-sm"}`}
        >
          {renderInlineNodes(paraLines.join(" "))}
        </p>
      );
    }
  }

  return <div className={`space-y-2 ${className}`}>{blocks}</div>;
}
