from fastapi import APIRouter, Depends
from app.schemas.review import ReviewRequest, ReviewResponse
from app.orchestrator.review_orchestrator import ReviewOrchestrator
from app.auth.dependencies import get_current_user

router = APIRouter()

orchestrator = ReviewOrchestrator()


@router.post("/review", response_model=ReviewResponse)
async def review_code(
    payload: ReviewRequest,
    user=Depends(get_current_user)
):
    result = await orchestrator.run_review(payload.code)
    return result
