import os
from typing import TypedDict, List, Optional
from langgraph.graph import StateGraph, END
from langchain_google_genai import ChatGoogleGenerativeAI
from pydantic import BaseModel, Field
from dotenv import load_dotenv

load_dotenv()

# Define the state schema
class ContractState(TypedDict):
    formData: dict
    template_id: str
    draft: Optional[str]
    is_compliant: bool
    compliance_reason: Optional[str]
    requires_human_review: bool
    errors: List[str]

# Define the LLM
api_key = os.getenv("GEMINI_API_KEY")
if api_key:
    llm = ChatGoogleGenerativeAI(model="gemini-1.5-pro", google_api_key=api_key)
else:
    llm = None
    print("WARNING: GEMINI_API_KEY not found. LLM will be mocked.")

# --- Nodes ---

def load_context(state: ContractState):
    """Initial node to ensure context is loaded."""
    print("--- LOADING CONTEXT ---")
    return state

def select_template(state: ContractState):
    """Select the appropriate legal template."""
    print("--- SELECTING TEMPLATE ---")
    # In a real app, this would fetch from a DB
    return {"template_id": state.get("template_id", "residential_ghana_v1")}

def compliance_check(state: ContractState):
    """Check if the contract terms comply with local laws (e.g., Ghana Rent Act)."""
    print("--- CHECKING COMPLIANCE ---")
    form_data = state["formData"]
    advance_period = int(form_data.get("advancePeriod", 0))
    monthly_rent = float(form_data.get("monthlyRent", 0))
    
    is_compliant = True
    reason = "Compliant with Ghana Rent Act (Act 220)."
    requires_review = False
    
    # Ghana Rent Act 1963 (Act 220) - Section 25
    # Advance rent should not exceed 6 months
    if advance_period > 6:
        is_compliant = False
        reason = f"Advance rent of {advance_period} months exceeds the 6-month legal limit (Act 220). Manual review required."
        requires_review = True
    
    # Additional sanity checks
    if monthly_rent <= 0:
        is_compliant = False
        reason = "Monthly rent must be a positive value."
        requires_review = True
        
    return {
        "is_compliant": is_compliant,
        "compliance_reason": reason,
        "requires_human_review": requires_review
    }

def generate_draft(state: ContractState):
    """Generate the contract draft using the LLM."""
    print("--- GENERATING DRAFT ---")
    if not state["is_compliant"] and not state["requires_human_review"]:
        return {"errors": ["Cannot generate non-compliant contract without review."]}
    
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("--- MOCKING LLM RESPONSE ---")
        return {"draft": "MOCK CONTRACT DRAFT: This is a sample residential lease agreement for Ghana. It includes clauses for parties, property, term, rent, and termination as requested."}

    prompt = f"""
    You are an expert legal drafting assistant specializing in Ghanaian property law, specifically the Rent Act, 1963 (Act 220).
    Generate a formal, legally binding residential lease agreement based on the following details:
    {state['formData']}
    
    The agreement MUST include:
    1. PARTIES: Full names and addresses of Landlord and Tenant.
    2. PROPERTY: Detailed description and address of the premises.
    3. TERM: Start date and duration of the lease.
    4. RENT: Monthly amount, total advance payment, and payment method.
    5. SECURITY DEPOSIT: Amount and conditions for refund.
    6. OBLIGATIONS: Landlord's and Tenant's responsibilities (repairs, utilities, taxes).
    7. TERMINATION: Notice period and conditions for ending the lease.
    8. DISPUTE RESOLUTION: Reference to the Rent Control Department of Ghana.
    
    Use professional legal language (e.g., 'The Lessor', 'The Lessee'). 
    Ensure all terms provided in the form data are accurately reflected.
    Return the contract in a clean Markdown format.
    """
    
    response = llm.invoke(prompt)
    return {"draft": response.content}

def validate_schema(state: ContractState):
    """Validate that the draft is substantial and contains key sections."""
    print("--- VALIDATING SCHEMA ---")
    draft = state.get("draft")
    if not draft or len(draft) < 500:
        return {"errors": ["Draft generation failed or is too short."]}
    
    # Basic check for key legal terms
    key_terms = ["Landlord", "Tenant", "Property", "Rent", "Termination"]
    missing_terms = [term for term in key_terms if term.lower() not in draft.lower()]
    
    if missing_terms:
        return {"errors": [f"Draft is missing key legal sections: {', '.join(missing_terms)}"]}
        
    return state

# --- Graph Construction ---

workflow = StateGraph(ContractState)

# Add nodes
workflow.add_node("load_context", load_context)
workflow.add_node("select_template", select_template)
workflow.add_node("compliance_check", compliance_check)
workflow.add_node("generate_draft", generate_draft)
workflow.add_node("validate_schema", validate_schema)

# Set entry point
workflow.set_entry_point("load_context")

# Add edges
workflow.add_edge("load_context", "select_template")
workflow.add_edge("select_template", "compliance_check")
workflow.add_edge("compliance_check", "generate_draft")
workflow.add_edge("generate_draft", "validate_schema")
workflow.add_edge("validate_schema", END)

# Compile the graph
app = workflow.compile()

def run_contract_workflow(form_data: dict, template_id: str = "residential_ghana_v1"):
    initial_state = {
        "formData": form_data,
        "template_id": template_id,
        "draft": None,
        "is_compliant": False,
        "compliance_reason": None,
        "requires_human_review": False,
        "errors": []
    }
    return app.invoke(initial_state)
