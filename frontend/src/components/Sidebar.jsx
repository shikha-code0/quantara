import React from "react";
import { NavLink } from "react-router-dom";
import {
  Activity,
  BrainCircuit,
  FileBarChart2,
  FlaskConical,
  GitBranch,
  LayoutDashboard,
  Network,
  Swords,
  X,
} from "lucide-react";
import { BRAND, NAV_ITEMS } from "../data/constants";

const ICONS = {
  LayoutDashboard,
  FlaskConical,
  Network,
  Activity,
  GitBranch,
  Swords,
  BrainCircuit,
  FileBarChart2,
};

export default function Sidebar({ open, onClose }) {
  return (
    <>
      {open && (
        <div
          className="fixed inset-0 z-30 bg-black/60 backdrop-blur-sm lg:hidden"
          onClick={onClose}
          aria-hidden="true"
        />
      )}
      <aside
        className={`fixed inset-y-0 left-0 z-40 flex w-64 flex-col border-r border-quantara-border/80 bg-[#0B1020]/95 backdrop-blur-xl transition-transform duration-200 lg:static lg:translate-x-0 ${
          open ? "translate-x-0" : "-translate-x-full"
        }`}
      >
        <div className="flex h-16 items-center justify-between border-b border-quantara-border/60 px-5">
          <div className="flex items-center gap-3">
            <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-[#8B5CF6] via-[#3B82F6] to-[#22D3EE] shadow-neon-violet">
              <span className="text-sm font-extrabold tracking-tight text-white">Q</span>
            </div>
            <div>
              <p className="text-sm font-bold tracking-[0.14em] text-white">{BRAND.name}</p>
              <p className="text-[10px] text-quantara-muted">AI Evaluation Lab</p>
            </div>
          </div>
          <button
            type="button"
            onClick={onClose}
            aria-label="Close navigation menu"
            className="rounded-lg p-1.5 text-quantara-muted hover:bg-white/5 hover:text-white lg:hidden"
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        <nav className="flex-1 space-y-1 overflow-y-auto px-3 py-4" aria-label="Primary navigation">
          {NAV_ITEMS.map((item) => {
            const Icon = ICONS[item.icon] || LayoutDashboard;
            return (
              <NavLink
                key={item.path}
                to={item.path}
                end={item.path === "/"}
                onClick={onClose}
                className={({ isActive }) =>
                  `group flex items-center gap-3 rounded-xl px-3.5 py-2.5 text-sm font-medium transition ${
                    isActive
                      ? "border border-quantara-violet/40 bg-gradient-to-r from-[#8B5CF6]/20 to-[#3B82F6]/10 text-white shadow-neon-violet"
                      : "border border-transparent text-quantara-muted hover:bg-white/5 hover:text-white"
                  }`
                }
              >
                <Icon className="h-4 w-4 shrink-0" />
                <span className="truncate">{item.label}</span>
              </NavLink>
            );
          })}
        </nav>

        <div className="border-t border-quantara-border/60 p-4">
          <div className="rounded-xl border border-quantara-border/70 bg-[#101629] p-3">
            <p className="text-[11px] font-semibold uppercase tracking-wider text-quantara-cyan">
              Core Principle
            </p>
            <p className="mt-1 text-[11px] leading-relaxed text-quantara-muted">
              Every score is computed from real Virtual Office state and LangGraph execution logs.
            </p>
          </div>
        </div>
      </aside>
    </>
  );
}
