# Payment Collection AI Agent

A production-ready conversational AI agent that handles end-to-end payment collection flows. The agent intelligently manages multi-turn conversations, performs strict identity verification, collects payment details, and processes payments via APIs—all while handling messy, natural language user input gracefully.

## Features

✅ **Multi-turn Conversational Flow** – Maintains full conversation state across interactions  
✅ **LLM-Powered NLU** – Extracts structured data from natural language using Hugging Face Inference API  
✅ **Strict Identity Verification** – Name + secondary factor (DOB, Aadhaar last 4, or Pincode)  
✅ **Intelligent Error Handling** – Maps API errors to specific fields and re-asks users  
✅ **Context-Aware Responses** – Tracks last question asked for better understanding  
✅ **Retry Logic** – Allows users to update details and retry on payment failure  
✅ **RESTful API** – FastAPI endpoint for easy integration  

## Architecture

```
backend/
├── app/
│   ├── main.py           # FastAPI entry point
│   ├── agent.py          # Core Agent class with conversation logic
│   ├── nlu.py            # LLM-powered extraction & response generation
│   ├── api_client.py     # Payment & account lookup API client
│   ├── verifier.py       # Identity verification logic
│   ├── config.py         # Configuration & env variables
│   └── __init__.py
├── tests/
│   └── test_nlu.py       # Unit tests
├── requirements.txt      # Python dependencies
├── .env                  # Environment variables
├── Dockerfile            # Container configuration
└── README.md            # This file
```

## Setup

### Prerequisites
- Python 3.9+
- Hugging Face API token
- pip / conda

### Installation

1. **Clone and navigate to backend:**
```bash
cd backend
```

2. **Create virtual environment:**
```bash
python -m venv venv
source venv/bin/activate  # macOS/Linux
# or
venv\Scripts\activate     # Windows
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

4. **Create `.env` file:**
```bash
cat > .env << 'EOF'
HF_TOKEN=your_hugging_face_api_token_here
MODEL=openai/gpt-oss-20b
PAYMENT_API_BASE=https://se-payment-verification-api.service.external.usea2.aws.prodigaltech.com
EOF
```

5. **Verify setup:**
```bash
python -c "from app.agent import Agent; print('✓ Agent imports successfully')"
```

## Running the Agent

### Option 1: Via FastAPI Server (Recommended)

```bash
uvicorn app.main:app --reload
```

Access the API at swagger UI docs


### Option 2: Using cURL

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message":"Hi, I want to pay my bill"}'
```

## Sample Conversations

### 1. Successful End-to-End Payment

```
You: Hi, I want to pay my bill
Agent: Hello! Welcome to our payment collection service. Please provide your account ID to get started.

You: My account ID is ACC1001
Agent: Thank you! I've retrieved your account. Now, could you please confirm your full name for verification?

You: My name is Nithin Jain
Agent: Could you verify your date of birth or Aadhaar last 4?

You: DOB is 1990-05-14
Agent: ✓ Identity verified! Your outstanding balance is ₹1,250.75. How much would you like to pay?

You: I want to pay 500
Agent: Please provide your card number.

You: 4532015112830366
Agent: What is your card's expiry date (month and year)?

You: December 2027
Agent: What is the CVV on the back of your card?

You: 123
Agent: What is the name on your card?

You: Nithin Jain
Agent: ✓ Payment successful! Transaction ID: txn_1762510325322_l1fl4oy. Thank you!
```

### 2. Verification Failure (User Exhausts Retries)

```
You: Hi
Agent: Hello! Welcome to our payment collection service. Please provide your account ID to get started.

You: ACC1001
Agent: Thank you! I've retrieved your account. Now, could you please confirm your full name for verification?

You: John Doe
Agent: Verification incomplete: Name does not match. Expected: Nithin Jain. Please provide the missing information.

You: Actually, my name is Smith Jones
Agent: Verification incomplete: Name does not match. Expected: Nithin Jain. Please provide the missing information.

You: Let me try again - Aadhaar ends with 5555
Agent: Verification incomplete: Name does not match. Expected: Nithin Jain. Please provide the missing information.

You: One more try - the name is Random Person
Agent: Verification incomplete: Name does not match. Expected: Nithin Jain. Please provide the missing information.

You: I keep getting it wrong
Agent: Verification failed after 5 attempts. Please contact support.
```

### 3. Payment Failure with Card Error and Retry

```
You: Hi
Agent: Hello! Welcome to our payment collection service. Please provide your account ID to get started.

You: ACC1001
Agent: Thank you! I've retrieved your account. Now, could you please confirm your full name for verification?

You: Nithin Jain
Agent: Could you verify your date of birth or Aadhaar last 4?

You: 1990-05-14
Agent: ✓ Identity verified! Your outstanding balance is ₹1,250.75. How much would you like to pay?

You: 1000
Agent: Please provide your card number.

You: 4532015112830366
Agent: What is your card's expiry date (month and year)?

You: 12/2020
Agent: What is the CVV on the back of your card?

You: 123
Agent: What is the name on your card?

You: Nithin Jain
Agent: ✗ The card has expired or the expiry date is invalid.

What is the correct expiry date for your card? (format: MM/YYYY or month and year)

You: 12/2027
Agent: ✓ Payment successful! Transaction ID: txn_1762510325323_m2gl5pz. Thank you!
```

### 4. Insufficient Balance Error and Amount Retry

```
You: ACC1003
Agent: Thank you! I've retrieved your account. Now, could you please confirm your full name for verification?

You: Priya Agarwal
Agent: Could you verify your date of birth or Aadhaar last 4?

You: 1992-08-10
Agent: ✓ Identity verified! Your outstanding balance is ₹0.00. How much would you like to pay?

You: I want to pay 1000
Agent: Please provide your card number.

You: 4532015112830366
Agent: What is your card's expiry date (month and year)?

You: 12/2027
Agent: What is the CVV on the back of your card?

You: 123
Agent: What is the name on your card?

You: Priya Agarwal
Agent: ✗ The amount exceeds your outstanding balance.

How much would you like to pay? (Please enter an amount less than or equal to your balance)

You: Actually, I have no balance to pay
Agent: Payment failed: insufficient_balance. Please update your details and try again.
```

### 5. Edge Case: Leap Year Date Validation (ACC1004)

```
You: Hi
Agent: Hello! Welcome to our payment collection service. Please provide your account ID to get started.

You: ACC1004
Agent: Thank you! I've retrieved your account. Now, could you please confirm your full name for verification?

You: Rahul Mehta
Agent: Could you verify your date of birth or Aadhaar last 4?

You: I was born on 29th February 1988
Agent: ✓ Identity verified! Your outstanding balance is ₹3,200.50. How much would you like to pay?

You: 2000
Agent: Please provide your card number.

You: 4532015112830366
Agent: What is your card's expiry date (month and year)?

You: 12/2027
Agent: What is the CVV on the back of your card?

You: 123
Agent: What is the name on your card?

You: Rahul Mehta
Agent: ✓ Payment successful! Transaction ID: txn_1762510325324_n3gl6qa. Thank you!
```

## API Endpoints

### POST /chat
Process a user message through the agent.

## Error Handling

The agent gracefully handles:
- **Invalid account IDs** – Prompts user to verify
- **Verification failures** – Strict matching with retry limit
- **API errors** – Maps to specific fields and re-asks
- **Malformed input** – Parses various date/amount formats
- **Network errors** – Returns meaningful error messages

## Limitations & Future Improvements

See [DESIGN.md](DESIGN.md) for architecture decisions, tradeoffs, and future roadmap.

## Support

For issues or questions:
1. Check `.env` configuration
2. Review logs for error messages
3. Ensure Hugging Face API token is valid
4. Verify payment API endpoint is accessible

## License

MIT