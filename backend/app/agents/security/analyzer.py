import ast
from typing import List, Dict
from app.agents.universal_analyzer import analyze_security as universal_security


class SecurityAnalyzerVisitor(ast.NodeVisitor):
    def __init__(self):
        self.issues: List[Dict] = []

    def visit_Call(self, node):
        if isinstance(node.func, ast.Name):
            if node.func.id == "eval":
                self.issues.append({
                    "type": "Dangerous Function",
                    "severity": "Critical",
                    "message": "Use of 'eval' detected. This is a severe security risk.",
                    "suggestion": "Replace eval() with a safer alternative."
                })
            elif node.func.id == "exec":
                 self.issues.append({
                    "type": "Dangerous Function",
                    "severity": "Critical",
                    "message": "Use of 'exec' detected. This is a severe security risk.",
                    "suggestion": "Avoid exec(); use defined functions instead."
                })
        # Check for sql injection patterns
        if isinstance(node.func, ast.Attribute):
            if node.func.attr == "execute":
                if node.args:
                    arg = node.args[0]
                    if isinstance(arg, ast.JoinedStr) or \
                       (isinstance(arg, ast.BinOp) and isinstance(arg.op, ast.Mod)):
                        self.issues.append({
                           "type": "Possible SQL Injection",
                           "severity": "High",
                           "message": "String interpolation in SQL execute. Use parameterized queries instead.",
                           "suggestion": "Use db.execute(query, params) with parameterized arguments."
                       })
        self.generic_visit(node)
    
    def visit_Assign(self, node):
        for target in node.targets:
            if isinstance(target, ast.Name):
                name = target.id.lower()
                if any(k in name for k in ['password', 'secret', 'key', 'token']):
                    if isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
                        self.issues.append({
                            "type": "Hardcoded Secret",
                            "severity": "High",
                            "message": f"Possible hardcoded secret assigned to '{target.id}'.",
                            "suggestion": "Use environment variables or a secrets manager."
                        })
        self.generic_visit(node)


async def analyze(code: str, language: str = "python") -> List[Dict]:
    # Always run universal regex checks (works for all languages)
    issues = universal_security(code)

    # Also run Python-specific AST analysis for Python
    if language.lower() in ("python", "py"):
        try:
            tree = ast.parse(code)
            visitor = SecurityAnalyzerVisitor()
            visitor.visit(tree)
            # Merge, avoid exact duplicate messages
            existing_messages = {i["message"] for i in issues}
            for issue in visitor.issues:
                if issue["message"] not in existing_messages:
                    issues.append(issue)
        except Exception:
            pass  # Syntax error handled by syntax agent
    
    return issues

