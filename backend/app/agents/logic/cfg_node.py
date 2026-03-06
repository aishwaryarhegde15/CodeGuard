class CFGNode:
    def __init__(self, id, ast_node=None):
        self.id = id
        self.ast_node = ast_node
        self.edges = []

    def connect(self, other):
        self.edges.append(other)
