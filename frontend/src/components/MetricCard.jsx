import React from "react";

const ACCENTS = {
  violet: "from-violet-500/20 to-violet-500/0 text-violet-300 border-violet-500/25",
  blue: "from-blue-500/20 to-blue-500/0 text-blue-300 border-blue-500/25",
  cyan: "from-cyan-500/20 to-cyan-500/0 text-cyan-300 border-cyan-500/25",
  emerald: "from-emerald-500/20 to-emerald-500/0 text-emerald-300 border-emerald-500/25",
  amber: "from-amber-500/20 to-amber-500/0 text-amber-300 border-amber-500/25",
  rose: "from-rose-500/20 to-rose-500/0 text-rose-300 border-rose-500/25",
};

export default function MetricCard({
  label,
  value,
  sublabel,
  icon: Icon,
  accent = "violet",
  badge,
}) {
  const accentStyle = ACCENTS[accent] || ACCENTS.violet;
  return (
    <div className="glass-card-hover relative overflow-hidden p-5">
      <div
        className={`pointer-events-none absolute inset-x-0 top-0 h-16 bg-gradient-to-b opacity-60 ${accentStyle}`}
      />
      <div className="relative flex items-start justify-between gap-3">
        <div>
          <p className="text-xs font-medium uppercase tracking-wider text-quantara-muted">{label}</p>
          <p className="mt-2 text-3xl font-bold tracking-tight text-white tabular-nums">{value}</p>
          {sublabel && <p className="mt-1.5 text-xs text-quantara-muted">{sublabel}</p>}
        </div>
        {Icon && (
          <div className={`flex h-10 w-10 shrink-0 items-center justify-center rounded-xl border bg-[#0D1324]/80 ${accentStyle}`}>
            <Icon className="h-5 w-5" />
          </div>
        )}
      </div>
      {badge && <div className="relative mt-3">{badge}</div>}
    </div>
  );
}
