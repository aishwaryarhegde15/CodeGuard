from fastapi import APIRouter, Request
from pydantic import BaseModel
from app.orchestrator.review_orchestrator import ReviewOrchestrator
from app.core.rate_limiter import limiter

router = APIRouter()

class ReviewRequest(BaseModel):
    code: str

@router.post("/review")
@limiter.limit("10/minute")
async def review_code(request: Request, payload: ReviewRequest):
    orchestrator = ReviewOrchestrator()
    result = await orchestrator.run_review(payload.code)
    return result
