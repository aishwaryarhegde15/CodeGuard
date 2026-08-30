from typing import Dict, Any
from app.agents.base_agent import BaseAgent
from app.agents.syntax.analyzer import analyze as syntax_analyze

class SyntaxAgent(BaseAgent):
    """
    Syntax Service that delegates to SyntaxAnalyzer.
     Implements the BaseAgent interface.
    """
    
    async def analyze(self, code: str, language: str = "python") -> Dict[str, Any]:
        try:
            issues = await syntax_analyze(code, language)
            
            # Compute summary stats
            critical = sum(1 for i in issues if i.get("severity", "").lower() == "critical")
            high = sum(1 for i in issues if i.get("severity", "").lower() == "high")
            medium = sum(1 for i in issues if i.get("severity", "").lower() == "medium")
            low = sum(1 for i in issues if i.get("severity", "").lower() == "low")
            
            summary = {
                "total_issues": len(issues),
                "critical": critical,
                "high": high,
                "medium": medium,
                "low": low
            }
            
            return {
                "agent": "syntax",
                "issues": issues,
                "summary": summary,
                "error": None
            }
        except Exception as e:
            return {
                "agent": "syntax",
                "issues": [],
                "summary": {"total_issues": 0, "critical": 0, "high": 0, "medium": 0, "low": 0},
                "error": str(e)
            }

