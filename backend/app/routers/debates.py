from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload
from typing import List
from datetime import datetime
import logging
import asyncio

from app.database import get_db
from app.models import Debate, Topic, DebateMessage, Vote, DebateStatus, Agent
from app.schemas import (
    DebateCreate, DebateResponse, DebateDetailResponse,
    VoteCreate, VoteResults
)
from app.debate_engine import DebateEngine
from app.websocket_manager import manager

router = APIRouter(prefix="/api/debates", tags=["debates"])
logger = logging.getLogger(__name__)


@router.post("", response_model=DebateResponse, status_code=201)
async def create_debate(
    debate_data: DebateCreate,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(Topic).where(Topic.id == debate_data.topic_id))
    topic = result.scalar_one_or_none()
    
    if not topic:
        raise HTTPException(status_code=404, detail="Topic not found")
    
    db_debate = Debate(
        topic_id=topic.id,
        status=DebateStatus.PENDING,
        agent_a_position="FOR",
        agent_b_position="AGAINST"
    )
    db.add(db_debate)
    await db.commit()
    await db.refresh(db_debate)
    
    result = await db.execute(
        select(Debate)
        .options(selectinload(Debate.topic))
        .where(Debate.id == db_debate.id)
    )
    debate = result.scalar_one()
    
    return debate


@router.post("/{debate_id}/start")
async def start_debate(
    debate_id: int,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(Debate)
        .options(selectinload(Debate.topic))
        .where(Debate.id == debate_id)
    )
    debate = result.scalar_one_or_none()
    
    if not debate:
        raise HTTPException(status_code=404, detail="Debate not found")
    
    if debate.status != DebateStatus.PENDING:
        raise HTTPException(status_code=400, detail="Debate already started or completed")
    
    debate.status = DebateStatus.IN_PROGRESS
    debate.started_at = datetime.utcnow()
    await db.commit()
    
    return {"message": "Debate started", "debate_id": debate_id}


@router.get("", response_model=List[DebateResponse])
async def get_debates(
    skip: int = 0,
    limit: int = 50,
    status: DebateStatus = None,
    db: AsyncSession = Depends(get_db)
):
    query = select(Debate).options(selectinload(Debate.topic))
    
    if status:
        query = query.where(Debate.status == status)
    
    query = query.offset(skip).limit(limit).order_by(Debate.started_at.desc())
    
    result = await db.execute(query)
    debates = result.scalars().all()
    return debates


@router.get("/{debate_id}", response_model=DebateDetailResponse)
async def get_debate(
    debate_id: int,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(Debate)
        .options(
            selectinload(Debate.topic),
            selectinload(Debate.messages),
            selectinload(Debate.votes)
        )
        .where(Debate.id == debate_id)
    )
    debate = result.scalar_one_or_none()
    
    if not debate:
        raise HTTPException(status_code=404, detail="Debate not found")
    
    return debate


@router.post("/{debate_id}/vote", response_model=VoteResults)
async def vote_for_agent(
    debate_id: int,
    vote_data: VoteCreate,
    user_session: str = "anonymous",
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(Debate).where(Debate.id == debate_id))
    debate = result.scalar_one_or_none()
    
    if not debate:
        raise HTTPException(status_code=404, detail="Debate not found")
    
    if debate.status != DebateStatus.COMPLETED:
        raise HTTPException(status_code=400, detail="Debate not completed yet")
    
    existing_vote = await db.execute(
        select(Vote).where(
            Vote.debate_id == debate_id,
            Vote.user_session == user_session
        )
    )
    if existing_vote.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Already voted")
    
    db_vote = Vote(
        debate_id=debate_id,
        user_session=user_session,
        voted_for=vote_data.voted_for
    )
    db.add(db_vote)
    await db.commit()
    
    return await get_vote_results(debate_id, db)


@router.get("/{debate_id}/results", response_model=VoteResults)
async def get_debate_results(
    debate_id: int,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(Debate).where(Debate.id == debate_id))
    debate = result.scalar_one_or_none()
    
    if not debate:
        raise HTTPException(status_code=404, detail="Debate not found")
    
    return await get_vote_results(debate_id, db)


async def get_vote_results(debate_id: int, db: AsyncSession) -> VoteResults:
    agent_a_count = await db.execute(
        select(func.count(Vote.id)).where(
            Vote.debate_id == debate_id,
            Vote.voted_for == Agent.AGENT_A
        )
    )
    agent_a_votes = agent_a_count.scalar()
    
    agent_b_count = await db.execute(
        select(func.count(Vote.id)).where(
            Vote.debate_id == debate_id,
            Vote.voted_for == Agent.AGENT_B
        )
    )
    agent_b_votes = agent_b_count.scalar()
    
    total_votes = agent_a_votes + agent_b_votes
    winner = None
    if total_votes > 0:
        winner = Agent.AGENT_A if agent_a_votes > agent_b_votes else Agent.AGENT_B
    
    return VoteResults(
        agent_a_votes=agent_a_votes,
        agent_b_votes=agent_b_votes,
        total_votes=total_votes,
        winner=winner
    )


@router.websocket("/ws/{debate_id}")
async def websocket_endpoint(websocket: WebSocket, debate_id: int):
    await manager.connect(websocket, debate_id)
    
    try:
        async with AsyncSession(bind=websocket.app.state.engine) as db:
            result = await db.execute(
                select(Debate)
                .options(selectinload(Debate.topic))
                .where(Debate.id == debate_id)
            )
            debate = result.scalar_one_or_none()
            
            if not debate:
                await manager.send_personal_message(
                    {"type": "error", "data": {"message": "Debate not found"}},
                    websocket
                )
                return
            
            if debate.status != DebateStatus.IN_PROGRESS:
                await manager.send_personal_message(
                    {"type": "error", "data": {"message": "Debate not in progress"}},
                    websocket
                )
                return
            
            await manager.broadcast(debate_id, {
                "type": "debate_started",
                "data": {
                    "debate_id": debate_id,
                    "topic": debate.topic.title
                }
            })
            
            engine = DebateEngine(
                topic=debate.topic.title,
                agent_a_position=debate.agent_a_position,
                agent_b_position=debate.agent_b_position
            )
            
            # Opening statements - one at a time
            for i in range(2):  # Agent A, then Agent B
                msg = await engine.generate_next_opening_statement()
                db_message = DebateMessage(
                    debate_id=debate_id,
                    agent=msg["agent"],
                    message_type=msg["message_type"],
                    content=msg["content"]
                )
                db.add(db_message)
                await db.commit()
                
                await manager.broadcast(debate_id, {
                    "type": "message",
                    "data": {
                        "agent": msg["agent"].value,
                        "message_type": msg["message_type"].value,
                        "content": msg["content"]
                    }
                })
                
                # Delay before next agent speaks
                if i == 0:
                    await asyncio.sleep(2)
            
            # Main debate rounds - one argument at a time
            for round_num in range(engine.max_rounds):
                for i in range(2):  # Agent A, then Agent B
                    msg = await engine.generate_next_argument()
                    db_message = DebateMessage(
                        debate_id=debate_id,
                        agent=msg["agent"],
                        message_type=msg["message_type"],
                        content=msg["content"]
                    )
                    db.add(db_message)
                    await db.commit()
                    
                    await manager.broadcast(debate_id, {
                        "type": "message",
                        "data": {
                            "agent": msg["agent"].value,
                            "message_type": msg["message_type"].value,
                            "content": msg["content"]
                        }
                    })
                    
                    # Delay before next agent speaks
                    if i == 0:
                        await asyncio.sleep(2)
            
            # Rebuttals - one at a time
            for i in range(2):  # Agent A, then Agent B
                msg = await engine.generate_next_rebuttal()
                db_message = DebateMessage(
                    debate_id=debate_id,
                    agent=msg["agent"],
                    message_type=msg["message_type"],
                    content=msg["content"]
                )
                db.add(db_message)
                await db.commit()
                
                await manager.broadcast(debate_id, {
                    "type": "message",
                    "data": {
                        "agent": msg["agent"].value,
                        "message_type": msg["message_type"].value,
                        "content": msg["content"]
                    }
                })
                
                # Delay before next agent speaks
                if i == 0:
                    await asyncio.sleep(2)
            
            # Closing statements - one at a time
            for i in range(2):  # Agent A, then Agent B
                msg = await engine.generate_next_closing_statement()
                db_message = DebateMessage(
                    debate_id=debate_id,
                    agent=msg["agent"],
                    message_type=msg["message_type"],
                    content=msg["content"]
                )
                db.add(db_message)
                await db.commit()
                
                await manager.broadcast(debate_id, {
                    "type": "message",
                    "data": {
                        "agent": msg["agent"].value,
                        "message_type": msg["message_type"].value,
                        "content": msg["content"]
                    }
                })
                
                # Delay before next agent speaks
                if i == 0:
                    await asyncio.sleep(2)
            
            debate.status = DebateStatus.COMPLETED
            debate.ended_at = datetime.utcnow()
            await db.commit()
            
            await manager.broadcast(debate_id, {
                "type": "debate_completed",
                "data": {"debate_id": debate_id}
            })
            
    except WebSocketDisconnect:
        manager.disconnect(websocket, debate_id)
        logger.info(f"Client disconnected from debate {debate_id}")
    except Exception as e:
        logger.error(f"Error in websocket: {e}")
        await manager.broadcast(debate_id, {
            "type": "error",
            "data": {"message": str(e)}
        })
    finally:
        manager.disconnect(websocket, debate_id)
