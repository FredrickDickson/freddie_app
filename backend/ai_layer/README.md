# Freddie AI Layer (Python)

This package implements the **deterministic AI orchestration layer** for contract generation and related controls.

## Design goals

- Deterministic workflows (LangGraph state machine), **no free-form AI orchestration**
- All AI usage **mediated via Google ADK actions** (no direct model calls in graph nodes)
- Strict JSON Schema validation for every generated contract
- Hardcoded clause library (v1) with mandatory/optional/forbidden constraints
- KYC-bound access control (Didit referenced via `services/kyc_service.py`)
- Signature preparation only (hash + signer payloads), **no signing**
- Append-only audit logging with hash-chaining for tamper-evidence

## Entry points

- `backend.ai_layer.graph.runner.run_contract_graph()` – invoke the LangGraph workflow with a request payload

