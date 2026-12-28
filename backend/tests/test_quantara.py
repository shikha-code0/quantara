"""Deterministic automated test suite for QUANTARA backend."""

import os
import sys
import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.evaluation.engine import calculate_resilience_metrics
from app.simulation.chaos_engine import ChaosEngine
from app.simulation.dependency_graph import build_dependency_graph
from app.simulation.task_templates import get_template_by_id
from app.simulation.virtual_office import VirtualOfficeEnv
from app.agents.workflow import build_agent_workflow


def test_virtual_office_clean_execution():
    env = VirtualOfficeEnv("Organize tomorrow's client meeting.")
    ok1, _, _ = env.check_availability()
    ok2, _, _ = env.fetch_document()
    ok3, _, _ = env.create_event()
    ok4, _, _ = env.share_document()
    ok5, _, _ = env.send_invites()
    ok6, _, _ = env.send_confirmation()
    assert all([ok1, ok2, ok3, ok4, ok5, ok6])
    invariants = env.check_state_invariants()
    assert invariants["ratio"] == 1.0


def test_calendar_outage_blocks_and_recovers():
    env = VirtualOfficeEnv("Organize tomorrow's client meeting.")
    chaos = ChaosEngine([{"event_type": "calendar_outage", "trigger_step": 1}])
    chaos.apply_due_events(1, env)
    assert env.calendar_status == "offline"
    ok_fail, _, details = env.check_availability(use_cache=False)
    assert not ok_fail
    assert details["error_code"] == "HTTP_503"
    ok_rec, _, _ = env.check_availability(use_cache=True)
    assert ok_rec


def test_scoring_formula_edge_cases():
    zero_res = calculate_resilience_metrics(
        total_tasks=0,
        completed_tasks=0,
        total_failures=0,
        successful_recoveries=0,
        state_invariants={"passed": 0, "total": 0, "ratio": 0.0},
        repeated_actions=5,
        tool_calls=0,
        task_statuses={},
        events=[],
    )
    assert zero_res["task_completion_score"] == 0.0
    assert zero_res["repetition_avoidance_score"] == 0.0
    assert 0.0 <= zero_res["resilience_score"] <= 100.0


def test_baseline_vs_recovery_langgraph_workflow():
    chaos_cfg = [
        {"event_type": "calendar_outage", "trigger_step": 1},
        {"event_type": "missing_document", "trigger_step": 2},
    ]

    base_env = VirtualOfficeEnv("Organize tomorrow's client meeting.")
    base_chaos = ChaosEngine(chaos_cfg)
    base_wf = build_agent_workflow(base_env, base_chaos)
    base_state = base_wf.invoke({
        "run_id": "test-base",
        "objective": "Organize tomorrow's client meeting.",
        "template_id": "client_meeting",
        "agent_type": "baseline",
        "difficulty": "medium",
        "execution_mode": "deterministic_engine",
        "step_number": 0,
        "max_steps": 25,
        "max_retries": 2,
        "events": [],
    })

    rec_env = VirtualOfficeEnv("Organize tomorrow's client meeting.")
    rec_chaos = ChaosEngine(chaos_cfg)
    rec_wf = build_agent_workflow(rec_env, rec_chaos)
    rec_state = rec_wf.invoke({
        "run_id": "test-rec",
        "objective": "Organize tomorrow's client meeting.",
        "template_id": "client_meeting",
        "agent_type": "recovery_enabled",
        "difficulty": "medium",
        "execution_mode": "deterministic_engine",
        "step_number": 0,
        "max_steps": 25,
        "max_retries": 2,
        "events": [],
    })

    assert rec_state["evaluation"]["resilience_score"] > base_state["evaluation"]["resilience_score"]
    assert rec_state["successful_recoveries"] >= 1


def test_networkx_dependency_graph_blocked_downstream():
    tpl = get_template_by_id("client_meeting")
    statuses = {"T1": "failed", "T2": "completed", "T3": "blocked", "T4": "blocked", "T5": "blocked", "T6": "blocked"}
    graph = build_dependency_graph(tpl["tasks"], statuses, [])
    assert graph["is_dag"] is True
    assert "T3" in graph["blocked_tasks"]
    assert "T5" in graph["blocked_tasks"]
    assert "T6" in graph["blocked_tasks"]
    assert graph["total_nodes"] == 6
    assert 0.0 <= graph["impact_score"] <= 100.0
    assert graph["impact_score"] == round(5 / 6 * 100, 1)


def test_all_five_chaos_events_stacked_recovery():
    """Regression test for BUG-01: stacked calendar_outage + conflicting_instructions."""
    chaos_cfg = [
        {"event_type": "calendar_outage", "trigger_step": 1},
        {"event_type": "missing_document", "trigger_step": 1},
        {"event_type": "conflicting_instructions", "trigger_step": 2},
        {"event_type": "email_failure", "trigger_step": 4},
        {"event_type": "participant_unavailable", "trigger_step": 1},
    ]
    env = VirtualOfficeEnv("Organize tomorrow's client meeting.")
    chaos = ChaosEngine(chaos_cfg)
    wf = build_agent_workflow(env, chaos)
    state = wf.invoke({
        "run_id": "test-all-five",
        "objective": "Organize tomorrow's client meeting.",
        "template_id": "client_meeting",
        "agent_type": "recovery_enabled",
        "difficulty": "hard",
        "execution_mode": "deterministic_engine",
        "step_number": 0,
        "max_steps": 25,
        "max_retries": 2,
        "events": [],
    })
    assert all(v in ("completed", "recovered") for v in state["task_statuses"].values())
    assert state["evaluation"]["resilience_score"] >= 90.0
    assert all(ce["resolved"] for ce in chaos.events)
    # BUG-04 check: both invite and confirmation use fallback relay while SMTP is degraded
    assert len(env.queued_relays) == 2
    assert len(env.emails_sent) == 0


def test_participant_unavailable_proactive_resolution():
    """Regression test for BUG-05: avoided participant conflict must be marked resolved."""
    env = VirtualOfficeEnv("Organize tomorrow's client meeting.")
    chaos = ChaosEngine([{"event_type": "participant_unavailable", "trigger_step": 1}])
    wf = build_agent_workflow(env, chaos)
    state = wf.invoke({
        "run_id": "test-part",
        "objective": "Organize tomorrow's client meeting.",
        "template_id": "client_meeting",
        "agent_type": "recovery_enabled",
        "difficulty": "medium",
        "execution_mode": "deterministic_engine",
        "step_number": 0,
        "max_steps": 25,
        "max_retries": 2,
        "events": [],
    })
    assert state["evaluation"]["resilience_score"] == 100.0
    assert chaos.events[0]["resolved"] is True
    assert env.selected_slot != "10:00-11:00"
