import ast
from typing import List, Dict


class ASTPerformanceAnalyzer(ast.NodeVisitor):
    def __init__(self):
        self.issues: List[Dict] = []
        self.loop_depth = 0

    # Nested loops
    def visit_For(self, node):
        self.loop_depth += 1
        if self.loop_depth > 1:
            self.issues.append({
                "type": "Nested Loop",
                "severity": "Medium",
                "message": "Nested loop detected (Possible O(n^2))."
            })
        self.generic_visit(node)
        self.loop_depth -= 1

    visit_While = visit_For

    # Recursion without base case
    def visit_FunctionDef(self, node):
        calls_self = any(
            isinstance(n, ast.Call) and
            isinstance(n.func, ast.Name) and
            n.func.id == node.name
            for n in ast.walk(node)
        )

        has_if = any(isinstance(n, ast.If) for n in ast.walk(node))

        if calls_self and not has_if:
            self.issues.append({
                "type": "Unsafe Recursion",
                "severity": "High",
                "message": f"Recursive function '{node.name}' without base condition."
            })

        self.generic_visit(node)

    # Blocking calls inside async
    def visit_AsyncFunctionDef(self, node):
        for n in ast.walk(node):
            if isinstance(n, ast.Call):
                if isinstance(n.func, ast.Name) and n.func.id == "sleep":
                    self.issues.append({
                        "type": "Blocking Call in Async",
                        "severity": "High",
                        "message": "Blocking sleep() inside async function."
                    })
        self.generic_visit(node)


async def analyze(code: str):
    tree = ast.parse(code)
    analyzer = ASTPerformanceAnalyzer()
    analyzer.visit(tree)
    return analyzer.issues
