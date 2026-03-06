from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import AsyncSessionLocal
from app.models.report import Report
from app.models.agent_result import AgentResult

async def save_agent_results(report_id, result):

    async with AsyncSessionLocal() as session:
        report = await session.get(Report, report_id)
        report.score = result["final_score"]

        for agent in result["agent_reports"]:
            ar = AgentResult(
                report_id=report_id,
                agent_name=agent["agent"],
                findings=agent
            )
            session.add(ar)

        await session.commit()
