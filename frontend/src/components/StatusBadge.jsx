import React from "react";

const TONE_MAP = {
  online: "border-emerald-500/30 bg-emerald-500/10 text-emerald-300",
  completed: "border-emerald-500/30 bg-emerald-500/10 text-emerald-300",
  success: "border-emerald-500/30 bg-emerald-500/10 text-emerald-300",
  recovered: "border-cyan-500/30 bg-cyan-500/10 text-cyan-200",
  degraded: "border-amber-500/30 bg-amber-500/10 text-amber-200",
  warning: "border-amber-500/30 bg-amber-500/10 text-amber-200",
  partial_failure: "border-amber-500/30 bg-amber-500/10 text-amber-200",
  offline: "border-rose-500/35 bg-rose-500/10 text-rose-300",
  failed: "border-rose-500/35 bg-rose-500/10 text-rose-300",
  error: "border-rose-500/35 bg-rose-500/10 text-rose-300",
  blocked: "border-orange-500/35 bg-orange-500/10 text-orange-300",
  violet: "border-violet-500/35 bg-violet-500/10 text-violet-200",
  blue: "border-blue-500/35 bg-blue-500/10 text-blue-200",
  cyan: "border-cyan-500/35 bg-cyan-500/10 text-cyan-200",
  sample: "border-indigo-400/35 bg-indigo-500/10 text-indigo-200",
  info: "border-slate-500/30 bg-slate-500/10 text-slate-300",
  pending: "border-slate-600/40 bg-slate-700/20 text-slate-300",
  high: "border-rose-500/35 bg-rose-500/10 text-rose-300",
  medium: "border-amber-500/30 bg-amber-500/10 text-amber-200",
  low: "border-cyan-500/30 bg-cyan-500/10 text-cyan-200",
};

const DOT_MAP = {
  online: "bg-emerald-400",
  completed: "bg-emerald-400",
  success: "bg-emerald-400",
  recovered: "bg-cyan-400",
  degraded: "bg-amber-400",
  warning: "bg-amber-400",
  partial_failure: "bg-amber-400",
  offline: "bg-rose-400",
  failed: "bg-rose-400",
  error: "bg-rose-400",
  blocked: "bg-orange-400",
};

export default function StatusBadge({ status = "info", label, showDot = false, className = "" }) {
  const key = String(status).toLowerCase();
  const styles = TONE_MAP[key] || TONE_MAP.info;
  const dotColor = DOT_MAP[key];
  const display = label || String(status).replace(/_/g, " ");

  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-[11px] font-medium capitalize tracking-wide whitespace-nowrap ${styles} ${className}`}
    >
      {showDot && dotColor && <span className={`h-1.5 w-1.5 rounded-full ${dotColor}`} />}
      {display}
    </span>
  );
}
