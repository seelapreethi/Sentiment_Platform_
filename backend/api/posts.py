from fastapi import APIRouter, Query, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from datetime import datetime
from pydantic import BaseModel
import uuid

from sqlalchemy import select

from database import get_db
from shared.models import SocialMediaPost, SentimentAnalysis
from shared.sentiment_analyzer import SentimentAnalyzer

router = APIRouter()

# -------------------------
# Pydantic Schema
# -------------------------
class PostCreate(BaseModel):
    content: str
    source: str = "manual"
    author: str = "anonymous"

# -------------------------
# ANALYZER INSTANCE
# -------------------------
sentiment_analyzer = SentimentAnalyzer(model_type="local")

# -------------------------
# GET /api/posts
# -------------------------
@router.get("/api/posts")
async def get_posts(
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    source: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    stmt = select(SocialMediaPost)

    if source:
        stmt = stmt.where(SocialMediaPost.source == source)

    stmt = stmt.offset(offset).limit(limit)

    result = await db.execute(stmt)
    posts = result.scalars().all()

    return {
        "total": len(posts),
        "limit": limit,
        "offset": offset,
        "posts": [
            {
                "post_id": p.post_id,
                "source": p.source,
                "content": p.content,
                "author": p.author,
                "created_at": p.created_at,
            }
            for p in posts
        ]
    }

# -------------------------
# POST /api/posts
# -------------------------
@router.post("/api/posts")
async def create_post(
    payload: PostCreate,
    db: AsyncSession = Depends(get_db)
):
    # 1️⃣ Save post
    post = SocialMediaPost(
        post_id=str(uuid.uuid4()),
        source=payload.source,
        content=payload.content,
        author=payload.author,
        created_at=datetime.utcnow()
    )

    db.add(post)
    await db.commit()
    await db.refresh(post)

    # 2️⃣ Sentiment analysis
    sentiment_result = await sentiment_analyzer.analyze_sentiment(payload.content)

    analysis = SentimentAnalysis(
        post_id=post.post_id,
        model_name=sentiment_result["model_name"],
        sentiment_label=sentiment_result["sentiment_label"],
        confidence_score=sentiment_result["confidence_score"],
        emotion="neutral",
        analyzed_at=datetime.utcnow()
    )

    db.add(analysis)
    await db.commit()

    return {
        "post_id": post.post_id,
        "sentiment": analysis.sentiment_label,
        "confidence": analysis.confidence_score
    }
