"""Pydantic request and response schemas for QUANTARA API."""

from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field, field_validator


ALLOWED_AGENTS = {"baseline", "recovery_enabled"}
ALLOWED_DIFFICULTIES = {"easy", "medium", "hard"}
ALLOWED_CHAOS = {
    "calendar_outage",
    "missing_document",
    "conflicting_instructions",
    "email_failure",
    "participant_unavailable",
}


class ChaosEventConfig(BaseModel):
    event_type: str
    severity: Optional[str] = None
    trigger_step: Optional[int] = Field(default=None, ge=1, le=20)
    parameters: Dict[str, Any] = Field(default_factory=dict)

    @field_validator("event_type")
    @classmethod
    def validate_chaos_type(cls, value: str) -> str:
        if value not in ALLOWED_CHAOS:
            raise ValueError(f"Unsupported chaos event type '{value}'. Allowed: {sorted(ALLOWED_CHAOS)}")
        return value


class CreateSimulationRequest(BaseModel):
    objective: str = Field(..., min_length=5, max_length=500)
    template_id: Optional[str] = "client_meeting"
    environment: str = "virtual_office"
    agent_type: str = "recovery_enabled"
    difficulty: str = "medium"
    chaos_events: List[ChaosEventConfig] = Field(default_factory=list)

    @field_validator("agent_type")
    @classmethod
    def validate_agent_type(cls, value: str) -> str:
        if value not in ALLOWED_AGENTS:
            raise ValueError(f"agent_type must be one of {sorted(ALLOWED_AGENTS)}")
        return value

    @field_validator("difficulty")
    @classmethod
    def validate_difficulty(cls, value: str) -> str:
        if value not in ALLOWED_DIFFICULTIES:
            raise ValueError(f"difficulty must be one of {sorted(ALLOWED_DIFFICULTIES)}")
        return value


class InjectChaosRequest(BaseModel):
    event_type: str
    severity: Optional[str] = None

    @field_validator("event_type")
    @classmethod
    def validate_chaos_type(cls, value: str) -> str:
        if value not in ALLOWED_CHAOS:
            raise ValueError(f"Unsupported chaos event type '{value}'.")
        return value


class ArenaCompareRequest(BaseModel):
    objective: str = Field(default="Organize tomorrow's client meeting.", min_length=5, max_length=500)
    template_id: Optional[str] = "client_meeting"
    difficulty: str = "medium"
    chaos_events: List[ChaosEventConfig] = Field(default_factory=list)

    @field_validator("difficulty")
    @classmethod
    def validate_difficulty(cls, value: str) -> str:
        if value not in ALLOWED_DIFFICULTIES:
            raise ValueError(f"difficulty must be one of {sorted(ALLOWED_DIFFICULTIES)}")
        return value


class ExecuteAdaptiveRequest(BaseModel):
    recommendation_id: str


class ExecutionEventOut(BaseModel):
    id: int
    step_number: int
    agent_name: str
    event_type: str
    task_id: Optional[str] = None
    service: Optional[str] = None
    status: str
    message: str
    details: Dict[str, Any]
    timestamp: datetime

    model_config = {"from_attributes": True}


class ChaosInjectionOut(BaseModel):
    id: int
    event_type: str
    label: str
    severity: str
    trigger_step: int
    injected_dynamically: bool
    triggered: bool
    resolved: bool
    parameters: Dict[str, Any]

    model_config = {"from_attributes": True}


class SimulationSummaryOut(BaseModel):
    id: str
    objective: str
    template_id: Optional[str] = None
    environment: str
    agent_type: str
    difficulty: str
    status: str
    execution_mode: str
    is_sample: bool
    resilience_score: float
    task_completion_score: float
    recovery_success_score: float
    state_preservation_score: float
    repetition_avoidance_score: float
    resource_efficiency_score: float
    score_interpretation: str
    total_tasks: int
    completed_tasks: int
    total_failures: int
    successful_recoveries: int
    repeated_actions: int
    tool_calls: int
    execution_time_ms: int
    created_at: datetime

    model_config = {"from_attributes": True}


class SimulationDetailOut(SimulationSummaryOut):
    initial_env_state: Dict[str, Any]
    final_env_state: Dict[str, Any]
    task_plan: List[Dict[str, Any]]
    service_status: Dict[str, Any]
    current_decision: Optional[str] = None
    metrics_breakdown: Dict[str, Any]
    total_recoveries: int
    step_count: int
    completed_at: Optional[datetime] = None
    events: List[ExecutionEventOut] = Field(default_factory=list)
    chaos_events: List[ChaosInjectionOut] = Field(default_factory=list)
