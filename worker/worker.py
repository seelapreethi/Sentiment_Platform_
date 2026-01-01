import os
import asyncio
import logging
import redis.asyncio as redis
from shared.sentiment_analyzer import SentimentAnalyzer
from shared.models import SocialMediaPost, SentimentAnalysis
from backend.database import AsyncSessionLocal  # Imported from your database.py
from processor import save_post_and_analysis

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("worker")

REDIS_HOST = os.getenv("REDIS_HOST", "redis")
REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))
STREAM_NAME = os.getenv("REDIS_STREAM_NAME", "sentiment_posts")
GROUP_NAME = "sentiment_workers"

class SentimentWorker:
    def __init__(self, redis_client, db_factory, stream, group):
        self.redis = redis_client
        self.db_factory = db_factory
        self.stream = stream
        self.group = group
        self.analyzer = SentimentAnalyzer("local")

    async def setup(self):
        try:
            await self.redis.xgroup_create(self.stream, self.group, id="0", mkstream=True)
            logger.info(f"Created consumer group: {self.group}")
        except Exception:
            logger.info(f"Consumer group {self.group} already exists.")

    async def process_message(self, msg_id, data):
        if "content" not in data:
            await self.redis.xack(self.stream, self.group, msg_id)
            return

        try:
            # Analyze
            sentiment = await self.analyzer.analyze_sentiment(data["content"])
            # Note: Ensure your analyzer has analyze_emotion or default it
            emotion = {"emotion": "neutral"}
            if hasattr(self.analyzer, 'analyze_emotion'):
                emotion = await self.analyzer.analyze_emotion(data["content"])

            # Save to DB
            async with self.db_factory() as db:
                await save_post_and_analysis(db, data, sentiment, emotion)

            # Acknowledge
            await self.redis.xack(self.stream, self.group, msg_id)
            logger.info(f"✅ Processed and Saved: {data.get('post_id')}")
        except Exception as e:
            logger.error(f"💥 Failed to process {msg_id}: {e}")

    async def run(self):
        await self.setup()
        logger.info(f"🎧 Worker listening on {self.stream}...")
        while True:
            resp = await self.redis.xreadgroup(
                self.group, "worker-1",
                streams={self.stream: ">"}, count=5, block=5000
            )

            if resp:
                for _, messages in resp:
                    tasks = [self.process_message(mid, data) for mid, data in messages]
                    await asyncio.gather(*tasks)

async def main():
    client = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)
    worker = SentimentWorker(client, AsyncSessionLocal, STREAM_NAME, GROUP_NAME)
    await worker.run()

if __name__ == "__main__":
    asyncio.run(main())