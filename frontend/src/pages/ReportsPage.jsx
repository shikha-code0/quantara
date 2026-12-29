import React, { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { Download, FileBarChart2, PlusCircle, Printer } from "lucide-react";
import PageHeader from "../components/PageHeader";
import StatusBadge from "../components/StatusBadge";
import LoadingState from "../components/LoadingState";
import ErrorState from "../components/ErrorState";
import EmptyState from "../components/EmptyState";
import { api } from "../services/api";

export default function ReportsPage() {
  const [params] = useSearchParams();
  const runIdParam = params.get("runId");

  const [reports, setReports] = useState([]);
  const [runs, setRuns] = useState([]);
  const [selectedRunId, setSelectedRunId] = useState(runIdParam || "");
  const [activeReport, setActiveReport] = useState(null);
  const [loading, setLoading] = useState(true);
  const [generating, setGenerating] = useState(false);
  const [error, setError] = useState("");

  const loadAll = async () => {
    setLoading(true);
    setError("");
    try {
      const [repList, runList] = await Promise.all([api.listReports(), api.listSimulations()]);
      const safeReports = Array.isArray(repList) ? repList : [];
      const safeRuns = Array.isArray(runList) ? runList : [];
      setReports(safeReports);
      setRuns(safeRuns);
      if (!selectedRunId && safeRuns.length) {
        setSelectedRunId(runIdParam || safeRuns[0].id);
      }
      if (safeReports.length) {
        const detail = await api.getReport(safeReports[0].id);
        setActiveReport(detail);
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadAll();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  useEffect(() => {
    if (runIdParam) {
      setSelectedRunId(runIdParam);
    }
  }, [runIdParam]);

  const handleSelectReport = async (id) => {
    try {
      const detail = await api.getReport(id);
      setActiveReport(detail);
    } catch (err) {
      setError(err.message);
    }
  };

  const handleGenerate = async () => {
    if (!selectedRunId) return;
    setGenerating(true);
    setError("");
    try {
      const created = await api.generateReport(selectedRunId);
      setActiveReport(created);
      const repList = await api.listReports();
      setReports(repList || []);
    } catch (err) {
      setError(err.message);
    } finally {
      setGenerating(false);
    }
  };

  if (loading) return <LoadingState label="Loading evaluation reports..." />;

  const data = activeReport?.report_data;
  const summary = data?.summary;

  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="Quantitative Documentation"
        title="Evaluation Reports"
        description="Generate, inspect, print, and export structured Markdown evaluation reports derived strictly from persisted SQLite logs."
        actions={
          <div className="no-print flex flex-wrap items-center gap-2">
            <select
              aria-label="Select run to generate report"
              value={selectedRunId}
              onChange={(e) => setSelectedRunId(e.target.value)}
              className="input-field w-auto max-w-[240px] py-2 text-xs"
            >
              {runs.map((r) => (
                <option key={r.id} value={r.id}>
                  {r.is_sample ? "[Sample] " : ""}
                  {r.agent_type === "recovery_enabled" ? "Recovery" : "Baseline"} — {r.resilience_score}/100
                </option>
              ))}
            </select>
            <button type="button" disabled={generating || !selectedRunId} onClick={handleGenerate} className="btn-primary py-2 text-xs">
              <PlusCircle className="h-3.5 w-3.5" />
              {generating ? "Generating..." : "Generate Report"}
            </button>
          </div>
        }
      />

      {error && <ErrorState message={error} onRetry={loadAll} />}

      <div className="grid grid-cols-1 gap-6 xl:grid-cols-12">
        {/* Saved report list */}
        <div className="no-print glass-card p-5 xl:col-span-4">
          <h2 className="text-sm font-semibold text-white">Saved Reports ({reports.length})</h2>
          <div className="mt-3 space-y-2.5">
            {reports.length === 0 ? (
              <p className="text-xs text-quantara-muted">No reports generated yet.</p>
            ) : (
              reports.map((r) => {
                const selected = activeReport?.id === r.id;
                return (
                  <button
                    key={r.id}
                    type="button"
                    onClick={() => handleSelectReport(r.id)}
                    className={`w-full rounded-xl border p-3 text-left transition ${
                      selected
                        ? "border-quantara-violet bg-quantara-violet/15"
                        : "border-quantara-border bg-[#0D1324] hover:border-quantara-cyan/40"
                    }`}
                  >
                    <div className="flex items-center justify-between gap-2">
                      <span className="truncate text-xs font-semibold text-white">{r.title}</span>
                      <span className="font-mono text-xs font-bold text-quantara-cyan">
                        {r.summary?.resilience_score ?? 0}
                      </span>
                    </div>
                    <div className="mt-1.5 flex items-center gap-2 text-[11px] text-quantara-muted">
                      <span>{r.summary?.agent_type === "recovery_enabled" ? "Recovery" : "Baseline"}</span>
                      <span>·</span>
                      <span className="capitalize">{r.summary?.difficulty}</span>
                      {r.is_sample && <StatusBadge status="sample" label="Sample" />}
                    </div>
                  </button>
                );
              })
            )}
          </div>
        </div>

        {/* Report viewer */}
        <div className="xl:col-span-8">
          {!activeReport || !summary ? (
            <EmptyState
              icon={FileBarChart2}
              title="Select or generate a report"
              description="Choose a simulation run from the dropdown above and click Generate Report."
            />
          ) : (
            <article className="glass-card space-y-6 p-6 sm:p-8">
              <div className="flex flex-col gap-4 border-b border-quantara-border/70 pb-5 sm:flex-row sm:items-start sm:justify-between">
                <div>
                  <p className="text-[11px] font-semibold uppercase tracking-[0.2em] text-quantara-cyan">
                    QUANTARA — Quantitative AI Evaluation
                  </p>
                  <h2 className="mt-1 text-xl font-bold text-white">{activeReport.title}</h2>
                  <p className="mt-1 text-xs text-quantara-muted">
                    Run ID: <span className="font-mono text-slate-300">{activeReport.run_id}</span> · Generated{" "}
                    {new Date(activeReport.created_at).toLocaleString()}
                  </p>
                </div>
                <div className="no-print flex flex-wrap gap-2">
                  <button type="button" onClick={() => window.print()} className="btn-secondary py-2 text-xs">
                    <Printer className="h-3.5 w-3.5" />
                    Print
                  </button>
                  <a
                    href={api.exportReportUrl(activeReport.id)}
                    download
                    className="btn-primary py-2 text-xs"
                  >
                    <Download className="h-3.5 w-3.5" />
                    Export .md
                  </a>
                </div>
              </div>

              {/* Headline metrics */}
              <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
                <div className="rounded-xl border border-quantara-border bg-[#0D1324] p-3.5">
                  <p className="text-[11px] text-quantara-muted">Resilience Score</p>
                  <p className="mt-1 text-2xl font-bold text-white">{summary.resilience_score}/100</p>
                  <p className="text-[11px] text-quantara-cyan">{summary.score_interpretation}</p>
                </div>
                <div className="rounded-xl border border-quantara-border bg-[#0D1324] p-3.5">
                  <p className="text-[11px] text-quantara-muted">Task Completion</p>
                  <p className="mt-1 text-2xl font-bold text-white">
                    {summary.completed_tasks}/{summary.total_tasks}
                  </p>
                  <p className="text-[11px] text-emerald-300">Verified state</p>
                </div>
                <div className="rounded-xl border border-quantara-border bg-[#0D1324] p-3.5">
                  <p className="text-[11px] text-quantara-muted">Failures / Recoveries</p>
                  <p className="mt-1 text-2xl font-bold text-white">
                    {summary.total_failures} / {summary.successful_recoveries}
                  </p>
                  <p className="text-[11px] text-amber-300">Logged events</p>
                </div>
                <div className="rounded-xl border border-quantara-border bg-[#0D1324] p-3.5">
                  <p className="text-[11px] text-quantara-muted">Tool Calls</p>
                  <p className="mt-1 text-2xl font-bold text-white">{summary.tool_calls}</p>
                  <p className="text-[11px] text-slate-300">{summary.repeated_actions} repeated</p>
                </div>
              </div>

              {/* Metrics breakdown table */}
              <div>
                <h3 className="mb-2 text-sm font-semibold text-white">Evaluation Metrics Breakdown</h3>
                <div className="overflow-x-auto rounded-xl border border-quantara-border">
                  <table className="w-full text-left text-xs">
                    <thead className="bg-[#0D1324] text-quantara-muted">
                      <tr>
                        <th className="px-3.5 py-2.5">Metric</th>
                        <th className="px-3.5 py-2.5">Weight</th>
                        <th className="px-3.5 py-2.5">Observation</th>
                        <th className="px-3.5 py-2.5">Score</th>
                        <th className="px-3.5 py-2.5">Contribution</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-quantara-border/50">
                      {(data.metrics_breakdown?.components || []).map((c) => (
                        <tr key={c.metric}>
                          <td className="px-3.5 py-2.5 font-medium text-white">{c.metric}</td>
                          <td className="px-3.5 py-2.5 font-mono text-slate-300">{c.weight}%</td>
                          <td className="px-3.5 py-2.5 text-quantara-muted">{c.raw_value}</td>
                          <td className="px-3.5 py-2.5 font-mono text-white">{c.score}</td>
                          <td className="px-3.5 py-2.5 font-mono text-quantara-cyan">{c.weighted_contribution}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>

              {/* Comparison section if linked */}
              {data.comparison && (
                <div className="rounded-xl border border-cyan-500/30 bg-cyan-500/5 p-4 text-xs">
                  <p className="font-semibold text-quantara-cyan">Linked Agent Arena Comparison</p>
                  <p className="mt-1 text-slate-200">{data.comparison.summary}</p>
                </div>
              )}

              {/* Final analysis */}
              <div className="border-t border-quantara-border/60 pt-4">
                <h3 className="text-sm font-semibold text-white">Final Analysis</h3>
                <p className="mt-1.5 text-sm leading-relaxed text-slate-300">{data.final_analysis}</p>
              </div>
            </article>
          )}
        </div>
      </div>
    </div>
  );
}
