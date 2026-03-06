import asyncio
from app.tasks.redis_queue import dequeue_review
from app.orchestrator.review_orchestrator import ReviewOrchestrator
from app.services.report_service import save_agent_results

async def worker():
    orchestrator = ReviewOrchestrator()

    while True:
        job = await dequeue_review()
        if job:
            report_id = job["report_id"]
            code = job["code"]

            result = await orchestrator.run_review(code)
            await save_agent_results(report_id, result)

if __name__ == "__main__":
    asyncio.run(worker())
