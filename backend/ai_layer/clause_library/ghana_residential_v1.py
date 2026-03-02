from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Literal, Set


ClauseCategory = Literal["MANDATORY", "OPTIONAL", "FORBIDDEN"]


@dataclass(frozen=True)
class ClauseDef:
    clause_id: str
    title: str
    category: ClauseCategory
    editable: bool
    # For v1 we keep policy metadata only; the contract draft will hold the rendered content.


# NOTE: This is a minimal v1 library scaffold. We are intentionally NOT asking the model
# to invent clauses. The model must reference IDs and produce content only for allowed,
# policy-backed clause IDs, which are then validated deterministically.
CLAUSES: Dict[str, ClauseDef] = {
    # Mandatory (Ghana-focused guardrails)
    "GH-MAND-001": ClauseDef(
        clause_id="GH-MAND-001",
        title="Parties and Premises",
        category="MANDATORY",
        editable=False,
    ),
    "GH-MAND-002": ClauseDef(
        clause_id="GH-MAND-002",
        title="Rent and Advance Payment (Act 220 guardrail)",
        category="MANDATORY",
        editable=False,
    ),
    "GH-MAND-003": ClauseDef(
        clause_id="GH-MAND-003",
        title="Repairs and Maintenance Responsibilities",
        category="MANDATORY",
        editable=True,
    ),
    "GH-MAND-004": ClauseDef(
        clause_id="GH-MAND-004",
        title="Termination and Notice",
        category="MANDATORY",
        editable=True,
    ),
    "GH-MAND-005": ClauseDef(
        clause_id="GH-MAND-005",
        title="Governing Law (Ghana)",
        category="MANDATORY",
        editable=False,
    ),
    # Optional
    "GH-OPT-001": ClauseDef(
        clause_id="GH-OPT-001",
        title="Utilities and Service Charges",
        category="OPTIONAL",
        editable=True,
    ),
    "GH-OPT-002": ClauseDef(
        clause_id="GH-OPT-002",
        title="Subletting Restrictions",
        category="OPTIONAL",
        editable=True,
    ),
    "GH-OPT-003": ClauseDef(
        clause_id="GH-OPT-003",
        title="Use of Premises (Residential only)",
        category="OPTIONAL",
        editable=False,
    ),
    # Forbidden
    "GH-FORB-001": ClauseDef(
        clause_id="GH-FORB-001",
        title="Waiver of statutory rights / unlawful penalty terms",
        category="FORBIDDEN",
        editable=False,
    ),
}


MANDATORY_CLAUSE_IDS: Set[str] = {c.clause_id for c in CLAUSES.values() if c.category == "MANDATORY"}
OPTIONAL_CLAUSE_IDS: Set[str] = {c.clause_id for c in CLAUSES.values() if c.category == "OPTIONAL"}
FORBIDDEN_CLAUSE_IDS: Set[str] = {c.clause_id for c in CLAUSES.values() if c.category == "FORBIDDEN"}
EDITABLE_CLAUSE_IDS: Set[str] = {c.clause_id for c in CLAUSES.values() if c.editable}


def clause_ids_for_prompt() -> List[dict]:
    """Return a compact representation safe to embed in prompts."""
    return [
        {
            "clause_id": c.clause_id,
            "title": c.title,
            "category": c.category,
            "editable": c.editable,
        }
        for c in CLAUSES.values()
    ]

