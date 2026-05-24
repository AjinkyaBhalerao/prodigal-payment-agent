from typing import Dict, Any, Optional, List
from enum import Enum
from .nlu import extract_structured_data, generate_response
from .api_client import PaymentAPIClient
from .verifier import IdentityVerifier
from .config import MAX_VERIFICATION_RETRIES

class ConversationStep(Enum):
    GREETING = "greeting"
    ACCOUNT_LOOKUP = "account_lookup"
    VERIFICATION = "verification"
    PAYMENT_COLLECTION = "payment_collection"
    PROCESSING = "processing"
    COMPLETION = "completion"

class Agent:
    def __init__(self):
        self.api_client = PaymentAPIClient()
        self.verifier = IdentityVerifier()
        
        # Conversation state
        self.step = ConversationStep.GREETING
        self.conversation_history: List[Dict[str, str]] = []
        self.last_question_asked: Optional[str] = None  # Track last question for context
        
        # Collected data
        self.account_id: Optional[str] = None
        self.account_data: Optional[Dict[str, Any]] = None
        self.user_name: Optional[str] = None
        self.user_dob: Optional[str] = None
        self.user_aadhaar: Optional[str] = None
        self.user_pincode: Optional[str] = None
        self.verified = False
        self.payment_amount: Optional[float] = None
        self.card_details: Dict[str, Any] = {}
        self.transaction_id: Optional[str] = None
        self.error_message: Optional[str] = None
        self.payment_failed = False  # Track if payment failed for retry
        
        # Retry tracking
        self.verification_attempts = 0
    
    def next(self, user_input: str) -> dict:
        """
        Process one turn of the conversation.
        Maintains state across calls.
        """
        self.conversation_history.append({"user": user_input})
        
        # Extract structured data from user input
        extracted = extract_structured_data(user_input, self._build_context())
        
        # Update state based on extracted data
        self._update_state(extracted)
        
        # Determine next action
        if self.step == ConversationStep.GREETING:
            response = self._handle_greeting(extracted)
        elif self.step == ConversationStep.ACCOUNT_LOOKUP:
            response = self._handle_account_lookup(extracted)
        elif self.step == ConversationStep.VERIFICATION:
            response = self._handle_verification(extracted)
        elif self.step == ConversationStep.PAYMENT_COLLECTION:
            response = self._handle_payment_collection(extracted)
        elif self.step == ConversationStep.PROCESSING:
            response = self._handle_payment_processing(extracted)
        elif self.step == ConversationStep.COMPLETION:
            response = self._handle_completion()
        else:
            response = "An error occurred. Please try again."
        
        self.conversation_history.append({"agent": response})
        return {"message": response}
    
    def _handle_greeting(self, extracted: Dict[str, Any]) -> str:
        """Initial greeting and account ID collection"""
        if self.account_id:
            self.step = ConversationStep.ACCOUNT_LOOKUP
            return self._handle_account_lookup(extracted)
        
        self.last_question_asked = "account_id"
        return "Hello! Welcome to our payment collection service. Please provide your account ID to get started."
    
    def _handle_account_lookup(self, extracted: Dict[str, Any]) -> str:
        """Look up account and move to verification"""
        if not self.account_id:
            self.last_question_asked = "account_id"
            return "I need your account ID to proceed. Could you please provide it?"
        
        # Fetch account data
        account_data = self.api_client.lookup_account(self.account_id)
        print("\nAccount lookup result:", account_data)  # Debug log
        
        if not account_data or "error" in account_data:
            self.error_message = "Account not found. Please check your account ID."
            return self.error_message
        
        self.account_data = account_data
        self.step = ConversationStep.VERIFICATION
        self.last_question_asked = "full_name"
        
        return f"Thank you! I've retrieved your account. Now, could you please confirm your full name for verification?"
    
    def _handle_verification(self, extracted: Dict[str, Any]) -> str:
        """Verify user identity"""
        if not self.user_name:
            self.last_question_asked = "full_name"
            return "Could you provide your full name?"
        
        user_data = {
            "full_name": self.user_name,
            "dob": self.user_dob,
            "aadhaar_last4": self.user_aadhaar,
            "pincode": self.user_pincode,
        }
        
        verified, message = self.verifier.verify(user_data, self.account_data)
        
        if verified:
            self.verified = True
            self.step = ConversationStep.PAYMENT_COLLECTION
            balance = self.account_data.get("balance", 0)
            self.last_question_asked = "payment_amount"
            return f"✓ Identity verified! Your outstanding balance is ₹{balance:.2f}. How much would you like to pay?"
        else:
            self.verification_attempts += 1
            if self.verification_attempts >= MAX_VERIFICATION_RETRIES:
                self.step = ConversationStep.COMPLETION
                return f"Verification failed after {MAX_VERIFICATION_RETRIES} attempts. Please contact support."
            
            self.last_question_asked = "verification_secondary"
            return f"Verification incomplete: {message} Please provide the missing information."
    
    def _handle_payment_collection(self, extracted: Dict[str, Any]) -> str:
        """Collect payment details"""
        # Check if we have all required fields
        if not self.payment_amount:
            self.last_question_asked = "payment_amount"
            return "What amount would you like to pay?"
        
        if not self.card_details.get("card_number"):
            self.last_question_asked = "card_number"
            return "Please provide your card number."
        
        if not self.card_details.get("card_expiry_month"):
            self.last_question_asked = "card_expiry"
            return "What is your card's expiry date (month and year)?"
        
        if not self.card_details.get("card_cvv"):
            self.last_question_asked = "card_cvv"
            return "What is the CVV on the back of your card?"
        
        if not self.card_details.get("cardholder_name"):
            self.last_question_asked = "cardholder_name"
            return "What is the name on your card?"
        
        # All required fields collected
        self.step = ConversationStep.PROCESSING
        self.last_question_asked = "confirming_payment"
        return self._handle_payment_processing(extracted)
    
    def _handle_payment_processing(self, extracted: Dict[str, Any]) -> str:
        """Process payment via API"""
        response = self.api_client.process_payment(
            self.account_id,
            self.payment_amount,
            {
                "cardholder_name": self.card_details.get("cardholder_name"),
                "card_number": self.card_details.get("card_number"),
                "cvv": self.card_details.get("card_cvv"),
                "expiry_month": self.card_details.get("card_expiry_month"),
                "expiry_year": self.card_details.get("card_expiry_year")
            }
        )
        
        if response.get("success"):
            self.transaction_id = response.get("transaction_id")
            self.step = ConversationStep.COMPLETION
            self.last_question_asked = None
            return f"✓ Payment successful! Transaction ID: {self.transaction_id}. Thank you!"
        else:
            error_code = response.get("error_code", "unknown")
            
            # Map error codes to specific fields and re-ask for them
            error_field_mapping = {
                "insufficient_balance": {
                    "field": "payment_amount",
                    "message": "The amount exceeds your outstanding balance.",
                    "prompt": "How much would you like to pay? (Please enter an amount less than or equal to your balance)"
                },
                "invalid_amount": {
                    "field": "payment_amount",
                    "message": "The amount format is invalid.",
                    "prompt": "How much would you like to pay? (Please enter a valid amount with up to 2 decimal places)"
                },
                "invalid_card": {
                    "field": "card_number",
                    "message": "The card number is invalid.",
                    "prompt": "Please provide a valid 16-19 digit card number."
                },
                "invalid_cvv": {
                    "field": "card_cvv",
                    "message": "The CVV is invalid (should be 3-4 digits).",
                    "prompt": "What is the correct CVV on the back of your card? (3 digits for most cards, 4 for Amex)"
                },
                "invalid_expiry": {
                    "field": "card_expiry",
                    "message": "The card has expired or the expiry date is invalid.",
                    "prompt": "What is the correct expiry date for your card? (format: MM/YYYY or month and year)"
                }
            }
            
            # Get error-specific handling
            error_info = error_field_mapping.get(error_code)
            
            # Stay in payment_collection step to allow retry
            self.step = ConversationStep.PAYMENT_COLLECTION
            self.payment_failed = True
            
            if error_info:
                # Clear the problematic field
                field = error_info["field"]
                if field == "payment_amount":
                    self.payment_amount = None
                elif field == "card_number":
                    self.card_details.pop("card_number", None)
                elif field == "card_cvv":
                    self.card_details.pop("card_cvv", None)
                elif field == "card_expiry":
                    self.card_details.pop("card_expiry_month", None)
                    self.card_details.pop("card_expiry_year", None)
                
                self.last_question_asked = field
                return f"✗ {error_info['message']}\n\n{error_info['prompt']}"
            else:
                # Generic error fallback
                self.last_question_asked = None
                return f"✗ Payment failed: {response.get('error', 'Unknown error occurred.')}\n\nPlease update your details and try again."
    
    def _handle_completion(self) -> str:
        """Final recap or transition back for retry"""
        if self.transaction_id:
            return "Thank you for your payment! Have a great day."
        else:
            # If we're here without a transaction_id but payment_failed is true,
            # transition back to payment collection for retry
            if self.payment_failed:
                self.step = ConversationStep.PAYMENT_COLLECTION
                self.payment_failed = False
                self.last_question_asked = None
                return "Let's try again. Please provide your payment details. Starting with the amount you'd like to pay."
            return "Transaction could not be completed. Please contact support."
    
    def _update_state(self, extracted: Dict[str, Any]) -> None:
        """Update agent state based on extracted data"""
        if extracted.get("account_id"):
            self.account_id = extracted["account_id"]
        
        if extracted.get("full_name"):
            self.user_name = extracted["full_name"]
        
        if extracted.get("dob"):
            self.user_dob = extracted["dob"]
        
        if extracted.get("aadhaar_last4"):
            self.user_aadhaar = extracted["aadhaar_last4"]
        
        if extracted.get("pincode"):
            self.user_pincode = extracted["pincode"]
        
        if extracted.get("payment_amount"):
            self.payment_amount = float(extracted["payment_amount"])
        
        if extracted.get("card_number"):
            self.card_details["card_number"] = extracted["card_number"]
        
        if extracted.get("card_expiry_month"):
            self.card_details["card_expiry_month"] = int(extracted["card_expiry_month"])
        
        if extracted.get("card_expiry_year"):
            self.card_details["card_expiry_year"] = int(extracted["card_expiry_year"])
        
        if extracted.get("card_cvv"):
            self.card_details["card_cvv"] = extracted["card_cvv"]
        
        if extracted.get("cardholder_name"):
            self.card_details["cardholder_name"] = extracted["cardholder_name"]
    
    def _build_context(self) -> str:
        """Build context string for LLM"""
        context_parts = []
        if self.account_id:
            context_parts.append(f"Account ID: {self.account_id}")
        if self.verified:
            context_parts.append(f"User verified: {self.user_name}")
        if self.account_data:
            context_parts.append(f"Outstanding balance: ₹{self.account_data.get('balance', 0):.2f}")
        if self.step:
            context_parts.append(f"Current step: {self.step.value}")
        if self.last_question_asked:
            context_parts.append(f"Last question asked: {self.last_question_asked}")
        if self.payment_failed:
            context_parts.append("Payment attempt failed - user is retrying")
        
        return " | ".join(context_parts) if context_parts else ""