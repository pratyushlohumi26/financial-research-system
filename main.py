"""FastAPI server for the Multi-Agent Research Assistant."""
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()
"""FastAPI server for the Multi-Agent Research Assistant."""

from typing import Optional, List, Dict
from uuid import uuid4

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from schema import ConversationState, Message
from agents.agent_router import process_conversation

app = FastAPI(title="Multi-Agent Research Assistant")

# CORS middleware for local UI access
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

# (Static UI mount moved below to avoid intercepting API routes)

# In-memory storage of conversation states
conversations: Dict[str, ConversationState] = {}


class ChatRequest(BaseModel):
    conversation_id: Optional[str] = None
    content: str


class ChatResponse(BaseModel):
    conversation_id: str
    history: List[Message]


@app.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    # Initialize or retrieve the conversation state
    if not req.conversation_id:
        conv_id = str(uuid4())
        state = ConversationState(conversation_id=conv_id)
    else:
        conv_id = req.conversation_id
        state = conversations.get(conv_id)
        if state is None:
            raise HTTPException(status_code=404, detail="Conversation not found")

    # Append the user's message and process agents
    state.history.append(Message(role="user", content=req.content))
    state = process_conversation(state)
    conversations[conv_id] = state

    return ChatResponse(conversation_id=conv_id, history=state.history)


# Serve static UI files (must come after API routes to allow POST /chat)
app.mount("/", StaticFiles(directory="static", html=True), name="static")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
