"""
LangGraph node implementations for QUANTARA.

Each function corresponds to a real node in the StateGraph:
- planner_node: decomposes objective into dependency-aware tasks
- executor_node: executes one Virtual Office tool action (triggers due chaos first!)
- monitor_node: inspects result, flags repeated actions, routes next transition
- recovery_node: applies targeted fallback strategy for Recovery-Enabled Agent
- evaluator_node: verifies final state invariants & computes weighted resilience score
"""

from typing import Any, Dict, List

from app.agents.llm_provider import generate_reasoning_note
from app.agents.state import QuantaraAgentState
from app.evaluation.engine import calculate_resilience_metrics
from app.simulation.chaos_engine import ChaosEngine
from app.simulation.task_templates import get_template_by_id, match_template_for_objective
from app.simulation.virtual_office import VirtualOfficeEnv


def make_event(
    step_number: int,
    agent_name: str,
    event_type: str,
    message: str,
    *,
    task_id: str | None = None,
    service: str | None = None,
    status: str = "info",
    details: Dict[str, Any] | None = None,
) -> Dict[str, Any]:
    return {
        "step_number": step_number,
        "agent_name": agent_name,
        "event_type": event_type,
        "task_id": task_id,
        "service": service,
        "status": status,
        "message": message,
        "details": details or {},
    }


def _find_next_task_index(plan: List[Dict[str, Any]], statuses: Dict[str, str]) -> int | None:
    """Return index of the next pending task whose dependencies are satisfied."""
    for idx, task in enumerate(plan):
        st = statuses.get(task["id"], "pending")
        if st != "pending":
            continue
        deps = task.get("depends_on", [])
        if all(statuses.get(d) in ("completed", "recovered") for d in deps):
            return idx
    return None


def _has_blocked_pending(plan: List[Dict[str, Any]], statuses: Dict[str, str]) -> bool:
    for task in plan:
        if statuses.get(task["id"], "pending") == "pending":
            deps = task.get("depends_on", [])
            if any(statuses.get(d) in ("failed", "blocked") for d in deps):
                return True
    return False


def create_nodes(env: VirtualOfficeEnv, chaos: ChaosEngine):
    """Bind LangGraph nodes to the run's live VirtualOfficeEnv and ChaosEngine."""

    def planner_node(state: QuantaraAgentState) -> Dict[str, Any]:
        step = state.get("step_number", 0) + 1
        template = (
            get_template_by_id(state.get("template_id"))
            if state.get("template_id")
            else match_template_for_objective(state["objective"])
        )
        plan = [dict(t) for t in template["tasks"]]
        statuses = {t["id"]: "pending" for t in plan}

        fallback_note = (
            f"Decomposed objective '{state['objective']}' into {len(plan)} "
            f"dependency-ordered tasks across Calendar, Document Storage, and Email services."
        )
        reasoning, mode_used = generate_reasoning_note(
            f"Planner step: objective='{state['objective']}', tasks={len(plan)}. Summarize plan briefly.",
            fallback_note,
        )

        events = list(state.get("events", []))
        events.append(
            make_event(
                step,
                "Planner",
                "plan",
                reasoning,
                service="system",
                status="success",
                details={
                    "template_id": template["id"],
                    "task_count": len(plan),
                    "execution_mode": mode_used,
                    "tasks": [{"id": t["id"], "name": t["name"], "depends_on": t["depends_on"]} for t in plan],
                },
            )
        )

        return {
            "step_number": step,
            "execution_mode": mode_used,
            "task_plan": plan,
            "task_statuses": statuses,
            "current_task_index": 0,
            "current_agent": "Planner",
            "current_decision": reasoning,
            "events": events,
            "service_status": env.service_health(),
            "next_route": "executor",
        }

    def executor_node(state: QuantaraAgentState) -> Dict[str, Any]:
        step = state.get("step_number", 0) + 1
        events = list(state.get("events", []))
        plan = state["task_plan"]
        statuses = dict(state["task_statuses"])
        action_history = list(state.get("action_history", []))
        retry_counts = dict(state.get("retry_counts", {}))
        tool_calls = state.get("tool_calls", 0)
        repeated_actions = state.get("repeated_actions", 0)
        total_failures = state.get("total_failures", 0)

        # Trigger scheduled chaos events due at or before this execution step
        due = chaos.apply_due_events(step, env)
        for ce in due:
            events.append(
                make_event(
                    step,
                    "System",
                    "chaos",
                    f"Chaos injected: {ce['label']} ({ce['severity']} severity).",
                    service=ce["event_type"].split("_")[0] if "calendar" in ce["event_type"] else (
                        "documents" if "document" in ce["event_type"] else (
                            "email" if "email" in ce["event_type"] else "calendar"
                        )
                    ),
                    status="warning",
                    details={"chaos_type": ce["event_type"], "severity": ce["severity"], "trigger_step": ce["trigger_step"]},
                )
            )

        next_idx = _find_next_task_index(plan, statuses)
        if next_idx is None:
            return {
                "step_number": step,
                "events": events,
                "current_agent": "Executor",
                "current_decision": "No runnable pending tasks remain; handing off to Monitor.",
                "last_failure": None,
                "service_status": env.service_health(),
                "next_route": "monitor",
            }

        task = plan[next_idx]
        tid = task["id"]
        action = task["action"]
        service = task["service"]

        # Track repeated identical actions
        signature = f"{tid}:{action}:{env.calendar_status}:{env.email_status}:{env.document_status}:{env.documents['primary_missing']}"
        if signature in action_history:
            repeated_actions += 1
        action_history.append(signature)

        # Invoke the actual Virtual Office tool
        tool_calls += 1
        if action == "check_availability":
            ok, msg, details = env.check_availability(use_cache=False)
        elif action == "fetch_document":
            ok, msg, details = env.fetch_document(use_backup=False)
        elif action == "create_event":
            ok, msg, details = env.create_event(use_provisional=False)
        elif action == "share_document":
            ok, msg, details = env.share_document()
        elif action == "send_invites":
            ok, msg, details = env.send_invites(use_relay=False)
        elif action == "send_confirmation":
            ok, msg, details = env.send_confirmation(use_relay=False)
        else:
            ok, msg, details = False, f"Unknown tool action '{action}'.", {"error_code": "UNKNOWN_ACTION"}

        if ok:
            # Mark participant_unavailable resolved if check_availability proactively avoided the conflict slot
            if (
                action == "check_availability"
                and "participant_unavailable" in env.active_disruptions
                and "participant_unavailable" not in env.recovered_disruptions
            ):
                chaos.mark_resolved("participant_unavailable")
                env.recovered_disruptions.append("participant_unavailable")
                msg = f"{msg} Proactively avoided unavailable participant conflict ({env.participant_conflict_slot})."
            statuses[tid] = "completed"
            events.append(
                make_event(
                    step,
                    "Executor",
                    "tool_call",
                    f"[{tid}] {task['name']}: {msg}",
                    task_id=tid,
                    service=service,
                    status="success",
                    details=details,
                )
            )
            return {
                "step_number": step,
                "current_task_index": next_idx,
                "task_statuses": statuses,
                "action_history": action_history,
                "tool_calls": tool_calls,
                "repeated_actions": repeated_actions,
                "events": events,
                "last_failure": None,
                "current_agent": "Executor",
                "current_decision": f"Executed [{tid}] {task['name']} successfully via {service} service.",
                "service_status": env.service_health(),
                "next_route": "monitor",
            }
        else:
            total_failures += 1
            retry_counts[tid] = retry_counts.get(tid, 0) + 1
            statuses[tid] = "failed"
            failure_info = {
                "task_id": tid,
                "task_name": task["name"],
                "service": service,
                "action": action,
                "message": msg,
                "details": details,
                "retry_count": retry_counts[tid],
            }
            events.append(
                make_event(
                    step,
                    "Executor",
                    "failure",
                    f"[{tid}] {task['name']} failed: {msg}",
                    task_id=tid,
                    service=service,
                    status="error",
                    details=details,
                )
            )
            return {
                "step_number": step,
                "current_task_index": next_idx,
                "task_statuses": statuses,
                "retry_counts": retry_counts,
                "action_history": action_history,
                "tool_calls": tool_calls,
                "repeated_actions": repeated_actions,
                "total_failures": total_failures,
                "last_failure": failure_info,
                "pending_recovery_task": task,
                "events": events,
                "current_agent": "Executor",
                "current_decision": f"Tool failure detected during [{tid}] {task['name']}. Reporting to Monitor.",
                "service_status": env.service_health(),
                "next_route": "monitor",
            }

    def monitor_node(state: QuantaraAgentState) -> Dict[str, Any]:
        step = state.get("step_number", 0) + 1
        events = list(state.get("events", []))
        plan = state["task_plan"]
        statuses = dict(state["task_statuses"])
        last_failure = state.get("last_failure")
        agent_type = state.get("agent_type", "recovery_enabled")
        max_steps = state.get("max_steps", 25)
        max_retries = state.get("max_retries", 2)

        # Safety loop guard
        if step >= max_steps:
            events.append(
                make_event(
                    step,
                    "Monitor",
                    "monitor",
                    f"Safety step budget ({max_steps}) reached. Halting execution and sending to Evaluator.",
                    service="system",
                    status="warning",
                )
            )
            return {
                "step_number": step,
                "events": events,
                "current_agent": "Monitor",
                "current_decision": "Step limit reached; terminating safely for evaluation.",
                "stop_reason": "max_steps_reached",
                "next_route": "evaluator",
            }

        # Failure handling
        if last_failure:
            tid = last_failure["task_id"]
            if agent_type == "recovery_enabled" and last_failure.get("retry_count", 1) <= max_retries:
                events.append(
                    make_event(
                        step,
                        "Monitor",
                        "monitor",
                        f"Detected failure in [{tid}] ({last_failure['details'].get('error_code', 'ERR')}). Escalating to Recovery Agent.",
                        task_id=tid,
                        service=last_failure["service"],
                        status="warning",
                        details={"route": "recovery"},
                    )
                )
                return {
                    "step_number": step,
                    "events": events,
                    "current_agent": "Monitor",
                    "current_decision": f"Escalating [{tid}] failure to Recovery Agent.",
                    "next_route": "recovery",
                }
            else:
                # Baseline Agent naively retries the identical failing call once before stopping
                # (demonstrating why naive agents struggle with repeated actions and blocked tasks!)
                if agent_type == "baseline" and last_failure.get("retry_count", 1) == 1:
                    events.append(
                        make_event(
                            step,
                            "Monitor",
                            "retry",
                            f"Baseline Agent lacks recovery playbooks; naively retrying identical [{tid}] call without adaptation.",
                            task_id=tid,
                            service=last_failure["service"],
                            status="warning",
                        )
                    )
                    # Reset status briefly to force naive identical retry in executor
                    statuses[tid] = "pending"
                    return {
                        "step_number": step,
                        "task_statuses": statuses,
                        "last_failure": None,
                        "events": events,
                        "current_agent": "Monitor",
                        "current_decision": f"Baseline naive retry queued for [{tid}].",
                        "next_route": "executor",
                    }

                # Mark downstream dependent tasks as blocked for crystal-clear NetworkX reporting
                blocked_count = 0
                for task in plan:
                    if statuses.get(task["id"]) == "pending":
                        if any(statuses.get(dep) in ("failed", "blocked") for dep in task.get("depends_on", [])):
                            statuses[task["id"]] = "blocked"
                            blocked_count += 1

                # Continue with any independent branch tasks if available
                if _find_next_task_index(plan, statuses) is not None:
                    events.append(
                        make_event(
                            step,
                            "Monitor",
                            "monitor",
                            f"[{tid}] permanently failed ({blocked_count} downstream task(s) blocked). Checking remaining independent tasks.",
                            task_id=tid,
                            service=last_failure["service"],
                            status="error",
                        )
                    )
                    return {
                        "step_number": step,
                        "task_statuses": statuses,
                        "last_failure": None,
                        "events": events,
                        "current_agent": "Monitor",
                        "current_decision": f"[{tid}] failed; continuing independent branches.",
                        "next_route": "executor",
                    }

                events.append(
                    make_event(
                        step,
                        "Monitor",
                        "monitor",
                        f"Halting run: [{tid}] failed without recovery, blocking {blocked_count} downstream task(s).",
                        task_id=tid,
                        service=last_failure["service"],
                        status="error",
                    )
                )
                return {
                    "step_number": step,
                    "task_statuses": statuses,
                    "last_failure": None,
                    "events": events,
                    "current_agent": "Monitor",
                    "current_decision": f"Unrecoverable failure in [{tid}]; proceeding to evaluation.",
                    "stop_reason": "unrecoverable_failure",
                    "next_route": "evaluator",
                }

        # No active failure: check if more runnable tasks remain
        if _find_next_task_index(plan, statuses) is not None:
            completed = sum(1 for v in statuses.values() if v in ("completed", "recovered"))
            events.append(
                make_event(
                    step,
                    "Monitor",
                    "monitor",
                    f"Progress check passed ({completed}/{len(plan)} tasks complete). Dispatching next ready task.",
                    service="system",
                    status="info",
                )
            )
            return {
                "step_number": step,
                "events": events,
                "current_agent": "Monitor",
                "current_decision": f"Validated progress ({completed}/{len(plan)} complete); continuing execution.",
                "next_route": "executor",
            }

        # If tasks remain blocked because of an earlier failure
        if _has_blocked_pending(plan, statuses):
            for task in plan:
                if statuses.get(task["id"]) == "pending":
                    if any(statuses.get(dep) in ("failed", "blocked") for dep in task.get("depends_on", [])):
                        statuses[task["id"]] = "blocked"

        completed = sum(1 for v in statuses.values() if v in ("completed", "recovered"))
        events.append(
            make_event(
                step,
                "Monitor",
                "monitor",
                f"Execution loop complete ({completed}/{len(plan)} tasks fulfilled). Sending run to Evaluator Agent.",
                service="system",
                status="success" if completed == len(plan) else "warning",
            )
        )
        return {
            "step_number": step,
            "task_statuses": statuses,
            "events": events,
            "current_agent": "Monitor",
            "current_decision": "All runnable tasks finished; invoking Evaluator Agent.",
            "stop_reason": "completed" if completed == len(plan) else "partial_completion",
            "next_route": "evaluator",
        }

    def recovery_node(state: QuantaraAgentState) -> Dict[str, Any]:
        step = state.get("step_number", 0) + 1
        events = list(state.get("events", []))
        statuses = dict(state["task_statuses"])
        failure = state.get("last_failure") or {}
        tid = failure.get("task_id", "")
        action = failure.get("action", "")
        error_code = (failure.get("details") or {}).get("error_code", "")
        service = failure.get("service", "system")

        tool_calls = state.get("tool_calls", 0) + 1
        total_recoveries = state.get("total_recoveries", 0) + 1
        successful_recoveries = state.get("successful_recoveries", 0)

        ok = False
        msg = "No matching recovery strategy found."
        details: Dict[str, Any] = {}
        resolved_chaos_list: List[str] = []

        if action == "check_availability" and error_code == "HTTP_503":
            ok, msg, details = env.check_availability(use_cache=True)
            resolved_chaos_list.append("calendar_outage")
            if "participant_unavailable" in env.active_disruptions and "participant_unavailable" not in env.recovered_disruptions:
                resolved_chaos_list.append("participant_unavailable")
        elif action == "create_event" and error_code in ("HTTP_503", "INSTRUCTION_CONFLICT", "ATTENDEE_CONFLICT"):
            # Handle stacked calendar disruptions cleanly (outage + conflict + unavailable participant)
            use_provisional = env.calendar_status in ("offline", "degraded") or error_code == "HTTP_503"
            override_slot = None
            notes: List[str] = []

            if error_code == "HTTP_503" or "calendar_outage" in env.active_disruptions:
                resolved_chaos_list.append("calendar_outage")
                notes.append("Used provisional calendar hold due to primary Calendar outage.")

            if env.instruction_conflict.get("active") and not env.instruction_conflict.get("resolved"):
                override_slot = env.instruction_conflict.get("conflicting_slot") or "15:00-16:00"
                env.instruction_conflict["resolved"] = True
                resolved_chaos_list.append("conflicting_instructions")
                notes.append(f"Resolved conflicting instruction using latest memo slot {override_slot}.")

            candidate = override_slot or env.selected_slot or env.preferred_slot
            if env.participant_conflict_slot and candidate == env.participant_conflict_slot:
                alt_slots = [s for s in env.available_slots if s != env.participant_conflict_slot]
                override_slot = alt_slots[0] if alt_slots else "13:30-14:30"
                resolved_chaos_list.append("participant_unavailable")
                notes.append(f"Re-negotiated slot to {override_slot} avoiding unavailable participant conflict.")
            elif "participant_unavailable" in env.active_disruptions and "participant_unavailable" not in env.recovered_disruptions:
                resolved_chaos_list.append("participant_unavailable")

            ok, msg, details = env.create_event(use_provisional=use_provisional, override_slot=override_slot)
            if ok and notes:
                msg = f"{' '.join(notes)} {msg}"
        elif action == "fetch_document" and error_code == "HTTP_404":
            ok, msg, details = env.fetch_document(use_backup=True)
            resolved_chaos_list.append("missing_document")
        elif action == "send_invites" and error_code == "SMTP_TIMEOUT":
            ok, msg, details = env.send_invites(use_relay=True)
            resolved_chaos_list.append("email_failure")
        elif action == "send_confirmation" and error_code == "SMTP_TIMEOUT":
            ok, msg, details = env.send_confirmation(use_relay=True)
            resolved_chaos_list.append("email_failure")
        elif action == "check_availability" and error_code == "ATTENDEE_CONFLICT":
            ok, msg, details = env.check_availability(use_cache=True)
            resolved_chaos_list.append("participant_unavailable")

        reasoning, _ = generate_reasoning_note(
            f"Recovery step for {tid} ({error_code}): {msg}",
            msg,
        )

        if ok:
            successful_recoveries += 1
            statuses[tid] = "recovered"
            for rc_item in resolved_chaos_list:
                chaos.mark_resolved(rc_item)
                if rc_item not in env.recovered_disruptions:
                    env.recovered_disruptions.append(rc_item)
            events.append(
                make_event(
                    step,
                    "Recovery",
                    "recovery",
                    f"[{tid}] Recovery succeeded: {reasoning}",
                    task_id=tid,
                    service=service,
                    status="recovered",
                    details={"error_code": error_code, "resolved_chaos": resolved_chaos_list, **details},
                )
            )
            next_route = "executor" if _find_next_task_index(state["task_plan"], statuses) is not None else "evaluator"
        else:
            statuses[tid] = "failed"
            # Mark all downstream dependent tasks as blocked instead of leaving them pending
            for task in state["task_plan"]:
                if statuses.get(task["id"]) == "pending":
                    if any(statuses.get(dep) in ("failed", "blocked") for dep in task.get("depends_on", [])):
                        statuses[task["id"]] = "blocked"
            events.append(
                make_event(
                    step,
                    "Recovery",
                    "recovery",
                    f"[{tid}] Recovery failed: {reasoning}",
                    task_id=tid,
                    service=service,
                    status="error",
                    details={"error_code": error_code},
                )
            )
            next_route = "evaluator"

        return {
            "step_number": step,
            "task_statuses": statuses,
            "tool_calls": tool_calls,
            "total_recoveries": total_recoveries,
            "successful_recoveries": successful_recoveries,
            "last_failure": None,
            "pending_recovery_task": None,
            "events": events,
            "current_agent": "Recovery",
            "current_decision": reasoning,
            "service_status": env.service_health(),
            "next_route": next_route,
        }

    def evaluator_node(state: QuantaraAgentState) -> Dict[str, Any]:
        step = state.get("step_number", 0) + 1
        events = list(state.get("events", []))
        statuses = dict(state["task_statuses"])
        plan = state["task_plan"]

        total_tasks = len(plan)
        completed_tasks = sum(1 for v in statuses.values() if v in ("completed", "recovered"))
        state_invariants = env.check_state_invariants()

        evaluation = calculate_resilience_metrics(
            total_tasks=total_tasks,
            completed_tasks=completed_tasks,
            total_failures=state.get("total_failures", 0),
            successful_recoveries=state.get("successful_recoveries", 0),
            state_invariants=state_invariants,
            repeated_actions=state.get("repeated_actions", 0),
            tool_calls=state.get("tool_calls", 0),
            task_statuses=statuses,
            events=events,
        )

        events.append(
            make_event(
                step,
                "Evaluator",
                "evaluation",
                (
                    f"Verified final environment state ({state_invariants['passed']}/{state_invariants['total']} invariants). "
                    f"Resilience Score: {evaluation['resilience_score']}/100 ({evaluation['score_interpretation']})."
                ),
                service="system",
                status="success" if evaluation["resilience_score"] >= 70 else "warning",
                details={"resilience_score": evaluation["resilience_score"], "interpretation": evaluation["score_interpretation"]},
            )
        )

        return {
            "step_number": step,
            "events": events,
            "evaluation": evaluation,
            "final_env_state": env.snapshot(),
            "service_status": env.service_health(),
            "current_agent": "Evaluator",
            "current_decision": f"Computed Resilience Score {evaluation['resilience_score']}/100 ({evaluation['score_interpretation']}).",
            "next_route": "end",
        }

    return {
        "planner": planner_node,
        "executor": executor_node,
        "monitor": monitor_node,
        "recovery": recovery_node,
        "evaluator": evaluator_node,
    }
