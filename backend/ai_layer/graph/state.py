from __future__ import annotations

from typing import Any, Dict, List, Literal, Optional, TypedDict


UserRole = Literal["OWNER", "AGENT", "SEEKER", "ADMIN"]
KycStatus = Literal["UNKNOWN", "PENDING", "VERIFIED", "FAILED", "REVIEW_REQUIRED"]
FlowStatus = Literal["OK", "ERROR"]


class ContractState(TypedDict, total=False):
    """Single state object passed through the LangGraph workflow.

    This is intentionally explicit and auditable: every node reads/writes
    well-defined keys and sets `status=ERROR` on failure.
    """

    # Request context (traceability)
    request_id: str
    ip_address: Optional[str]
    current_state: str

    # Identity & access control
    user_id: str
    user_role: UserRole
    kyc_provider: Literal["didit"]
    kyc_status: KycStatus

    # Contract request
    lease_type: Literal["RESIDENTIAL"]
    contract_version: str
    requested_clauses: Optional[List[str]]
    input_payload: Dict[str, Any]

    # AI artifacts
    contract_draft: Optional[Dict[str, Any]]
    contract_summary: Optional[Dict[str, Any]]

    # Validation evidence
    schema_validation_errors: List[Dict[str, Any]]
    clause_validation_errors: List[Dict[str, Any]]

    # Signature preparation
    signer_payloads: Optional[List[Dict[str, Any]]]
    contract_hash: Optional[str]

    # Audit/model metadata
    ai_model_used: Optional[str]
    prompt_hash: Optional[str]
    output_hash: Optional[str]

    # Control/error
    status: FlowStatus
    error_code: Optional[str]
    error_message: Optional[str]


def init_state_from_request(payload: Dict[str, Any]) -> ContractState:
    """Create a normalized initial ContractState from an API payload.

    This does not perform deep validation; deeper schema validation happens
    in `collect_contract_inputs`.
    """
    return {
        "request_id": str(payload.get("request_id", "")),
        "ip_address": payload.get("ip_address"),
        "current_state": "start_contract_request",
        "user_id": str(payload.get("user_id", "")),
        "user_role": payload.get("user_role", "SEEKER"),
        "kyc_provider": "didit",
        "kyc_status": payload.get("kyc_status", "UNKNOWN"),
        "lease_type": payload.get("lease_type", "RESIDENTIAL"),
        "contract_version": payload.get("contract_version", "GH_RES_LEASE_V1"),
        "requested_clauses": payload.get("requested_clauses"),
        "input_payload": payload.get("input_payload", {}) or {},
        "contract_draft": None,
        "contract_summary": None,
        "schema_validation_errors": [],
        "clause_validation_errors": [],
        "signer_payloads": None,
        "contract_hash": None,
        "ai_model_used": None,
        "prompt_hash": None,
        "output_hash": None,
        "status": "OK",
        "error_code": None,
        "error_message": None,
    }

