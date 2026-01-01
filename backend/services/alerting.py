from sqlalchemy import select, func, text
from datetime import datetime
import asyncio
import os

from sqlalchemy.ext.asyncio import AsyncSession
from shared.models import SocialMediaPost, SentimentAnalysis, SentimentAlert


class AlertService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.NEG_RATIO_THRESHOLD = float(
            os.getenv("ALERT_NEGATIVE_RATIO_THRESHOLD", 2.0)
        )
        self.WINDOW_MINUTES = int(
            os.getenv("ALERT_WINDOW_MINUTES", 5)
        )
        self.MIN_POSTS = int(
            os.getenv("ALERT_MIN_POSTS", 10)
        )

    async def check_thresholds(self):
        since_stmt = func.now() - text(
            f"INTERVAL '{self.WINDOW_MINUTES} minutes'"
        )

        stmt = (
            select(
                SentimentAnalysis.sentiment_label,
                func.count()
            )
            .join(
                SocialMediaPost,
                SocialMediaPost.post_id == SentimentAnalysis.post_id
            )
            .where(SocialMediaPost.created_at >= since_stmt)
            .group_by(SentimentAnalysis.sentiment_label)
        )

        result = await self.db.execute(stmt)
        counts = dict(result.all())

        pos = counts.get("positive", 0)
        neg = counts.get("negative", 0)
        neu = counts.get("neutral", 0)
        total = pos + neg + neu

        if total < self.MIN_POSTS or pos == 0:
            return None

        ratio = neg / pos

        if ratio > self.NEG_RATIO_THRESHOLD:
            return {
                "alert_type": "high_negative_ratio",
                "threshold": self.NEG_RATIO_THRESHOLD,
                "actual_ratio": ratio,
                "metrics": {
                    "positive": pos,
                    "negative": neg,
                    "neutral": neu,
                    "total": total,
                },
            }

        return None

    async def save_alert(self, alert: dict):
        record = SentimentAlert(
            alert_type=alert["alert_type"],
            threshold_value=alert["threshold"],
            actual_value=alert["actual_ratio"],
            post_count=alert["metrics"]["total"],
            details=alert,
        )
        self.db.add(record)
        await self.db.commit()

    async def run_monitoring_loop(self, interval_seconds: int = 10):
        while True:
            alert = await self.check_thresholds()
            if alert:
                await self.save_alert(alert)
            await asyncio.sleep(interval_seconds)
