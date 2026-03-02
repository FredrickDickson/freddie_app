from __future__ import annotations

import hashlib
import json
from typing import Any


def canonical_json_dumps(obj: Any) -> str:
    """Deterministic JSON serialization for hashing/auditing.

    - sort_keys ensures stable key ordering
    - separators remove whitespace differences
    """
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def sha256_hex(data: str) -> str:
    return hashlib.sha256(data.encode("utf-8")).hexdigest()


def hash_json(obj: Any) -> str:
    return sha256_hex(canonical_json_dumps(obj))

