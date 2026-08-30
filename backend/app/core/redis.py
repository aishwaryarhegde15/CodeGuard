import redis.asyncio as redis
import json
import hashlib
from app.core.config import settings

redis_client = redis.from_url(settings.REDIS_URL, decode_responses=True)

async def get_cached_report(code: str):
    code_hash = hashlib.sha256(code.encode()).hexdigest()
    cached = await redis_client.get(f"report:{code_hash}")
    if cached:
        return json.loads(cached)
    return None

async def set_cached_report(code: str, report_data: dict, ttl_seconds: int = 3600):
    code_hash = hashlib.sha256(code.encode()).hexdigest()
    await redis_client.setex(f"report:{code_hash}", ttl_seconds, json.dumps(report_data))
    
async def set_job_status(job_id: str, status: str, result: dict = None):
    data = {"status": status}
    if result:
         data["result"] = result
    await redis_client.setex(f"job:{job_id}", 3600, json.dumps(data))
    
async def get_job_status(job_id: str):
    data = await redis_client.get(f"job:{job_id}")
    if data:
        return json.loads(data)
    return None
