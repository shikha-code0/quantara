import React from "react";
import { AlertCircle, CheckCircle2, Info, RefreshCw, ShieldAlert, Zap } from "lucide-react";
import StatusBadge from "./StatusBadge";

const EVENT_ICON = {
  plan: Info,
  tool_call: CheckCircle2,
  chaos: Zap,
  failure: AlertCircle,
  retry: RefreshCw,
  recovery: RefreshCw,
  monitor: ShieldAlert,
  evaluation: CheckCircle2,
};

const ICON_COLOR = {
  success: "text-emerald-400 border-emerald-500/30 bg-emerald-500/10",
  recovered: "text-cyan-300 border-cyan-500/30 bg-cyan-500/10",
  warning: "text-amber-300 border-amber-500/30 bg-amber-500/10",
  error: "text-rose-300 border-rose-500/35 bg-rose-500/10",
  info: "text-blue-300 border-blue-500/30 bg-blue-500/10",
};

export default function ActivityTimeline({ events = [], maxHeight = "440px" }) {
  const safeEvents = Array.isArray(events) ? events : [];
  if (safeEvents.length === 0) {
    return <p className="text-sm text-quantara-muted">No execution events recorded yet.</p>;
  }

  return (
    <div className="space-y-3 overflow-y-auto pr-1" style={{ maxHeight }}>
      {safeEvents.map((evt, idx) => {
        const Icon = EVENT_ICON[evt.event_type] || Info;
        const iconStyle = ICON_COLOR[evt.status] || ICON_COLOR.info;
        return (
          <div
            key={`${evt.id || idx}-${evt.step_number}`}
            className="relative flex gap-3 rounded-xl border border-quantara-border/70 bg-[#0D1324]/75 p-3.5 transition hover:border-quantara-violet/35"
          >
            <div className={`mt-0.5 flex h-8 w-8 shrink-0 items-center justify-center rounded-lg border ${iconStyle}`}>
              <Icon className="h-4 w-4" />
            </div>
            <div className="min-w-0 flex-1">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div className="flex flex-wrap items-center gap-2">
                  <span className="font-mono text-[11px] font-semibold text-quantara-muted">
                    STEP {evt.step_number}
                  </span>
                  <span className="text-xs font-semibold text-white">{evt.agent_name}</span>
                  {evt.task_id && (
                    <span className="rounded bg-white/5 px-1.5 py-0.5 font-mono text-[10px] text-quantara-cyan">
                      {evt.task_id}
                    </span>
                  )}
                </div>
                <StatusBadge status={evt.status} label={evt.event_type.replace(/_/g, " ")} />
              </div>
              <p className="mt-1.5 text-xs leading-relaxed text-slate-300">{evt.message}</p>
            </div>
          </div>
        );
      })}
    </div>
  );
}
