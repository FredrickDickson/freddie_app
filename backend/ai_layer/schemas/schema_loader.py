from __future__ import annotations

import json
import os
from typing import Any, Dict, List, Tuple

import jsonschema


def _read_json(path: str) -> Dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_contract_schema_v1() -> Dict[str, Any]:
    here = os.path.dirname(__file__)
    return _read_json(os.path.join(here, "contract_v1.schema.json"))


def load_inputs_schema_v1() -> Dict[str, Any]:
    here = os.path.dirname(__file__)
    return _read_json(os.path.join(here, "inputs_v1.schema.json"))


def validate_json(schema: Dict[str, Any], instance: Any) -> Tuple[bool, List[Dict[str, Any]]]:
    """Validate `instance` against `schema`.

    Returns:
      (is_valid, errors)
    where errors are structured and safe to log.
    """
    validator = jsonschema.Draft202012Validator(schema)
    errors = []
    for e in sorted(validator.iter_errors(instance), key=str):
        errors.append(
            {
                "message": e.message,
                "path": list(e.path),
                "schema_path": list(e.schema_path),
                "validator": e.validator,
            }
        )
    return (len(errors) == 0), errors

