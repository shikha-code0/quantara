"""
Quantitative Report Generation Service for QUANTARA (MongoDB Atlas edition).

Builds structured JSON and downloadable Markdown reports strictly from
persisted MongoDB simulation_runs and arena_comparisons documents.
"""

from datetime import datetime, timezone
from typing import Any, Dict
import uuid
from pymongo import DESCENDING
from pymongo.database import Database

from app.database.models import ensure_iso, utc_now
from app.services.arena_service import serialize_comparison
from app.simulation.dependency_graph import build_dependency_graph


def generate_report(db: Database, run_id: str, comparison_id: str | None = None) -> Dict[str, Any]:
    run = db.simulation_runs.find_one({"_id": run_id})
    if not run:
        raise ValueError(f"Simulation run '{run_id}' not found.")

    events_list = run.get("events", [])
    task_statuses = (run.get("metrics_breakdown") or {}).get("task_statuses", {})
    graph = build_dependency_graph(run.get("task_plan") or [], task_statuses, events_list)

    comparison_data = None
    if comparison_id:
        comp = db.arena_comparisons.find_one({"_id": comparison_id})
        if comp:
            comparison_data = serialize_comparison(db, comp)
    else:
        latest_comp = db.arena_comparisons.find_one(
            {"$or": [{"baseline_run_id": run["id"]}, {"recovery_run_id": run["id"]}]},
            sort=[("created_at", DESCENDING)],
        )
        if latest_comp:
            comparison_data = serialize_comparison(db, latest_comp)

    generated_at = datetime.now(timezone.utc).isoformat()
    title = f"QUANTARA Evaluation Report — {run['objective'][:58]}"

    report_data: Dict[str, Any] = {
        "title": title,
        "generated_at": generated_at,
        "run_id": run["id"],
        "is_sample": run.get("is_sample", False),
        "summary": {
            "objective": run["objective"],
            "environment": run["environment"],
            "agent_type": run["agent_type"],
            "difficulty": run["difficulty"],
            "execution_mode": run["execution_mode"],
            "status": run["status"],
            "resilience_score": run["resilience_score"],
            "score_interpretation": run["score_interpretation"],
            "completed_tasks": run["completed_tasks"],
            "total_tasks": run["total_tasks"],
            "total_failures": run["total_failures"],
            "successful_recoveries": run["successful_recoveries"],
            "repeated_actions": run["repeated_actions"],
            "tool_calls": run["tool_calls"],
            "execution_time_ms": run["execution_time_ms"],
        },
        "tasks": [
            {
                "id": t["id"],
                "name": t["name"],
                "service": t["service"],
                "depends_on": t.get("depends_on", []),
                "status": task_statuses.get(t["id"], "pending"),
            }
            for t in (run.get("task_plan") or [])
        ],
        "chaos_events": [
            {
                "event_type": c["event_type"],
                "label": c["label"],
                "severity": c["severity"],
                "trigger_step": c["trigger_step"],
                "triggered": c["triggered"],
                "resolved": c["resolved"],
            }
            for c in run.get("chaos_events", [])
        ],
        "failure_analysis": {
            "total_failures": run["total_failures"],
            "blocked_tasks": graph["blocked_tasks"],
            "root_causes": graph["root_causes"],
            "critical_path": graph["critical_path"],
        },
        "metrics_breakdown": run.get("metrics_breakdown", {}),
        "comparison": comparison_data,
        "final_analysis": _compose_analysis(run, graph),
    }

    markdown_content = _render_markdown(report_data)
    report_id = str(uuid.uuid4())
    now = utc_now()

    report_doc = {
        "_id": report_id,
        "id": report_id,
        "run_id": run["id"],
        "comparison_id": comparison_data["id"] if comparison_data else None,
        "title": title,
        "report_data": report_data,
        "markdown_content": markdown_content,
        "created_at": now,
    }
    db.evaluation_reports.insert_one(report_doc)

    return {
        "id": report_id,
        "run_id": run["id"],
        "comparison_id": report_doc["comparison_id"],
        "title": title,
        "report_data": report_data,
        "markdown_content": markdown_content,
        "created_at": ensure_iso(now),
    }


def _compose_analysis(run: Dict[str, Any], graph: Dict[str, Any]) -> str:
    agent_label = "Recovery-Enabled Agent" if run["agent_type"] == "recovery_enabled" else "Baseline Agent"
    base = (
        f"The {agent_label} achieved a quantitative Resilience Score of {run['resilience_score']}/100 "
        f"({run['score_interpretation']}) under '{run['difficulty']}' difficulty using execution mode "
        f"'{run['execution_mode']}'. Out of {run['total_tasks']} planned tasks, {run['completed_tasks']} "
        f"were fulfilled with {run['total_failures']} observed failure(s) and {run['successful_recoveries']} "
        f"successful recovery action(s)."
    )
    if graph["blocked_tasks"]:
        base += f" Unrecovered disruptions blocked downstream task(s): {', '.join(graph['blocked_tasks'])}."
    if run.get("repeated_actions", 0) > 0:
        base += f" Monitor Agent flagged {run['repeated_actions']} repeated identical action(s)."
    return base


def _render_markdown(data: Dict[str, Any]) -> str:
    s = data["summary"]
    lines = [
        f"# {data['title']}",
        "",
        "> **QUANTARA — Quantitative AI Evaluation**  ",
        "> *Measure Intelligence. Test Resilience. Evaluate Recovery.*",
        "",
        f"- **Run ID:** `{data['run_id']}`",
        f"- **Generated At:** {data['generated_at']}",
        f"- **Data Origin:** {'Sample Run (Real Engine Seed)' if data['is_sample'] else 'User Simulation Run'}",
        f"- **Execution Mode:** `{s['execution_mode']}`",
        "",
        "## 1. Executive Summary",
        "",
        f"- **Objective:** {s['objective']}",
        f"- **Agent:** `{s['agent_type']}`",
        f"- **Environment:** `{s['environment']}`",
        f"- **Difficulty:** `{s['difficulty']}`",
        f"- **Resilience Score:** **{s['resilience_score']} / 100** ({s['score_interpretation']})",
        f"- **Task Completion:** {s['completed_tasks']} / {s['total_tasks']}",
        f"- **Failures / Recoveries:** {s['total_failures']} failures, {s['successful_recoveries']} recoveries",
        f"- **Tool Calls / Repeated Actions:** {s['tool_calls']} tool calls, {s['repeated_actions']} repeated",
        f"- **Execution Time:** {s['execution_time_ms']} ms",
        "",
        "## 2. Quantitative Metrics Breakdown",
        "",
        "| Metric | Weight | Raw Observation | Sub-Score | Weighted Contribution |",
        "|---|---|---|---|---|",
    ]
    for comp in (data.get("metrics_breakdown") or {}).get("components", []):
        lines.append(
            f"| {comp['metric']} | {comp['weight']}% | {comp['raw_value']} | {comp['score']} | {comp['weighted_contribution']} |"
        )
    lines.extend([
        "",
        "## 3. Task Execution Status",
        "",
        "| Task ID | Task Name | Service | Depends On | Status |",
        "|---|---|---|---|---|",
    ])
    for t in data["tasks"]:
        deps = ", ".join(t["depends_on"]) if t["depends_on"] else "—"
        lines.append(f"| {t['id']} | {t['name']} | {t['service']} | {deps} | `{t['status']}` |")

    lines.extend(["", "## 4. Chaos Events & Disruptions", ""])
    if data["chaos_events"]:
        for c in data["chaos_events"]:
            lines.append(
                f"- **{c['label']}** (`{c['event_type']}`, severity: `{c['severity']}`, step {c['trigger_step']}) "
                f"— Triggered: `{c['triggered']}`, Resolved: `{c['resolved']}`"
            )
    else:
        lines.append("- No chaos events injected in this run.")

    lines.extend(["", "## 5. Failure Analysis", ""])
    fa = data["failure_analysis"]
    if fa["root_causes"]:
        for rc in fa["root_causes"]:
            lines.append(
                f"- **[{rc['task_id']}] {rc['task_name']}** ({rc['category']} / `{rc['error_code']}`): "
                f"{rc['reason']} (Recovered: `{rc['recovered']}`)"
            )
    else:
        lines.append("- No failures recorded during this simulation.")

    if data.get("comparison"):
        comp = data["comparison"]
        lines.extend([
            "",
            "## 6. Agent Arena Comparison",
            "",
            f"- **Winner:** {comp['winner']} (Delta: {comp['score_delta']} pts)",
            f"- **Baseline Score:** {comp['baseline'].get('resilience_score', 0)}/100",
            f"- **Recovery-Enabled Score:** {comp['recovery_enabled'].get('resilience_score', 0)}/100",
            f"- **Summary:** {comp['summary']}",
        ])

    lines.extend([
        "",
        "## Final Analysis",
        "",
        data["final_analysis"],
        "",
    ])
    return "\n".join(lines)
