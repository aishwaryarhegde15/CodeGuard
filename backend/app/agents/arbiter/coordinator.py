import asyncio
from typing import Dict, Any

from app.agents.syntax.service import SyntaxAgent
from app.agents.logic.service import LogicAgent
from app.agents.performance.service import PerformanceAgent
from app.agents.security.service import SecurityAgent

class ArbiterAgent:
    """
    Coordinator Agent that runs all analysis agents in parallel,
    aggregates their findings, and computes a final score.
    """
    def __init__(self):
        self.agents = [
            SyntaxAgent(),
            LogicAgent(),
            PerformanceAgent(),
            SecurityAgent()
        ]

    async def analyze(self, code: str, language: str = "python") -> Dict[str, Any]:
        # Run all agents in parallel, passing language so they can tailor analysis
        tasks = [agent.analyze(code, language) for agent in self.agents]
        results = await asyncio.gather(*tasks)
        
        # Aggregate reports
        agent_reports = []
        severity_breakdown = {
            "critical": 0,
            "high": 0,
            "medium": 0,
            "low": 0
        }
        
        final_score = 10.0 # Base score out of 10
        
        for index, report in enumerate(results):
            agent_name = report.get("agent", "unknown")
            agent_reports.append(report)
            
            summary = report.get("summary", {})
            critical = summary.get("critical", 0)
            high = summary.get("high", 0)
            medium = summary.get("medium", 0)
            low = summary.get("low", 0)
            
            severity_breakdown["critical"] += critical
            severity_breakdown["high"] += high
            severity_breakdown["medium"] += medium
            severity_breakdown["low"] += low
            
            # Deduct points based on severities across all agents
            if critical > 0:
                final_score -= (critical * 2.0)
            if high > 0:
                final_score -= (high * 1.0)
            if medium > 0:
                final_score -= (medium * 0.5)
            if low > 0:
                final_score -= (low * 0.2)
                
            if agent_name == "performance":
                # Special performance penalty logic
                score = report.get("score", 100)
                if score < 100:
                   final_score -= ((100 - score) / 20.0)

        # Normalize final score between 0 and 10
        final_score = max(0.0, min(10.0, final_score))
        
        return {
            "final_score": round(final_score, 1),
            "severity_breakdown": severity_breakdown,
            "agent_reports": agent_reports,
            "summary": f"Analysis complete. Found {sum(severity_breakdown.values())} issues.",
            "recommendations": self._generate_recommendations(severity_breakdown)
        }

    def _generate_recommendations(self, breakdown: Dict[str, int]) -> list:
        recs = []
        if breakdown.get("critical", 0) > 0:
            recs.append("Immediate action required: Remove 'eval' or 'exec' calls and secure hardcoded secrets.")
        if breakdown.get("high", 0) > 0:
            recs.append("Refactor highly nested loops and check for SQL Injection patterns.")
        if breakdown.get("medium", 0) > 0:
            recs.append("Fix constant logical conditions and duplicate functions.")
        if breakdown.get("low", 0) > 0:
             recs.append("Clean up unused imports and unreachable code.")
        if not recs:
            recs.append("Code looks great! No major issues found.")
        return recs

coordinator = ArbiterAgent()
