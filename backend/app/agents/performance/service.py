from typing import Dict, Any
from app.agents.base_agent import BaseAgent
from app.agents.performance.analyzer import analyze as perf_analyze

class PerformanceAgent(BaseAgent):
    """
    Performance Optimization Service that identifies complexity
    using the PerformanceAnalyzer.
    """
    
    async def analyze(self, code: str, language: str = "python") -> Dict[str, Any]:
        try:
            result = await perf_analyze(code, language)
            issues = result.get("issues", [])
            max_depth = result.get("max_depth", 0)
            
            high = sum(1 for i in issues if i.get("severity") == "High")
            medium = sum(1 for i in issues if i.get("severity") == "Medium")
            low = sum(1 for i in issues if i.get("severity") == "Low")
            
            score = 100.0
            if max_depth == 2:
                score -= 20
            elif max_depth >= 3:
                score -= 50
                
            summary = {
                "total_issues": len(issues),
                "high": high,
                "medium": medium,
                "low": low,
                "max_loop_depth": max_depth
            }
            
            return {
                "agent": "performance",
                "issues": issues,
                "score": max(0, score),
                "summary": summary,
                "error": None
            }
        except Exception as e:
            return {
                "agent": "performance",
                "issues": [],
                "score": 0.0,
                "summary": {"total_issues": 0, "max_loop_depth": 0, "high": 0, "medium": 0, "low": 0},
                "error": str(e)
            }
