from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List
from app.models import DebateStatus, MessageType, Agent


class TopicCreate(BaseModel):
    title: str = Field(..., min_length=10, max_length=500)
    description: Optional[str] = None
    category: Optional[str] = None


class TopicResponse(BaseModel):
    id: int
    title: str
    description: Optional[str]
    category: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True


class DebateCreate(BaseModel):
    topic_id: int


class DebateMessageResponse(BaseModel):
    id: int
    agent: Agent
    message_type: MessageType
    content: str
    timestamp: datetime
    
    class Config:
        from_attributes = True


class VoteCreate(BaseModel):
    voted_for: Agent


class VoteResponse(BaseModel):
    id: int
    voted_for: Agent
    timestamp: datetime
    
    class Config:
        from_attributes = True


class DebateResponse(BaseModel):
    id: int
    topic_id: int
    status: DebateStatus
    agent_a_position: str
    agent_b_position: str
    started_at: Optional[datetime]
    ended_at: Optional[datetime]
    winner: Optional[Agent]
    topic: TopicResponse
    
    class Config:
        from_attributes = True


class DebateDetailResponse(DebateResponse):
    messages: List[DebateMessageResponse] = []
    votes: List[VoteResponse] = []


class VoteResults(BaseModel):
    agent_a_votes: int
    agent_b_votes: int
    total_votes: int
    winner: Optional[Agent]


class WebSocketMessage(BaseModel):
    type: str
    data: dict
