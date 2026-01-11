from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
from app.database import get_db
from app.models import Topic
from app.schemas import TopicCreate, TopicResponse

router = APIRouter(prefix="/api/topics", tags=["topics"])


@router.post("", response_model=TopicResponse, status_code=201)
async def create_topic(
    topic: TopicCreate,
    db: AsyncSession = Depends(get_db)
):
    db_topic = Topic(
        title=topic.title,
        description=topic.description,
        category=topic.category
    )
    db.add(db_topic)
    await db.commit()
    await db.refresh(db_topic)
    return db_topic


@router.get("", response_model=List[TopicResponse])
async def get_topics(
    skip: int = 0,
    limit: int = 50,
    category: str = None,
    db: AsyncSession = Depends(get_db)
):
    query = select(Topic)
    
    if category:
        query = query.where(Topic.category == category)
    
    query = query.offset(skip).limit(limit).order_by(Topic.created_at.desc())
    
    result = await db.execute(query)
    topics = result.scalars().all()
    return topics


@router.get("/{topic_id}", response_model=TopicResponse)
async def get_topic(
    topic_id: int,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(Topic).where(Topic.id == topic_id))
    topic = result.scalar_one_or_none()
    
    if not topic:
        raise HTTPException(status_code=404, detail="Topic not found")
    
    return topic
