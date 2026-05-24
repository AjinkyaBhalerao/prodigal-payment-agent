import json
import re
from typing import Dict, Any, Optional
from huggingface_hub import InferenceClient
from .config import HF_TOKEN, HF_MODEL

client = InferenceClient(
    api_key=HF_TOKEN,
    model=HF_MODEL
)

def extract_structured_data(user_input: str, context: str = "") -> Dict[str, Any]:
    """
    Use LLM to extract structured data from natural language user input.
    Handles: account_id, full_name, dob, aadhaar_last4, pincode, amount, card_details
    """
    print(f"Current context at this stage: {context}\n")  # Debug log

    prompt = f"""You are an expert at extracting structured data from messy, conversational user input.
Extract any relevant payment/identity information from the user's message. 
They might only respond with value of the question asked, make sure to use the context to fill in any gaps. 

Context so far: {context if context else "No prior context"}

User message: "{user_input}"

Return a JSON object with these fields (use null if not mentioned):
{{
    "account_id": "ACC1001 or similar format",
    "full_name": "Full name as stated",
    "dob": "YYYY-MM-DD format only",
    "aadhaar_last4": "last 4 digits",
    "pincode": "postal code",
    "payment_amount": "amount as number or null",
    "card_number": "16-19 digit card number without spaces",
    "card_expiry_month": "1-12",
    "card_expiry_year": "4-digit year",
    "card_cvv": "3-4 digit CVV",
    "cardholder_name": "name on card",
    "intent": "account_lookup|verification|payment|balance|greeting|clarification"
}}

Be strict: only extract data that is explicitly mentioned. Return null for anything ambiguous or unstated.
Match account_id patterns like ACC (capitalize if not in the request) followed by 4 digits. 
For dates, convert all formats to YYYY-MM-DD.
For card numbers, remove all spaces and validate format.
Return ONLY valid JSON, no markdown, no explanation."""

    try:
        response = client.chat_completion(
            messages=[{"role": "user", "content": prompt}],
            max_tokens=500,
            temperature=0.3
        )
        result = json.loads(response.choices[0].message.content)
        return result
    except (json.JSONDecodeError, AttributeError):
        return {
            "account_id": None,
            "full_name": None,
            "dob": None,
            "aadhaar_last4": None,
            "pincode": None,
            "payment_amount": None,
            "card_number": None,
            "card_expiry_month": None,
            "card_expiry_year": None,
            "card_cvv": None,
            "cardholder_name": None,
            "intent": "clarification"
        }


def generate_response(state: Dict[str, Any], user_input: str, system_message: str) -> str:
    """
    Use LLM to generate a natural, contextual response to the user.
    """
    prompt = f"""You are a helpful payment collection agent for a financial services company.

Agent State:
- Account verified: {state.get('verified', False)}
- Account ID: {state.get('account_id', 'Not provided')}
- User's name: {state.get('user_name', 'Not provided')}
- Balance: {state.get('balance', 'Not available')}
- Payment collected: {state.get('payment_collected', False)}

System instruction: {system_message}

User's last message: "{user_input}"

Respond naturally and conversationally. Keep responses brief (1-2 sentences). Be professional but friendly.
Do not repeat information already provided. Ask for the next required piece of information."""

    response = client.chat_completion(
        messages=[{"role": "user", "content": prompt}],
        max_tokens=200,
        temperature=0.3
    )
    
    return response.choices[0].message.content