import redis.asyncio as redis
from app.core.config import settings

cache = redis.Redis(
    host=settings.REDIS_HOST,
    port=settings.REDIS_PORT,
    decode_responses=True
)

async def cache_result(key: str, value: str):
    await cache.set(key, value, ex=3600)

async def get_cached(key: str):
    return await cache.get(key)
