import requests
from typing import Dict, Any, Optional
from .config import PAYMENT_API_BASE

class PaymentAPIClient:
    def __init__(self):
        self.base_url = PAYMENT_API_BASE
    
    def lookup_account(self, account_id: str) -> Optional[Dict[str, Any]]:
        """Fetch account details for verification"""
        try:
            print(f"Looking up account ID: {account_id}")  # Debug log
            lookup_url = f"{self.base_url}/api/lookup-account"
            print(f"Lookup URL: {lookup_url}")  # Debug log
            response = requests.post(
                lookup_url,
                json={"account_id": account_id},
                timeout=10
            )
            if response.status_code == 200:
                return response.json()
            elif response.status_code == 404:
                return None
            else:
                return {"error": f"API error: {response.status_code}"}
        except Exception as e:
            return {"error": str(e)}
    
    def process_payment(self, account_id: str, amount: float, card_details: Dict[str, Any]) -> Dict[str, Any]:
        """Process payment via API"""
        try:
            payload = {
                "account_id": account_id,
                "amount": amount,
                "payment_method": {
                    "type": "card",
                    "card": {
                        "cardholder_name": card_details.get("cardholder_name"),
                        "card_number": card_details.get("card_number"),
                        "cvv": card_details.get("cvv"),
                        "expiry_month": int(card_details.get("expiry_month")),
                        "expiry_year": int(card_details.get("expiry_year"))
                    }
                }
            }
            print(f"Processing payment for account: {account_id}")  # Debug log
            print(f"Payment payload: {payload}")  # Debug log
            response = requests.post(
                f"{self.base_url}/api/process-payment",
                json=payload,
                timeout=10
            )
            return response.json()
        except Exception as e:
            return {"success": False, "error": str(e)}