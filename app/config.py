import os
from dotenv import load_dotenv

load_dotenv()

# Hugging Face Configuration
HF_TOKEN = os.getenv("HF_TOKEN")
HF_MODEL = os.getenv("MODEL", "mistralai/Mistral-7B-Instruct-v0.1")

# API Configuration
PAYMENT_API_BASE = os.getenv("PAYMENT_API_BASE", "https://se-payment-verification-api.service.external.usea2.aws.prodigaltech.com")

# Agent Configuration
MAX_VERIFICATION_RETRIES = 5
CONVERSATION_TIMEOUT = 300  # 5 minutes

# Verify required environment variables
if not HF_TOKEN:
    raise ValueError("HF_TOKEN environment variable not set")