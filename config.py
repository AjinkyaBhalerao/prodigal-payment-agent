import os
from dotenv import load_dotenv

load_dotenv()

# OpenRouter Configuration
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENROUTER_BASE_URL = os.getenv("OPENROUTER_URL", "https://openrouter.ai/api/v1")
OPENROUTER_MODEL = os.getenv("MODEL", "openai/gpt-3.5-turbo")

# API Configuration
PAYMENT_API_BASE = os.getenv("BASE_URL", "https://se-payment-verification-api.service.external.usea2.aws.prodigaltech.com")

# Agent Configuration
MAX_VERIFICATION_RETRIES = 3
CONVERSATION_TIMEOUT = 900  # 15 minutes

# Verify required environment variables
if not OPENROUTER_API_KEY:
    raise ValueError("OPENROUTER_API_KEY environment variable not set")