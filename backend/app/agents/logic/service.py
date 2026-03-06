from .analyzer import LogicAnalyzer


class LogicAgent:

    async def analyze(self, code: str):
        analyzer = LogicAnalyzer()
        issues = analyzer.analyze(code)

        return {
            "agent": "logic",
            "issues": issues,
            "summary": {
                "total_issues": len(issues)
            }
        }
