"""
LangGraph StateGraph builder for QUANTARA.

Graph topology:
    planner -> executor -> monitor
    monitor --(executor|recovery|evaluator)--> next node
    recovery --(executor|evaluator)--> next node
    evaluator -> END
"""

from langgraph.graph import END, StateGraph

from app.agents.nodes import create_nodes
from app.agents.state import QuantaraAgentState
from app.simulation.chaos_engine import ChaosEngine
from app.simulation.virtual_office import VirtualOfficeEnv


def build_agent_workflow(env: VirtualOfficeEnv, chaos: ChaosEngine):
    """Compile and return a live LangGraph workflow bound to `env` and `chaos`."""
    nodes = create_nodes(env, chaos)
    graph = StateGraph(QuantaraAgentState)

    graph.add_node("planner", nodes["planner"])
    graph.add_node("executor", nodes["executor"])
    graph.add_node("monitor", nodes["monitor"])
    graph.add_node("recovery", nodes["recovery"])
    graph.add_node("evaluator", nodes["evaluator"])

    graph.set_entry_point("planner")
    graph.add_edge("planner", "executor")
    graph.add_edge("executor", "monitor")

    graph.add_conditional_edges(
        "monitor",
        lambda state: state.get("next_route", "evaluator"),
        {
            "executor": "executor",
            "recovery": "recovery",
            "evaluator": "evaluator",
        },
    )

    graph.add_conditional_edges(
        "recovery",
        lambda state: state.get("next_route", "evaluator"),
        {
            "executor": "executor",
            "evaluator": "evaluator",
        },
    )

    graph.add_edge("evaluator", END)
    return graph.compile()
