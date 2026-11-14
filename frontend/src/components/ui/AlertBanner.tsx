import React from "react";
import { AlertCircle, AlertTriangle, CheckCircle2, Info, X } from "lucide-react";

export type AlertBannerVariant = "info" | "warning" | "error" | "success";

export interface AlertBannerProps extends React.HTMLAttributes<HTMLDivElement> {
  variant?: AlertBannerVariant;
  title?: string;
  onDismiss?: () => void;
  icon?: React.ReactNode;
}

const variantStyles: Record<
  AlertBannerVariant,
  { container: string; iconClass: string; defaultIcon: React.ReactNode; defaultRole: "alert" | "status" }
> = {
  info: {
    container: "bg-indigo-50/90 border-indigo-200/80 text-indigo-950",
    iconClass: "text-indigo-600",
    defaultIcon: <Info className="w-4 h-4 text-indigo-600 shrink-0 mt-0.5" />,
    defaultRole: "status",
  },
  warning: {
    container: "bg-amber-50/90 border-amber-200/80 text-amber-950",
    iconClass: "text-amber-600",
    defaultIcon: <AlertTriangle className="w-4 h-4 text-amber-600 shrink-0 mt-0.5" />,
    defaultRole: "alert",
  },
  error: {
    container: "bg-rose-50/90 border-rose-200/80 text-rose-950",
    iconClass: "text-rose-600",
    defaultIcon: <AlertCircle className="w-4 h-4 text-rose-600 shrink-0 mt-0.5" />,
    defaultRole: "alert",
  },
  success: {
    container: "bg-emerald-50/90 border-emerald-200/80 text-emerald-950",
    iconClass: "text-emerald-600",
    defaultIcon: <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0 mt-0.5" />,
    defaultRole: "status",
  },
};

export const AlertBanner = React.forwardRef<HTMLDivElement, AlertBannerProps>(
  (
    {
      variant = "info",
      title,
      onDismiss,
      icon,
      className = "",
      children,
      role,
      ...props
    },
    ref
  ) => {
    const config = variantStyles[variant];
    const resolvedRole = role || config.defaultRole;

    return (
      <div
        ref={ref}
        role={resolvedRole}
        className={`p-3.5 sm:p-4 rounded-2xl border text-xs sm:text-sm shadow-xs flex items-start gap-3 ${config.container} ${className}`}
        {...props}
      >
        <div className="shrink-0">{icon || config.defaultIcon}</div>
        <div className="flex-1 min-w-0 leading-relaxed">
          {title && <p className="font-bold mb-0.5 text-slate-900">{title}</p>}
          <div className="text-slate-700">{children}</div>
        </div>
        {onDismiss && (
          <button
            type="button"
            onClick={onDismiss}
            aria-label="Dismiss alert"
            className="shrink-0 p-1 rounded-lg text-slate-400 hover:text-slate-700 hover:bg-black/5 transition-colors"
          >
            <X className="w-4 h-4" />
          </button>
        )}
      </div>
    );
  }
);

AlertBanner.displayName = "AlertBanner";

export default AlertBanner;
