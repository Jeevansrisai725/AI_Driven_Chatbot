from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List
import uvicorn

from backend.database.database import get_db
from sqlalchemy.orm import Session
from backend.ai.model import HealthChatbotAI
from backend.api import health_management

app = FastAPI(
    title="Health Awareness Chatbot API",
    description="AI-Driven Public Health Chatbot for Disease Awareness",
    version="1.0.0"
)

# Initialize AI model
chatbot_ai = HealthChatbotAI()

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatMessage(BaseModel):
    message: str

class ChatResponse(BaseModel):
    response: str
    confidence: float
    sources: List[str] = []

@app.get("/")
async def root():
    return {"message": "Welcome to the Health Awareness Chatbot API"}

@app.post("/chat", response_model=ChatResponse)
async def chat(message: ChatMessage, db: Session = Depends(get_db)):
    """Process a chat message and return the AI response."""
    try:
        # Get AI response
        ai_response = chatbot_ai.get_response(message.message)
        return ai_response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Include health management routes
app.include_router(
    health_management.router,
    prefix="/api/health",
    tags=["health_management"]
)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)