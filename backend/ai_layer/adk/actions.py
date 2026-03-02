from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional

from ..config import settings
from ..services.hashing import hash_json


@dataclass(frozen=True)
class AdkResult:
    output_json: Dict[str, Any]
    model_used: str
    prompt_hash: str
    output_hash: str


class AdkClient:
    """Thin ADK wrapper.

    IMPORTANT:
    - This is the only module allowed to call models.
    - For now this is a stub to keep the graph deterministic and testable
      while you wire real ADK runtime in your environment.
    """

    def generate_contract(self, *, prompt: str) -> AdkResult:
        # TODO: Replace stub with google-adk invocation.
        # The stub returns a minimal schema-shaped draft to allow end-to-end wiring.
        draft: Dict[str, Any] = {
            "schema_version": "GH_RES_LEASE_V1",
            "contract_type": "RESIDENTIAL_LEASE",
            "jurisdiction": {"country": "Ghana", "governing_law": "Ghana"},
            "language": "en",
            "parties": {
                "landlord": {
                    "full_name": "Landlord Name",
                    "address": {"line1": "TBD", "line2": None, "city": "Accra", "region": "Greater Accra", "country": "Ghana", "postal_code": None},
                    "phone": None,
                    "email": None,
                    "kyc_id": "didit:landlord:kyc",
                },
                "tenant": {
                    "full_name": "Tenant Name",
                    "address": {"line1": "TBD", "line2": None, "city": "Accra", "region": "Greater Accra", "country": "Ghana", "postal_code": None},
                    "phone": None,
                    "email": None,
                    "kyc_id": "didit:tenant:kyc",
                },
            },
            "property": {
                "address": {"line1": "TBD", "line2": None, "city": "Accra", "region": "Greater Accra", "country": "Ghana", "postal_code": None},
                "type": "APARTMENT",
                "description": "Residential premises as described in inputs.",
                "fixtures_and_fittings": [],
            },
            "lease_term": {"start_date": "2026-01-01", "duration_months": 12, "end_date": None},
            "rent": {
                "currency": "GHS",
                "monthly_amount": 1000,
                "payment_frequency": "MONTHLY",
                "advance_months": 0,
                "payment_method": "MOBILE_MONEY",
                "payment_details": None,
                "due_day_of_month": 1,
            },
            "deposit": {"currency": "GHS", "amount": 0, "refund_terms": "Refundable subject to inspection and lawful deductions."},
            "termination": {
                "notice_period_months": 1,
                "grounds": ["Non-payment of rent", "Breach of lease terms"],
                "handover_requirements": "Return keys and hand over vacant possession in good condition.",
            },
            "clauses": [
                {
                    "clause_id": "GH-MAND-001",
                    "title": "Parties and Premises",
                    "content": "This Agreement identifies the Landlord and Tenant and describes the residential premises to be leased.",
                    "editable": False,
                },
                {
                    "clause_id": "GH-MAND-002",
                    "title": "Rent and Advance Payment",
                    "content": "Rent shall be payable in Ghana Cedis under the agreed schedule. Any advance rent must respect applicable Ghana requirements.",
                    "editable": False,
                },
                {
                    "clause_id": "GH-MAND-003",
                    "title": "Repairs and Maintenance",
                    "content": "The parties agree on responsibilities for routine maintenance, reporting of defects, and lawful repair handling.",
                    "editable": True,
                },
                {
                    "clause_id": "GH-MAND-004",
                    "title": "Termination and Notice",
                    "content": "Either party may terminate subject to the notice period and conditions stated in this Agreement and applicable law.",
                    "editable": True,
                },
                {"clause_id": "GH-MAND-005", "title": "Governing Law", "content": "This Agreement shall be governed by the laws of Ghana.", "editable": False},
            ],
            "signatures": {
                "landlord": {"signer_name": "Landlord Name", "kyc_id": "didit:landlord:kyc", "signature_status": "PENDING", "signature_provider": None, "signature_envelope_id": None},
                "tenant": {"signer_name": "Tenant Name", "kyc_id": "didit:tenant:kyc", "signature_status": "PENDING", "signature_provider": None, "signature_envelope_id": None},
            },
            "metadata": {"created_at": "2026-01-01T00:00:00Z", "created_by_user_id": "system", "source": "AI_LAYER"},
        }

        return AdkResult(
            output_json=draft,
            model_used=settings.gemini_model,
            prompt_hash=hash_json({"prompt": prompt}),
            output_hash=hash_json(draft),
        )

    def repair_contract_schema(self, *, prompt: str) -> AdkResult:
        # TODO: Replace stub with google-adk invocation.
        # Stub simply reuses generate_contract output to ensure schema validity.
        return self.generate_contract(prompt=prompt)

    def summarize_contract_for_user(self, *, prompt: str) -> AdkResult:
        # TODO: Replace stub with google-adk invocation.
        summary = {"summary": "Summary generation not yet wired; use contract JSON for review."}
        return AdkResult(
            output_json=summary,
            model_used=settings.gemini_model,
            prompt_hash=hash_json({"prompt": prompt}),
            output_hash=hash_json(summary),
        )


adk_client = AdkClient()

