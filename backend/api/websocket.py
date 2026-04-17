import asyncio
from datetime import datetime, timedelta

from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from sqlalchemy import func, select

from database import AsyncSessionLocal
from shared.models import SentimentAnalysis, SocialMediaPost

router = APIRouter()


@router.websocket("/ws/sentiment")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    last_seen_post_id = None

    await websocket.send_json({
        "type": "connected",
        "timestamp": datetime.utcnow().isoformat(),
    })

    try:
        while True:
            async with AsyncSessionLocal() as session:
                now = datetime.utcnow()
                since = now - timedelta(minutes=5)

                summary_stmt = (
                    select(SentimentAnalysis.sentiment_label, func.count().label("count"))
                    .join(SocialMediaPost, SocialMediaPost.post_id == SentimentAnalysis.post_id)
                    .where(SocialMediaPost.created_at >= since)
                    .group_by(SentimentAnalysis.sentiment_label)
                )
                result = await session.execute(summary_stmt)
                rows = result.all()

                summary = {"positive": 0, "negative": 0, "neutral": 0}
                for label, count in rows:
                    summary[label] = count

                await websocket.send_json(
                    {
                        "type": "sentiment_update",
                        "timestamp": now.isoformat(),
                        "data": summary,
                        "trend": {
                            "timestamp": now.isoformat(),
                            "positive": summary["positive"],
                            "negative": summary["negative"],
                            "neutral": summary["neutral"],
                        },
                        "total": sum(summary.values()),
                    }
                )

                latest_stmt = (
                    select(SocialMediaPost, SentimentAnalysis)
                    .join(SentimentAnalysis, SentimentAnalysis.post_id == SocialMediaPost.post_id, isouter=True)
                    .order_by(SocialMediaPost.created_at.desc())
                    .limit(1)
                )
                latest = (await session.execute(latest_stmt)).first()
                if latest:
                    post, analysis = latest
                    if post.post_id != last_seen_post_id:
                        last_seen_post_id = post.post_id
                        await websocket.send_json(
                            {
                                "type": "post",
                                "post_id": post.post_id,
                                "text": post.content,
                                "source": post.source,
                                "sentiment": analysis.sentiment_label if analysis else "neutral",
                                "timestamp": post.created_at.isoformat(),
                            }
                        )

            await asyncio.sleep(3)

    except WebSocketDisconnect:
        return
