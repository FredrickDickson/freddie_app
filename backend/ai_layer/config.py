from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    """AI layer settings.

    Keep this module small and dependency-free (no Pydantic required).
    """

    # Contract/schema versioning
    contract_version: str = os.getenv("AI_CONTRACT_VERSION", "GH_RES_LEASE_V1")

    # Provider IDs (metadata only; actual calls are mediated via ADK actions)
    gemini_model: str = os.getenv("AI_GEMINI_MODEL", "gemini-2.0-pro")
    claude_model: str = os.getenv("AI_CLAUDE_MODEL", "claude-3-5-sonnet-latest")

    # Audit log (append-only). For production, replace with DB + WORM storage.
    audit_log_path: str = os.getenv(
        "AI_AUDIT_LOG_PATH",
        os.path.join(os.path.dirname(__file__), "runtime", "audit.log.jsonl"),
    )

    # Repair attempts for schema failures (bounded retries = deterministic safety)
    schema_repair_attempts: int = int(os.getenv("AI_SCHEMA_REPAIR_ATTEMPTS", "2"))


settings = Settings()

