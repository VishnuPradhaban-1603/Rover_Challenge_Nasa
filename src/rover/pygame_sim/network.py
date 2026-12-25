"""Convert the road graph into screen-sized nodes and edges for pygame."""
from rover.pygame_sim.edge import Edge
from rover.pygame_sim.node import Node


def build_network(graph, width, height):
    """Scale graph to width x height pixels. Returns ({map point: Node}, [Edge])."""
    xs, ys = zip(*graph.nodes)
    min_x, min_y = min(xs), min(ys)
    scale_x = width / (max(xs) - min_x)
    scale_y = height / (max(ys) - min_y)

    nodes = {}
    for i, (x, y) in enumerate(graph.nodes):
        # Screen y grows downwards, map y grows upwards.
        nodes[(x, y)] = Node((x - min_x) * scale_x, height - (y - min_y) * scale_y, i)

    edges = []
    for a, b in graph.edges:
        nodes[a].neighbors.append(nodes[b])
        nodes[b].neighbors.append(nodes[a])
        edges.append(Edge(nodes[a].p, nodes[b].p))
    return nodes, edges
