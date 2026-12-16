"use client";

import { useCallback, useEffect, useState } from "react";
import { admissionApi } from "@/lib/api";
import { College, CollegeAccessOverviewResponse } from "@/types";
import AlertBanner from "@/components/ui/AlertBanner";
import Button from "@/components/ui/Button";
import {
  Calendar,
  CheckCircle2,
  Clock,
  Layers,
  Lock,
  ScrollText,
  Sliders,
  Unlock,
} from "lucide-react";

export default function CollegeAccessSection({ colleges }: { colleges: College[] }) {
  const [selectedCollegeId, setSelectedCollegeId] = useState<number>(colleges[0]?.id || 1);
  const [overview, setOverview] = useState<CollegeAccessOverviewResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [busyKey, setBusyKey] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [successMsg, setSuccessMsg] = useState<string | null>(null);
  const [selectedDomainForSets, setSelectedDomainForSets] = useState<number | null>(null);
  const [scheduleTarget, setScheduleTarget] = useState<{ domainId: number; setNumber: number } | null>(
    null
  );
  const [scheduleDatetime, setScheduleDatetime] = useState("");

  useEffect(() => {
    if (colleges.length > 0 && !colleges.some((c) => c.id === selectedCollegeId)) {
      setSelectedCollegeId(colleges[0].id);
    }
  }, [colleges, selectedCollegeId]);

  const loadAccess = useCallback(async () => {
    if (!selectedCollegeId) return;
    try {
      setLoading(true);
      setError(null);
      const res = await admissionApi.getCollegeAccessOverview(selectedCollegeId);
      setOverview(res);
      const firstActive = res.domains.find((d) => d.is_enrollable);
      if (
        firstActive &&
        (!selectedDomainForSets || !res.domains.some((d) => d.domain_id === selectedDomainForSets))
      ) {
        setSelectedDomainForSets(firstActive.domain_id);
      }
    } catch (err: any) {
      setError(err?.message || "Failed to load college domain and set access.");
    } finally {
      setLoading(false);
    }
  }, [selectedCollegeId, selectedDomainForSets]);

  useEffect(() => {
    loadAccess();
  }, [loadAccess]);

  const handleToggleDomain = async (domainId: number, nextEnabled: boolean, domainName: string) => {
    try {
      setBusyKey(`domain-${domainId}`);
      setError(null);
      setSuccessMsg(null);
      await admissionApi.toggleCollegeDomain(selectedCollegeId, domainId, nextEnabled);
      setSuccessMsg(
        `${nextEnabled ? "Enabled" : "Disabled"} ${domainName} for ${overview?.college_name || "college"}.`
      );
      await loadAccess();
    } catch (err: any) {
      setError(err?.message || "Failed to update college domain access.");
    } finally {
      setBusyKey(null);
    }
  };

  const handleReleaseNextSet = async (domainId: number, domainName: string) => {
    try {
      setBusyKey(`release-next-${domainId}`);
      setError(null);
      setSuccessMsg(null);
      const res = await admissionApi.releaseNextSetForCollege(selectedCollegeId, domainId);
      setSuccessMsg(
        `Unlocked Set ${res.set_number} (${domainName}) for ${overview?.college_name || "selected college"} only.`
      );
      await loadAccess();
    } catch (err: any) {
      setError(err?.message || "Failed to release next set.");
    } finally {
      setBusyKey(null);
    }
  };

  const handleSetState = async (
    domainId: number,
    setNumber: number,
    statusVal: "unlocked" | "locked" | "scheduled",
    scheduledAt?: string | null
  ) => {
    try {
      setBusyKey(`set-${domainId}-${setNumber}`);
      setError(null);
      setSuccessMsg(null);
      await admissionApi.updateCollegeSetRelease(selectedCollegeId, domainId, setNumber, {
        status: statusVal,
        scheduled_release_at: scheduledAt || null,
      });
      setSuccessMsg(
        `Updated Set ${setNumber} to '${statusVal}' for ${overview?.college_name || "selected college"}.`
      );
      setScheduleTarget(null);
      setScheduleDatetime("");
      await loadAccess();
    } catch (err: any) {
      setError(err?.message || "Failed to update learning set release state.");
    } finally {
      setBusyKey(null);
    }
  };

  const setsForDomain = (overview?.sets || []).filter(
    (s) => !selectedDomainForSets || s.domain_id === selectedDomainForSets
  );
  const activeDomainObj = overview?.domains.find((d) => d.domain_id === selectedDomainForSets);

  return (
    <div className="bg-white rounded-3xl border border-slate-200/80 shadow-xs p-6 space-y-6">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 pb-4 border-b border-slate-100">
        <div>
          <div className="flex items-center gap-2 mb-1">
            <Sliders className="w-4 h-4 text-indigo-600" />
            <span className="text-xs font-mono font-bold uppercase tracking-wider text-indigo-600">
              Campus Curriculum Control
            </span>
          </div>
          <h2 className="text-lg font-bold text-slate-900">
            College-Specific Domain Enablement &amp; Learning Set Releases
          </h2>
          <p className="text-xs text-slate-500 mt-0.5">
            Releases and domain toggles apply strictly to the selected college. Releasing a set for one campus never unlocks other colleges.
          </p>
        </div>

        <div className="min-w-[240px]">
          <label className="block text-[11px] font-bold uppercase tracking-wider text-slate-500 mb-1">
            Target Institution
          </label>
          <select
            value={selectedCollegeId}
            onChange={(e) => setSelectedCollegeId(Number(e.target.value))}
            className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-sm font-semibold text-slate-900 focus:bg-white focus:outline-none focus:ring-2 focus:ring-indigo-500/30"
          >
            {colleges.map((c) => (
              <option key={c.id} value={c.id}>
                {c.name} ({c.college_code})
              </option>
            ))}
          </select>
        </div>
      </div>

      {error && (
        <AlertBanner variant="error" onDismiss={() => setError(null)}>
          {error}
        </AlertBanner>
      )}
      {successMsg && (
        <AlertBanner variant="success" onDismiss={() => setSuccessMsg(null)}>
          {successMsg}
        </AlertBanner>
      )}

      {loading || !overview ? (
        <div className="py-10 text-center text-sm text-slate-500">
          Loading college access policy...
        </div>
      ) : (
        <div className="space-y-6">
          {/* Domains grid */}
          <div>
            <h3 className="text-xs font-bold uppercase tracking-wider text-slate-500 mb-3">
              Domains for {overview.college_name}
            </h3>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
              {overview.domains.map((dom) => {
                const isBusy = busyKey === `domain-${dom.domain_id}`;
                return (
                  <div
                    key={dom.domain_id}
                    className={`p-4 rounded-2xl border transition ${
                      dom.college_enabled
                        ? "bg-white border-slate-200"
                        : "bg-slate-50 border-slate-200/80 opacity-85"
                    }`}
                  >
                    <div className="flex items-start justify-between gap-2">
                      <div>
                        <div className="font-bold text-sm text-slate-900">{dom.domain_name}</div>
                        <span
                          className={`inline-block mt-1 px-2 py-0.5 rounded-full text-[10px] font-bold border ${
                            !dom.is_enrollable
                              ? "bg-amber-50 text-amber-800 border-amber-200"
                              : dom.college_enabled
                              ? "bg-emerald-50 text-emerald-700 border-emerald-200"
                              : "bg-slate-100 text-slate-600 border-slate-300"
                          }`}
                        >
                          {!dom.is_enrollable
                            ? dom.registry_status
                            : dom.college_enabled
                            ? "Enabled for Campus"
                            : "Disabled for Campus"}
                        </span>
                      </div>

                      {dom.is_enrollable && (
                        <Button
                          size="sm"
                          variant={dom.college_enabled ? "outline" : "primary"}
                          isLoading={isBusy}
                          onClick={() =>
                            handleToggleDomain(dom.domain_id, !dom.college_enabled, dom.domain_name)
                          }
                        >
                          {dom.college_enabled ? "Disable" : "Enable"}
                        </Button>
                      )}
                    </div>
                  </div>
                );
              })}
            </div>
          </div>

          {/* Learning set releases */}
          <div className="p-5 rounded-2xl bg-slate-50 border border-slate-200/80 space-y-4">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
              <div>
                <h3 className="text-sm font-bold text-slate-900 flex items-center gap-2">
                  <Layers className="w-4 h-4 text-indigo-600" />
                  <span>Learning Set Releases ({overview.college_name})</span>
                </h3>
                <p className="text-xs text-slate-500 mt-0.5">
                  Control Sets 1 to 4 independently per domain for this college.
                </p>
              </div>

              <div className="flex flex-wrap items-center gap-2">
                <select
                  value={selectedDomainForSets ?? ""}
                  onChange={(e) => setSelectedDomainForSets(Number(e.target.value))}
                  className="rounded-xl border border-slate-200 bg-white px-3 py-1.5 text-xs font-semibold text-slate-800"
                >
                  {overview.domains
                    .filter((d) => d.is_enrollable)
                    .map((d) => (
                      <option key={d.domain_id} value={d.domain_id}>
                        {d.domain_name}
                      </option>
                    ))}
                </select>
                {activeDomainObj && (
                  <Button
                    size="sm"
                    variant="primary"
                    isLoading={busyKey === `release-next-${activeDomainObj.domain_id}`}
                    onClick={() =>
                      handleReleaseNextSet(activeDomainObj.domain_id, activeDomainObj.domain_name)
                    }
                    leftIcon={<Unlock className="w-3.5 h-3.5" />}
                  >
                    Release Next Set
                  </Button>
                )}
              </div>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
              {setsForDomain.map((item) => {
                const isBusy = busyKey === `set-${item.domain_id}-${item.set_number}`;
                const badgeClass =
                  item.effective_unlocked
                    ? "bg-emerald-50 text-emerald-700 border-emerald-200"
                    : item.status === "scheduled"
                    ? "bg-amber-50 text-amber-800 border-amber-200"
                    : "bg-slate-100 text-slate-700 border-slate-200";
                const StatusIcon = item.effective_unlocked
                  ? CheckCircle2
                  : item.status === "scheduled"
                  ? Clock
                  : Lock;

                return (
                  <div
                    key={`${item.domain_id}-${item.set_number}`}
                    className="p-4 rounded-2xl bg-white border border-slate-200 space-y-3"
                  >
                    <div className="flex items-center justify-between">
                      <span className="font-extrabold text-sm text-slate-900">
                        Set {item.set_number}
                      </span>
                      <span
                        className={`inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-bold border uppercase ${badgeClass}`}
                      >
                        <StatusIcon className="w-3 h-3" />
                        <span>{item.effective_unlocked ? "Unlocked" : item.status}</span>
                      </span>
                    </div>

                    {item.scheduled_release_at && !item.effective_unlocked && (
                      <div className="text-[11px] text-amber-700 flex items-center gap-1">
                        <Calendar className="w-3 h-3 shrink-0" />
                        <span>{new Date(item.scheduled_release_at).toLocaleString()}</span>
                      </div>
                    )}

                    <div className="flex flex-wrap gap-1.5 pt-1">
                      {!item.effective_unlocked ? (
                        <Button
                          size="sm"
                          variant="primary"
                          disabled={isBusy}
                          isLoading={isBusy}
                          onClick={() => handleSetState(item.domain_id, item.set_number, "unlocked")}
                          leftIcon={<Unlock className="w-3 h-3" />}
                        >
                          Unlock
                        </Button>
                      ) : (
                        <Button
                          size="sm"
                          variant="secondary"
                          disabled={isBusy}
                          isLoading={isBusy}
                          onClick={() => handleSetState(item.domain_id, item.set_number, "locked")}
                          leftIcon={<Lock className="w-3 h-3" />}
                        >
                          Lock
                        </Button>
                      )}
                      <Button
                        size="sm"
                        variant="outline"
                        disabled={isBusy}
                        onClick={() => {
                          setScheduleTarget({ domainId: item.domain_id, setNumber: item.set_number });
                          setScheduleDatetime("");
                        }}
                        leftIcon={<Calendar className="w-3 h-3" />}
                      >
                        Schedule
                      </Button>
                    </div>
                  </div>
                );
              })}
            </div>

            {scheduleTarget && (
              <div className="p-4 rounded-xl bg-white border border-indigo-200 flex flex-col sm:flex-row sm:items-end gap-3">
                <div className="flex-1">
                  <label className="block text-xs font-bold text-slate-800 mb-1">
                    Schedule Set {scheduleTarget.setNumber} Unlock Time (ISO / Local)
                  </label>
                  <input
                    type="datetime-local"
                    value={scheduleDatetime}
                    onChange={(e) => setScheduleDatetime(e.target.value)}
                    className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-1.5 text-sm text-slate-900"
                  />
                </div>
                <div className="flex gap-2">
                  <Button
                    size="sm"
                    variant="secondary"
                    onClick={() => setScheduleTarget(null)}
                  >
                    Cancel
                  </Button>
                  <Button
                    size="sm"
                    variant="primary"
                    disabled={!scheduleDatetime}
                    onClick={() =>
                      handleSetState(
                        scheduleTarget.domainId,
                        scheduleTarget.setNumber,
                        "scheduled",
                        new Date(scheduleDatetime).toISOString()
                      )
                    }
                  >
                    Save Schedule
                  </Button>
                </div>
              </div>
            )}
          </div>

          {/* Audit history */}
          <div>
            <h3 className="text-xs font-bold uppercase tracking-wider text-slate-500 mb-2 flex items-center gap-1.5">
              <ScrollText className="w-3.5 h-3.5 text-indigo-600" />
              <span>Access &amp; Release Audit History ({overview.history.length})</span>
            </h3>
            {overview.history.length === 0 ? (
              <p className="text-xs text-slate-400 italic py-2">
                No access changes recorded for this college yet.
              </p>
            ) : (
              <div className="space-y-1.5 max-h-56 overflow-y-auto">
                {overview.history.map((h) => (
                  <div
                    key={h.id}
                    className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 px-3 py-2 rounded-xl bg-slate-50 border border-slate-100 text-xs"
                  >
                    <div className="flex flex-wrap items-center gap-2">
                      <span className="font-mono font-bold text-[10px] uppercase px-2 py-0.5 rounded bg-indigo-50 text-indigo-700 border border-indigo-100">
                        {h.action}
                      </span>
                      <span className="font-semibold text-slate-800">{h.actor_email || "system"}</span>
                      {h.details_json?.domain_name && (
                        <span className="text-slate-600">{String(h.details_json.domain_name)}</span>
                      )}
                      {h.details_json?.set_number && (
                        <span className="text-slate-600 font-mono">
                          Set {String(h.details_json.set_number)}
                        </span>
                      )}
                    </div>
                    <span className="text-[11px] text-slate-400 shrink-0">
                      {new Date(h.created_at).toLocaleString()}
                    </span>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
