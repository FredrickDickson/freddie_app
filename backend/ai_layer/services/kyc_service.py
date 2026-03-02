from __future__ import annotations

from typing import Literal, Optional


KycStatus = Literal["UNKNOWN", "PENDING", "VERIFIED", "FAILED", "REVIEW_REQUIRED"]


class KycService:
    """KYC lookup service.

    Didit verification is handled elsewhere, but the AI layer must reference it.
    In production, this reads from a verified store (e.g., Supabase `profiles.kyc_status`)
    populated by the Didit webhook handler.
    """

    def get_status(self, *, user_id: str) -> KycStatus:
        # TODO: integrate with Supabase / internal KYC store.
        # Safe default: if we cannot confirm VERIFIED, treat as not verified.
        return "UNKNOWN"

    def get_didit_kyc_id(self, *, user_id: str) -> Optional[str]:
        # TODO: fetch the identity-bound Didit identifier from your KYC store.
        return None


kyc_service = KycService()

