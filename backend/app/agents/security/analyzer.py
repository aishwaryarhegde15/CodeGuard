import ast
from typing import List, Dict


class ASTSecurityAnalyzer(ast.NodeVisitor):
    def __init__(self):
        self.issues: List[Dict] = []

    def visit_Call(self, node):
        if isinstance(node.func, ast.Name):

            if node.func.id in ["eval", "exec"]:
                self.issues.append({
                    "type": "Code Injection Risk",
                    "severity": "Critical",
                    "message": f"Use of {node.func.id} detected."
                })

            if node.func.id == "pickle":
                self.issues.append({
                    "type": "Insecure Deserialization",
                    "severity": "High",
                    "message": "pickle usage detected."
                })

        self.generic_visit(node)

    def visit_Attribute(self, node):
        if node.attr in ["md5", "sha1"]:
            self.issues.append({
                "type": "Weak Hash Algorithm",
                "severity": "Medium",
                "message": f"Weak hash {node.attr} used."
            })
        self.generic_visit(node)

    def visit_Assign(self, node):
        for target in node.targets:
            if isinstance(target, ast.Name) and "password" in target.id.lower():
                if isinstance(node.value, ast.Constant):
                    self.issues.append({
                        "type": "Hardcoded Password",
                        "severity": "High",
                        "message": "Hardcoded password detected."
                    })
        self.generic_visit(node)


async def analyze(code: str):
    tree = ast.parse(code)
    analyzer = ASTSecurityAnalyzer()
    analyzer.visit(tree)
    return analyzer.issues
