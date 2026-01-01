from fastapi import APIRouter, HTTPException
from datetime import datetime, timedelta
from sqlalchemy import text
from database import async_session
from redis_client import redis

router = APIRouter()

@router.get("/api/health")
async def health_check():
    db_status = "connected"
    redis_status = "connected"

    try:
        async with async_session() as session:
            await session.execute(text("SELECT 1"))
    except Exception:
        db_status = "disconnected"

    try:
        await redis.ping()
    except Exception:
        redis_status = "disconnected"

    if db_status == "disconnected" or redis_status == "disconnected":
        status = "unhealthy"
        http_status = 503
    else:
        status = "healthy"
        http_status = 200

    async with async_session() as session:
        total_posts = (await session.execute(
            text("SELECT COUNT(*) FROM social_media_posts"))
        ).scalar()

        total_analyses = (await session.execute(
            text("SELECT COUNT(*) FROM sentiment_analysis"))
        ).scalar()

        recent_posts_1h = (await session.execute(
            text("""
                SELECT COUNT(*) FROM social_media_posts
                WHERE created_at >= NOW() - INTERVAL '1 hour'
            """))
        ).scalar()

    response = {
        "status": status,
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "services": {
            "database": db_status,
            "redis": redis_status
        },
        "stats": {
            "total_posts": total_posts,
            "total_analyses": total_analyses,
            "recent_posts_1h": recent_posts_1h
        }
    }

    if http_status == 503:
        raise HTTPException(status_code=503, detail=response)

    return response
