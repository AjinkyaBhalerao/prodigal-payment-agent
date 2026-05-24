from fastapi import FastAPI
from pydantic import BaseModel
from .agent import Agent

app = FastAPI()

# Global agent instance
agent = Agent()

class MessageRequest(BaseModel):
    message: str

@app.post("/chat")
async def handle_chat(request: MessageRequest):
    """
    Handles user messages through the payment collection agent.
    """
    result = agent.next(request.message)
    return result

@app.get("/health")
async def health():
    """Health check endpoint"""
    return {"status": "ok"}