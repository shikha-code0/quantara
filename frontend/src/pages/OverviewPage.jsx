import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  Activity,
  ArrowRight,
  CheckCircle2,
  FlaskConical,
  RefreshCw,
  ShieldCheck,
  Sparkles,
} from "lucide-react";
import heroLabImg from "../assets/quantara-lab-hero.jpg";
import MetricCard from "../components/MetricCard";
import PerformanceChart from "../components/PerformanceChart";
import SimulationCard from "../components/SimulationCard";
import StatusBadge from "../components/StatusBadge";
import LoadingState from "../components/LoadingState";
import ErrorState from "../components/ErrorState";
import EmptyState from "../components/EmptyState";
import { BRAND, SCORING_FORMULA_DOCS } from "../data/constants";
import { api } from "../services/api";

export default function OverviewPage() {
  const navigate = useNavigate();
  const [overview, setOverview] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const fetchOverview = async () => {
    setLoading(true);
    setError("");
    try {
      const data = await api.getOverview();
      setOverview(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchOverview();
  }, []);

  if (loading) return <LoadingState label="Loading QUANTARA laboratory overview..." />;
  if (error) return <ErrorState message={error} onRetry={fetchOverview} />;
  if (!overview || typeof overview !== "object") {
    return <ErrorState message="Received invalid overview data from the backend API." onRetry={fetchOverview} />;
  }

  const recentSimulations = Array.isArray(overview.recent_simulations)
    ? overview.recent_simulations
    : [];
  const performanceSeries = Array.isArray(overview.performance_series)
    ? overview.performance_series
    : [];

  return (
    <div className="space-y-6">
      {/* Hero section with custom AI lab illustration */}
      <section className="glass-card relative overflow-hidden p-0">
        <div className="grid grid-cols-1 lg:grid-cols-12">
          <div className="relative z-10 flex flex-col justify-center p-6 sm:p-8 lg:col-span-7">
            <div className="flex flex-wrap items-center gap-2">
              <StatusBadge status="cyan" label="Quantitative AI Evaluation" />
              {overview.sample_count > 0 && (
                <StatusBadge
                  status="sample"
                  label={`${overview.sample_count} sample run(s) seeded`}
                />
              )}
            </div>
            <h1 className="mt-4 text-3xl font-extrabold tracking-tight text-white sm:text-4xl">
              {BRAND.name} Research Lab
            </h1>
            <p className="mt-2 text-base font-medium text-quantara-cyan">{BRAND.tagline}</p>
            <p className="mt-3 max-w-xl text-sm leading-relaxed text-slate-300">
              Stress-test autonomous AI agents inside a stateful Virtual Office environment.
              Inject service outages, missing files, and conflicting instructions — then measure
              recovery using transparent, log-derived scoring.
            </p>
            <div className="mt-6 flex flex-wrap items-center gap-3">
              <button type="button" onClick={() => navigate("/lab")} className="btn-primary">
                <FlaskConical className="h-4 w-4" />
                Quick Launch Simulation
              </button>
              <button type="button" onClick={() => navigate("/arena")} className="btn-secondary">
                Compare Agents
                <ArrowRight className="h-4 w-4" />
              </button>
            </div>
          </div>

          <div className="relative min-h-[220px] lg:col-span-5">
            <img
              src={heroLabImg}
              alt="QUANTARA futuristic holographic AI evaluation laboratory"
              className="h-full w-full object-cover"
            />
            <div className="pointer-events-none absolute inset-0 bg-gradient-to-r from-[#151D32] via-[#151D32]/30 to-transparent" />
            <div className="pointer-events-none absolute inset-0 bg-gradient-to-t from-[#151D32]/60 to-transparent lg:hidden" />
          </div>
        </div>
      </section>

      {/* Core KPI Metrics */}
      <section className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <MetricCard
          label="Total Simulation Runs"
          value={overview.total_simulations}
          sublabel="Persisted in SQLite database"
          icon={Activity}
          accent="violet"
        />
        <MetricCard
          label="Average Resilience Score"
          value={`${overview.avg_resilience_score}`}
          sublabel="Weighted 0–100 scale"
          icon={ShieldCheck}
          accent="blue"
        />
        <MetricCard
          label="Successful Recovery Rate"
          value={`${overview.recovery_success_rate}%`}
          sublabel="Resolved vs triggered failures"
          icon={RefreshCw}
          accent="cyan"
        />
        <MetricCard
          label="Task Completion Rate"
          value={`${overview.task_completion_rate}%`}
          sublabel="Verified from environment state"
          icon={CheckCircle2}
          accent="emerald"
        />
      </section>

      {/* Performance chart + Transparent formula card */}
      <section className="grid grid-cols-1 gap-6 xl:grid-cols-3">
        <div className="glass-card p-6 xl:col-span-2">
          <div className="mb-4 flex flex-wrap items-center justify-between gap-2">
            <div>
              <h2 className="text-base font-semibold text-white">Agent Performance Trend</h2>
              <p className="text-xs text-quantara-muted">
                Real Resilience Score & Task Completion across recent SQLite runs
              </p>
            </div>
            <button
              type="button"
              onClick={() => navigate("/live")}
              className="text-xs font-medium text-quantara-cyan hover:text-white"
            >
              Inspect live trace →
            </button>
          </div>
          <PerformanceChart data={performanceSeries} />
        </div>

        <div className="glass-card p-6">
          <div className="flex items-center gap-2">
            <Sparkles className="h-4 w-4 text-quantara-violet" />
            <h2 className="text-base font-semibold text-white">Resilience Formula</h2>
          </div>
          <p className="mt-1 text-xs text-quantara-muted">
            Deterministic weighted sum computed directly from actual logs:
          </p>
          <div className="mt-4 space-y-3">
            {SCORING_FORMULA_DOCS.map((item) => (
              <div key={item.name} className="space-y-1">
                <div className="flex items-center justify-between text-xs">
                  <span className="font-medium text-slate-200">{item.name}</span>
                  <span className="font-mono font-semibold text-white">{item.weight}%</span>
                </div>
                <div className="h-1.5 w-full overflow-hidden rounded-full bg-[#0D1324]">
                  <div
                    className="h-full rounded-full"
                    style={{ width: `${item.weight * 2}%`, backgroundColor: item.color }}
                  />
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Recent Simulation Activity */}
      <section>
        <div className="mb-4 flex items-center justify-between">
          <div>
            <h2 className="text-base font-semibold text-white">Recent Simulation Activity</h2>
            <p className="text-xs text-quantara-muted">
              Click any run to inspect its live execution timeline, chaos events, and scores
            </p>
          </div>
          <button
            type="button"
            onClick={() => navigate("/reports")}
            className="text-xs font-medium text-quantara-cyan hover:text-white"
          >
            View reports →
          </button>
        </div>

        {recentSimulations.length === 0 ? (
          <EmptyState
            title="No simulations recorded yet"
            description="Launch your first Virtual Office evaluation in the Simulation Lab."
            action={
              <button type="button" onClick={() => navigate("/lab")} className="btn-primary">
                Launch Simulation
              </button>
            }
          />
        ) : (
          <div className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-3">
            {recentSimulations.map((sim) => (
              <SimulationCard
                key={sim.id}
                sim={sim}
                onOpen={(s) => navigate(`/live?runId=${s.id}`)}
              />
            ))}
          </div>
        )}
      </section>
    </div>
  );
}
