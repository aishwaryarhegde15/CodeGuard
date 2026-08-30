"""
GitHub Integration Router
Endpoints: list repo files, review a specific file from GitHub.
"""
from fastapi import APIRouter, BackgroundTasks, Request, Security
from fastapi.security import HTTPAuthorizationCredentials
from pydantic import BaseModel
from typing import Optional

from app.services.github_service import list_repo_files, get_file_by_path
from app.core.rate_limit import limiter
from app.core.redis import get_cached_report, set_job_status
from app.auth.security import security, get_current_user
from app.routes.review import process_review_task

import uuid

router = APIRouter(prefix="/github", tags=["GitHub"])


class GitHubFilesRequest(BaseModel):
    repo_url: str
    path: str = ""
    token: Optional[str] = None


class GitHubReviewRequest(BaseModel):
    repo_url: str
    file_path: str
    token: Optional[str] = None
    language: str = "python"


@router.post("/files")
@limiter.limit("20/minute")
async def get_repo_files(request: Request, payload: GitHubFilesRequest):
    """
    List files and directories in a GitHub repository at a given path.
    Returns name, path, type (file/dir), size, and download URL.
    """
    files = await list_repo_files(
        repo_url=payload.repo_url,
        path=payload.path,
        token=payload.token,
    )
    return {"status": "success", "data": files}


@router.post("/review")
@limiter.limit("10/minute")
async def review_github_file(
    request: Request,
    payload: GitHubReviewRequest,
    background_tasks: BackgroundTasks,
    credentials: Optional[HTTPAuthorizationCredentials] = Security(security, scopes=[]),
):
    """
    Fetch a file from a GitHub repository and submit it for code review.
    Returns a job_id to track the analysis via WebSocket.
    """
    # Fetch the raw file content
    code = await get_file_by_path(
        repo_url=payload.repo_url,
        file_path=payload.file_path,
        token=payload.token,
    )

    # Resolve authenticated user ID
    user_id = 0
    if credentials:
        try:
            user_data = get_current_user(credentials)
            user_id = int(user_data["id"])
        except Exception:
            pass

    # Check cache
    cache_key = f"{payload.language}:{code}"
    from app.core.redis import get_cached_report
    cached = await get_cached_report(cache_key)
    if cached:
        return {"status": "cached", "report": cached}

    # Enqueue review task
    job_id = str(uuid.uuid4())
    await set_job_status(job_id, "pending")
    background_tasks.add_task(
        process_review_task,
        job_id,
        code,
        user_id,
        payload.language,
    )

    return {
        "status": "accepted",
        "job_id": job_id,
        "file": payload.file_path,
        "repo": payload.repo_url,
    }
