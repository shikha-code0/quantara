import React, { useEffect, useMemo, useState } from "react";
import ReactFlow, { Background, Controls, MarkerType } from "reactflow";
import "reactflow/dist/style.css";
import { Award, Cpu, Eye, ListTree, RefreshCw } from "lucide-react";
import PageHeader from "../components/PageHeader";
import AgentCard from "../components/AgentCard";
import StatusBadge from "../components/StatusBadge";
import LoadingState from "../components/LoadingState";
import ErrorState from "../components/ErrorState";
import { EXECUTION_MODE_LABELS } from "../data/constants";
import { api } from "../services/api";

const AGENT_ICONS = {
  planner: ListTree,
  executor: Cpu,
  monitor: Eye,
  recovery: RefreshCw,
  evaluator: Award,
};

const NODE_POSITIONS = {
  planner: { x: 40, y: 120 },
  executor: { x: 270, y: 120 },
  monitor: { x: 500, y: 120 },
  recovery: { x: 500, y: 270 },
  evaluator: { x: 760, y: 120 },
};

const ACCENT_HEX = {
  violet: "#8B5CF6",
  blue: "#3B82F6",
  cyan: "#22D3EE",
  emerald: "#10B981",
  amber: "#F59E0B",
};

export default function AgentStudioPage() {
  const [arch, setArch] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    api
      .getAgentArchitecture()
      .then(setArch)
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, []);

  const flowNodes = useMemo(() => {
    if (!arch?.agents) return [];
    return arch.agents.map((a) => ({
      id: a.id,
      position: NODE_POSITIONS[a.id] || { x: 0, y: 0 },
      data: { label: `${a.name}\n(${a.id})` },
      style: {
        background: "#151D32",
        color: "#F8FAFC",
        border: `1.5px solid ${ACCENT_HEX[a.accent] || "#8B5CF6"}`,
        borderRadius: "14px",
        padding: "12px 16px",
        fontSize: "12px",
        fontWeight: 600,
        width: 170,
        textAlign: "center",
        boxShadow: "0 10px 25px rgba(0,0,0,0.35)",
        whiteSpace: "pre-line",
      },
    }));
  }, [arch]);

  const flowEdges = useMemo(() => {
    if (!arch?.edges) return [];
    const colorMap = {
      success: "#10B981",
      warning: "#F59E0B",
      recovery: "#22D3EE",
      error: "#F43F5E",
      default: "#64748B",
    };
    return arch.edges.map((e) => ({
      id: e.id,
      source: e.source,
      target: e.target,
      label: e.label,
      animated: e.type === "recovery" || e.type === "warning",
      markerEnd: { type: MarkerType.ArrowClosed, color: colorMap[e.type] || "#64748B" },
      style: { stroke: colorMap[e.type] || "#64748B", strokeWidth: 2 },
      labelStyle: { fill: "#CBD5E1", fontSize: 10, fontWeight: 500 },
      labelBgStyle: { fill: "#0B1020", fillOpacity: 0.9 },
      labelBgPadding: [6, 3],
      labelBgBorderRadius: 6,
    }));
  }, [arch]);

  if (loading) return <LoadingState label="Loading LangGraph agent architecture..." />;
  if (error) return <ErrorState message={error} onRetry={() => window.location.reload()} />;
  if (!arch || typeof arch !== "object") {
    return <ErrorState message="Received invalid agent architecture data from the backend API." onRetry={() => window.location.reload()} />;
  }

  const agentsList = Array.isArray(arch.agents) ? arch.agents : [];

  const modeInfo =
    EXECUTION_MODE_LABELS[arch.execution_mode] || EXECUTION_MODE_LABELS.deterministic_engine;

  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="LangGraph Orchestration"
        title="Agent Studio"
        description="Explore the five specialized nodes inside QUANTARA's LangGraph StateGraph and inspect how conditional transitions route tasks, failures, and recovery actions."
        actions={
          <div className="flex flex-wrap items-center gap-2">
            <StatusBadge status={modeInfo.tone} label={modeInfo.label} />
            <StatusBadge status="info" label={`Max steps guard: ${arch.max_steps_guard}`} />
          </div>
        }
      />

      {/* Interactive Workflow Graph */}
      <section className="glass-card overflow-hidden p-5">
        <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
          <div>
            <h2 className="text-base font-semibold text-white">StateGraph Communication Topology</h2>
            <p className="text-xs text-quantara-muted">
              Drag, zoom, or inspect conditional edges connecting Planner → Executor → Monitor → Recovery → Evaluator
            </p>
          </div>
          <StatusBadge status="violet" label={arch.orchestrator} />
        </div>
        <div className="h-[380px] w-full overflow-hidden rounded-xl border border-quantara-border bg-[#0A0F1E]">
          <ReactFlow
            nodes={flowNodes}
            edges={flowEdges}
            fitView
            nodesDraggable={false}
            proOptions={{ hideAttribution: true }}
          >
            <Background color="#23304F" gap={24} size={1} />
            <Controls showInteractive={false} />
          </ReactFlow>
        </div>
      </section>

      {/* Honest execution mode banner */}
      <section className="glass-card border-cyan-500/25 bg-cyan-500/5 p-4 text-xs leading-relaxed text-slate-300">
        <span className="font-semibold text-quantara-cyan">Execution Mode Transparency: </span>
        {modeInfo.hint}
      </section>

      {/* Individual Agent Cards */}
      <section className="grid grid-cols-1 gap-5 md:grid-cols-2 xl:grid-cols-3">
        {agentsList.map((agent) => (
          <AgentCard key={agent.id} agent={agent} icon={AGENT_ICONS[agent.id] || Cpu} />
        ))}
      </section>
    </div>
  );
}
