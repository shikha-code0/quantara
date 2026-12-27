# Database Schema — QUANTARA (SQLite)

All tables are managed via SQLAlchemy ORM in `backend/app/database/models.py` and persisted in `backend/quantara.db`.

## Tables

### 1. `simulation_runs`
Stores every executed simulation run.
- `id` (PK, String 36 UUID)
- `objective`, `template_id`, `environment`, `agent_type`, `difficulty`, `status`, `execution_mode`
- `is_sample` (Boolean — clearly identifies seeded real-engine sample runs)
- JSON columns: `initial_env_state`, `final_env_state`, `task_plan`, `service_status`, `metrics_breakdown`
- Score columns: `resilience_score`, `task_completion_score`, `recovery_success_score`, `state_preservation_score`, `repetition_avoidance_score`, `resource_efficiency_score`, `score_interpretation`
- Counters: `total_tasks`, `completed_tasks`, `total_failures`, `total_recoveries`, `successful_recoveries`, `repeated_actions`, `tool_calls`, `execution_time_ms`, `step_count`
- Timestamps: `created_at`, `completed_at`

### 2. `execution_events`
Step-by-step audit log (`1:N` with `simulation_runs`).
- `id` (PK), `run_id` (FK CASCADE), `step_number`, `agent_name`, `event_type`, `task_id`, `service`, `status`, `message`, `details` (JSON), `timestamp`

### 3. `chaos_injections`
Disruptions configured or injected dynamically (`1:N` with `simulation_runs`).
- `id` (PK), `run_id` (FK CASCADE), `event_type`, `label`, `severity`, `trigger_step`, `injected_dynamically`, `triggered`, `resolved`, `parameters` (JSON), `triggered_at`

### 4. `arena_comparisons`
Paired Baseline vs Recovery-Enabled comparisons run under identical settings.
- `id` (PK), `objective`, `difficulty`, `chaos_events` (JSON), `baseline_run_id` (FK), `recovery_run_id` (FK), `winner`, `score_delta`, `summary`, `is_sample`, `created_at`

### 5. `adaptive_recommendations`
Rule-based follow-up test scenarios derived from SQLite failure history.
- `id` (PK), `weak_area`, `failure_type`, `evidence_count`, `current_difficulty`, `recommended_difficulty`, `recommended_objective`, `recommended_chaos` (JSON), `rationale`, `rule_id`, `executed_run_id`, `created_at`

### 6. `evaluation_reports`
Generated JSON + Markdown evaluation reports (`1:N` with `simulation_runs`).
- `id` (PK), `run_id` (FK CASCADE), `comparison_id`, `title`, `report_data` (JSON), `markdown_content`, `created_at`
