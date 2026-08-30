import ast
from typing import List, Dict
from app.agents.universal_analyzer import analyze_syntax as universal_syntax


class ASTSyntaxAnalyzer(ast.NodeVisitor):
    def __init__(self):
        self.issues: List[Dict] = []
        self.imports = set()
        self.used_names = set()
        self.functions = {}
        self.max_depth = 0

    def visit_Import(self, node):
        for alias in node.names:
            self.imports.add(alias.name.split(".")[0])
        self.generic_visit(node)

    def visit_ImportFrom(self, node):
        if node.module:
            self.imports.add(node.module.split(".")[0])
        self.generic_visit(node)

    def visit_Name(self, node):
        self.used_names.add(node.id)
        self.generic_visit(node)

    def visit_FunctionDef(self, node):
        if node.name in self.functions:
            self.issues.append({
                "type": "Duplicate Function",
                "severity": "Medium",
                "message": f"Function '{node.name}' defined multiple times.",
                "suggestion": "Remove or rename one of the duplicate functions."
            })
        self.functions[node.name] = node

        if not any(isinstance(n, ast.Return) for n in ast.walk(node)):
            self.issues.append({
                "type": "Missing Return",
                "severity": "Low",
                "message": f"Function '{node.name}' has no return statement.",
                "suggestion": "Add a return statement or explicitly return None."
            })

        self.generic_visit(node)

    def visit_ExceptHandler(self, node):
        if not node.body or all(isinstance(n, ast.Pass) for n in node.body):
            self.issues.append({
                "type": "Empty Except Block",
                "severity": "Medium",
                "message": "Empty except block detected.",
                "suggestion": "Log the exception or add meaningful error handling."
            })
        self.generic_visit(node)

    def generic_visit(self, node):
        if isinstance(node, (ast.If, ast.For, ast.While, ast.With, ast.Try)):
            self.max_depth += 1
            if self.max_depth > 3:
                self.issues.append({
                    "type": "Deep Nesting",
                    "severity": "Medium",
                    "message": "Code nested deeper than 3 levels.",
                    "suggestion": "Refactor to reduce nesting using early returns or helper functions."
                })
        super().generic_visit(node)

    def finalize(self):
        unused = self.imports - self.used_names
        for name in unused:
            self.issues.append({
                "type": "Unused Import",
                "severity": "Low",
                "message": f"Unused import '{name}'.",
                "suggestion": f"Remove the unused import '{name}'."
            })


async def analyze(code: str, language: str = "python") -> List[Dict]:
    # Universal regex-based checks (works for all languages)
    issues = universal_syntax(code)

    if language.lower() in ("python", "py"):
        try:
            tree = ast.parse(code)
        except SyntaxError as e:
            return issues + [{
                "type": "Syntax Error",
                "severity": "High",
                "message": str(e),
                "suggestion": "Fix the syntax error before proceeding."
            }]

        analyzer = ASTSyntaxAnalyzer()
        analyzer.visit(tree)
        analyzer.finalize()
        existing_messages = {i["message"] for i in issues}
        for issue in analyzer.issues:
            if issue["message"] not in existing_messages:
                issues.append(issue)

    return issues
