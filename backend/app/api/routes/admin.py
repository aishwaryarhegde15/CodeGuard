from fastapi import APIRouter, Depends
from app.auth.rbac import require_admin
from sqlalchemy import select, func
from app.models.report import Report
from app.db.session import AsyncSessionLocal

router = APIRouter()

@router.get("/analytics")
async def analytics(user=Depends(require_admin)):
    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(func.count(Report.id))
        )
        total = result.scalar()
        return {"total_reports": total}
