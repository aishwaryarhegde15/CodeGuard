import ast
from typing import Dict
from .cfg_node import CFGNode


class CFGBuilder(ast.NodeVisitor):
    def __init__(self):
        self.nodes: Dict[int, CFGNode] = {}
        self.current = None
        self.counter = 0

    def new_node(self, ast_node=None):
        node = CFGNode(self.counter, ast_node)
        self.nodes[self.counter] = node
        self.counter += 1
        return node

    def build(self, tree):
        entry = self.new_node()
        self.current = entry
        self.visit(tree)
        return entry, self.nodes

    def visit_If(self, node):
        cond_node = self.new_node(node)
        self.current.connect(cond_node)

        prev = self.current
        self.current = cond_node

        for stmt in node.body:
            self.visit(stmt)

        if node.orelse:
            else_node = self.new_node()
            prev.connect(else_node)
            self.current = else_node
            for stmt in node.orelse:
                self.visit(stmt)

    def visit_While(self, node):
        loop_node = self.new_node(node)
        self.current.connect(loop_node)

        self.current = loop_node
        for stmt in node.body:
            self.visit(stmt)

        # back edge (loop)
        self.current.connect(loop_node)

    def visit_Return(self, node):
        return_node = self.new_node(node)
        self.current.connect(return_node)
        self.current = return_node
