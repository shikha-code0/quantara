"""
NetworkX-based Dependency Graph & Failure Impact Analyzer for QUANTARA.

Builds a directed acyclic graph (DAG) of tasks and computes:
- Directly failed tasks
- Blocked downstream tasks (using nx.descendants)
- Root-cause chains (using nx.ancestors / shortest paths)
- Graph layout coordinates formatted for React Flow on the frontend
"""

from typing import Any, Dict, List
import networkx as nx


def build_dependency_graph(
    task_plan: List[Dict[str, Any]],
    task_statuses: Dict[str, str] | None = None,
    events: List[Dict[str, Any]] | None = None,
) -> Dict[str, Any]:
    """
    Analyze task dependencies and failure propagation using NetworkX.

    Returns nodes/edges ready for React Flow plus root-cause and impact summaries.
    """
    G = nx.DiGraph()
    statuses = task_statuses or {}
    events = events or []

    task_map = {t["id"]: t for t in task_plan}
    for task in task_plan:
        G.add_node(
            task["id"],
            name=task["name"],
            service=task.get("service", "system"),
            critical=bool(task.get("critical", True)),
            status=statuses.get(task["id"], "pending"),
            description=task.get("description", ""),
        )
    for task in task_plan:
        for dep in task.get("depends_on", []):
            if dep in task_map:
                G.add_edge(dep, task["id"])

    # Determine topological layers for clean horizontal React Flow layout
    layers: Dict[int, List[str]] = {}
    if nx.is_directed_acyclic_graph(G):
        for gen_idx, generation in enumerate(nx.topological_generations(G)):
            layers[gen_idx] = sorted(generation)
    else:
        layers[0] = list(G.nodes())

    positions: Dict[str, Dict[str, float]] = {}
    for layer_idx, node_ids in layers.items():
        for row_idx, nid in enumerate(node_ids):
            x = 40 + layer_idx * 250
            y = 70 + row_idx * 155 + (55 if len(node_ids) == 1 else 0)
            positions[nid] = {"x": float(x), "y": float(y)}

    # Compute failure propagation
    failed_events = [e for e in events if e.get("event_type") == "failure"]
    recovered_events = [e for e in events if e.get("event_type") == "recovery"]
    recovered_task_ids = {e.get("task_id") for e in recovered_events if e.get("task_id")}

    failed_nodes = [nid for nid, st in statuses.items() if st in ("failed", "blocked")]
    permanently_failed = [nid for nid, st in statuses.items() if st == "failed"]

    blocked_downstream: Dict[str, List[str]] = {}
    all_blocked: set[str] = set()
    root_causes: List[Dict[str, Any]] = []

    for fid in permanently_failed:
        desc = sorted(nx.descendants(G, fid))
        blocked_downstream[fid] = desc
        all_blocked.update(desc)
        # Find earliest failure event for this task
        matching = [e for e in failed_events if e.get("task_id") == fid]
        first_err = matching[0] if matching else None
        root_causes.append({
            "task_id": fid,
            "task_name": task_map.get(fid, {}).get("name", fid),
            "service": task_map.get(fid, {}).get("service", "unknown"),
            "category": (first_err or {}).get("details", {}).get("category", "Execution Failure"),
            "error_code": (first_err or {}).get("details", {}).get("error_code", "TASK_FAILED"),
            "reason": (first_err or {}).get("message", f"Task {fid} failed without successful recovery."),
            "blocked_tasks": desc,
            "blocked_task_names": [task_map.get(d, {}).get("name", d) for d in desc],
            "recovered": fid in recovered_task_ids,
        })

    # Include recovered failures as informative entries too
    for ev in failed_events:
        tid = ev.get("task_id")
        if tid and tid not in permanently_failed:
            desc = sorted(nx.descendants(G, tid)) if tid in G else []
            root_causes.append({
                "task_id": tid,
                "task_name": task_map.get(tid, {}).get("name", tid),
                "service": ev.get("service") or task_map.get(tid, {}).get("service", "unknown"),
                "category": (ev.get("details") or {}).get("category", "Transient Disruption"),
                "error_code": (ev.get("details") or {}).get("error_code", "RECOVERED_FAULT"),
                "reason": ev.get("message", ""),
                "blocked_tasks": desc,
                "blocked_task_names": [task_map.get(d, {}).get("name", d) for d in desc],
                "recovered": tid in recovered_task_ids or statuses.get(tid) in ("completed", "recovered"),
            })

    nodes = []
    for nid, attrs in G.nodes(data=True):
        st = attrs["status"]
        if nid in all_blocked and st == "pending":
            st = "blocked"
        nodes.append({
            "id": nid,
            "position": positions.get(nid, {"x": 0, "y": 0}),
            "data": {
                "id": nid,
                "label": attrs["name"],
                "service": attrs["service"],
                "status": st,
                "critical": attrs["critical"],
                "description": attrs["description"],
                "downstream_count": len(nx.descendants(G, nid)),
                "had_recovery": nid in recovered_task_ids,
            },
        })

    edges = []
    for src, dst in G.edges():
        src_status = statuses.get(src, "pending")
        edge_state = "blocked" if src_status == "failed" else ("recovered" if src in recovered_task_ids else "normal")
        edges.append({
            "id": f"{src}-{dst}",
            "source": src,
            "target": dst,
            "animated": edge_state in ("blocked", "recovered"),
            "data": {"state": edge_state},
        })

    critical_path = nx.dag_longest_path(G) if nx.is_directed_acyclic_graph(G) and len(G.nodes) > 0 else []

    impacted_unique = set(failed_nodes) | all_blocked
    impact_score = round(min(100.0, len(impacted_unique) / max(1, G.number_of_nodes()) * 100), 1)

    return {
        "nodes": nodes,
        "edges": edges,
        "critical_path": critical_path,
        "total_nodes": G.number_of_nodes(),
        "total_edges": G.number_of_edges(),
        "failed_tasks": permanently_failed,
        "blocked_tasks": sorted(all_blocked),
        "blocked_by_task": blocked_downstream,
        "root_causes": root_causes,
        "is_dag": nx.is_directed_acyclic_graph(G),
        "impact_score": impact_score,
    }
