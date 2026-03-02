from __future__ import annotations

from typing import Any, Dict

from .state import ContractState
from ..config import settings
from ..services.audit_log import append_audit_entry


def audit_log_write(state: ContractState) -> ContractState:
    """Append-only audit log write.

    This node runs on both success and failure paths.
    """
    state["current_state"] = "audit_log_write"

    entry: Dict[str, Any] = {
        "request_id": state.get("request_id"),
        "user_id": state.get("user_id"),
        "role": state.get("user_role"),
        "kyc_status": state.get("kyc_status"),
        "contract_version": state.get("contract_version"),
        "ai_model_used": state.get("ai_model_used"),
        "prompt_hash": state.get("prompt_hash"),
        "output_hash": state.get("output_hash"),
        "status": state.get("status"),
        "error_code": state.get("error_code"),
        "error_message": state.get("error_message"),
        "ip_address": state.get("ip_address"),
    }

    # Include the contract hash if available (evidence pointer), but avoid dumping full contract in audit log.
    if state.get("contract_hash"):
        entry["contract_hash"] = state["contract_hash"]

    try:
        append_audit_entry(settings.audit_log_path, entry)
    except Exception:
        # Deterministic handling: audit log failure is surfaced.
        state["status"] = "ERROR"
        state["error_code"] = "AUDIT_LOG_FAILED"
        state["error_message"] = "Unable to write audit log entry (append-only)."

    return state

