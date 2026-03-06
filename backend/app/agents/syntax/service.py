from .analyzer import ASTSyntaxAnalyzer


class SyntaxAgent:

    async def analyze(self, code: str):
        analyzer = ASTSyntaxAnalyzer()
        issues = analyzer.analyze(code)

        return {
            "agent": "syntax",
            "issues": issues,
            "summary": {
                "total_issues": len(issues)
            }
        }
