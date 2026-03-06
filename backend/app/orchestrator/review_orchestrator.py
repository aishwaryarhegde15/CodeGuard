import asyncio

from app.agents.syntax.service import SyntaxAgent
from app.agents.logic.service import LogicAgent
from app.agents.performance.service import PerformanceAgent
from app.agents.security.service import SecurityAgent
from app.agents.arbiter.service import ArbiterService


class ReviewOrchestrator:

    async def run_review(self, code: str):

        # Initialize agents
        syntax = SyntaxAgent()
        logic = LogicAgent()
        performance = PerformanceAgent()
        security = SecurityAgent()

        # Run agents concurrently
        agent_results = await asyncio.gather(
            syntax.analyze(code),
            logic.analyze(code),
            performance.analyze(code),
            security.analyze(code),
        )

        # Format outputs consistently
        agent_outputs = [
            {
                "agent": "syntax",
                "issues": agent_results[0].get("issues", []),
                "summary": agent_results[0].get("summary", {})
            },
            {
                "agent": "logic",
                "issues": agent_results[1].get("issues", []),
                "summary": agent_results[1].get("summary", {})
            },
            {
                "agent": "performance",
                "issues": agent_results[2].get("issues", []),
                "summary": agent_results[2].get("summary", {})
            },
            {
                "agent": "security",
                "issues": agent_results[3].get("issues", []),
                "summary": agent_results[3].get("summary", {})
            },
        ]

        # Pass results to arbiter
        arbiter = ArbiterService()
        final_result = arbiter.evaluate(agent_outputs)

        return final_result
