from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from app.database import Base


class DebateStatus(str, enum.Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class MessageType(str, enum.Enum):
    OPENING_STATEMENT = "opening_statement"
    ARGUMENT = "argument"
    REBUTTAL = "rebuttal"
    CLOSING_STATEMENT = "closing_statement"


class Agent(str, enum.Enum):
    AGENT_A = "agent_a"
    AGENT_B = "agent_b"


class Topic(Base):
    __tablename__ = "topics"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(500), nullable=False)
    description = Column(Text, nullable=True)
    category = Column(String(100), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    debates = relationship("Debate", back_populates="topic")


class Debate(Base):
    __tablename__ = "debates"
    
    id = Column(Integer, primary_key=True, index=True)
    topic_id = Column(Integer, ForeignKey("topics.id"), nullable=False)
    status = Column(Enum(DebateStatus), default=DebateStatus.PENDING)
    agent_a_position = Column(String(10), nullable=False)
    agent_b_position = Column(String(10), nullable=False)
    started_at = Column(DateTime, nullable=True)
    ended_at = Column(DateTime, nullable=True)
    winner = Column(Enum(Agent), nullable=True)
    
    topic = relationship("Topic", back_populates="debates")
    messages = relationship("DebateMessage", back_populates="debate", cascade="all, delete-orphan")
    votes = relationship("Vote", back_populates="debate", cascade="all, delete-orphan")


class DebateMessage(Base):
    __tablename__ = "debate_messages"
    
    id = Column(Integer, primary_key=True, index=True)
    debate_id = Column(Integer, ForeignKey("debates.id"), nullable=False)
    agent = Column(Enum(Agent), nullable=False)
    message_type = Column(Enum(MessageType), nullable=False)
    content = Column(Text, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)
    
    debate = relationship("Debate", back_populates="messages")


class Vote(Base):
    __tablename__ = "votes"
    
    id = Column(Integer, primary_key=True, index=True)
    debate_id = Column(Integer, ForeignKey("debates.id"), nullable=False)
    user_session = Column(String(100), nullable=False)
    voted_for = Column(Enum(Agent), nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)
    
    debate = relationship("Debate", back_populates="votes")
