import uuid
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from shared.models import SentimentAnalysis, SocialMediaPost
from shared.sentiment_analyzer import SentimentAnalyzer

router = APIRouter()


class PostCreate(BaseModel):
    content: str = Field(..., min_length=1, max_length=2000)
    source: str = Field(default="manual", min_length=2, max_length=50)
    author: str = Field(default="anonymous", min_length=2, max_length=255)


sentiment_analyzer = SentimentAnalyzer(model_type="local")


@router.get("/api/posts")
async def get_posts(
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    source: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
):
    stmt = (
        select(SocialMediaPost, SentimentAnalysis)
        .join(SentimentAnalysis, SentimentAnalysis.post_id == SocialMediaPost.post_id, isouter=True)
        .order_by(SocialMediaPost.created_at.desc())
        .offset(offset)
        .limit(limit)
    )

    if source:
        stmt = stmt.where(SocialMediaPost.source == source)

    result = await db.execute(stmt)
    rows = result.all()

    posts = []
    for post, analysis in rows:
        posts.append(
            {
                "post_id": post.post_id,
                "source": post.source,
                "content": post.content,
                "author": post.author,
                "created_at": post.created_at,
                "sentiment": analysis.sentiment_label if analysis else None,
                "confidence": analysis.confidence_score if analysis else None,
            }
        )

    return {
        "total": len(posts),
        "limit": limit,
        "offset": offset,
        "posts": posts,
    }


@router.post("/api/posts")
async def create_post(payload: PostCreate, db: AsyncSession = Depends(get_db)):
    post = SocialMediaPost(
        post_id=str(uuid.uuid4()),
        source=payload.source,
        content=payload.content,
        author=payload.author,
        created_at=datetime.utcnow(),
    )

    db.add(post)
    await db.flush()

    sentiment_result = await sentiment_analyzer.analyze_sentiment(payload.content)

    analysis = SentimentAnalysis(
        post_id=post.post_id,
        model_name=sentiment_result["model_name"],
        sentiment_label=sentiment_result["sentiment_label"],
        confidence_score=sentiment_result["confidence_score"],
        emotion="neutral",
        analyzed_at=datetime.utcnow(),
    )

    db.add(analysis)
    await db.commit()

    return {
        "post_id": post.post_id,
        "sentiment": analysis.sentiment_label,
        "confidence": analysis.confidence_score,
        "created_at": post.created_at,
    }
