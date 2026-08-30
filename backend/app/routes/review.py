import uuid
from fastapi import APIRouter, Request, BackgroundTasks, WebSocket, WebSocketDisconnect, Depends, Security
from fastapi.security import HTTPAuthorizationCredentials
from pydantic import BaseModel
from typing import Optional

from app.core.rate_limit import limiter
from app.agents.arbiter.coordinator import coordinator
from app.core.redis import get_cached_report, set_cached_report, set_job_status
from app.websocket.manager import manager
from app.auth.security import get_current_user, security
from app.db.session import AsyncSessionLocal
from app.models.report import Report
from app.models.agent_result import AgentResult

router = APIRouter(prefix="/review", tags=["Review"])

class ReviewRequest(BaseModel):
    code: str
    language: str = "python"

import asyncio
import logging
logger = logging.getLogger(__name__)

async def process_review_task(job_id: str, code: str, user_id: int, language: str = "python"):
    """
    Background task: run multi-agent analysis, then push result via WebSocket.
    Redis and DB interactions are best-effort — the WebSocket delivery always
    succeeds so the client always receives results even in minimal local setups.
    """
    # Brief pause to allow the frontend WebSocket to connect before we start
    await asyncio.sleep(0.6)

    # Notify client that analysis has started
    try:
        await set_job_status(job_id, "in_progress")
    except Exception as e:
        logger.warning(f"Redis unavailable (set_job_status in_progress): {e}")

    await manager.send_json({"status": "in_progress", "step": f"Running {language} analysis..."}, job_id)

    # ── Core analysis — always runs ──────────────────────────────────────────
    try:
        report_data = await coordinator.analyze(code, language)
    except Exception as e:
        logger.error(f"Analysis failed for job {job_id}: {e}")
        await manager.send_json({"status": "error", "step": f"Analysis error: {e}"}, job_id)
        return

    # ── Persist to database — best effort ───────────────────────────────────
    try:
        async with AsyncSessionLocal() as db:
            new_report = Report(
                job_id=job_id,
                user_id=user_id,
                final_score=report_data.get("final_score"),
                severity_breakdown=report_data.get("severity_breakdown"),
                summary=report_data.get("summary"),
            )
            db.add(new_report)
            await db.commit()
            await db.refresh(new_report)

            for agent in report_data.get("agent_reports", []):
                db.add(AgentResult(
                    report_id=new_report.id,
                    agent_name=agent.get("agent"),
                    issues=agent.get("issues", []),
                    metrics=agent.get("summary", {}),
                ))
            await db.commit()
    except Exception as e:
        logger.warning(f"DB write failed for job {job_id} (results still delivered via WS): {e}")

    # ── Cache result — best effort ───────────────────────────────────────────
    try:
        await set_cached_report(code, report_data)
        await set_job_status(job_id, "completed", report_data)
    except Exception as e:
        logger.warning(f"Redis unavailable (cache/status update): {e}")

    # ── Always deliver result to connected WebSocket client ──────────────────
    await manager.send_json({"status": "completed", "result": report_data}, job_id)



@router.post("/")
@limiter.limit("30/minute")
async def trigger_review(
    request: Request,
    payload: ReviewRequest,
    background_tasks: BackgroundTasks,
    credentials: Optional[HTTPAuthorizationCredentials] = Security(security, scopes=[]),
):
    code = payload.code
    language = payload.language

    # Resolve user_id from JWT if provided; fall back to guest (0) for anonymous use
    user_id = 0
    if credentials:
        try:
            user_data = get_current_user(credentials)
            user_id = int(user_data["id"])
        except Exception:
            pass

    # 1. Check Cache (language-aware key, best effort)
    cache_key = f"{language}:{code}"
    try:
        cached = await get_cached_report(cache_key)
        if cached:
            return {"status": "cached", "report": cached}
    except Exception as e:
        logger.warning(f"Redis cache check failed (will continue without cache): {e}")

    # 2. Generate Job ID
    job_id = str(uuid.uuid4())
    try:
        await set_job_status(job_id, "pending")
    except Exception as e:
        logger.warning(f"Redis unavailable (set_job_status pending): {e}")

    # 3. Fire background task with language
    background_tasks.add_task(process_review_task, job_id, code, user_id, language)


    return {"status": "accepted", "job_id": job_id}


@router.websocket("/ws/{job_id}")
async def websocket_endpoint(websocket: WebSocket, job_id: str):
    await manager.connect(websocket, job_id)
    try:
        while True:
            # Keep connection alive, wait for disconnect
            data = await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(job_id)
