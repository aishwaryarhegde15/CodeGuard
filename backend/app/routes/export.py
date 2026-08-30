"""
Export Router — generate and download a PDF for any analysis report.
"""
from fastapi import APIRouter, Depends, Security, HTTPException
from fastapi.responses import Response
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.db.session import get_db
from app.auth.security import get_current_user
from app.models.report import Report
from app.models.agent_result import AgentResult
from app.services.pdf_service import generate_report_pdf

router = APIRouter(prefix="/reports", tags=["Export"])


@router.get("/{report_id}/export")
async def export_report_pdf(
    report_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Security(get_current_user, scopes=[]),
):
    """Download a PDF copy of an analysis report."""
    user_id = int(current_user["id"])

    # Fetch report (must belong to the requesting user)
    report_res = await db.execute(
        select(Report).where(Report.id == report_id, Report.user_id == user_id)
    )
    report = report_res.scalars().first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")

    # Fetch child agent results
    agents_res = await db.execute(
        select(AgentResult).where(AgentResult.report_id == report_id)
    )
    agent_results = [
        {
            "agent": ar.agent_name,
            "issues": ar.issues or [],
            "summary": ar.metrics or {},
        }
        for ar in agents_res.scalars().all()
    ]

    pdf_bytes = generate_report_pdf(
        report_id=report.id,
        job_id=str(report.job_id),
        final_score=float(report.final_score or 0),
        severity_breakdown=report.severity_breakdown or {},
        summary=report.summary,
        agent_results=agent_results,
        created_at=report.created_at.isoformat() if report.created_at else None,
    )

    filename = f"codeguard_report_{report_id}.pdf"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"',
            "Content-Length": str(len(pdf_bytes)),
        },
    )
