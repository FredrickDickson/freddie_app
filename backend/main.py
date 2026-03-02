from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from backend.graph import run_contract_workflow
from backend.kyc_graph import run_kyc_workflow
import os
from dotenv import load_dotenv
import httpx
from supabase import create_client, Client

load_dotenv()

app = FastAPI(title="Freddie AI Backend")

# Supabase setup
supabase_url = os.getenv("SUPABASE_URL")
supabase_key = os.getenv("SUPABASE_SERVICE_ROLE_KEY") # Use service role for backend updates
supabase: Client = create_client(supabase_url, supabase_key) if supabase_url and supabase_key else None

class ContractRequest(BaseModel):
    formData: dict
    template_id: Optional[str] = "residential_ghana_v1"

class KYCSessionRequest(BaseModel):
    user_id: str
    callback_url: Optional[str] = None

@app.get("/")
async def root():
    return {"message": "Freddie AI Backend is running"}

@app.get("/gen-ui/steps/{template_id}")
async def get_gen_ui_steps(template_id: str):
    # This would ideally be dynamic based on the template
    if template_id == "residential_ghana_v1" or template_id == "lease":
        return [
            {
                "step": 1,
                "question": "Let's start with the property and parties.",
                "fields": [
                    {"key": "propertyAddress", "type": "text", "label": "Property Address"},
                    {"key": "landlordName", "type": "text", "label": "Landlord Name"},
                    {"key": "tenantName", "type": "text", "label": "Tenant Name"}
                ]
            },
            {
                "step": 2,
                "question": "Now, the financial terms.",
                "fields": [
                    {"key": "monthlyRent", "type": "number", "label": "Monthly Rent (GHS)"},
                    {"key": "advancePeriod", "type": "number", "label": "Advance Rent (Months)"},
                    {"key": "securityDeposit", "type": "number", "label": "Security Deposit (GHS)"}
                ]
            },
            {
                "step": 3,
                "question": "Finally, the lease duration and notice period.",
                "fields": [
                    {"key": "leaseDuration", "type": "number", "label": "Lease Duration (Months)"},
                    {"key": "startDate", "type": "text", "label": "Start Date (YYYY-MM-DD)"},
                    {"key": "noticePeriod", "type": "number", "label": "Notice Period (Months)"}
                ]
            }
        ]
    else:
        raise HTTPException(status_code=404, detail="Template not found")

@app.post("/kyc/session")
async def create_kyc_session(request: KYCSessionRequest):
    """Create a KYC session with Didit."""
    didit_api_key = os.getenv("DIDIT_API_KEY")
    workflow_id = os.getenv("DIDIT_WORKFLOW_ID")
    
    if not didit_api_key or not workflow_id:
        # Mocking for development if keys are missing
        return {
            "status": "mock",
            "session_id": "mock_session_123",
            "url": f"https://verification.didit.me/v2/session/mock_session_123?vendor_data={request.user_id}"
        }

    async with httpx.AsyncClient() as client:
        response = await client.post(
            "https://verification.didit.me/v2/session/",
            headers={
                "x-api-key": didit_api_key,
                "accept": "application/json",
                "content-type": "application/json"
            },
            json={
                "workflow_id": workflow_id,
                "vendor_data": request.user_id,
                "callback": request.callback_url
            }
        )
        
        if response.status_code != 201 and response.status_code != 200:
            raise HTTPException(status_code=response.status_code, detail=response.text)
            
        return response.json()

@app.post("/kyc/webhook")
async def kyc_webhook(payload: dict):
    """Handle KYC webhooks from Didit."""
    # In a real app, verify the signature here
    
    user_id = payload.get("data", {}).get("vendor_data")
    if not user_id:
        raise HTTPException(status_code=400, detail="Missing vendor_data (user_id)")
        
    try:
        # Run the KYC LangGraph workflow
        result = run_kyc_workflow(user_id, payload)
        
        # Update Supabase
        if supabase:
            supabase.table("profiles").update({
                "kyc_status": result["verification_status"],
                "risk_score": result["risk_score"],
                "kyc_updated_at": "now()"
            }).eq("id", user_id).execute()
            
            # Log audit trail
            supabase.table("kyc_audit_logs").insert({
                "user_id": user_id,
                "provider": "didit",
                "status": result["verification_status"],
                "risk_score": result["risk_score"],
                "raw_response": payload
            }).execute()
            
        return {"status": "success", "verification_status": result["verification_status"]}
    except Exception as e:
        print(f"Error processing KYC webhook: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/contract/generate")
# ... (rest of the file)
async def generate_contract(request: ContractRequest):
    try:
        result = run_contract_workflow(request.formData, request.template_id)
        return {
            "status": "success",
            "draft": result.get("draft"),
            "is_compliant": result.get("is_compliant"),
            "compliance_reason": result.get("compliance_reason"),
            "requires_human_review": result.get("requires_human_review"),
            "errors": result.get("errors")
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
