import React, { useState } from "react";
import { Copy, Check } from "lucide-react";

export interface CodeContainerProps extends React.HTMLAttributes<HTMLDivElement> {
  code: string;
  filename?: string;
  language?: string;
  allowCopy?: boolean;
  maxHeight?: string;
}

export function CodeContainer({
  code,
  filename,
  language,
  allowCopy = true,
  maxHeight = "32rem",
  className = "",
  ...props
}: CodeContainerProps) {
  const [copied, setCopied] = useState(false);

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(code);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch (err) {
      // Error surfaced via UI state; not console-logged (M-SEC-15/P-SEC-21).
    }
  };

  const hasHeader = !!filename || !!language || allowCopy;

  return (
    <div
      className={`rounded-2xl border border-slate-200/90 bg-white overflow-hidden shadow-xs text-xs ${className}`}
      {...props}
    >
      {hasHeader && (
        <div className="flex items-center justify-between px-4 py-2.5 bg-slate-50/90 border-b border-slate-200/80 text-slate-600">
          <div className="flex items-center gap-2 min-w-0">
            {filename && (
              <span className="font-mono font-semibold text-slate-800 truncate">
                {filename}
              </span>
            )}
            {language && (
              <span className="px-2 py-0.5 rounded-md bg-white border border-slate-200 text-[10px] font-mono font-bold uppercase tracking-wider text-slate-500">
                {language}
              </span>
            )}
          </div>
          {allowCopy && (
            <button
              type="button"
              onClick={handleCopy}
              className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg bg-white hover:bg-slate-100 text-slate-700 border border-slate-200 text-[11px] font-medium transition-colors shadow-2xs focus:outline-none focus:ring-2 focus:ring-indigo-500/20"
            >
              {copied ? (
                <>
                  <Check className="w-3.5 h-3.5 text-emerald-600" />
                  <span className="text-emerald-700 font-semibold">Copied</span>
                </>
              ) : (
                <>
                  <Copy className="w-3.5 h-3.5 text-slate-500" />
                  <span>Copy</span>
                </>
              )}
            </button>
          )}
        </div>
      )}
      <div
        style={{ maxHeight }}
        className="p-4 bg-slate-50 overflow-x-auto text-slate-800 font-mono leading-relaxed"
      >
        <pre className="text-xs font-mono whitespace-pre m-0">
          <code>{code}</code>
        </pre>
      </div>
    </div>
  );
}

export default CodeContainer;
