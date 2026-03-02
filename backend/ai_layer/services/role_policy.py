from __future__ import annotations

from typing import Literal

UserRole = Literal["OWNER", "AGENT", "SEEKER", "ADMIN"]


def can_generate_contract(role: UserRole) -> bool:
    """RBAC policy for contract generation flows."""
    if role == "OWNER":
        return True
    if role == "ADMIN":
        # Admin can be allowed for operational backoffice/testing; still fully audited.
        return True
    # Agents and seekers are restricted for generation.
    return False

