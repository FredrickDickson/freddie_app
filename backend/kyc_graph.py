import os
from typing import TypedDict, Optional, List
from langgraph.graph import StateGraph, END
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv

load_dotenv()

class KYCState(TypedDict):
    user_id: str
    provider_status: str
    risk_score: Optional[float]
    verification_status: str # UNVERIFIED, PENDING, VERIFIED, FAILED, REVIEW_REQUIRED
    raw_response: dict
    compliance_reason: Optional[str]
    errors: List[str]

# Define the LLM for compliance guard
api_key = os.getenv("GEMINI_API_KEY")
if api_key:
    llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash", google_api_key=api_key)
else:
    llm = None

# --- Nodes ---

def parse_webhook(state: KYCState):
    """Parse the KYC provider webhook data."""
    print("--- PARSING WEBHOOK ---")
    raw = state["raw_response"]
    # Assuming Didit format based on docs
    # status.updated event
    event_type = raw.get("event")
    data = raw.get("data", {})
    
    provider_status = data.get("status", "unknown").lower()
    risk_score = data.get("risk_score")
    
    return {
        "provider_status": provider_status,
        "risk_score": risk_score
    }

def compliance_guard(state: KYCState):
    """Ensure the decision matches allowed rules and prevent AI from being 'creative'."""
    print("--- COMPLIANCE GUARD ---")
    provider_status = state["provider_status"]
    risk_score = state["risk_score"]
    
    verification_status = "FAILED"
    reason = "Identity verification failed."
    
    if provider_status == "approved":
        if risk_score is not None and risk_score > 0.8: # Example threshold
            verification_status = "REVIEW_REQUIRED"
            reason = "Approved by provider but high risk score requires manual review."
        else:
            verification_status = "VERIFIED"
            reason = "Identity successfully verified."
    elif provider_status in ["pending", "in_progress", "in_review"]:
        verification_status = "PENDING"
        reason = "Verification is still being processed by the provider."
    elif provider_status == "declined":
        verification_status = "FAILED"
        reason = "Identity verification declined by provider."
    
    return {
        "verification_status": verification_status,
        "compliance_reason": reason
    }

def update_database(state: KYCState):
    """Update the user's verification status in Supabase."""
    print("--- UPDATING DATABASE ---")
    # In a real implementation, this would call Supabase
    # For now, we'll just return the state
    return state

# --- Graph Construction ---

workflow = StateGraph(KYCState)

workflow.add_node("parse_webhook", parse_webhook)
workflow.add_node("compliance_guard", compliance_guard)
workflow.add_node("update_database", update_database)

workflow.set_entry_point("parse_webhook")

workflow.add_edge("parse_webhook", "compliance_guard")
workflow.add_edge("compliance_guard", "update_database")
workflow.add_edge("update_database", END)

app = workflow.compile()

def run_kyc_workflow(user_id: str, raw_response: dict):
    initial_state = {
        "user_id": user_id,
        "provider_status": "unknown",
        "risk_score": None,
        "verification_status": "UNVERIFIED",
        "raw_response": raw_response,
        "compliance_reason": None,
        "errors": []
    }
    return app.invoke(initial_state)
