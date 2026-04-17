from datetime import datetime

from fastapi import APIRouter, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from database import AsyncSessionLocal
from redis_client import redis_client

router = APIRouter()


@router.get("/api/health")
async def health_check():
    db_status = "connected"
    redis_status = "connected"
    stats = {
        "total_posts": 0,
        "total_analyses": 0,
        "recent_posts_1h": 0,
    }

    try:
        async with AsyncSessionLocal() as session:
            await session.execute(text("SELECT 1"))
            stats["total_posts"] = int((await session.execute(text("SELECT COUNT(*) FROM social_media_posts"))).scalar() or 0)
            stats["total_analyses"] = int((await session.execute(text("SELECT COUNT(*) FROM sentiment_analysis"))).scalar() or 0)
            stats["recent_posts_1h"] = int(
                (
                    await session.execute(
                        text(
                            """
                            SELECT COUNT(*) FROM social_media_posts
                            WHERE created_at >= NOW() - INTERVAL '1 hour'
                            """
                        )
                    )
                ).scalar()
                or 0
            )
    except SQLAlchemyError:
        db_status = "disconnected"

    try:
        await redis_client.ping()
    except Exception:
        redis_status = "disconnected"

    status = "healthy" if db_status == "connected" and redis_status == "connected" else "unhealthy"
    payload = {
        "status": status,
        "timestamp": f"{datetime.utcnow().isoformat()}Z",
        "services": {"database": db_status, "redis": redis_status},
        "stats": stats,
    }

    if status == "unhealthy":
        raise HTTPException(status_code=503, detail=payload)

    return payload
