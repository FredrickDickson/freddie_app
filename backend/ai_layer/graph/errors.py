from __future__ import annotations

from typing import Optional

from .state import ContractState


def fail(
    state: ContractState,
    *,
    current_state: str,
    error_code: str,
    error_message: str,
) -> ContractState:
    """Set a deterministic failure state.

    We keep both machine-parseable `error_code` and human-readable `error_message`.
    """
    state["status"] = "ERROR"
    state["current_state"] = current_state
    state["error_code"] = error_code
    state["error_message"] = error_message
    return state


def ok(state: ContractState, *, current_state: Optional[str] = None) -> ContractState:
    state["status"] = "OK"
    if current_state is not None:
        state["current_state"] = current_state
    state["error_code"] = None
    state["error_message"] = None
    return state

