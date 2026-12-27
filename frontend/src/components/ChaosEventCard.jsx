import React from "react";
import { Zap, Check } from "lucide-react";
import StatusBadge from "./StatusBadge";

export default function ChaosEventCard({ chaos, selected = false, onToggle, disabled = false }) {
  return (
    <button
      type="button"
      disabled={disabled}
      onClick={() => onToggle?.(chaos)}
      className={`group flex w-full flex-col rounded-xl border p-4 text-left transition ${
        selected
          ? "border-quantara-violet bg-quantara-violet/15 shadow-neon-violet"
          : "border-quantara-border bg-[#0D1324]/80 hover:border-quantara-cyan/45"
      } disabled:cursor-not-allowed disabled:opacity-50`}
    >
      <div className="flex w-full items-start justify-between gap-2">
        <div className="flex items-center gap-2">
          <div
            className={`flex h-7 w-7 items-center justify-center rounded-lg border ${
              selected
                ? "border-quantara-violet/60 bg-quantara-violet/25 text-white"
                : "border-quantara-border bg-[#151D32] text-amber-300"
            }`}
          >
            {selected ? <Check className="h-4 w-4" /> : <Zap className="h-3.5 w-3.5" />}
          </div>
          <span className="text-sm font-semibold text-white">{chaos.label}</span>
        </div>
        <StatusBadge status={chaos.default_severity || "medium"} />
      </div>
      <p className="mt-2 text-xs leading-relaxed text-quantara-muted">{chaos.description}</p>
      <div className="mt-3 flex items-center justify-between text-[11px] text-slate-400">
        <span>
          Service: <span className="font-mono text-quantara-cyan">{chaos.affected_service}</span>
        </span>
        <span>Default trigger: step {chaos.default_trigger_step}</span>
      </div>
    </button>
  );
}
