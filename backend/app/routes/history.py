from fastapi import APIRouter, Depends, Security
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.db.session import get_db
from app.auth.security import get_current_user, security
from app.models.report import Report
from app.models.agent_result import AgentResult

router = APIRouter(prefix="/history", tags=["History"])

@router.get("/")
async def get_history(
    page: int = 1, limit: int = 10,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Security(get_current_user, scopes=[]),
):
    offset = (page - 1) * limit
    user_id = int(current_user["id"])

    query = (
        select(Report)
        .where(Report.user_id == user_id)
        .order_by(Report.created_at.desc())
        .offset(offset)
        .limit(limit)
    )
    result = await db.execute(query)
    reports = result.scalars().all()

    # Also fetch total count for pagination metadata
    count_result = await db.execute(
        select(Report).where(Report.user_id == user_id)
    )
    total = len(count_result.scalars().all())

    return {
        "status": "success",
        "page": page,
        "limit": limit,
        "total": total,
        "data": [
            {
                "id": r.id,
                "job_id": r.job_id,
                "final_score": r.final_score,
                "severity_breakdown": r.severity_breakdown,
                "summary": r.summary,
                "created_at": r.created_at.isoformat() if r.created_at else None,
            }
            for r in reports
        ],
    }


@router.get("/{report_id}")
async def get_report_detail(
    report_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Security(get_current_user, scopes=[]),
):
    """Get full detail of a single report including per-agent results."""
    user_id = int(current_user["id"])

    report_result = await db.execute(
        select(Report).where(Report.id == report_id, Report.user_id == user_id)
    )
    report = report_result.scalars().first()

    if not report:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Report not found")

    agents_result = await db.execute(
        select(AgentResult).where(AgentResult.report_id == report_id)
    )
    agent_results = agents_result.scalars().all()

    return {
        "status": "success",
        "data": {
            "id": report.id,
            "job_id": report.job_id,
            "final_score": report.final_score,
            "severity_breakdown": report.severity_breakdown,
            "summary": report.summary,
            "created_at": report.created_at.isoformat() if report.created_at else None,
            "agent_reports": [
                {
                    "agent": ar.agent_name,
                    "issues": ar.issues or [],
                    "summary": ar.metrics or {},
                }
                for ar in agent_results
            ],
        },
    }
