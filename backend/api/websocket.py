from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from sqlalchemy import func, select
from datetime import datetime, timedelta
import asyncio

from database import AsyncSessionLocal
from shared.models import SocialMediaPost, SentimentAnalysis

router = APIRouter()


@router.websocket("/ws/sentiment")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()

    # Initial handshake
    await websocket.send_json({
        "type": "connected",
        "timestamp": datetime.utcnow().isoformat()
    })

    try:
        while True:
            async with AsyncSessionLocal() as session:
                now = datetime.utcnow()
                since = now - timedelta(minutes=5)

                stmt = (
                    select(
                        SentimentAnalysis.sentiment_label,
                        func.count().label("count")
                    )
                    .join(
                        SocialMediaPost,
                        SocialMediaPost.post_id == SentimentAnalysis.post_id
                    )
                    .where(SocialMediaPost.created_at >= since)
                    .group_by(SentimentAnalysis.sentiment_label)
                )

                result = await session.execute(stmt)
                rows = result.all()

                summary = {
                    "positive": 0,
                    "negative": 0,
                    "neutral": 0
                }

                for label, count in rows:
                    summary[label] = count

                await websocket.send_json({
                    "type": "sentiment_update",
                    "timestamp": now.isoformat(),
                    "data": summary,
                    "total": sum(summary.values())
                })

            # keep INSIDE while
            await asyncio.sleep(3)

    except WebSocketDisconnect:
        print("WebSocket disconnected cleanly")
