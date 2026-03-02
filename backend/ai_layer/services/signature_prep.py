from __future__ import annotations

from typing import Any, Dict, List

from .hashing import hash_json


def prepare_signature_payloads(*, contract: Dict[str, Any]) -> Dict[str, Any]:
    """Prepare signature payloads (but do not sign).

    Output is intended to be adaptable to DocuSign / SignRequest.
    """
    contract_hash = hash_json(contract)

    landlord = contract["parties"]["landlord"]
    tenant = contract["parties"]["tenant"]

    signers: List[Dict[str, Any]] = [
        {
            "signer_role": "LANDLORD",
            "signer_name": landlord["full_name"],
            "kyc_id": landlord["kyc_id"],
            "contract_hash": contract_hash,
        },
        {
            "signer_role": "TENANT",
            "signer_name": tenant["full_name"],
            "kyc_id": tenant["kyc_id"],
            "contract_hash": contract_hash,
        },
    ]

    return {
        "contract_hash": contract_hash,
        "signers": signers,
        # Minimal provider-neutral envelope structure.
        "signature_envelope": {
            "document_title": "Ghana Residential Lease Agreement",
            "document_hash": contract_hash,
            "signers": signers,
        },
    }

