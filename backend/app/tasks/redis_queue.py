import json
import redis.asyncio as redis
from app.core.config import settings

redis_client = redis.Redis(
    host=settings.REDIS_HOST,
    port=settings.REDIS_PORT,
    decode_responses=True
)

QUEUE_NAME = "review_queue"

async def enqueue_review(data: dict):
    await redis_client.lpush(QUEUE_NAME, json.dumps(data))

async def dequeue_review():
    item = await redis_client.brpop(QUEUE_NAME)
    if item:
        return json.loads(item[1])
    return None
