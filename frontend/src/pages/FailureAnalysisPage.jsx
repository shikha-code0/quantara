import React, { useEffect, useMemo, useState } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";
import ReactFlow, { Background, Controls, MarkerType } from "reactflow";
import "reactflow/dist/style.css";
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { AlertOctagon, GitBranch, Lightbulb, ShieldAlert } from "lucide-react";
import PageHeader from "../components/PageHeader";
import MetricCard from "../components/MetricCard";
import StatusBadge from "../components/StatusBadge";
import ActivityTimeline from "../components/ActivityTimeline";
import LoadingState from "../components/LoadingState";
import ErrorState from "../components/ErrorState";
import EmptyState from "../components/EmptyState";
import { api } from "../services/api";

const STATUS_BORDER = {
  completed: "#10B981",
  recovered: "#22D3EE",
  failed: "#F43F5E",
  blocked: "#F97316",
  pending: "#475569",
};

export default function FailureAnalysisPage() {
  const navigate = useNavigate();
  const [params] = useSearchParams();
  const runIdParam = params.get("runId");

  const [runs, setRuns] = useState([]);
  const [analysis, setAnalysis] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const loadData = async (targetRunId = null) => {
    setLoading(true);
    setError("");
    try {
      const latest = await api.getLatestFailureAnalysis();
      setRuns(latest.runs || []);
      if (targetRunId) {
        const specific = await api.getFailureAnalysis(targetRunId);
        setAnalysis(specific);
      } else {
        setAnalysis(latest.analysis);
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData(runIdParam);
  }, [runIdParam]);

  const flowNodes = useMemo(() => {
    const raw = analysis?.dependency_graph?.nodes || [];
    return raw.map((n) => {
      const st = n.data?.status || "pending";
      return {
        id: n.id,
        position: n.position,
        data: {
          label: `${n.id}: ${n.data.label}\n[${n.data.service}] · ${st.toUpperCase()}`,
        },
        style: {
          background: st === "failed" ? "#2A1220" : st === "blocked" ? "#2B1B12" : "#151D32",
          color: "#F8FAFC",
          border: `1.5px solid ${STATUS_BORDER[st] || "#475569"}`,
          borderRadius: "12px",
          padding: "10px 12px",
          fontSize: "11px",
          fontWeight: 600,
          width: 195,
          textAlign: "center",
          whiteSpace: "pre-line",
          boxShadow: "0 10px 24px rgba(0,0,0,0.3)",
        },
      };
    });
  }, [analysis]);

  const flowEdges = useMemo(() => {
    const raw = analysis?.dependency_graph?.edges || [];
    return raw.map((e) => {
      const state = e.data?.state || "normal";
      const color = state === "blocked" ? "#F97316" : state === "recovered" ? "#22D3EE" : "#475569";
      return {
        id: e.id,
        source: e.source,
        target: e.target,
        animated: e.animated,
        markerEnd: { type: MarkerType.ArrowClosed, color },
        style: { stroke: color, strokeWidth: state === "normal" ? 1.5 : 2.2 },
      };
    });
  }, [analysis]);

  if (loading) return <LoadingState label="Computing NetworkX dependency graph and root causes..." />;
  if (error) return <ErrorState message={error} onRetry={() => loadData(runIdParam)} />;

  if (!analysis) {
    return (
      <EmptyState
        icon={GitBranch}
        title="No failure analysis records"
        description="Run a simulation with chaos events in the Simulation Lab to inspect dependency graphs."
        action={
          <button type="button" onClick={() => navigate("/lab")} className="btn-primary">
            Go to Simulation Lab
          </button>
        }
      />
    );
  }

  const graph = analysis.dependency_graph || {};

  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="NetworkX Graph Analytics"
        title="Failure Analysis"
        description="Investigate root-cause failures, downstream blocked task propagation, and actionable recovery recommendations generated directly from backend graph traversal."
        actions={
          <select
            aria-label="Select simulation for failure analysis"
            value={analysis.run_id}
            onChange={(e) => navigate(`/analysis?runId=${e.target.value}`)}
            className="input-field w-auto max-w-[280px] py-2 text-xs"
          >
            {runs.map((r) => (
              <option key={r.id} value={r.id}>
                {r.is_sample ? "[Sample] " : ""}
                {r.agent_type === "recovery_enabled" ? "Recovery" : "Baseline"} · {r.total_failures} fail · {r.resilience_score}
              </option>
            ))}
          </select>
        }
      />

      {/* Metrics */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <MetricCard
          label="Total Failures"
          value={analysis.total_failures}
          sublabel="Detected by Monitor Agent"
          icon={AlertOctagon}
          accent="rose"
        />
        <MetricCard
          label="Blocked Downstream"
          value={(graph.blocked_tasks || []).length}
          sublabel={graph.blocked_tasks?.join(", ") || "None blocked"}
          icon={GitBranch}
          accent="amber"
        />
        <MetricCard
          label="Recovered Faults"
          value={analysis.successful_recoveries}
          sublabel="Resolved during execution"
          icon={ShieldAlert}
          accent="cyan"
        />
        <MetricCard
          label="DAG Impact Score"
          value={`${graph.impact_score || 0}%`}
          sublabel={`${graph.total_nodes || 0} tasks, ${graph.total_edges || 0} edges`}
          icon={GitBranch}
          accent="violet"
        />
      </div>

      {/* React Flow Dependency Graph */}
      <section className="glass-card p-5">
        <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
          <div>
            <h2 className="text-base font-semibold text-white">Task Dependency & Propagation Graph</h2>
            <p className="text-xs text-quantara-muted">
              Critical path: {(graph.critical_path || []).join(" → ") || "N/A"} · Computed by backend NetworkX DAG analyzer
            </p>
          </div>
          <div className="flex flex-wrap items-center gap-2 text-[11px]">
            <StatusBadge status="completed" label="Completed" />
            <StatusBadge status="recovered" label="Recovered" />
            <StatusBadge status="failed" label="Failed" />
            <StatusBadge status="blocked" label="Blocked" />
          </div>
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

      {/* Root Causes + Failure Categories Chart */}
      <div className="grid grid-cols-1 gap-6 xl:grid-cols-12">
        <div className="glass-card p-6 xl:col-span-7">
          <h2 className="text-base font-semibold text-white">Root-Cause Analysis</h2>
          <div className="mt-4 space-y-3">
            {(graph.root_causes || []).length === 0 ? (
              <p className="text-sm text-quantara-muted">No root-cause failures occurred in this run.</p>
            ) : (
              graph.root_causes.map((rc, idx) => (
                <div
                  key={`${rc.task_id}-${idx}`}
                  className="rounded-xl border border-quantara-border/80 bg-[#0D1324] p-4"
                >
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <div className="flex items-center gap-2">
                      <span className="rounded bg-white/5 px-2 py-0.5 font-mono text-xs text-quantara-cyan">
                        {rc.task_id}
                      </span>
                      <span className="text-sm font-semibold text-white">{rc.task_name}</span>
                    </div>
                    <StatusBadge
                      status={rc.recovered ? "recovered" : "failed"}
                      label={rc.recovered ? "Recovered" : "Unrecovered"}
                    />
                  </div>
                  <p className="mt-2 text-xs text-slate-300">{rc.reason}</p>
                  <div className="mt-2.5 flex flex-wrap gap-3 text-[11px] text-quantara-muted">
                    <span>Category: <span className="text-slate-200">{rc.category}</span></span>
                    <span>Code: <span className="font-mono text-amber-300">{rc.error_code}</span></span>
                    <span>
                      Downstream impact:{" "}
                      <span className="text-orange-300">
                        {rc.blocked_tasks?.length ? rc.blocked_tasks.join(", ") : "None"}
                      </span>
                    </span>
                  </div>
                </div>
              ))
            )}
          </div>
        </div>

        <div className="glass-card p-6 xl:col-span-5">
          <h2 className="text-base font-semibold text-white">Failure Categories</h2>
          <p className="mt-1 text-xs text-quantara-muted">Distribution observed in this run</p>
          {(analysis.failure_categories || []).length === 0 ? (
            <div className="flex h-[200px] items-center justify-center text-sm text-quantara-muted">
              Zero failures recorded.
            </div>
          ) : (
            <div className="mt-4 h-[230px] w-full">
              <ResponsiveContainer>
                <BarChart data={analysis.failure_categories}>
                  <CartesianGrid strokeDasharray="3 3" stroke="rgba(148,163,184,0.12)" />
                  <XAxis dataKey="category" tick={{ fill: "#94A3B8", fontSize: 11 }} axisLine={false} />
                  <YAxis allowDecimals={false} tick={{ fill: "#94A3B8", fontSize: 11 }} axisLine={false} />
                  <Tooltip
                    contentStyle={{
                      backgroundColor: "#101629",
                      border: "1px solid #23304F",
                      borderRadius: "10px",
                      color: "#F8FAFC",
                      fontSize: "12px",
                    }}
                  />
                  <Bar dataKey="count" name="Failures" fill="#8B5CF6" radius={[8, 8, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          )}

          <div className="mt-5 border-t border-quantara-border/60 pt-4">
            <div className="flex items-center gap-2 text-sm font-semibold text-white">
              <Lightbulb className="h-4 w-4 text-amber-300" />
              Recovery Suggestions
            </div>
            <div className="mt-2.5 space-y-2 text-xs">
              {(analysis.recovery_suggestions || []).length === 0 ? (
                <p className="text-quantara-muted">No disruption suggestions needed for a clean run.</p>
              ) : (
                analysis.recovery_suggestions.map((s) => (
                  <div key={s.chaos_type} className="rounded-lg border border-quantara-border/60 bg-[#0D1324] p-2.5">
                    <div className="flex items-center justify-between">
                      <span className="font-semibold text-slate-200">{s.label}</span>
                      <StatusBadge status={s.resolved ? "recovered" : "warning"} label={s.resolved ? "Mitigated" : "Open"} />
                    </div>
                    <p className="mt-1 text-quantara-muted">{s.suggestion}</p>
                  </div>
                ))
              )}
            </div>
          </div>
        </div>
      </div>

      {/* Failure Timeline */}
      <section className="glass-card p-6">
        <h2 className="mb-3 text-base font-semibold text-white">Failure & Recovery Timeline</h2>
        <ActivityTimeline events={analysis.failure_timeline || []} maxHeight="360px" />
      </section>
    </div>
  );
}
