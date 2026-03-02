from __future__ import annotations

from typing import Any, Dict, List

from .errors import fail, ok
from .state import ContractState
from ..adk.actions import adk_client
from ..adk.prompt_templates import repair_contract_schema_prompt
from ..clause_library.ghana_residential_v1 import (
    CLAUSES,
    EDITABLE_CLAUSE_IDS,
    FORBIDDEN_CLAUSE_IDS,
    MANDATORY_CLAUSE_IDS,
)
from ..config import settings
from ..schemas.schema_loader import load_contract_schema_v1, validate_json


def validate_contract_schema(state: ContractState) -> ContractState:
    state["current_state"] = "validate_contract_schema"

    contract = state.get("contract_draft")
    if not isinstance(contract, dict):
        return fail(
            state,
            current_state="validate_contract_schema",
            error_code="MISSING_CONTRACT_DRAFT",
            error_message="No contract draft available for schema validation.",
        )

    schema = load_contract_schema_v1()

    # Bounded repair loop keeps behaviour deterministic.
    for attempt in range(settings.schema_repair_attempts + 1):
        is_valid, errors = validate_json(schema, contract)
        state["schema_validation_errors"] = errors
        if is_valid:
            state["contract_draft"] = contract
            return ok(state, current_state="validate_contract_schema")

        if attempt >= settings.schema_repair_attempts:
            break

        # Attempt repair via approved ADK action.
        prompt = repair_contract_schema_prompt(
            contract_version=state["contract_version"],
            schema_errors=errors,
            invalid_contract_json=contract,
            contract_schema_json=schema,
        )
        try:
            repair = adk_client.repair_contract_schema(prompt=prompt)
        except Exception:
            return fail(
                state,
                current_state="validate_contract_schema",
                error_code="ADK_REPAIR_FAILED",
                error_message="Schema repair failed via approved AI action.",
            )
        contract = repair.output_json
        state["ai_model_used"] = repair.model_used
        state["prompt_hash"] = repair.prompt_hash
        state["output_hash"] = repair.output_hash

    return fail(
        state,
        current_state="validate_contract_schema",
        error_code="CONTRACT_SCHEMA_INVALID",
        error_message="Contract draft failed strict JSON Schema validation.",
    )


def validate_clause_library(state: ContractState) -> ContractState:
    state["current_state"] = "validate_clause_library"

    contract = state.get("contract_draft")
    if not isinstance(contract, dict):
        return fail(
            state,
            current_state="validate_clause_library",
            error_code="MISSING_CONTRACT_DRAFT",
            error_message="No contract draft available for clause validation.",
        )

    clauses = contract.get("clauses") or []
    clause_ids = [c.get("clause_id") for c in clauses if isinstance(c, dict)]
    clause_ids_set = set([cid for cid in clause_ids if isinstance(cid, str)])

    errors: List[Dict[str, Any]] = []

    # Mandatory clauses must all be present
    missing_mandatory = sorted(list(MANDATORY_CLAUSE_IDS - clause_ids_set))
    if missing_mandatory:
        errors.append(
            {
                "type": "MISSING_MANDATORY_CLAUSES",
                "missing_clause_ids": missing_mandatory,
            }
        )

    # Forbidden clauses must not appear
    forbidden_present = sorted(list(FORBIDDEN_CLAUSE_IDS & clause_ids_set))
    if forbidden_present:
        errors.append(
            {
                "type": "FORBIDDEN_CLAUSES_PRESENT",
                "forbidden_clause_ids": forbidden_present,
            }
        )

    # Only clause IDs from the library are allowed
    unknown_clause_ids = sorted([cid for cid in clause_ids_set if cid not in CLAUSES])
    if unknown_clause_ids:
        errors.append(
            {
                "type": "UNKNOWN_CLAUSE_IDS",
                "unknown_clause_ids": unknown_clause_ids,
            }
        )

    # Enforce editable vs non-editable
    for c in clauses:
        if not isinstance(c, dict):
            continue
        cid = c.get("clause_id")
        editable_flag = c.get("editable")
        if not isinstance(cid, str):
            continue
        if cid in EDITABLE_CLAUSE_IDS and editable_flag is not True:
            errors.append(
                {
                    "type": "EDITABLE_FLAG_MISMATCH",
                    "clause_id": cid,
                    "expected_editable": True,
                    "actual_editable": editable_flag,
                }
            )
        if cid not in EDITABLE_CLAUSE_IDS and editable_flag is not False:
            errors.append(
                {
                    "type": "EDITABLE_FLAG_MISMATCH",
                    "clause_id": cid,
                    "expected_editable": False,
                    "actual_editable": editable_flag,
                }
            )

    state["clause_validation_errors"] = errors
    if errors:
        return fail(
            state,
            current_state="validate_clause_library",
            error_code="CLAUSE_POLICY_VIOLATION",
            error_message="Contract draft violates clause library policy.",
        )

    return ok(state, current_state="validate_clause_library")

