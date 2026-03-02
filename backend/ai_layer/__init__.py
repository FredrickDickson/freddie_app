"""Freddie AI Layer package.

This is intentionally separated from app/UI concerns:
- `graph/` contains the LangGraph state machine wiring + nodes.
- `schemas/` contains strict JSON Schema files.
- `clause_library/` is hardcoded, versioned policy data (not AI-generated).
- `adk/` is the only place allowed to talk to LLM providers (Gemini/Claude) via ADK actions.
"""

