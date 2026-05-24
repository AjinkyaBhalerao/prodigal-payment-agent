from pydantic import BaseModel
from typing import Dict, Any
from .nlu import classify_message

# ----- Request / Response Models -----
class MessageRequest(BaseModel):
    message: str

class MessageResponse(BaseModel):
    intent: str
    entities: Dict[str, Any]

# ----- NLU Integration -----
def chat(request: MessageRequest) -> MessageResponse:
    """
    Core handler: receives a user message, runs NLU,
    and formats the output.
    """
    result = classify_message(request.message)
    return MessageResponse(intent=result["intent"], entities=result["entities"])