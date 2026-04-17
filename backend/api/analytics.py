from fastapi import APIRouter, Query, Depends
from datetime import datetime, timedelta
from typing import Optional, Dict

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import func, select

from database import get_db
from shared.models import SocialMediaPost, SentimentAnalysis

router = APIRouter()

# -------------------------------------------------
# SENTIMENT AGGREGATE (TIME SERIES)
# -------------------------------------------------
@router.get("/api/sentiment/aggregate")
async def sentiment_aggregate(
    period: str = Query(..., pattern="^(minute|hour|day)$"),
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    source: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
):
    if not start_date:
        start_date = datetime.utcnow() - timedelta(hours=24)
    if not end_date:
        end_date = datetime.utcnow()

    trunc_map = {
        "minute": "minute",
        "hour": "hour",
        "day": "day",
    }

    ts_bucket = func.date_trunc(
        trunc_map[period],
        SocialMediaPost.created_at
    ).label("ts")

    stmt = (
        select(
            ts_bucket,
            SentimentAnalysis.sentiment_label,
            func.count().label("count"),
            func.avg(SentimentAnalysis.confidence_score).label("avg_conf"),
        )
        .join(
            SentimentAnalysis,
            SocialMediaPost.post_id == SentimentAnalysis.post_id  # ✅ FIX
        )
        .where(
            SocialMediaPost.created_at.between(start_date, end_date)
        )
        .group_by(ts_bucket, SentimentAnalysis.sentiment_label)
        .order_by(ts_bucket)
    )

    if source:
        stmt = stmt.where(SocialMediaPost.source == source)

    result = await db.execute(stmt)
    rows = result.all()

    buckets: Dict[str, dict] = {}

    for ts, label, count, avg_conf in rows:
        ts_key = ts.isoformat()

        if ts_key not in buckets:
            buckets[ts_key] = {
                "positive_count": 0,
                "negative_count": 0,
                "neutral_count": 0,
                "total_count": 0,
            }

        buckets[ts_key][f"{label}_count"] += count
        buckets[ts_key]["total_count"] += count

    data = []
    for ts, values in sorted(buckets.items()):
        data.append({
            "timestamp": ts,
            "positive": values["positive_count"],
            "negative": values["negative_count"],
            "neutral": values["neutral_count"],
        })

    return {
        "period": period,
        "start_date": start_date,
        "end_date": end_date,
        "data": data,
    }

# -------------------------------------------------
# SENTIMENT DISTRIBUTION
# -------------------------------------------------
@router.get("/api/sentiment/distribution")
async def sentiment_distribution(
    hours: int = Query(24, ge=1, le=168),
    source: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
):
    since = datetime.utcnow() - timedelta(hours=hours)

    stmt = (
        select(
            SentimentAnalysis.sentiment_label,
            func.count().label("count")
        )
        .join(
            SocialMediaPost,
            SocialMediaPost.post_id == SentimentAnalysis.post_id  # ✅ FIX
        )
        .where(SocialMediaPost.created_at >= since)
        .group_by(SentimentAnalysis.sentiment_label)
    )

    if source:
        stmt = stmt.where(SocialMediaPost.source == source)

    result = await db.execute(stmt)
    rows = result.all()

    counts = {"positive": 0, "negative": 0, "neutral": 0}
    for label, count in rows:
        counts[label] = count
    total = sum(counts.values())

    return {
        "timeframe_hours": hours,
        "distribution": counts,
        "total": total,
        "percentages": {
            k: (v / total) * 100 if total else 0
            for k, v in counts.items()
        }
    }
