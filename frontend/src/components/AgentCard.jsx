import React from "react";
import { ArrowRight } from "lucide-react";
import StatusBadge from "./StatusBadge";

const ACCENT_BORDER = {
  violet: "border-violet-500/35 hover:border-violet-400/60",
  blue: "border-blue-500/35 hover:border-blue-400/60",
  cyan: "border-cyan-500/35 hover:border-cyan-400/60",
  emerald: "border-emerald-500/35 hover:border-emerald-400/60",
  amber: "border-amber-500/35 hover:border-amber-400/60",
};

export default function AgentCard({ agent, icon: Icon }) {
  const borderClass = ACCENT_BORDER[agent.accent] || ACCENT_BORDER.violet;
  return (
    <div className={`glass-card flex flex-col justify-between p-5 transition ${borderClass}`}>
      <div>
        <div className="flex items-start justify-between gap-3">
          <div className="flex items-center gap-3">
            {Icon && (
              <div className="flex h-10 w-10 items-center justify-center rounded-xl border border-quantara-border bg-[#0E1426] text-quantara-cyan">
                <Icon className="h-5 w-5" />
              </div>
            )}
            <div>
              <h3 className="text-base font-semibold text-white">{agent.name}</h3>
              <p className="text-xs text-quantara-muted">{agent.role}</p>
            </div>
          </div>
          <StatusBadge status={agent.accent || "violet"} label={agent.id} />
        </div>
        <p className="mt-3 text-sm leading-relaxed text-slate-300">{agent.description}</p>

        <div className="mt-4 grid grid-cols-1 gap-3 border-t border-quantara-border/60 pt-3 sm:grid-cols-2">
          <div>
            <p className="text-[11px] font-semibold uppercase tracking-wider text-quantara-muted">Inputs</p>
            <ul className="mt-1 space-y-1 text-xs text-slate-300">
              {(agent.inputs || []).map((item) => (
                <li key={item}>• {item}</li>
              ))}
            </ul>
          </div>
          <div>
            <p className="text-[11px] font-semibold uppercase tracking-wider text-quantara-muted">Outputs</p>
            <ul className="mt-1 space-y-1 text-xs text-slate-300">
              {(agent.outputs || []).map((item) => (
                <li key={item}>• {item}</li>
              ))}
            </ul>
          </div>
        </div>
      </div>

      <div className="mt-4 flex flex-wrap items-center gap-1.5 border-t border-quantara-border/50 pt-3 text-xs text-quantara-muted">
        <span>Routes to:</span>
        {(agent.next_nodes || []).map((target) => (
          <span
            key={target}
            className="inline-flex items-center gap-1 rounded-md border border-quantara-border bg-[#0D1324] px-2 py-0.5 font-mono text-[11px] text-quantara-cyan"
          >
            <ArrowRight className="h-3 w-3" />
            {target}
          </span>
        ))}
      </div>
    </div>
  );
}
