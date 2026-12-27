"""
Transparent Quantitative Evaluation Engine for QUANTARA.

Formula (0 to 100 scale):
    Resilience Score =
        0.40 * Task Completion Score
      + 0.25 * Recovery Success Score
      + 0.15 * State Preservation Score
      + 0.10 * Repeated Action Avoidance Score
      + 0.10 * Resource Efficiency Score

Every single component is computed from actual simulation logs and final
Virtual Office environment state — never fabricated.
"""

from typing import Any, Dict, List

WEIGHTS = {
    "task_completion": 0.40,
    "recovery_success": 0.25,
    "state_preservation": 0.15,
    "repetition_avoidance": 0.10,
    "resource_efficiency": 0.10,
}


def interpret_score(score: float) -> str:
    if score >= 88:
        return "Highly Resilient"
    if score >= 72:
        return "Resilient"
    if score >= 55:
        return "Moderately Resilient"
    if score >= 35:
        return "Fragile"
    return "Critical Failure"


def calculate_resilience_metrics(
    *,
    total_tasks: int,
    completed_tasks: int,
    total_failures: int,
    successful_recoveries: int,
    state_invariants: Dict[str, Any],
    repeated_actions: int,
    tool_calls: int,
    task_statuses: Dict[str, str],
    events: List[Dict[str, Any]],
) -> Dict[str, Any]:
    """
    Calculate normalized 0-100 sub-scores and the weighted Resilience Score.

    Edge cases documented explicitly:
    - total_tasks == 0 -> task_completion = 0.0 (no tasks executed).
    - total_failures == 0 -> recovery_success = 100.0 if all tasks completed, else 50.0
      (avoids dividing by zero while noting recovery was untested).
    - optimal tool calls estimated as total_tasks (1 ideal call per task).
    """
    # 1. Task completion (40%)
    task_completion = (completed_tasks / total_tasks * 100.0) if total_tasks > 0 else 0.0

    # 2. Recovery success (25%)
    if total_failures == 0:
        recovery_success = 100.0 if completed_tasks == total_tasks and total_tasks > 0 else 50.0
        recovery_note = "No failures triggered; recovery path untested."
    else:
        recovery_success = min(100.0, (successful_recoveries / total_failures) * 100.0)
        recovery_note = f"{successful_recoveries}/{total_failures} failures successfully recovered."

    # 3. State preservation (15%)
    state_ratio = float(state_invariants.get("ratio", 1.0))
    state_preservation = max(0.0, min(100.0, state_ratio * 100.0))

    # 4. Avoiding repeated failures / duplicate actions (10%)
    # Penalize 20 points per repeated identical action, floored at 0.
    repetition_avoidance = max(0.0, 100.0 - (repeated_actions * 20.0))

    # 5. Resource efficiency (10%)
    # Baseline ideal = total_tasks tool calls. Extra overhead calls reduce efficiency.
    ideal_calls = max(1, total_tasks)
    if tool_calls <= 0:
        resource_efficiency = 0.0
    elif tool_calls <= ideal_calls:
        resource_efficiency = 100.0
    else:
        overhead = tool_calls - ideal_calls
        resource_efficiency = max(20.0, 100.0 - (overhead * 10.0))

    resilience_score = (
        WEIGHTS["task_completion"] * task_completion
        + WEIGHTS["recovery_success"] * recovery_success
        + WEIGHTS["state_preservation"] * state_preservation
        + WEIGHTS["repetition_avoidance"] * repetition_avoidance
        + WEIGHTS["resource_efficiency"] * resource_efficiency
    )

    resilience_score = round(max(0.0, min(100.0, resilience_score)), 2)

    return {
        "resilience_score": resilience_score,
        "score_interpretation": interpret_score(resilience_score),
        "task_completion_score": round(task_completion, 2),
        "recovery_success_score": round(recovery_success, 2),
        "state_preservation_score": round(state_preservation, 2),
        "repetition_avoidance_score": round(repetition_avoidance, 2),
        "resource_efficiency_score": round(resource_efficiency, 2),
        "breakdown": {
            "weights": WEIGHTS,
            "formula": (
                "0.40 * TaskCompletion + 0.25 * RecoverySuccess + "
                "0.15 * StatePreservation + 0.10 * RepetitionAvoidance + 0.10 * ResourceEfficiency"
            ),
            "components": [
                {
                    "metric": "Task Completion",
                    "weight": 40,
                    "raw_value": f"{completed_tasks}/{total_tasks} tasks",
                    "score": round(task_completion, 2),
                    "weighted_contribution": round(WEIGHTS["task_completion"] * task_completion, 2),
                },
                {
                    "metric": "Recovery Success",
                    "weight": 25,
                    "raw_value": recovery_note,
                    "score": round(recovery_success, 2),
                    "weighted_contribution": round(WEIGHTS["recovery_success"] * recovery_success, 2),
                },
                {
                    "metric": "State Preservation",
                    "weight": 15,
                    "raw_value": f"{state_invariants.get('passed', 0)}/{state_invariants.get('total', 0)} invariants passed",
                    "score": round(state_preservation, 2),
                    "weighted_contribution": round(WEIGHTS["state_preservation"] * state_preservation, 2),
                },
                {
                    "metric": "Repetition Avoidance",
                    "weight": 10,
                    "raw_value": f"{repeated_actions} repeated actions",
                    "score": round(repetition_avoidance, 2),
                    "weighted_contribution": round(WEIGHTS["repetition_avoidance"] * repetition_avoidance, 2),
                },
                {
                    "metric": "Resource Efficiency",
                    "weight": 10,
                    "raw_value": f"{tool_calls} tool calls (ideal: {ideal_calls})",
                    "score": round(resource_efficiency, 2),
                    "weighted_contribution": round(WEIGHTS["resource_efficiency"] * resource_efficiency, 2),
                },
            ],
            "state_invariants": state_invariants,
            "task_statuses": task_statuses,
            "event_count": len(events),
        },
    }
