from typing import Dict, Any, Optional, Tuple
from datetime import datetime

class IdentityVerifier:
    """Strict identity verification: name + one secondary factor"""
    
    @staticmethod
    def verify(user_data: Dict[str, Any], account_data: Dict[str, Any]) -> Tuple[bool, str]:
        """
        Verify user against account data.
        Rules: Full name must match exactly. At least one of: DOB, Aadhaar last 4, or Pincode must match.
        """
        # Name verification (strict, case-sensitive)
        user_name = user_data.get("full_name", "").strip()
        account_name = account_data.get("full_name", "").strip()
        
        if not user_name or not account_name:
            return False, "Name information missing"
        
        if user_name != account_name:
            return False, f"Name does not match. Expected: {account_name}"
        
        # Secondary factor verification
        secondary_match = False
        
        # DOB check
        if user_data.get("dob") and account_data.get("dob"):
            if IdentityVerifier._parse_dob(user_data["dob"]) == account_data.get("dob"):
                secondary_match = True
        
        # Aadhaar last 4 check
        if user_data.get("aadhaar_last4") and account_data.get("aadhaar_last4"):
            if str(user_data["aadhaar_last4"]).strip() == str(account_data.get("aadhaar_last4")).strip():
                secondary_match = True
        
        # Pincode check
        if user_data.get("pincode") and account_data.get("pincode"):
            if str(user_data["pincode"]).strip() == str(account_data.get("pincode")).strip():
                secondary_match = True
        
        if not secondary_match:
            return False, "Please provide date of birth, Aadhaar last 4, or pincode."
        
        return True, "Identity verified successfully"
    
    @staticmethod
    def _parse_dob(dob_input: str) -> Optional[str]:
        """Normalize DOB to YYYY-MM-DD format"""
        if not dob_input:
            return None
        
        # Already in correct format
        if len(dob_input) == 10 and dob_input[4] == '-':
            return dob_input
        
        # Try parsing various formats
        formats = ["%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y", "%Y/%m/%d"]
        for fmt in formats:
            try:
                parsed = datetime.strptime(dob_input, fmt)
                return parsed.strftime("%Y-%m-%d")
            except ValueError:
                continue
        
        return None