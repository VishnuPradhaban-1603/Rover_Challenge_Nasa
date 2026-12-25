class Node:
    def __init__(self, x, y, node_id):
        self.x = x
        self.y = y
        self.node_id = node_id
        self.neighbors = []

    @property
    def p(self):
        return (self.x, self.y)

    def __repr__(self):
        return f"Node({self.node_id}, {self.x:.1f}, {self.y:.1f})"
