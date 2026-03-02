from backend.graph import run_contract_workflow
import json

def test_workflow():
    print("Testing compliant workflow...")
    form_data = {
        "propertyAddress": "123 Accra St",
        "landlordName": "Kofi Mensah",
        "tenantName": "Ama Serwaa",
        "monthlyRent": "2000",
        "advancePeriod": "6",
        "leaseDuration": "12"
    }
    result = run_contract_workflow(form_data)
    print(f"Result: {json.dumps(result, indent=2)}")
    assert result["is_compliant"] == True
    assert result["draft"] is not None

    print("\nTesting non-compliant workflow (advance > 6)...")
    form_data["advancePeriod"] = "12"
    result = run_contract_workflow(form_data)
    print(f"Result: {json.dumps(result, indent=2)}")
    assert result["is_compliant"] == False
    assert result["requires_human_review"] == True
    assert result["draft"] is not None

if __name__ == "__main__":
    test_workflow()
