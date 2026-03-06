from .analyzer import PerformanceAnalyzer


class PerformanceAgent:

    async def analyze(self, code: str):
        analyzer = PerformanceAnalyzer()
        issues, complexity = analyzer.analyze(code)

        return {
            "agent": "performance",
            "issues": issues,
            "summary": {
                "estimated_complexity": complexity
            }
        }
