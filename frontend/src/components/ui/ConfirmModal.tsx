import React, { useEffect, useRef, useState } from "react";
import { AlertTriangle, AlertCircle, HelpCircle, X } from "lucide-react";

export type ConfirmModalIntent = "danger" | "warning" | "info";

export interface ConfirmModalProps {
  isOpen: boolean;
  onClose: () => void;
  onConfirm: () => void | Promise<void>;
  title: string;
  description: React.ReactNode;
  confirmLabel?: string;
  cancelLabel?: string;
  intent?: ConfirmModalIntent;
  isLoading?: boolean;
  requiredConfirmationText?: string;
}

const intentIcons: Record<ConfirmModalIntent, React.ReactNode> = {
  danger: <AlertCircle className="w-6 h-6 text-rose-600" />,
  warning: <AlertTriangle className="w-6 h-6 text-amber-600" />,
  info: <HelpCircle className="w-6 h-6 text-indigo-600" />,
};

const intentConfirmBtn: Record<ConfirmModalIntent, string> = {
  danger: "bg-rose-600 hover:bg-rose-700 text-white border-rose-600 focus:ring-rose-500/25",
  warning: "bg-amber-600 hover:bg-amber-700 text-white border-amber-600 focus:ring-amber-500/25",
  info: "bg-indigo-600 hover:bg-indigo-700 text-white border-indigo-600 focus:ring-indigo-500/25",
};

const FOCUSABLE_SELECTOR =
  'button:not([disabled]), [href], input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])';

export function ConfirmModal({
  isOpen,
  onClose,
  onConfirm,
  title,
  description,
  confirmLabel = "Confirm",
  cancelLabel = "Cancel",
  intent = "info",
  isLoading = false,
  requiredConfirmationText,
}: ConfirmModalProps) {
  const [typedConfirmation, setTypedConfirmation] = useState("");
  const modalRef = useRef<HTMLDivElement>(null);
  const cancelBtnRef = useRef<HTMLButtonElement>(null);
  const previousActiveElementRef = useRef<HTMLElement | null>(null);

  // Focus restoration & initial setup when modal opens
  useEffect(() => {
    if (isOpen) {
      previousActiveElementRef.current = document.activeElement as HTMLElement | null;
      setTypedConfirmation("");

      // Prevent background scrolling while modal is active
      const originalOverflow = document.body.style.overflow;
      document.body.style.overflow = "hidden";

      // Focus the cancel button as the safe default
      const focusTimer = setTimeout(() => {
        cancelBtnRef.current?.focus();
      }, 50);

      return () => {
        clearTimeout(focusTimer);
        document.body.style.overflow = originalOverflow;
        // Restore focus to the trigger element when the modal closes
        if (
          previousActiveElementRef.current &&
          typeof previousActiveElementRef.current.focus === "function"
        ) {
          previousActiveElementRef.current.focus();
        }
      };
    }
  }, [isOpen]);

  // Keyboard navigation: Escape key to cancel & Tab focus trap
  useEffect(() => {
    if (!isOpen) return;

    const handleKeyDown = (e: KeyboardEvent) => {
      // Escape closes safely (never confirms)
      if (e.key === "Escape") {
        e.preventDefault();
        if (!isLoading) {
          onClose();
        }
        return;
      }

      // Trap focus within the modal container
      if (e.key === "Tab" && modalRef.current) {
        const focusableElements = Array.from(
          modalRef.current.querySelectorAll<HTMLElement>(FOCUSABLE_SELECTOR)
        );

        if (focusableElements.length === 0) {
          e.preventDefault();
          return;
        }

        const firstElement = focusableElements[0];
        const lastElement = focusableElements[focusableElements.length - 1];

        if (e.shiftKey) {
          // Shift + Tab: if on first element, wrap to last
          if (document.activeElement === firstElement) {
            e.preventDefault();
            lastElement.focus();
          }
        } else {
          // Tab: if on last element, wrap to first
          if (document.activeElement === lastElement) {
            e.preventDefault();
            firstElement.focus();
          }
        }
      }
    };

    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [isOpen, isLoading, onClose]);

  if (!isOpen) return null;

  const isConfirmationSatisfied =
    !requiredConfirmationText || typedConfirmation.trim() === requiredConfirmationText;

  const handleBackdropClick = (e: React.MouseEvent<HTMLDivElement>) => {
    if (e.target === e.currentTarget && !isLoading) {
      onClose();
    }
  };

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-labelledby="confirm-modal-title"
      onClick={handleBackdropClick}
      className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/40 backdrop-blur-xs p-4 animate-in fade-in duration-150"
    >
      <div
        ref={modalRef}
        className="bg-white rounded-3xl border border-slate-200/80 shadow-2xl p-6 sm:p-8 max-w-md w-full space-y-4 animate-in zoom-in-95 duration-150"
      >
        <div className="flex items-start justify-between gap-3">
          <div className="flex items-center gap-3">
            <div className="p-2.5 rounded-2xl bg-slate-50 border border-slate-200/80 shadow-2xs shrink-0">
              {intentIcons[intent]}
            </div>
            <h3 id="confirm-modal-title" className="text-lg font-bold text-slate-900 tracking-tight">
              {title}
            </h3>
          </div>
          <button
            type="button"
            onClick={onClose}
            disabled={isLoading}
            aria-label="Close dialog"
            className="p-1 rounded-lg text-slate-400 hover:text-slate-600 hover:bg-slate-100 transition-colors disabled:opacity-50"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        <div className="text-xs sm:text-sm text-slate-600 leading-relaxed space-y-2">
          {description}
        </div>

        {requiredConfirmationText && (
          <div className="space-y-1.5 pt-2">
            <label className="block text-xs font-semibold text-slate-700">
              Type <strong className="text-slate-900 font-mono">{requiredConfirmationText}</strong> to confirm:
            </label>
            <input
              type="text"
              value={typedConfirmation}
              onChange={(e) => setTypedConfirmation(e.target.value)}
              placeholder={requiredConfirmationText}
              disabled={isLoading}
              className="w-full text-xs sm:text-sm px-3.5 py-2.5 rounded-xl border border-slate-300 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-500 font-mono text-slate-900 bg-white"
            />
          </div>
        )}

        <div className="pt-4 border-t border-slate-100 flex flex-col-reverse sm:flex-row items-center justify-end gap-2.5 sm:gap-3">
          <button
            ref={cancelBtnRef}
            type="button"
            onClick={onClose}
            disabled={isLoading}
            className="w-full sm:w-auto px-4 py-2.5 rounded-xl border border-slate-200 bg-white hover:bg-slate-50 active:bg-slate-100 text-slate-700 font-semibold text-xs transition shadow-xs disabled:opacity-50"
          >
            {cancelLabel}
          </button>
          <button
            type="button"
            onClick={onConfirm}
            disabled={!isConfirmationSatisfied || isLoading}
            className={`w-full sm:w-auto px-5 py-2.5 rounded-xl font-bold text-xs transition shadow-xs border inline-flex items-center justify-center gap-2 disabled:opacity-40 disabled:cursor-not-allowed ${intentConfirmBtn[intent]}`}
          >
            {isLoading && (
              <span className="w-3.5 h-3.5 border-2 border-current border-t-transparent rounded-full animate-spin shrink-0" />
            )}
            <span>{confirmLabel}</span>
          </button>
        </div>
      </div>
    </div>
  );
}

export default ConfirmModal;
