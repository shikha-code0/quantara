# Decision Log — QUANTARA

| ID | Decision | Rationale |
|---|---|---|
| D-01 | SQLite + SQLAlchemy instead of Postgres | Zero-setup local persistence ideal for a beginner-friendly research lab MVP while keeping ORM models portable. |
| D-02 | Explicit `deterministic_engine` fallback mode | Ensures honest evaluation without API keys and prevents fake "AI-powered" claims when `LLM_PROVIDER=none`. |
| D-03 | Seed initial runs through the real `SimulationController` with `is_sample=True` | First launch feels alive AND every single number traces back to real LangGraph execution logs. |
| D-04 | Native `<dialog>` for `ConfirmationDialog` | Accessibility, top-layer rendering, `Esc` dismissal, and zero manual focus-trap hacks. |
| D-05 | NetworkX on backend + React Flow on frontend | Keeps graph algorithms testable in Python while giving interactive zoom/pan visualization in React. |
| D-06 | Rule-based Adaptive Intelligence MVP | Transparent, explainable heuristics derived from SQLite failure history without falsely claiming ML training. |
| D-07 | Strict `QUANTARA` branding | Eliminates all legacy naming across UI, API, and docs. |
