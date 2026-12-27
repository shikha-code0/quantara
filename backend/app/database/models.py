"""
ORM models for QUANTARA persistent simulation history.

Tables:
- simulation_runs: Each experiment run with objective, config, env state, and scores.
- execution_events: Step-by-step agent decisions, tool calls, failures, and recoveries.
- chaos_injections: Disruptions configured or dynamically injected into a run.
- arena_comparisons: Paired Baseline vs Recovery-Enabled evaluations.
- adaptive_recommendations: Rule-based follow-up test scenarios derived from failures.
- evaluation_reports: Generated evaluation reports persisted for viewing/export.
"""

from datetime import datetime, timezone
from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
)
from sqlalchemy.orm import relationship

from app.database.connection import Base


def utc_now():
    return datetime.now(timezone.utc)


class SimulationRun(Base):
    __tablename__ = "simulation_runs"

    id = Column(String(36), primary_key=True, index=True)
    objective = Column(Text, nullable=False)
    template_id = Column(String(64), nullable=True)
    environment = Column(String(64), nullable=False, default="virtual_office")
    agent_type = Column(String(64), nullable=False, default="recovery_enabled")
    difficulty = Column(String(32), nullable=False, default="medium")
    status = Column(String(32), nullable=False, default="created")
    execution_mode = Column(String(64), nullable=False, default="deterministic_engine")

    # Transparency flag for seeded initial runs
    is_sample = Column(Boolean, nullable=False, default=False)

    # Environment snapshots and plan
    initial_env_state = Column(JSON, nullable=False, default=dict)
    final_env_state = Column(JSON, nullable=False, default=dict)
    task_plan = Column(JSON, nullable=False, default=list)
    service_status = Column(JSON, nullable=False, default=dict)
    current_decision = Column(Text, nullable=True)

    # Quantitative metrics computed strictly from real logs + final environment state
    resilience_score = Column(Float, nullable=False, default=0.0)
    task_completion_score = Column(Float, nullable=False, default=0.0)
    recovery_success_score = Column(Float, nullable=False, default=0.0)
    state_preservation_score = Column(Float, nullable=False, default=0.0)
    repetition_avoidance_score = Column(Float, nullable=False, default=0.0)
    resource_efficiency_score = Column(Float, nullable=False, default=0.0)
    metrics_breakdown = Column(JSON, nullable=False, default=dict)

    # Operational counters
    total_tasks = Column(Integer, nullable=False, default=0)
    completed_tasks = Column(Integer, nullable=False, default=0)
    total_failures = Column(Integer, nullable=False, default=0)
    total_recoveries = Column(Integer, nullable=False, default=0)
    successful_recoveries = Column(Integer, nullable=False, default=0)
    repeated_actions = Column(Integer, nullable=False, default=0)
    tool_calls = Column(Integer, nullable=False, default=0)
    execution_time_ms = Column(Integer, nullable=False, default=0)
    step_count = Column(Integer, nullable=False, default=0)

    # Failure & dependency graph summary
    score_interpretation = Column(String(64), nullable=False, default="Pending")
    error_message = Column(Text, nullable=True)

    created_at = Column(DateTime, nullable=False, default=utc_now)
    completed_at = Column(DateTime, nullable=True)

    events = relationship(
        "ExecutionEvent",
        back_populates="run",
        cascade="all, delete-orphan",
        order_by="ExecutionEvent.step_number",
    )
    chaos_events = relationship(
        "ChaosInjection",
        back_populates="run",
        cascade="all, delete-orphan",
        order_by="ChaosInjection.trigger_step",
    )
    reports = relationship(
        "EvaluationReport",
        back_populates="run",
        cascade="all, delete-orphan",
    )


class ExecutionEvent(Base):
    __tablename__ = "execution_events"

    id = Column(Integer, primary_key=True, autoincrement=True)
    run_id = Column(String(36), ForeignKey("simulation_runs.id", ondelete="CASCADE"), nullable=False, index=True)
    step_number = Column(Integer, nullable=False)
    agent_name = Column(String(64), nullable=False)  # Planner | Executor | Monitor | Recovery | Evaluator | System
    event_type = Column(String(64), nullable=False)  # plan | action | tool_call | chaos | failure | retry | recovery | monitor | evaluation
    task_id = Column(String(64), nullable=True)
    service = Column(String(64), nullable=True)
    status = Column(String(32), nullable=False, default="info")  # info | success | warning | error | recovered
    message = Column(Text, nullable=False)
    details = Column(JSON, nullable=False, default=dict)
    timestamp = Column(DateTime, nullable=False, default=utc_now)

    run = relationship("SimulationRun", back_populates="events")


class ChaosInjection(Base):
    __tablename__ = "chaos_injections"

    id = Column(Integer, primary_key=True, autoincrement=True)
    run_id = Column(String(36), ForeignKey("simulation_runs.id", ondelete="CASCADE"), nullable=False, index=True)
    event_type = Column(String(64), nullable=False)  # calendar_outage | missing_document | conflicting_instructions | email_failure | participant_unavailable
    label = Column(String(128), nullable=False)
    severity = Column(String(32), nullable=False, default="medium")
    trigger_step = Column(Integer, nullable=False, default=2)
    injected_dynamically = Column(Boolean, nullable=False, default=False)
    triggered = Column(Boolean, nullable=False, default=False)
    resolved = Column(Boolean, nullable=False, default=False)
    parameters = Column(JSON, nullable=False, default=dict)
    triggered_at = Column(DateTime, nullable=True)

    run = relationship("SimulationRun", back_populates="chaos_events")


class ArenaComparison(Base):
    __tablename__ = "arena_comparisons"

    id = Column(String(36), primary_key=True, index=True)
    objective = Column(Text, nullable=False)
    difficulty = Column(String(32), nullable=False, default="medium")
    chaos_events = Column(JSON, nullable=False, default=list)
    baseline_run_id = Column(String(36), ForeignKey("simulation_runs.id", ondelete="CASCADE"), nullable=False)
    recovery_run_id = Column(String(36), ForeignKey("simulation_runs.id", ondelete="CASCADE"), nullable=False)
    winner = Column(String(64), nullable=False)
    score_delta = Column(Float, nullable=False, default=0.0)
    summary = Column(Text, nullable=False)
    is_sample = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime, nullable=False, default=utc_now)


class AdaptiveRecommendation(Base):
    __tablename__ = "adaptive_recommendations"

    id = Column(String(36), primary_key=True, index=True)
    weak_area = Column(String(128), nullable=False)
    failure_type = Column(String(64), nullable=False)
    evidence_count = Column(Integer, nullable=False, default=0)
    current_difficulty = Column(String(32), nullable=False, default="medium")
    recommended_difficulty = Column(String(32), nullable=False, default="medium")
    recommended_objective = Column(Text, nullable=False)
    recommended_chaos = Column(JSON, nullable=False, default=list)
    rationale = Column(Text, nullable=False)
    rule_id = Column(String(64), nullable=False)
    executed_run_id = Column(String(36), nullable=True)
    created_at = Column(DateTime, nullable=False, default=utc_now)


class EvaluationReport(Base):
    __tablename__ = "evaluation_reports"

    id = Column(String(36), primary_key=True, index=True)
    run_id = Column(String(36), ForeignKey("simulation_runs.id", ondelete="CASCADE"), nullable=False, index=True)
    comparison_id = Column(String(36), nullable=True)
    title = Column(String(200), nullable=False)
    report_data = Column(JSON, nullable=False, default=dict)
    markdown_content = Column(Text, nullable=False)
    created_at = Column(DateTime, nullable=False, default=utc_now)

    run = relationship("SimulationRun", back_populates="reports")
