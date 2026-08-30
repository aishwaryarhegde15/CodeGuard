import ast
from typing import List, Dict
from app.agents.universal_analyzer import analyze_performance as universal_performance


class PerformanceAnalyzerVisitor(ast.NodeVisitor):
    def __init__(self):
        self.issues: List[Dict] = []
        self.loop_depth = 0
        self.max_depth = 0

    def visit_For(self, node):
        self.loop_depth += 1
        if self.loop_depth > self.max_depth:
            self.max_depth = self.loop_depth
            
        if self.loop_depth >= 3:
             self.issues.append({
                "type": "Nested Loops",
                "severity": "High",
                "message": f"Found nested loops of depth {self.loop_depth}. O(N^{self.loop_depth}) detected.",
                "suggestion": "Consider hash maps or set lookups instead of deep nesting."
            })
            
        self.generic_visit(node)
        self.loop_depth -= 1

    def visit_While(self, node):
         self.loop_depth += 1
         if self.loop_depth > self.max_depth:
            self.max_depth = self.loop_depth
            
         if self.loop_depth >= 3:
             self.issues.append({
                "type": "Nested Loops",
                "severity": "High",
                "message": f"Found nested loops of depth {self.loop_depth}. O(N^{self.loop_depth}) detected.",
                "suggestion": "Consider restructuring to reduce time complexity."
            })
         self.generic_visit(node)
         self.loop_depth -= 1


async def analyze(code: str, language: str = "python") -> Dict:
    issues = []
    max_depth = 0

    # Always run universal regex checks
    regex_issues = universal_performance(code)
    issues.extend(regex_issues)

    if language.lower() in ("python", "py"):
        try:
            tree = ast.parse(code)
            visitor = PerformanceAnalyzerVisitor()
            visitor.visit(tree)
            max_depth = visitor.max_depth
            existing_messages = {i["message"] for i in issues}
            for issue in visitor.issues:
                if issue["message"] not in existing_messages:
                    issues.append(issue)
        except SyntaxError:
            pass  # handled by syntax agent

    return {
        "issues": issues,
        "max_depth": max_depth
    }

