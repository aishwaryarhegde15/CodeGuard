import ast
from typing import List, Dict
from app.agents.universal_analyzer import analyze_logic as universal_logic


class LogicAnalyzerVisitor(ast.NodeVisitor):
    def __init__(self):
        self.issues: List[Dict] = []

    def visit_If(self, node):
        # Detect constant conditions like "if True:" or "if False:" or "if 1:"
        if isinstance(node.test, ast.Constant):
            self.issues.append({
                "type": "Constant Condition",
                "severity": "Medium",
                "message": f"If statement relies on a constant condition ({node.test.value}).",
                "suggestion": "Replace with a meaningful runtime condition."
            })
        self.generic_visit(node)
        
    def visit_While(self, node):
        if isinstance(node.test, ast.Constant) and node.test.value is False:
             self.issues.append({
                "type": "Unreachable Code",
                "severity": "Low",
                "message": "While loop condition is always False. Code inside is unreachable.",
                "suggestion": "Remove dead code or fix the condition."
            })
        self.generic_visit(node)


async def analyze(code: str, language: str = "python") -> List[Dict]:
    # Always run universal regex checks
    issues = universal_logic(code)

    if language.lower() in ("python", "py"):
        try:
            tree = ast.parse(code)
            visitor = LogicAnalyzerVisitor()
            visitor.visit(tree)
            existing_messages = {i["message"] for i in issues}
            for issue in visitor.issues:
                if issue["message"] not in existing_messages:
                    issues.append(issue)
        except SyntaxError:
            pass  # handled by syntax agent

    return issues

