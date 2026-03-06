import ast


class BigOEstimator(ast.NodeVisitor):
    def __init__(self):
        self.max_loop_depth = 0
        self.current_depth = 0
        self.recursive = False
        self.function_name = None

    def visit_For(self, node):
        self.current_depth += 1
        self.max_loop_depth = max(self.max_loop_depth, self.current_depth)
        self.generic_visit(node)
        self.current_depth -= 1

    visit_While = visit_For

    def visit_FunctionDef(self, node):
        self.function_name = node.name
        self.generic_visit(node)

    def visit_Call(self, node):
        if isinstance(node.func, ast.Name):
            if node.func.id == self.function_name:
                self.recursive = True
        self.generic_visit(node)

    def estimate(self):
        if self.recursive:
            return "O(2^n)"

        if self.max_loop_depth == 0:
            return "O(1)"
        if self.max_loop_depth == 1:
            return "O(n)"
        if self.max_loop_depth == 2:
            return "O(n^2)"
        return "O(n^k)"
