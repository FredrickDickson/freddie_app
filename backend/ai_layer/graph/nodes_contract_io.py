from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict

from .errors import fail, ok
from .state import ContractState
from ..adk.actions import adk_client
from ..adk.prompt_templates import primary_generate_contract_prompt
from ..clause_library.ghana_residential_v1 import clause_ids_for_prompt
from ..schemas.schema_loader import load_inputs_schema_v1, validate_json


def collect_contract_inputs(state: ContractState) -> ContractState:
    state["current_state"] = "collect_contract_inputs"

    inputs_schema = load_inputs_schema_v1()
    is_valid, errors = validate_json(inputs_schema, state.get("input_payload"))
    if not is_valid:
        state["schema_validation_errors"] = errors
        return fail(
            state,
            current_state="collect_contract_inputs",
            error_code="MISSING_OR_INVALID_INPUTS",
            error_message="Input payload failed validation.",
        )

    return ok(state, current_state="collect_contract_inputs")


def generate_contract_draft(state: ContractState) -> ContractState:
    state["current_state"] = "generate_contract_draft"

    # Build ADK prompt with clause library guardrails.
    prompt = primary_generate_contract_prompt(
        contract_version=state["contract_version"],
        lease_type=state["lease_type"],
        input_payload=state["input_payload"],
        clause_library_compact=clause_ids_for_prompt(),
        requested_clauses=state.get("requested_clauses"),
    )

    try:
        result = adk_client.generate_contract(prompt=prompt)
    except Exception:
        return fail(
            state,
            current_state="generate_contract_draft",
            error_code="ADK_GENERATION_FAILED",
            error_message="Contract generation failed via approved AI action.",
        )

    contract = result.output_json

    # Ensure metadata fields are bound to the identity/request (deterministic overwrite).
    contract.setdefault("metadata", {})
    contract["metadata"]["created_by_user_id"] = state["user_id"]
    contract["metadata"]["source"] = "AI_LAYER"
    contract["metadata"]["created_at"] = datetime.now(timezone.utc).isoformat()

    state["contract_draft"] = contract
    state["ai_model_used"] = result.model_used
    state["prompt_hash"] = result.prompt_hash
    state["output_hash"] = result.output_hash

    return ok(state, current_state="generate_contract_draft")

