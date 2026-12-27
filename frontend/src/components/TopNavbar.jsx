import React from "react";
import { Menu, Play, ShieldCheck } from "lucide-react";
import { useNavigate } from "react-router-dom";
import { EXECUTION_MODE_LABELS } from "../data/constants";
import StatusBadge from "./StatusBadge";

export default function TopNavbar({ onMenuClick, health }) {
  const navigate = useNavigate();
  const modeKey = health?.execution_mode || "deterministic_engine";
  const modeInfo = EXECUTION_MODE_LABELS[modeKey] || EXECUTION_MODE_LABELS.deterministic_engine;

  return (
    <header className="sticky top-0 z-20 flex h-16 items-center justify-between border-b border-quantara-border/70 bg-[#080B16]/85 px-4 backdrop-blur-xl sm:px-6">
      <div className="flex items-center gap-3">
        <button
          type="button"
          onClick={onMenuClick}
          aria-label="Open navigation menu"
          className="rounded-lg border border-quantara-border bg-[#101629] p-2 text-quantara-muted hover:text-white lg:hidden"
        >
          <Menu className="h-4 w-4" />
        </button>
        <div className="hidden items-center gap-2 text-xs text-quantara-muted sm:flex">
          <ShieldCheck className="h-4 w-4 text-emerald-400" />
          <span>Backend:</span>
          <StatusBadge
            status={health ? "online" : "offline"}
            label={health ? "Connected" : "Checking..."}
            showDot
          />
        </div>
      </div>

      <div className="flex items-center gap-3">
        <div title={modeInfo.hint} className="hidden md:block">
          <StatusBadge status={modeInfo.tone} label={modeInfo.label} />
        </div>
        <button type="button" onClick={() => navigate("/lab")} className="btn-primary py-2 text-xs">
          <Play className="h-3.5 w-3.5" />
          New Simulation
        </button>
      </div>
    </header>
  );
}
