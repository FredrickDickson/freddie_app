## Example request → response flow (v1)

### Request (to orchestrator)

```json
{
  "request_id": "req_123",
  "ip_address": "203.0.113.10",
  "user_id": "user_landlord_001",
  "user_role": "OWNER",
  "kyc_status": "VERIFIED",
  "lease_type": "RESIDENTIAL",
  "contract_version": "GH_RES_LEASE_V1",
  "requested_clauses": ["GH-OPT-001"],
  "input_payload": {
    "landlord": {
      "full_name": "Ama Mensah",
      "kyc_id": "didit:ama:kyc_001",
      "address": { "line1": "12 Ring Road", "line2": null, "city": "Accra", "region": "Greater Accra", "country": "Ghana", "postal_code": null },
      "phone": "+233200000000",
      "email": "ama@example.com"
    },
    "tenant": {
      "full_name": "Kojo Boateng",
      "kyc_id": "didit:kojo:kyc_002",
      "address": { "line1": "East Legon", "line2": null, "city": "Accra", "region": "Greater Accra", "country": "Ghana", "postal_code": null },
      "phone": "+233240000000",
      "email": "kojo@example.com"
    },
    "property": {
      "address": { "line1": "East Legon, Accra", "line2": null, "city": "Accra", "region": "Greater Accra", "country": "Ghana", "postal_code": null },
      "type": "APARTMENT",
      "description": "2-bedroom apartment in East Legon.",
      "fixtures_and_fittings": ["Wardrobes", "Air conditioners"]
    },
    "lease_term": { "start_date": "2026-02-01", "duration_months": 12 },
    "rent": { "monthly_amount": 2500, "advance_months": 6, "payment_method": "MOBILE_MONEY", "payment_details": "MTN MoMo: 024xxxxxxx", "due_day_of_month": 1 },
    "deposit": { "amount": 2000, "refund_terms": "Refundable within 14 days after inspection, less lawful deductions." },
    "termination": { "notice_period_months": 1, "grounds": ["Non-payment", "Breach"], "handover_requirements": "Vacate premises, return keys, settle utilities." }
  }
}
```

### Response (shape)

- `status`: OK or ERROR (explicit)
- `error_code` / `error_message`: present only on errors
- `contract_draft`: strict JSON schema object
- `contract_hash`: immutable hash of the contract JSON
- `signer_payloads`: identity-bound signer objects
- `schema_validation_errors` / `clause_validation_errors`: machine-readable evidence

This is returned by `backend.ai_layer.graph.runner.run_contract_graph()`.

