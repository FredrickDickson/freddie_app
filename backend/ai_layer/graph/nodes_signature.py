from __future__ import annotations

from .errors import fail, ok
from .state import ContractState
from ..services.signature_prep import prepare_signature_payloads


def prepare_for_signature(state: ContractState) -> ContractState:
    state["current_state"] = "prepare_for_signature"

    contract = state.get("contract_draft")
    if not isinstance(contract, dict):
        return fail(
            state,
            current_state="prepare_for_signature",
            error_code="MISSING_CONTRACT_DRAFT",
            error_message="No contract draft available for signature preparation.",
        )

    # KYC IDs must be present for identity binding.
    landlord_kyc = contract.get("parties", {}).get("landlord", {}).get("kyc_id")
    tenant_kyc = contract.get("parties", {}).get("tenant", {}).get("kyc_id")
    if not landlord_kyc or not tenant_kyc:
        return fail(
            state,
            current_state="prepare_for_signature",
            error_code="SIGNATURE_PREP_FAILED",
            error_message="Missing KYC IDs for one or more signers.",
        )

    payload = prepare_signature_payloads(contract=contract)
    state["contract_hash"] = payload["contract_hash"]
    state["signer_payloads"] = payload["signers"]

    return ok(state, current_state="prepare_for_signature")


def finalize_contract(state: ContractState) -> ContractState:
    state["current_state"] = "finalize_contract"

    if not state.get("contract_draft") or not state.get("contract_hash") or not state.get("signer_payloads"):
        return fail(
            state,
            current_state="finalize_contract",
            error_code="FINALIZATION_FAILED",
            error_message="Contract cannot be finalized without draft, hash, and signer payloads.",
        )

    # Optional: summarization action can be added later via ADK.
    return ok(state, current_state="finalize_contract")

