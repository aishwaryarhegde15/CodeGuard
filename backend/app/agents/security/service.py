from typing import Dict, Any
from app.agents.base_agent import BaseAgent
from app.agents.security.analyzer import analyze as security_analyze

class SecurityAgent(BaseAgent):
    """
    Security Vulnerability Service identifying exec/eval,
    hardcoded secrets and basic SQLi patterns.
    """
    
    async def analyze(self, code: str, language: str = "python") -> Dict[str, Any]:
        try:
            issues = await security_analyze(code, language)
            
            critical = sum(1 for i in issues if i.get("severity", "").lower() == "critical")
            high = sum(1 for i in issues if i.get("severity") == "High")
            medium = sum(1 for i in issues if i.get("severity") == "Medium")
            low = sum(1 for i in issues if i.get("severity") == "Low")
            
            summary = {
                "total_issues": len(issues),
                "critical": critical,
                "high": high,
                "medium": medium,
                "low": low
            }
            
            return {
                "agent": "security",
                "issues": issues,
                "summary": summary,
                "error": None
            }
        except Exception as e:
            return {
                "agent": "security",
                "issues": [],
                "summary": {"total_issues": 0, "critical": 0, "high": 0, "medium": 0, "low": 0},
                "error": str(e)
            }
