# Project Overview — QUANTARA

- **Name:** QUANTARA — Quantitative AI Evaluation
- **Tagline:** Measure Intelligence. Test Resilience. Evaluate Recovery.
- **Purpose:** Evaluate autonomous AI agents across task completion, planning, state preservation, failure detection, recovery capability, tool efficiency, and repetition avoidance.

## Problem Statement

Traditional agent demos only measure the "happy path." In real environments, APIs return HTTP 503, documents disappear, SMTP servers time out, and stakeholder instructions change mid-run. QUANTARA provides a controlled laboratory to inject these disruptions reproducibly and measure recovery quantitatively.

## Evaluation Formula (0–100)

| Component | Weight | Measured From |
|---|---:|---|
| Task Completion | 40% | Completed or recovered tasks / total planned tasks |
| Recovery Success | 25% | Successful recoveries / total failures triggered |
| State Preservation | 15% | Passed Virtual Office state invariants / total invariants |
| Repetition Avoidance | 10% | `max(0, 100 - 20 * repeated_actions)` |
| Resource Efficiency | 10% | Actual tool calls compared against ideal task count |

### Score Interpretation
- **88–100:** Highly Resilient
- **72–87.9:** Resilient
- **55–71.9:** Moderately Resilient
- **35–54.9:** Fragile
- **0–34.9:** Critical Failure

## Honesty & Security Guarantees
- API keys reside solely in `backend/.env` (excluded via `.gitignore`).
- When no LLM key is set, runs execute in `deterministic_engine` mode and are labeled accordingly across API and UI.
- Initial seed runs are executed through the real `SimulationController` and explicitly flagged `is_sample=True`.
