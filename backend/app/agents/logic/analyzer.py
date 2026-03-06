import ast
from typing import List, Dict
from .cfg_builder import CFGBuilder


class ASTLogicAnalyzer(ast.NodeVisitor):
    def __init__(self):
        self.issues: List[Dict] = []
        self.return_found_stack = []

    # =====================================================
    # 1️⃣ FUNCTION LEVEL ANALYSIS
    # =====================================================
    def visit_FunctionDef(self, node: ast.FunctionDef):
        found_terminator = False

        for stmt in node.body:
            if found_terminator:
                self.issues.append({
                    "type": "Unreachable Code",
                    "severity": "High",
                    "message": f"Unreachable code detected after return/break in function '{node.name}'."
                })

            if isinstance(stmt, (ast.Return, ast.Raise)):
                found_terminator = True

        self.generic_visit(node)

    # =====================================================
    # 2️⃣ CONSTANT CONDITION DETECTION
    # =====================================================
    def visit_If(self, node: ast.If):

        # Case 1: if True / if False
        if isinstance(node.test, ast.Constant):
            self.issues.append({
                "type": "Constant Condition",
                "severity": "Medium",
                "message": f"If condition always evaluates to {node.test.value}"
            })

        # Case 2: if 5 > 3
        if isinstance(node.test, ast.Compare):
            if self._is_constant_compare(node.test):
                self.issues.append({
                    "type": "Constant Comparison",
                    "severity": "Medium",
                    "message": "Comparison always evaluates to constant result."
                })

        self.generic_visit(node)

    # =====================================================
    # 3️⃣ DIVISION BY ZERO
    # =====================================================
    def visit_BinOp(self, node: ast.BinOp):
        if isinstance(node.op, ast.Div):
            if isinstance(node.right, ast.Constant) and node.right.value == 0:
                self.issues.append({
                    "type": "Division by Zero",
                    "severity": "High",
                    "message": "Division by zero detected."
                })
        self.generic_visit(node)

    # =====================================================
    # 4️⃣ ALWAYS FALSE COMPARISONS
    # =====================================================
    def visit_Compare(self, node: ast.Compare):

        if isinstance(node.left, ast.Constant):
            for comp in node.comparators:
                if isinstance(comp, ast.Constant):
                    if node.left.value != comp.value:
                        self.issues.append({
                            "type": "Always False Comparison",
                            "severity": "Medium",
                            "message": "Comparison always false."
                        })

        self.generic_visit(node)

    # =====================================================
    # 5️⃣ UNREACHABLE AFTER BREAK / CONTINUE
    # =====================================================
    def visit_For(self, node: ast.For):
        self._check_loop_body(node.body)
        self.generic_visit(node)

    def visit_While(self, node: ast.While):
        self._check_loop_body(node.body)
        self.generic_visit(node)

    def _check_loop_body(self, body):
        found_break = False
        for stmt in body:
            if found_break:
                self.issues.append({
                    "type": "Unreachable Code",
                    "severity": "Medium",
                    "message": "Code exists after break/continue inside loop."
                })

            if isinstance(stmt, (ast.Break, ast.Continue)):
                found_break = True

    # =====================================================
    # 6️⃣ HELPER: CONSTANT COMPARE EVALUATION
    # =====================================================
    def _is_constant_compare(self, node: ast.Compare) -> bool:
        if not isinstance(node.left, ast.Constant):
            return False

        for comp in node.comparators:
            if not isinstance(comp, ast.Constant):
                return False

        try:
            # Safely evaluate constant comparison
            return eval(compile(ast.Expression(node), filename="", mode="eval"))
        except Exception:
            return False


# =====================================================
# 7️⃣ CFG INTEGRATION (ADVANCED)
# =====================================================
def build_cfg(code: str):
    tree = ast.parse(code)
    builder = CFGBuilder()
    entry, nodes = builder.build(tree)
    return entry, nodes


# =====================================================
# 8️⃣ MAIN ANALYZE FUNCTION
# =====================================================
async def analyze(code: str):
    tree = ast.parse(code)

    analyzer = ASTLogicAnalyzer()
    analyzer.visit(tree)

    # Optional: build CFG (future scoring / complexity)
    entry, nodes = build_cfg(code)

    return analyzer.issues
