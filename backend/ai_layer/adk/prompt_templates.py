from __future__ import annotations

import json
from typing import Any, Dict, List, Optional


def primary_generate_contract_prompt(
    *,
    contract_version: str,
    lease_type: str,
    input_payload: Dict[str, Any],
    clause_library_compact: List[dict],
    requested_clauses: Optional[List[str]] = None,
) -> str:
    """Primary Gemini prompt (JSON-only, clause-ID based).

    This prompt is designed for strict, structured generation. Any deviation
    is caught by schema validation and repaired via a dedicated ADK action.
    """
    return f"""
You are generating a {lease_type} lease contract for Ghana.

STRICT OUTPUT RULES:
- Output ONLY valid JSON (no markdown, no backticks, no commentary).
- The JSON MUST conform to schema_version = "{contract_version}" and contract_type = "RESIDENTIAL_LEASE".
- Use ONLY clause IDs from the clause library below. Do NOT invent new clause IDs.
- Do NOT provide legal advice. Do NOT speculate. Use the provided inputs only.

CLAUSE LIBRARY (v1):
{json.dumps(clause_library_compact, ensure_ascii=False)}

REQUESTED CLAUSES (optional):
{json.dumps(requested_clauses or [], ensure_ascii=False)}

INPUTS (validated, trusted structure; do NOT add extra fields):
{json.dumps(input_payload, ensure_ascii=False)}

Now produce the contract JSON object.
""".strip()


def retry_generate_contract_prompt(*, previous_error: str) -> str:
    return f"""
Your previous output was rejected.

STRICT OUTPUT RULES:
- Output ONLY valid JSON.
- Do not include any explanation.

Reason for rejection:
{previous_error}

Return a corrected JSON object.
""".strip()


def repair_contract_schema_prompt(
    *,
    contract_version: str,
    schema_errors: List[dict],
    invalid_contract_json: Dict[str, Any],
    contract_schema_json: Dict[str, Any],
) -> str:
    return f"""
You are repairing a JSON document to satisfy a JSON Schema.

STRICT OUTPUT RULES:
- Output ONLY valid JSON.
- Make the MINIMUM required edits to pass validation.
- Do NOT change semantic meaning of inputs beyond what is required for schema compliance.

Target schema_version: "{contract_version}"

SCHEMA ERRORS:
{json.dumps(schema_errors, ensure_ascii=False)}

JSON SCHEMA:
{json.dumps(contract_schema_json, ensure_ascii=False)}

INVALID JSON:
{json.dumps(invalid_contract_json, ensure_ascii=False)}

Return the repaired JSON only.
""".strip()

