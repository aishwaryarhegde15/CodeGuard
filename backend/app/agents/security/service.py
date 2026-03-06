from .analyzer import SecurityAnalyzer


class SecurityAgent:

    async def analyze(self, code: str):
        analyzer = SecurityAnalyzer()
        issues = analyzer.analyze(code)

        return {
            "agent": "security",
            "issues": issues,
            "summary": {
                "total_issues": len(issues)
            }
        }
