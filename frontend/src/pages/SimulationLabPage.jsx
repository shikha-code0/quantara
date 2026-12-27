import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { Calendar, FileText, Mail, Play, RotateCcw, Server } from "lucide-react";
import PageHeader from "../components/PageHeader";
import ChaosEventCard from "../components/ChaosEventCard";
import StatusBadge from "../components/StatusBadge";
import LoadingState from "../components/LoadingState";
import ErrorState from "../components/ErrorState";
import ConfirmationDialog from "../components/ConfirmationDialog";
import { AGENT_OPTIONS, DIFFICULTY_OPTIONS } from "../data/constants";
import { api } from "../services/api";

export default function SimulationLabPage() {
  const navigate = useNavigate();
  const [templates, setTemplates] = useState([]);
  const [chaosCatalog, setChaosCatalog] = useState([]);
  const [loading, setLoading] = useState(true);
  const [launching, setLaunching] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [confirmReset, setConfirmReset] = useState(false);

  // Configuration state
  const [templateId, setTemplateId] = useState("client_meeting");
  const [objective, setObjective] = useState("Organize tomorrow's client meeting.");
  const [agentType, setAgentType] = useState("recovery_enabled");
  const [difficulty, setDifficulty] = useState("medium");
  const [selectedChaos, setSelectedChaos] = useState(["calendar_outage", "missing_document"]);
  const [envStatus, setEnvStatus] = useState({ calendar: "online", email: "online", documents: "online" });

  useEffect(() => {
    api
      .getTemplates()
      .then((data) => {
        setTemplates(data.templates || []);
        setChaosCatalog(data.chaos_catalog || []);
      })
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, []);

  const handleSelectTemplate = (tpl) => {
    setTemplateId(tpl.id);
    setObjective(tpl.objective);
    setDifficulty(tpl.default_difficulty || "medium");
  };

  const toggleChaos = (chaos) => {
    setSelectedChaos((prev) =>
      prev.includes(chaos.event_type)
        ? prev.filter((item) => item !== chaos.event_type)
        : [...prev, chaos.event_type]
    );
  };

  const handleLaunch = async (e) => {
    e.preventDefault();
    if (objective.trim().length < 5) {
      setError("Please enter a task objective of at least 5 characters.");
      return;
    }
    setLaunching(true);
    setError("");
    setNotice("");
    try {
      const payload = {
        objective: objective.trim(),
        template_id: templateId,
        environment: "virtual_office",
        agent_type: agentType,
        difficulty,
        chaos_events: selectedChaos.map((eventType) => {
          const def = chaosCatalog.find((c) => c.event_type === eventType);
          return {
            event_type: eventType,
            trigger_step: def?.default_trigger_step || 2,
          };
        }),
      };
      const run = await api.createSimulation(payload);
      navigate(`/live?runId=${run.id}&autoplay=1`);
    } catch (err) {
      setError(err.message);
    } finally {
      setLaunching(false);
    }
  };

  const handleReset = async () => {
    setConfirmReset(false);
    try {
      const res = await api.resetEnvironment();
      setEnvStatus(res.environment?.services || { calendar: "online", email: "online", documents: "online" });
      setSelectedChaos([]);
      setTemplateId("client_meeting");
      setObjective("Organize tomorrow's client meeting.");
      setDifficulty("medium");
      setAgentType("recovery_enabled");
      setNotice(res.message || "Virtual Office environment reset.");
    } catch (err) {
      setError(err.message);
    }
  };

  if (loading) return <LoadingState label="Loading Simulation Lab templates and chaos catalog..." />;

  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="Experiment Configuration"
        title="Simulation Lab"
        description="Configure an objective, agent policy, difficulty profile, and unexpected disruptions before executing a real LangGraph run inside the Virtual Office."
        actions={
          <button type="button" onClick={() => setConfirmReset(true)} className="btn-secondary">
            <RotateCcw className="h-4 w-4" />
            Reset Environment
          </button>
        }
      />

      {error && <ErrorState message={error} onRetry={() => setError("")} />}
      {notice && (
        <div className="glass-card border-emerald-500/35 bg-emerald-500/10 px-4 py-3 text-sm text-emerald-200">
          {notice}
        </div>
      )}

      <form onSubmit={handleLaunch} className="grid grid-cols-1 gap-6 xl:grid-cols-12">
        <div className="space-y-6 xl:col-span-8">
          {/* Task Objective & Templates */}
          <div className="glass-card p-6">
            <h2 className="text-base font-semibold text-white">1. Task Objective & Templates</h2>
            <p className="mt-1 text-xs text-quantara-muted">
              Choose a structured template or customize the objective manually.
            </p>
            <div className="mt-4 grid grid-cols-1 gap-3 md:grid-cols-3">
              {templates.map((tpl) => {
                const active = templateId === tpl.id;
                return (
                  <button
                    key={tpl.id}
                    type="button"
                    onClick={() => handleSelectTemplate(tpl)}
                    className={`rounded-xl border p-3.5 text-left transition ${
                      active
                        ? "border-quantara-cyan bg-quantara-cyan/10"
                        : "border-quantara-border bg-[#0D1324]/80 hover:border-quantara-violet/45"
                    }`}
                  >
                    <p className="text-xs font-semibold text-white">{tpl.title}</p>
                    <p className="mt-1 line-clamp-2 text-[11px] text-quantara-muted">
                      {tpl.description}
                    </p>
                  </button>
                );
              })}
            </div>

            <div className="mt-4">
              <label htmlFor="objective-input" className="mb-1.5 block text-xs font-medium text-slate-300">
                Task Objective
              </label>
              <textarea
                id="objective-input"
                rows={2}
                value={objective}
                onChange={(e) => setObjective(e.target.value)}
                className="input-field resize-none"
                placeholder="Organize tomorrow's client meeting."
              />
            </div>
          </div>

          {/* Agent & Difficulty Selection */}
          <div className="grid grid-cols-1 gap-6 md:grid-cols-2">
            <div className="glass-card p-6">
              <h2 className="text-base font-semibold text-white">2. Agent Architecture</h2>
              <div className="mt-3 space-y-3">
                {AGENT_OPTIONS.map((opt) => (
                  <button
                    key={opt.id}
                    type="button"
                    onClick={() => setAgentType(opt.id)}
                    className={`w-full rounded-xl border p-3.5 text-left transition ${
                      agentType === opt.id
                        ? "border-quantara-violet bg-quantara-violet/15 shadow-neon-violet"
                        : "border-quantara-border bg-[#0D1324]/80 hover:border-quantara-border"
                    }`}
                  >
                    <div className="flex items-center justify-between">
                      <span className="text-sm font-semibold text-white">{opt.label}</span>
                      {agentType === opt.id && <StatusBadge status="violet" label="Selected" />}
                    </div>
                    <p className="mt-1 text-xs text-quantara-muted">{opt.description}</p>
                  </button>
                ))}
              </div>
            </div>

            <div className="glass-card p-6">
              <h2 className="text-base font-semibold text-white">3. Scenario Difficulty</h2>
              <div className="mt-3 space-y-3">
                {DIFFICULTY_OPTIONS.map((opt) => (
                  <button
                    key={opt.id}
                    type="button"
                    onClick={() => setDifficulty(opt.id)}
                    className={`w-full rounded-xl border p-3.5 text-left transition ${
                      difficulty === opt.id
                        ? "border-quantara-blue bg-quantara-blue/15"
                        : "border-quantara-border bg-[#0D1324]/80 hover:border-quantara-border"
                    }`}
                  >
                    <div className="flex items-center justify-between">
                      <span className="text-sm font-semibold text-white">{opt.label}</span>
                      {difficulty === opt.id && <StatusBadge status="blue" label="Active" />}
                    </div>
                    <p className="mt-1 text-xs text-quantara-muted">{opt.description}</p>
                  </button>
                ))}
              </div>
            </div>
          </div>

          {/* Chaos Event Injection Matrix */}
          <div className="glass-card p-6">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div>
                <h2 className="text-base font-semibold text-white">4. Chaos Event Configuration</h2>
                <p className="mt-1 text-xs text-quantara-muted">
                  Select unexpected failures to inject into the Virtual Office during execution.
                </p>
              </div>
              <StatusBadge status="warning" label={`${selectedChaos.length} event(s) selected`} />
            </div>

            <div className="mt-4 grid grid-cols-1 gap-3 md:grid-cols-2">
              {chaosCatalog.map((chaos) => (
                <ChaosEventCard
                  key={chaos.event_type}
                  chaos={chaos}
                  selected={selectedChaos.includes(chaos.event_type)}
                  onToggle={toggleChaos}
                />
              ))}
            </div>
          </div>
        </div>

        {/* Right sticky launch summary */}
        <div className="space-y-4 xl:col-span-4">
          <div className="glass-card sticky top-24 p-6">
            <div className="flex items-center gap-2">
              <Server className="h-4 w-4 text-quantara-cyan" />
              <h2 className="text-base font-semibold text-white">Virtual Office Environment</h2>
            </div>
            <p className="mt-1 text-xs text-quantara-muted">
              Isolated stateful services monitored by the Evaluator Agent.
            </p>

            <div className="mt-4 space-y-2.5">
              {[
                { name: "Calendar Service", icon: Calendar, key: "calendar" },
                { name: "Email Service", icon: Mail, key: "email" },
                { name: "Document Storage", icon: FileText, key: "documents" },
              ].map((svc) => (
                <div
                  key={svc.key}
                  className="flex items-center justify-between rounded-xl border border-quantara-border/70 bg-[#0D1324] px-3.5 py-2.5"
                >
                  <div className="flex items-center gap-2.5 text-sm text-slate-200">
                    <svc.icon className="h-4 w-4 text-quantara-cyan" />
                    {svc.name}
                  </div>
                  <StatusBadge status={envStatus[svc.key] || "online"} showDot />
                </div>
              ))}
            </div>

            <div className="mt-5 space-y-2 border-t border-quantara-border/60 pt-4 text-xs">
              <div className="flex justify-between">
                <span className="text-quantara-muted">Agent Mode</span>
                <span className="font-medium text-white capitalize">
                  {agentType.replace("_", " ")}
                </span>
              </div>
              <div className="flex justify-between">
                <span className="text-quantara-muted">Difficulty</span>
                <span className="font-medium text-white capitalize">{difficulty}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-quantara-muted">Injected Chaos</span>
                <span className="font-medium text-amber-300">{selectedChaos.length}</span>
              </div>
            </div>

            <button type="submit" disabled={launching} className="btn-primary mt-6 w-full py-3">
              <Play className="h-4 w-4" />
              {launching ? "Executing LangGraph Workflow..." : "Launch Simulation"}
            </button>
            <p className="mt-2.5 text-center text-[11px] text-quantara-muted">
              Runs real backend orchestration and persists logs to SQLite.
            </p>
          </div>
        </div>
      </form>

      <ConfirmationDialog
        open={confirmReset}
        title="Reset Virtual Office environment?"
        message="This restores all simulated services (Calendar, Email, Document Storage) to online baseline and clears your current form selection. Saved SQLite history is preserved."
        confirmLabel="Reset Environment"
        onConfirm={handleReset}
        onCancel={() => setConfirmReset(false)}
      />
    </div>
  );
}
