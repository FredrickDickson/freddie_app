from __future__ import annotations

from typing import Any, Dict

from .graph_definition import contract_graph_app
from .state import init_state_from_request


def run_contract_graph(request_payload: Dict[str, Any]) -> Dict[str, Any]:
    """Invoke the deterministic contract orchestration workflow.

    Request payload is normalized into `ContractState`, then processed through the graph.
    """
    initial = init_state_from_request(request_payload)
    return contract_graph_app.invoke(initial)

