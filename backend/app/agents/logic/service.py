from typing import Dict, Any
from app.agents.base_agent import BaseAgent
from app.agents.logic.analyzer import analyze as logic_analyze

class LogicAgent(BaseAgent):
    """
    Logic Bug Service that delegates control flow analysis
    to the LogicAnalyzer.
    """
    
    async def analyze(self, code: str, language: str = "python") -> Dict[str, Any]:
        try:
            issues = await logic_analyze(code, language)
            
            high = sum(1 for i in issues if i.get("severity") == "High")
            medium = sum(1 for i in issues if i.get("severity") == "Medium")
            low = sum(1 for i in issues if i.get("severity") == "Low")
            
            summary = {
                "total_issues": len(issues),
                "high": high,
                "medium": medium,
                "low": low
            }
            
            return {
                "agent": "logic",
                "issues": issues,
                "summary": summary,
                "error": None
            }
        except Exception as e:
            return {
                "agent": "logic",
                "issues": [],
                "summary": {"total_issues": 0, "high": 0, "medium": 0, "low": 0},
                "error": str(e)
            }
