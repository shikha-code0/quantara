import React, { useEffect, useState } from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  PolarAngleAxis,
  PolarGrid,
  PolarRadiusAxis,
  Radar,
  RadarChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { Play, Swords, Trophy } from "lucide-react";
import PageHeader from "../components/PageHeader";
import StatusBadge from "../components/StatusBadge";
import LoadingState from "../components/LoadingState";
import ErrorState from "../components/ErrorState";
import EmptyState from "../components/EmptyState";
import { api } from "../services/api";

const PRESET_CHAOS = [
  { id: "calendar_outage", label: "Calendar Outage" },
  { id: "missing_document", label: "Missing Document" },
  { id: "conflicting_instructions", label: "Conflicting Instructions" },
  { id: "email_failure", label: "Email Failure" },
  { id: "participant_unavailable", label: "Participant Unavailable" },
];

export default function AgentArenaPage() {
  const [comparisons, setComparisons] = useState([]);
  const [selectedIdx, setSelectedIdx] = useState(0);
  const [loading, setLoading] = useState(true);
  const [running, setRunning] = useState(false);
  const [error, setError] = useState("");

  // New Arena match config
  const [objective, setObjective] = useState("Organize tomorrow's client meeting.");
  const [difficulty, setDifficulty] = useState("medium");
  const [chaosEvents, setChaosEvents] = useState(["calendar_outage", "missing_document"]);

  const loadComparisons = async () => {
    setLoading(true);
    setError("");
    try {
      const data = await api.listComparisons();
      setComparisons(Array.isArray(data) ? data : []);
      setSelectedIdx(0);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadComparisons();
  }, []);

  const toggleChaos = (id) => {
    setChaosEvents((prev) => (prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id]));
  };

  const handleCompare = async (e) => {
    e.preventDefault();
    setRunning(true);
    setError("");
    try {
      const result = await api.compareAgents({
        objective: objective.trim(),
        template_id: "client_meeting",
        difficulty,
        chaos_events: chaosEvents.map((et) => ({ event_type: et })),
      });
      setComparisons((prev) => [result, ...prev]);
      setSelectedIdx(0);
    } catch (err) {
      setError(err.message);
    } finally {
      setRunning(false);
    }
  };

  if (loading) return <LoadingState label="Loading Agent Arena benchmarks..." />;

  const active = comparisons[selectedIdx];
  const base = active?.baseline || {};
  const rec = active?.recovery_enabled || {};

  const barData = active
    ? [
        { metric: "Resilience", baseline: base.resilience_score, recovery: rec.resilience_score },
        { metric: "Completion", baseline: base.task_completion_score, recovery: rec.task_completion_score },
        { metric: "Recovery", baseline: base.recovery_success_score, recovery: rec.recovery_success_score },
        { metric: "State Pres.", baseline: base.state_preservation_score, recovery: rec.state_preservation_score },
        { metric: "No Repeat", baseline: base.repetition_avoidance_score, recovery: rec.repetition_avoidance_score },
        { metric: "Efficiency", baseline: base.resource_efficiency_score, recovery: rec.resource_efficiency_score },
      ]
    : [];

  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="Head-to-Head Benchmark"
        title="Agent Arena"
        description="Evaluate Baseline Agent vs Recovery-Enabled Agent under identical objectives, initial Virtual Office states, chaos disruptions, and scoring rules."
      />

      {error && <ErrorState message={error} onRetry={loadComparisons} />}

      {/* Launch new fair comparison */}
      <form onSubmit={handleCompare} className="glass-card p-6">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div className="flex items-center gap-2">
            <Swords className="h-5 w-5 text-quantara-cyan" />
            <h2 className="text-base font-semibold text-white">Launch Fair Arena Comparison</h2>
          </div>
          <span className="text-xs text-quantara-muted">Both agents receive identical chaos inputs</span>
        </div>

        <div className="mt-4 grid grid-cols-1 gap-4 lg:grid-cols-12">
          <div className="lg:col-span-6">
            <label htmlFor="arena-obj" className="mb-1 block text-xs text-slate-300">
              Shared Objective
            </label>
            <input
              id="arena-obj"
              value={objective}
              onChange={(e) => setObjective(e.target.value)}
              className="input-field"
            />
          </div>
          <div className="lg:col-span-3">
            <label htmlFor="arena-diff" className="mb-1 block text-xs text-slate-300">
              Difficulty
            </label>
            <select
              id="arena-diff"
              value={difficulty}
              onChange={(e) => setDifficulty(e.target.value)}
              className="input-field"
            >
              <option value="easy">Easy</option>
              <option value="medium">Medium</option>
              <option value="hard">Hard</option>
            </select>
          </div>
          <div className="flex items-end lg:col-span-3">
            <button type="submit" disabled={running} className="btn-primary w-full py-2.5">
              <Play className="h-4 w-4" />
              {running ? "Comparing..." : "Compare Agents"}
            </button>
          </div>
        </div>

        <div className="mt-4 flex flex-wrap gap-2">
          {PRESET_CHAOS.map((c) => {
            const selected = chaosEvents.includes(c.id);
            return (
              <button
                key={c.id}
                type="button"
                onClick={() => toggleChaos(c.id)}
                className={`rounded-full border px-3 py-1 text-xs font-medium transition ${
                  selected
                    ? "border-quantara-violet bg-quantara-violet/20 text-white"
                    : "border-quantara-border bg-[#0D1324] text-quantara-muted hover:text-white"
                }`}
              >
                {c.label}
              </button>
            );
          })}
        </div>
      </form>

      {!active ? (
        <EmptyState
          icon={Swords}
          title="No comparisons yet"
          description="Click Compare Agents above to run Baseline vs Recovery-Enabled evaluation."
        />
      ) : (
        <>
          {/* Winner summary banner */}
          <section className="glass-card border-cyan-500/35 bg-gradient-to-r from-violet-950/35 via-[#151D32] to-cyan-950/30 p-6">
            <div className="flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
              <div className="space-y-1.5">
                <div className="flex flex-wrap items-center gap-2">
                  <StatusBadge status="cyan" label="Verified Comparison" />
                  {active.is_sample && <StatusBadge status="sample" label="Sample Run" />}
                  <select
                    aria-label="Select comparison history"
                    value={selectedIdx}
                    onChange={(e) => setSelectedIdx(Number(e.target.value))}
                    className="rounded-lg border border-quantara-border bg-[#0D1324] px-2.5 py-1 text-xs text-white"
                  >
                    {comparisons.map((c, idx) => (
                      <option key={c.id} value={idx}>
                        #{comparisons.length - idx} — {c.difficulty} ({c.score_delta >= 0 ? "+" : ""}{c.score_delta})
                      </option>
                    ))}
                  </select>
                </div>
                <h2 className="flex items-center gap-2 text-xl font-bold text-white">
                  <Trophy className="h-5 w-5 text-amber-400" />
                  Winner: {active.winner} ({active.score_delta >= 0 ? "+" : ""}{active.score_delta} pts)
                </h2>
                <p className="max-w-3xl text-sm text-slate-300">{active.summary}</p>
              </div>
            </div>
          </section>

          {/* Side-by-side comparison cards */}
          <section className="grid grid-cols-1 gap-5 md:grid-cols-2">
            {[
              { title: "Baseline Agent", data: base, accent: "border-slate-600/60" },
              { title: "Recovery-Enabled Agent", data: rec, accent: "border-quantara-cyan/50 shadow-neon-cyan" },
            ].map((side) => (
              <div key={side.title} className={`glass-card p-6 ${side.accent}`}>
                <div className="flex items-center justify-between">
                  <h3 className="text-base font-semibold text-white">{side.title}</h3>
                  <StatusBadge status={side.data.status || "info"} showDot />
                </div>
                <p className="mt-2 text-4xl font-extrabold text-white tabular-nums">
                  {side.data.resilience_score}
                  <span className="text-base font-medium text-quantara-muted"> / 100</span>
                </p>
                <p className="text-xs text-quantara-cyan">{side.data.score_interpretation}</p>

                <div className="mt-4 grid grid-cols-2 gap-3 border-t border-quantara-border/60 pt-4 text-xs">
                  <div>
                    <p className="text-quantara-muted">Task Completion</p>
                    <p className="mt-0.5 text-sm font-semibold text-white">
                      {side.data.completed_tasks}/{side.data.total_tasks} ({side.data.task_completion_score}%)
                    </p>
                  </div>
                  <div>
                    <p className="text-quantara-muted">Recovery Success</p>
                    <p className="mt-0.5 text-sm font-semibold text-white">
                      {side.data.recovery_success_score}%
                    </p>
                  </div>
                  <div>
                    <p className="text-quantara-muted">Repeated Actions</p>
                    <p className="mt-0.5 text-sm font-semibold text-amber-300">{side.data.repeated_actions}</p>
                  </div>
                  <div>
                    <p className="text-quantara-muted">Tool Calls</p>
                    <p className="mt-0.5 text-sm font-semibold text-white">{side.data.tool_calls}</p>
                  </div>
                  <div>
                    <p className="text-quantara-muted">State Preservation</p>
                    <p className="mt-0.5 text-sm font-semibold text-emerald-300">
                      {side.data.state_preservation_score}%
                    </p>
                  </div>
                  <div>
                    <p className="text-quantara-muted">Execution Time</p>
                    <p className="mt-0.5 text-sm font-semibold text-white">{side.data.execution_time_ms} ms</p>
                  </div>
                </div>
              </div>
            ))}
          </section>

          {/* Charts */}
          <section className="grid grid-cols-1 gap-6 xl:grid-cols-2">
            <div className="glass-card p-6">
              <h3 className="mb-3 text-base font-semibold text-white">Metric Comparison (Bar)</h3>
              <div className="h-[300px] w-full">
                <ResponsiveContainer>
                  <BarChart data={barData}>
                    <CartesianGrid strokeDasharray="3 3" stroke="rgba(148,163,184,0.12)" />
                    <XAxis dataKey="metric" tick={{ fill: "#94A3B8", fontSize: 11 }} axisLine={false} />
                    <YAxis domain={[0, 100]} tick={{ fill: "#94A3B8", fontSize: 11 }} axisLine={false} />
                    <Tooltip
                      contentStyle={{
                        backgroundColor: "#101629",
                        border: "1px solid #23304F",
                        borderRadius: "10px",
                        color: "#F8FAFC",
                        fontSize: "12px",
                      }}
                    />
                    <Legend wrapperStyle={{ fontSize: "12px" }} />
                    <Bar dataKey="baseline" name="Baseline" fill="#64748B" radius={[6, 6, 0, 0]} />
                    <Bar dataKey="recovery" name="Recovery-Enabled" fill="#22D3EE" radius={[6, 6, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div className="glass-card p-6">
              <h3 className="mb-3 text-base font-semibold text-white">Resilience Profile (Radar)</h3>
              <div className="h-[300px] w-full">
                <ResponsiveContainer>
                  <RadarChart data={barData}>
                    <PolarGrid stroke="#23304F" />
                    <PolarAngleAxis dataKey="metric" tick={{ fill: "#CBD5E1", fontSize: 11 }} />
                    <PolarRadiusAxis domain={[0, 100]} tick={{ fill: "#64748B", fontSize: 10 }} />
                    <Radar name="Baseline" dataKey="baseline" stroke="#94A3B8" fill="#64748B" fillOpacity={0.28} />
                    <Radar name="Recovery-Enabled" dataKey="recovery" stroke="#8B5CF6" fill="#8B5CF6" fillOpacity={0.35} />
                    <Legend wrapperStyle={{ fontSize: "12px" }} />
                  </RadarChart>
                </ResponsiveContainer>
              </div>
            </div>
          </section>
        </>
      )}
    </div>
  );
}
