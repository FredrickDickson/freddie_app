from __future__ import annotations

import json
import os
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Dict, Optional

from .hashing import hash_json


@dataclass(frozen=True)
class AuditAppendResult:
    entry_hash: str
    previous_hash: Optional[str]
    path: str


def _ensure_parent_dir(path: str) -> None:
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)


def read_last_entry_hash(path: str) -> Optional[str]:
    """Read last entry hash from a JSONL audit file.

    This is simple and deterministic; for production, use a datastore with WORM guarantees.
    """
    if not os.path.exists(path):
        return None
    last = None
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                last = json.loads(line)
            except Exception:
                continue
    if not last:
        return None
    return last.get("entry_hash")


def append_audit_entry(path: str, entry: Dict[str, Any]) -> AuditAppendResult:
    """Append an audit entry with hash chaining (tamper-evident).

    Each record includes:
    - previous_hash
    - entry_hash = sha256(canonical_json(record_without_entry_hash))
    """
    _ensure_parent_dir(path)
    previous_hash = read_last_entry_hash(path)

    record = dict(entry)
    record["timestamp"] = record.get("timestamp") or datetime.now(timezone.utc).isoformat()
    record["previous_hash"] = previous_hash

    # entry_hash must not include itself; compute on a copy without entry_hash
    record_for_hash = dict(record)
    record_for_hash.pop("entry_hash", None)
    entry_hash = hash_json(record_for_hash)
    record["entry_hash"] = entry_hash

    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")

    return AuditAppendResult(entry_hash=entry_hash, previous_hash=previous_hash, path=path)

