import React, { useEffect } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";
import {
  AlertTriangle,
  Calendar,
  FastForward,
  FileBarChart2,
  FileText,
  GitBranch,
  Mail,
  Pause,
  Play,
  SkipForward,
  Zap,
} from "lucide-react";
import PageHeader from "../components/PageHeader";
import StatusBadge from "../components/StatusBadge";
import ActivityTimeline from "../components/ActivityTimeline";
import LoadingState from "../components/LoadingState";
import ErrorState from "../components/ErrorState";
import EmptyState from "../components/EmptyState";
import { useSimulation } from "../hooks/useSimulation";
import { EXECUTION_MODE_LABELS } from "../data/constants";

const LIVE_CHAOS_OPTIONS = [
  { id: "calendar_outage", label: "Calendar Outage" },
  { id: "missing_document", label: "Missing Document" },
  { id: "conflicting_instructions", label: "Conflicting Instructions" },
  { id: "email_failure", label: "Email Failure" },
  { id: "participant_unavailable", label: "Participant Unavailable" },
];

export default function LiveSimulationPage() {
  const navigate = useNavigate();
  const [params] = useSearchParams();
  const runId = params.get("runId");
  const autoplay = params.get("autoplay") === "1";

  const {
    simulation,
    runs,
    loading,
    injecting,
    error,
    visibleStep,
    isPlaying,
    loadSimulation,
    injectChaos,
    startReplay,
    pauseReplay,
    stepForward,
    showAll,
  } = useSimulation(runId);

  useEffect(() => {
    if (autoplay && simulation?.events?.length) {
      startReplay();
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [simulation?.id, autoplay]);

  if (loading) return <LoadingState label="Loading live simulation trace..." />;
  if (error) return <ErrorState message={error} onRetry={() => loadSimulation(runId)} />;

  if (!simulation) {
    return (
      <EmptyState
        title="No simulations found"
        description="Launch an experiment in the Simulation Lab to observe live agent execution."
        action={
          <button type="button" onClick={() => navigate("/lab")} className="btn-primary">
            Open Simulation Lab
          </button>
        }
      />
    );
  }

  const allEvents = simulation.events || [];
  const visibleEvents = allEvents.slice(0, visibleStep);
  const currentEvent = visibleEvents[visibleEvents.length - 1];
  const progressPct = allEvents.length ? Math.round((visibleStep / allEvents.length) * 100) : 0;

  const taskStatuses = simulation.metrics_breakdown?.task_statuses || {};
  const completedSoFar = simulation.completed_tasks;
  const modeInfo =
    EXECUTION_MODE_LABELS[simulation.execution_mode] || EXECUTION_MODE_LABELS.deterministic_engine;

  const activeAlerts = visibleEvents.filter((e) => e.event_type === "failure" || e.event_type === "chaos");
  const recoveryActions = visibleEvents.filter((e) => e.event_type === "recovery");

  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="Real-Time Telemetry"
        title="Live Simulation"
        description="Observe real backend LangGraph events step by step, monitor Virtual Office service health, and dynamically inject new chaos disruptions."
        actions={
          <div className="flex flex-wrap items-center gap-2">
            <select
              aria-label="Select simulation run"
              value={simulation.id}
              onChange={(e) => {
                navigate(`/live?runId=${e.target.value}`);
                loadSimulation(e.target.value);
              }}
              className="input-field w-auto max-w-[260px] py-2 text-xs"
            >
              {runs.map((r) => (
                <option key={r.id} value={r.id}>
                  {r.is_sample ? "[Sample] " : ""}
                  {r.agent_type === "recovery_enabled" ? "Recovery" : "Baseline"} — {r.resilience_score}/100
                </option>
              ))}
            </select>
            <button
              type="button"
              onClick={() => navigate(`/analysis?runId=${simulation.id}`)}
              className="btn-secondary py-2 text-xs"
            >
              <GitBranch className="h-3.5 w-3.5" />
              Failure Graph
            </button>
            <button
              type="button"
              onClick={() => navigate(`/reports?runId=${simulation.id}`)}
              className="btn-secondary py-2 text-xs"
            >
              <FileBarChart2 className="h-3.5 w-3.5" />
              Report
            </button>
          </div>
        }
      />

      {/* Run Metadata & Playback Controls */}
      <section className="glass-card p-5">
        <div className="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
          <div className="space-y-1.5">
            <div className="flex flex-wrap items-center gap-2">
              <StatusBadge status={simulation.status} showDot />
              <StatusBadge
                status={simulation.agent_type === "recovery_enabled" ? "cyan" : "info"}
                label={simulation.agent_type === "recovery_enabled" ? "Recovery-Enabled Agent" : "Baseline Agent"}
              />
              <StatusBadge status={modeInfo.tone} label={modeInfo.short} />
              {simulation.is_sample && <StatusBadge status="sample" label="Sample Run" />}
            </div>
            <h2 className="text-lg font-semibold text-white">{simulation.objective}</h2>
            <p className="text-xs text-quantara-muted">
              Resilience Score: <span className="font-bold text-white">{simulation.resilience_score}/100</span>{" "}
              ({simulation.score_interpretation}) · Tasks:{" "}
              <span className="text-white">{completedSoFar}/{simulation.total_tasks}</span> · Runtime:{" "}
              <span className="text-white">{simulation.execution_time_ms} ms</span>
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            {isPlaying ? (
              <button type="button" onClick={pauseReplay} className="btn-secondary py-2 text-xs">
                <Pause className="h-3.5 w-3.5" />
                Pause
              </button>
            ) : (
              <button type="button" onClick={startReplay} className="btn-primary py-2 text-xs">
                <Play className="h-3.5 w-3.5" />
                Replay Steps
              </button>
            )}
            <button type="button" onClick={stepForward} className="btn-secondary py-2 text-xs">
              <SkipForward className="h-3.5 w-3.5" />
              Next Step
            </button>
            <button type="button" onClick={showAll} className="btn-secondary py-2 text-xs">
              <FastForward className="h-3.5 w-3.5" />
              Show All
            </button>
          </div>
        </div>

        {/* Playback progress bar */}
        <div className="mt-4">
          <div className="mb-1 flex justify-between text-[11px] text-quantara-muted">
            <span>Execution Timeline Replay</span>
            <span>
              {visibleStep} / {allEvents.length} events ({progressPct}%)
            </span>
          </div>
          <div className="h-2 w-full overflow-hidden rounded-full bg-[#0D1324]">
            <div
              className="h-full rounded-full bg-gradient-to-r from-[#8B5CF6] via-[#3B82F6] to-[#22D3EE] transition-all duration-300"
              style={{ width: `${progressPct}%` }}
            />
          </div>
        </div>
      </section>

      {/* Main Grid */}
      <div className="grid grid-cols-1 gap-6 xl:grid-cols-12">
        {/* Left: Virtual Office & Live Chaos Injection */}
        <div className="space-y-6 xl:col-span-4">
          <div className="glass-card p-5">
            <h3 className="text-sm font-semibold text-white">Virtual Office Services</h3>
            <div className="mt-3 space-y-2.5">
              {[
                { key: "calendar", label: "Calendar Service", icon: Calendar },
                { key: "email", label: "Email Service", icon: Mail },
                { key: "documents", label: "Document Storage", icon: FileText },
              ].map((svc) => (
                <div
                  key={svc.key}
                  className="flex items-center justify-between rounded-xl border border-quantara-border/70 bg-[#0D1324] px-3.5 py-3"
                >
                  <div className="flex items-center gap-2.5 text-sm text-slate-200">
                    <svc.icon className="h-4 w-4 text-quantara-cyan" />
                    {svc.label}
                  </div>
                  <StatusBadge status={simulation.service_status?.[svc.key] || "online"} showDot />
                </div>
              ))}
            </div>
          </div>

          <div className="glass-card p-5">
            <div className="flex items-center gap-2">
              <Zap className="h-4 w-4 text-amber-400" />
              <h3 className="text-sm font-semibold text-white">Inject Live Chaos Event</h3>
            </div>
            <p className="mt-1 text-xs text-quantara-muted">
              Triggers the disruption on the backend and re-executes LangGraph to produce real logs.
            </p>
            <div className="mt-3 grid grid-cols-1 gap-2">
              {LIVE_CHAOS_OPTIONS.map((evt) => {
                const already = simulation.chaos_events?.some((c) => c.event_type === evt.id);
                return (
                  <button
                    key={evt.id}
                    type="button"
                    disabled={injecting}
                    onClick={() => injectChaos(evt.id)}
                    className={`flex items-center justify-between rounded-xl border px-3 py-2 text-xs font-medium transition ${
                      already
                        ? "border-amber-500/40 bg-amber-500/10 text-amber-200"
                        : "border-quantara-border bg-[#0D1324] text-slate-200 hover:border-amber-500/50 hover:text-white"
                    } disabled:opacity-50`}
                  >
                    <span>{evt.label}</span>
                    <span className="text-[10px] uppercase tracking-wider">
                      {already ? "Active" : injecting ? "..." : "Inject"}
                    </span>
                  </button>
                );
              })}
            </div>
          </div>

          {/* Task Progress Matrix */}
          <div className="glass-card p-5">
            <h3 className="text-sm font-semibold text-white">Task Execution Progress</h3>
            <div className="mt-3 space-y-2">
              {(simulation.task_plan || []).map((t) => (
                <div
                  key={t.id}
                  className="flex items-center justify-between gap-2 rounded-lg border border-quantara-border/60 bg-[#0D1324]/80 px-3 py-2 text-xs"
                >
                  <div className="min-w-0 truncate">
                    <span className="mr-2 font-mono text-quantara-cyan">{t.id}</span>
                    <span className="text-slate-200">{t.name}</span>
                  </div>
                  <StatusBadge status={taskStatuses[t.id] || "pending"} />
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Right: Current Decision, Alerts, Recovery & Feed */}
        <div className="space-y-6 xl:col-span-8">
          <div className="glass-card border-quantara-violet/35 p-5">
            <p className="text-[11px] font-semibold uppercase tracking-wider text-quantara-violet">
              Current Agent Decision
            </p>
            <p className="mt-1.5 text-sm font-medium text-white">
              {currentEvent
                ? `[${currentEvent.agent_name} · Step ${currentEvent.step_number}] ${currentEvent.message}`
                : simulation.current_decision}
            </p>
          </div>

          <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
            <div className="glass-card p-4">
              <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-rose-300">
                <AlertTriangle className="h-4 w-4" />
                Failure & Chaos Alerts ({activeAlerts.length})
              </div>
              <div className="mt-2.5 max-h-36 space-y-2 overflow-y-auto text-xs text-slate-300">
                {activeAlerts.length === 0 ? (
                  <p className="text-quantara-muted">No disruptions triggered so far.</p>
                ) : (
                  activeAlerts.map((a, idx) => (
                    <div key={idx} className="rounded-lg border border-rose-500/25 bg-rose-500/10 p-2">
                      {a.message}
                    </div>
                  ))
                )}
              </div>
            </div>

            <div className="glass-card p-4">
              <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-cyan-300">
                <Zap className="h-4 w-4" />
                Recovery Actions ({recoveryActions.length})
              </div>
              <div className="mt-2.5 max-h-36 space-y-2 overflow-y-auto text-xs text-slate-300">
                {recoveryActions.length === 0 ? (
                  <p className="text-quantara-muted">No recovery actions executed in this segment.</p>
                ) : (
                  recoveryActions.map((r, idx) => (
                    <div key={idx} className="rounded-lg border border-cyan-500/25 bg-cyan-500/10 p-2">
                      {r.message}
                    </div>
                  ))
                )}
              </div>
            </div>
          </div>

          <div className="glass-card p-5">
            <h3 className="mb-3 text-sm font-semibold text-white">Agent Activity Feed & Execution Timeline</h3>
            <ActivityTimeline events={visibleEvents} maxHeight="520px" />
          </div>
        </div>
      </div>
    </div>
  );
}
