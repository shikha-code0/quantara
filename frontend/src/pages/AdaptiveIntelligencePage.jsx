import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { BrainCircuit, Info, Play, Sparkles, Target } from "lucide-react";
import PageHeader from "../components/PageHeader";
import MetricCard from "../components/MetricCard";
import PerformanceChart from "../components/PerformanceChart";
import StatusBadge from "../components/StatusBadge";
import LoadingState from "../components/LoadingState";
import ErrorState from "../components/ErrorState";
import { api } from "../services/api";

export default function AdaptiveIntelligencePage() {
  const navigate = useNavigate();
  const [insights, setInsights] = useState(null);
  const [loading, setLoading] = useState(true);
  const [generating, setGenerating] = useState(false);
  const [executingId, setExecutingId] = useState(null);
  const [error, setError] = useState("");

  const loadInsights = async () => {
    setLoading(true);
    setError("");
    try {
      const data = await api.getAdaptiveInsights();
      setInsights(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadInsights();
  }, []);

  const handleGenerate = async () => {
    setGenerating(true);
    setError("");
    try {
      await api.generateAdaptiveScenario();
      await loadInsights();
    } catch (err) {
      setError(err.message);
    } finally {
      setGenerating(false);
    }
  };

  const handleExecute = async (recId) => {
    setExecutingId(recId);
    setError("");
    try {
      const res = await api.executeAdaptiveScenario(recId);
      navigate(`/live?runId=${res.run_id}&autoplay=1`);
    } catch (err) {
      setError(err.message);
    } finally {
      setExecutingId(null);
    }
  };

  if (loading) return <LoadingState label="Analyzing historical failures for adaptive rules..." />;
  if (error) return <ErrorState message={error} onRetry={loadInsights} />;
  if (!insights || typeof insights !== "object") {
    return <ErrorState message="Received invalid adaptive insights data from the backend API." onRetry={loadInsights} />;
  }

  const weakAreas = Array.isArray(insights.weak_areas) ? insights.weak_areas : [];
  const improvementHistory = Array.isArray(insights.improvement_history) ? insights.improvement_history : [];
  const recommendations = Array.isArray(insights.recommendations) ? insights.recommendations : [];
  const recommendedDifficulty = String(insights.recommended_global_difficulty || "medium").toUpperCase();

  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="Rule-Based Curriculum Adaptation"
        title="Adaptive Intelligence"
        description="Automatically inspects past simulation failures in SQLite, highlights weak resilience areas, and generates targeted follow-up test scenarios."
        actions={
          <button type="button" disabled={generating} onClick={handleGenerate} className="btn-primary">
            <Sparkles className="h-4 w-4" />
            {generating ? "Generating..." : "Generate Targeted Test"}
          </button>
        }
      />

      {/* Explicit honesty notice */}
      <div className="glass-card flex items-start gap-3 border-amber-500/30 bg-amber-500/5 p-4 text-xs leading-relaxed text-amber-100">
        <Info className="mt-0.5 h-4 w-4 shrink-0 text-amber-300" />
        <p>
          <span className="font-semibold">MVP Transparency: </span>
          {insights.transparency_notice}
        </p>
      </div>

      {/* Summary metrics */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <MetricCard
          label="Runs Analyzed"
          value={insights.total_runs_analyzed}
          icon={BrainCircuit}
          accent="violet"
        />
        <MetricCard
          label="Observed Failures"
          value={insights.total_failure_events}
          icon={Target}
          accent="rose"
        />
        <MetricCard
          label="Average Score"
          value={insights.average_resilience_score}
          sublabel="Across persisted runs"
          icon={Sparkles}
          accent="blue"
        />
        <MetricCard
          label="Next Difficulty"
          value={recommendedDifficulty}
          sublabel="Rule-adjusted difficulty"
          icon={Target}
          accent="cyan"
        />
      </div>

      {/* Weak areas + Improvement chart */}
      <div className="grid grid-cols-1 gap-6 xl:grid-cols-12">
        <div className="glass-card p-6 xl:col-span-5">
          <h2 className="text-base font-semibold text-white">Detected Weak Performance Areas</h2>
          <p className="mt-1 text-xs text-quantara-muted">
            Ranked by unresolved chaos events from SQLite logs
          </p>
          <div className="mt-4 space-y-3">
            {weakAreas.length === 0 ? (
              <p className="text-sm text-quantara-muted">No chaos failure data collected yet.</p>
            ) : (
              weakAreas.map((w) => (
                <div key={w.rule_id} className="rounded-xl border border-quantara-border bg-[#0D1324] p-3.5">
                  <div className="flex items-center justify-between gap-2">
                    <span className="text-sm font-semibold text-white">{w.weak_area}</span>
                    <StatusBadge
                      status={w.priority === "high" ? "high" : "completed"}
                      label={w.priority === "high" ? "Needs Testing" : "Stable"}
                    />
                  </div>
                  <p className="mt-1 text-xs text-quantara-muted">
                    Triggered: <span className="text-white">{w.triggered_count}</span> · Unresolved:{" "}
                    <span className="text-rose-300">{w.unresolved_count}</span> · Resolution rate:{" "}
                    <span className="text-cyan-300">{w.resolution_rate}%</span>
                  </p>
                </div>
              ))
            )}
          </div>
        </div>

        <div className="glass-card p-6 xl:col-span-7">
          <h2 className="text-base font-semibold text-white">Improvement History Across Runs</h2>
          <p className="mb-4 mt-1 text-xs text-quantara-muted">
            Resilience Score and Task Completion progression over recent evaluations
          </p>
          <PerformanceChart data={improvementHistory} height={290} />
        </div>
      </div>

      {/* Generated targeted scenarios */}
      <section className="glass-card p-6">
        <h2 className="text-base font-semibold text-white">Generated Adaptive Test Scenarios</h2>
        <div className="mt-4 grid grid-cols-1 gap-4 md:grid-cols-2">
          {recommendations.map((rec) => (
            <div key={rec.id} className="flex flex-col justify-between rounded-xl border border-quantara-border bg-[#0D1324] p-4">
              <div>
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <StatusBadge status="violet" label={rec.rule_id} />
                  <StatusBadge status="cyan" label={`Difficulty: ${rec.recommended_difficulty}`} />
                </div>
                <h3 className="mt-2.5 text-sm font-semibold text-white">{rec.weak_area}</h3>
                <p className="mt-1 text-xs text-slate-300">{rec.recommended_objective}</p>
                <p className="mt-2 text-[11px] leading-relaxed text-quantara-muted">{rec.rationale}</p>
              </div>
              <div className="mt-4 flex items-center justify-between border-t border-quantara-border/60 pt-3">
                <span className="text-[11px] text-amber-300">
                  {rec.recommended_chaos?.map((c) => c.event_type).join(", ")}
                </span>
                {rec.executed_run_id ? (
                  <button
                    type="button"
                    onClick={() => navigate(`/live?runId=${rec.executed_run_id}`)}
                    className="text-xs font-medium text-quantara-cyan hover:text-white"
                  >
                    View Executed Run →
                  </button>
                ) : (
                  <button
                    type="button"
                    disabled={executingId === rec.id}
                    onClick={() => handleExecute(rec.id)}
                    className="btn-secondary py-1.5 text-xs"
                  >
                    <Play className="h-3.5 w-3.5" />
                    {executingId === rec.id ? "Running..." : "Run Scenario"}
                  </button>
                )}
              </div>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}
