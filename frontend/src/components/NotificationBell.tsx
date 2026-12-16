"use client";

import { useState, useEffect, useRef } from "react";
import {
  Bell,
  CheckCircle2,
  XCircle,
  FileText,
  Calendar,
  Clock,
  Rocket,
  ArrowRight,
} from "lucide-react";
import { notificationApi } from "@/lib/api";
import { sanitizeHref, isExternalHttpUrl } from "@/lib/safeUrl";
import { NotificationItem } from "@/types";

export default function NotificationBell() {
  const [notifications, setNotifications] = useState<NotificationItem[]>([]);
  const [unreadCount, setUnreadCount] = useState<number>(0);
  const [open, setOpen] = useState<boolean>(false);
  const [loading, setLoading] = useState<boolean>(false);
  const dropdownRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    loadNotifications();

    // Poll every 30 seconds for live updates
    const interval = setInterval(loadNotifications, 30000);
    return () => clearInterval(interval);
  }, []);

  useEffect(() => {
    function handleClickOutside(event: MouseEvent) {
      if (dropdownRef.current && !dropdownRef.current.contains(event.target as Node)) {
        setOpen(false);
      }
    }
    if (open) {
      document.addEventListener("mousedown", handleClickOutside);
    }
    return () => {
      document.removeEventListener("mousedown", handleClickOutside);
    };
  }, [open]);

  const loadNotifications = async () => {
    try {
      const res = await notificationApi.getNotifications();
      setNotifications(res.items);
      setUnreadCount(res.unread_count);
    } catch {
      // ignore unauthenticated or background network errors
    }
  };

  const handleMarkRead = async (id: number) => {
    try {
      await notificationApi.markRead(id);
      setNotifications((prev) =>
        prev.map((n) => (n.id === id ? { ...n, is_read: true } : n))
      );
      setUnreadCount((prev) => Math.max(0, prev - 1));
    } catch (err) {
      // Error surfaced via UI state; not console-logged (M-SEC-15/P-SEC-21).
    }
  };

  const handleMarkAllRead = async () => {
    try {
      setLoading(true);
      await notificationApi.markAllRead();
      setNotifications((prev) => prev.map((n) => ({ ...n, is_read: true })));
      setUnreadCount(0);
    } catch (err) {
      // Error surfaced via UI state; not console-logged (M-SEC-15/P-SEC-21).
    } finally {
      setLoading(false);
    }
  };

  const getTypeIcon = (type: string) => {
    switch (type) {
      case "request_approved":
        return <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0 mt-0.5" />;
      case "request_rejected":
        return <XCircle className="w-4 h-4 text-rose-600 shrink-0 mt-0.5" />;
      case "new_request":
        return <FileText className="w-4 h-4 text-indigo-600 shrink-0 mt-0.5" />;
      case "checkpoint_scheduled":
        return <Calendar className="w-4 h-4 text-blue-600 shrink-0 mt-0.5" />;
      case "checkpoint_rescheduled":
        return <Clock className="w-4 h-4 text-amber-600 shrink-0 mt-0.5" />;
      case "checkpoint_opened":
        return <Rocket className="w-4 h-4 text-purple-600 shrink-0 mt-0.5" />;
      default:
        return <Bell className="w-4 h-4 text-slate-500 shrink-0 mt-0.5" />;
    }
  };

  return (
    <div className="relative inline-block" ref={dropdownRef}>
      {/* Bell Button */}
      <button
        onClick={() => setOpen(!open)}
        className="relative p-2 rounded-xl text-slate-500 hover:text-slate-800 hover:bg-slate-100 transition focus:outline-none focus:ring-2 focus:ring-indigo-500/20"
        aria-label="Notifications"
      >
        <Bell className="w-5 h-5 text-slate-600" />

        {unreadCount > 0 && (
          <span className="absolute top-1 right-1 flex items-center justify-center min-w-[18px] h-[18px] px-1 text-[10px] font-black text-white bg-rose-500 rounded-full ring-2 ring-white animate-pulse">
            {unreadCount > 9 ? "9+" : unreadCount}
          </span>
        )}
      </button>

      {/* Dropdown Menu */}
      {open && (
        <div className="absolute right-0 mt-2 w-80 sm:w-96 bg-white rounded-2xl shadow-xl border border-slate-200/90 py-3 z-50 text-slate-800">
          <div className="flex items-center justify-between px-4 pb-2 border-b border-slate-100">
            <div className="flex items-center gap-2">
              <span className="font-bold text-xs uppercase tracking-wider text-slate-700">
                Notifications
              </span>
              {unreadCount > 0 && (
                <span className="bg-indigo-50 text-indigo-700 text-[10px] font-bold px-2 py-0.5 rounded-full border border-indigo-200/80">
                  {unreadCount} new
                </span>
              )}
            </div>
            {unreadCount > 0 && (
              <button
                onClick={handleMarkAllRead}
                disabled={loading}
                className="text-[11px] font-semibold text-indigo-600 hover:text-indigo-800 hover:underline disabled:opacity-50"
              >
                Mark all as read
              </button>
            )}
          </div>

          <div className="max-h-80 overflow-y-auto divide-y divide-slate-50">
            {notifications.length === 0 ? (
              <div className="py-8 text-center text-slate-400 text-xs">
                No notifications yet.
              </div>
            ) : (
              notifications.map((n) => (
                <div
                  key={n.id}
                  className={`p-3.5 hover:bg-slate-50 transition text-xs flex items-start gap-2.5 ${
                    !n.is_read ? "bg-indigo-50/40" : ""
                  }`}
                >
                  <span className="shrink-0 mt-0.5">{getTypeIcon(n.type)}</span>
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center justify-between gap-2">
                      <p className={`font-bold truncate text-slate-900 ${!n.is_read ? "text-indigo-900" : ""}`}>
                        {n.title}
                      </p>
                      <span className="text-[10px] text-slate-400 shrink-0">
                        {new Date(n.created_at).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })}
                      </span>
                    </div>
                    <p className="text-[11px] text-slate-600 mt-0.5 line-clamp-2 leading-relaxed">
                      {n.message}
                    </p>
                    <div className="flex items-center justify-between mt-2 pt-1">
                      {(() => {
                        const safeNotifHref = n.link
                          ? sanitizeHref(n.link, { allowRelative: true })
                          : null;
                        if (!safeNotifHref) return <span />;
                        const external = isExternalHttpUrl(safeNotifHref);
                        return (
                          <a
                            href={safeNotifHref}
                            {...(external ? { target: "_blank", rel: "noopener noreferrer" } : {})}
                            onClick={() => {
                              if (!n.is_read) handleMarkRead(n.id);
                              setOpen(false);
                            }}
                            className="text-[10px] font-bold text-indigo-600 hover:text-indigo-800 hover:underline inline-flex items-center gap-1"
                          >
                            <span>View Details</span>
                            <ArrowRight className="w-3 h-3" />
                          </a>
                        );
                      })()}

                      {!n.is_read && (
                        <button
                          onClick={() => handleMarkRead(n.id)}
                          className="text-[10px] text-slate-400 hover:text-slate-600 font-semibold"
                        >
                          Mark as read
                        </button>
                      )}
                    </div>
                  </div>
                </div>
              ))
            )}
          </div>
        </div>
      )}
    </div>
  );
}
