"""Conversation state schema definitions for the multi-agent assistant."""
from typing import List, Dict, Any, Literal, Optional
from pydantic import BaseModel, Field


class Message(BaseModel):
    """
    Represents a single message in the conversation.
    """
    role: Literal[
        'user',
        'clarity_agent',
        'research_agent',
        'validator_agent',
        'synthesis_agent',
        'system'
    ]
    content: str


class ConversationState(BaseModel):
    """
    Tracks the full state of a multi-agent conversation.
    """
    conversation_id: str
    history: List[Message] = Field(default_factory=list)
    clarity_status: Optional[Literal['clear', 'needs_clarification']] = None
    research_report: Optional[str] = None
    validation_result: Optional[Literal['sufficient', 'insufficient']] = None
    attempts: int = 0
    next_agent: Optional[Literal['clarity_agent','research_agent','validator_agent','synthesis_agent','interrupt']] = None
    memory: Dict[str, Any] = Field(default_factory=dict)
