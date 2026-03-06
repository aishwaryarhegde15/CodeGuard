import ast
from typing import List, Dict


class ASTSyntaxAnalyzer(ast.NodeVisitor):
    def __init__(self):
        self.issues: List[Dict] = []
        self.imports = set()
        self.used_names = set()
        self.functions = {}
        self.max_depth = 0

    # -------------------------
    # Imports tracking
    # -------------------------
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

    # -------------------------
    # Duplicate functions
    # -------------------------
    def visit_FunctionDef(self, node):
        if node.name in self.functions:
            self.issues.append({
                "type": "Duplicate Function",
                "severity": "Medium",
                "message": f"Function '{node.name}' defined multiple times."
            })
        self.functions[node.name] = node

        # Missing return detection
        if not any(isinstance(n, ast.Return) for n in ast.walk(node)):
            self.issues.append({
                "type": "Missing Return",
                "severity": "Low",
                "message": f"Function '{node.name}' has no return statement."
            })

        self.generic_visit(node)

    # -------------------------
    # Empty except blocks
    # -------------------------
    def visit_ExceptHandler(self, node):
        if not node.body or all(isinstance(n, ast.Pass) for n in node.body):
            self.issues.append({
                "type": "Empty Except Block",
                "severity": "Medium",
                "message": "Empty except block detected."
            })
        self.generic_visit(node)

    # -------------------------
    # Nested depth check
    # -------------------------
    def generic_visit(self, node):
        if isinstance(node, (ast.If, ast.For, ast.While, ast.With, ast.Try)):
            self.max_depth += 1
            if self.max_depth > 3:
                self.issues.append({
                    "type": "Deep Nesting",
                    "severity": "Medium",
                    "message": "Code nested deeper than 3 levels."
                })
        super().generic_visit(node)

    # -------------------------
    # Final analysis
    # -------------------------
    def finalize(self):
        unused = self.imports - self.used_names
        for name in unused:
            self.issues.append({
                "type": "Unused Import",
                "severity": "Low",
                "message": f"Unused import '{name}'."
            })


async def analyze(code: str):
    issues = []
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        return [{
            "type": "Syntax Error",
            "severity": "High",
            "message": str(e)
        }]

    analyzer = ASTSyntaxAnalyzer()
    analyzer.visit(tree)
    analyzer.finalize()

    return analyzer.issues
