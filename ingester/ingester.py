import os
import asyncio
import logging
import random
from datetime import datetime
from faker import Faker
import redis.asyncio as redis
from redis.exceptions import RedisError

# Configuration
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("ingester")
fake = Faker()

# Environment Variables
REDIS_HOST = os.getenv("REDIS_HOST", "redis")
REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))
STREAM_NAME = os.getenv("REDIS_STREAM_NAME", "sentiment_posts")
POSTS_PER_MINUTE = int(os.getenv("POSTS_PER_MINUTE", "30"))

PRODUCTS = ["iPhone 16", "Tesla Model 3", "ChatGPT", "Netflix", "Amazon Prime", "Pixel 9"]
POSITIVE_TEMPLATES = ["I love {product}!", "{product} is amazing.", "Great job on {product}!"]
NEGATIVE_TEMPLATES = ["{product} is bad.", "I hate {product}.", "Disappointed in {product}."]
NEUTRAL_TEMPLATES = ["Checking out {product}.", "Used {product} today.", "Thinking about {product}."]

class DataIngester:
    def __init__(self, redis_client, stream_name: str, ppm: int):
        self.redis = redis_client
        self.stream_name = stream_name
        self.delay = 60.0 / ppm

    def generate_post(self) -> dict:
        product = random.choice(PRODUCTS)
        roll = random.random()
        if roll < 0.4: content = random.choice(POSITIVE_TEMPLATES)
        elif roll < 0.7: content = random.choice(NEUTRAL_TEMPLATES)
        else: content = random.choice(NEGATIVE_TEMPLATES)

        return {
            "post_id": f"post_{int(datetime.utcnow().timestamp() * 1000)}",
            "source": random.choice(["twitter", "reddit"]),
            "content": content.format(product=product),
            "author": fake.user_name(),
            "created_at": datetime.utcnow().isoformat()
        }

    async def start(self):
        logger.info(f"🚀 Ingester started. Target: {STREAM_NAME} at {POSTS_PER_MINUTE} PPM")
        while True:
            post = self.generate_post()
            try:
                await self.redis.xadd(self.stream_name, post)
                logger.info(f"📤 Published: {post['post_id']}")
            except RedisError as e:
                logger.error(f"❌ Redis Error: {e}")
            await asyncio.sleep(self.delay)

async def main():
    # Use standard host/port for Docker networking
    client = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)
    ingester = DataIngester(client, STREAM_NAME, POSTS_PER_MINUTE)
    await ingester.start()

if __name__ == "__main__":
    asyncio.run(main())