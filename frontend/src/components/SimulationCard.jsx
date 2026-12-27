import React from "react";
import { ArrowUpRight, ShieldAlert, CheckCircle2 } from "lucide-react";
import StatusBadge from "./StatusBadge";

export default function SimulationCard({ sim, onOpen }) {
  const agentLabel = sim.agent_type === "recovery_enabled" ? "Recovery-Enabled" : "Baseline";
  return (
    <div className="glass-card-hover flex flex-col justify-between gap-3 p-4">
      <div className="flex items-start justify-between gap-3">
        <div className="min-w-0">
          <div className="flex flex-wrap items-center gap-2">
            <StatusBadge status={sim.status} showDot />
            <StatusBadge status={sim.agent_type === "recovery_enabled" ? "cyan" : "info"} label={agentLabel} />
            {sim.is_sample && <StatusBadge status="sample" label="Sample Run" />}
          </div>
          <h3 className="mt-2 truncate text-sm font-semibold text-white">{sim.objective}</h3>
          <p className="mt-0.5 text-xs text-quantara-muted">
            Difficulty: <span className="capitalize text-slate-300">{sim.difficulty}</span> ·{" "}
            {sim.completed_tasks}/{sim.total_tasks} tasks
          </p>
        </div>
        <div className="text-right shrink-0">
          <p className="text-xl font-bold text-white tabular-nums">{sim.resilience_score}</p>
          <p className="text-[11px] text-quantara-muted">/ 100</p>
        </div>
      </div>

      <div className="flex items-center justify-between border-t border-quantara-border/50 pt-3 text-xs text-quantara-muted">
        <div className="flex items-center gap-3">
          <span className="inline-flex items-center gap-1">
            <ShieldAlert className="h-3.5 w-3.5 text-amber-400" />
            {sim.total_failures} fail
          </span>
          <span className="inline-flex items-center gap-1">
            <CheckCircle2 className="h-3.5 w-3.5 text-cyan-400" />
            {sim.successful_recoveries} rec
          </span>
        </div>
        {onOpen && (
          <button
            type="button"
            onClick={() => onOpen(sim)}
            className="inline-flex items-center gap-1 font-medium text-quantara-cyan hover:text-white"
          >
            View Details
            <ArrowUpRight className="h-3.5 w-3.5" />
          </button>
        )}
      </div>
    </div>
  );
}
