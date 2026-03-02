from __future__ import annotations

from langgraph.graph import END, StateGraph

from .nodes_audit import audit_log_write
from .nodes_contract_io import collect_contract_inputs, generate_contract_draft
from .nodes_signature import finalize_contract, prepare_for_signature
from .nodes_start_and_access import check_kyc_status, start_contract_request, validate_user_role
from .nodes_validation import validate_clause_library, validate_contract_schema
from .state import ContractState


def _route_ok_or_audit(state: ContractState, *, ok_next: str) -> str:
    # Any node can set status=ERROR; errors must go to audit then END.
    if state.get("status") == "ERROR":
        return "audit_log_write"
    return ok_next


def build_contract_graph():
    """Build the required deterministic LangGraph contract state machine."""
    graph = StateGraph(ContractState)

    # Nodes
    graph.add_node("start_contract_request", start_contract_request)
    graph.add_node("validate_user_role", validate_user_role)
    graph.add_node("check_kyc_status", check_kyc_status)
    graph.add_node("collect_contract_inputs", collect_contract_inputs)
    graph.add_node("generate_contract_draft", generate_contract_draft)
    graph.add_node("validate_contract_schema", validate_contract_schema)
    graph.add_node("validate_clause_library", validate_clause_library)
    graph.add_node("prepare_for_signature", prepare_for_signature)
    graph.add_node("finalize_contract", finalize_contract)
    graph.add_node("audit_log_write", audit_log_write)

    graph.set_entry_point("start_contract_request")

    # Conditional edges (explicit error routing)
    graph.add_conditional_edges(
        "start_contract_request",
        lambda s: _route_ok_or_audit(s, ok_next="validate_user_role"),
        {"validate_user_role": "validate_user_role", "audit_log_write": "audit_log_write"},
    )
    graph.add_conditional_edges(
        "validate_user_role",
        lambda s: _route_ok_or_audit(s, ok_next="check_kyc_status"),
        {"check_kyc_status": "check_kyc_status", "audit_log_write": "audit_log_write"},
    )
    graph.add_conditional_edges(
        "check_kyc_status",
        lambda s: _route_ok_or_audit(s, ok_next="collect_contract_inputs"),
        {"collect_contract_inputs": "collect_contract_inputs", "audit_log_write": "audit_log_write"},
    )
    graph.add_conditional_edges(
        "collect_contract_inputs",
        lambda s: _route_ok_or_audit(s, ok_next="generate_contract_draft"),
        {"generate_contract_draft": "generate_contract_draft", "audit_log_write": "audit_log_write"},
    )
    graph.add_conditional_edges(
        "generate_contract_draft",
        lambda s: _route_ok_or_audit(s, ok_next="validate_contract_schema"),
        {"validate_contract_schema": "validate_contract_schema", "audit_log_write": "audit_log_write"},
    )
    graph.add_conditional_edges(
        "validate_contract_schema",
        lambda s: _route_ok_or_audit(s, ok_next="validate_clause_library"),
        {"validate_clause_library": "validate_clause_library", "audit_log_write": "audit_log_write"},
    )
    graph.add_conditional_edges(
        "validate_clause_library",
        lambda s: _route_ok_or_audit(s, ok_next="prepare_for_signature"),
        {"prepare_for_signature": "prepare_for_signature", "audit_log_write": "audit_log_write"},
    )
    graph.add_conditional_edges(
        "prepare_for_signature",
        lambda s: _route_ok_or_audit(s, ok_next="finalize_contract"),
        {"finalize_contract": "finalize_contract", "audit_log_write": "audit_log_write"},
    )
    graph.add_conditional_edges(
        "finalize_contract",
        lambda s: _route_ok_or_audit(s, ok_next="audit_log_write"),
        {"audit_log_write": "audit_log_write"},
    )

    graph.add_edge("audit_log_write", END)

    return graph.compile()


contract_graph_app = build_contract_graph()

