from __future__ import annotations

from typing import Any, Dict

from .errors import fail, ok
from .state import ContractState
from ..services.role_policy import can_generate_contract
from ..services.kyc_service import kyc_service


def start_contract_request(state: ContractState) -> ContractState:
    state["current_state"] = "start_contract_request"

    if not state.get("request_id") or not state.get("user_id"):
        return fail(
            state,
            current_state="start_contract_request",
            error_code="BAD_REQUEST",
            error_message="Missing required request_id or user_id.",
        )

    if state.get("lease_type") != "RESIDENTIAL":
        return fail(
            state,
            current_state="start_contract_request",
            error_code="LEASE_TYPE_NOT_SUPPORTED",
            error_message="Only residential leases are supported in this workflow.",
        )

    return ok(state, current_state="start_contract_request")


def validate_user_role(state: ContractState) -> ContractState:
    state["current_state"] = "validate_user_role"

    role = state.get("user_role")
    if role is None:
        return fail(
            state,
            current_state="validate_user_role",
            error_code="BAD_REQUEST",
            error_message="Missing user_role.",
        )

    if not can_generate_contract(role):  # deterministic RBAC policy
        return fail(
            state,
            current_state="validate_user_role",
            error_code="ROLE_NOT_PERMITTED",
            error_message=f"Role '{role}' is not permitted to generate contracts.",
        )

    return ok(state, current_state="validate_user_role")


def check_kyc_status(state: ContractState) -> ContractState:
    state["current_state"] = "check_kyc_status"

    # If upstream already provided VERIFIED, accept it; otherwise query KYC store.
    if state.get("kyc_status") != "VERIFIED":
        try:
            state["kyc_status"] = kyc_service.get_status(user_id=state["user_id"])
        except Exception:
            return fail(
                state,
                current_state="check_kyc_status",
                error_code="KYC_SERVICE_UNAVAILABLE",
                error_message="Unable to verify KYC status at this time.",
            )

    if state.get("kyc_status") != "VERIFIED":
        return fail(
            state,
            current_state="check_kyc_status",
            error_code="KYC_NOT_VERIFIED",
            error_message=f"KYC must be VERIFIED to generate contracts (current: {state.get('kyc_status')}).",
        )

    return ok(state, current_state="check_kyc_status")

