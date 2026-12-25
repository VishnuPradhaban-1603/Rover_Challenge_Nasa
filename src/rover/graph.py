"""Load road data and turn it into a graph. Nodes are (x, y) tuples."""
import math

import geopandas as gpd
import networkx as nx
from shapely.geometry import LineString


def load_roads(path):
    return gpd.read_file(path)


def build_graph(roads):
    """Make every point on a road a node and every road segment an edge."""
    graph = nx.Graph()
    for geom in roads.geometry:
        if isinstance(geom, LineString):
            coords = list(geom.coords)
            for p1, p2 in zip(coords, coords[1:]):
                graph.add_edge(p1, p2, weight=math.dist(p1, p2))
    return graph


def segment_intersection(a1, a2, b1, b2):
    """Return the point where segments a1-a2 and b1-b2 cross, or None."""
    def ccw(p1, p2, p3):
        return (p3[1] - p1[1]) * (p2[0] - p1[0]) > (p2[1] - p1[1]) * (p3[0] - p1[0])

    if ccw(a1, b1, b2) == ccw(a2, b1, b2) or ccw(a1, a2, b1) == ccw(a1, a2, b2):
        return None
    x1, y1 = a1
    x2, y2 = a2
    x3, y3 = b1
    x4, y4 = b2
    denom = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    if denom == 0:
        return None
    px = ((x1 * y2 - y1 * x2) * (x3 - x4) - (x1 - x2) * (x3 * y4 - y3 * x4)) / denom
    py = ((x1 * y2 - y1 * x2) * (y3 - y4) - (y1 - y2) * (x3 * y4 - y3 * x4)) / denom
    return (round(px, 6), round(py, 6))


def add_intersection_nodes(graph):
    """Add a node wherever two roads cross. Returns the new nodes."""
    edges = list(graph.edges)
    new_nodes = set()
    for i, (p1, p2) in enumerate(edges):
        for q1, q2 in edges[i + 1:]:
            point = segment_intersection(p1, p2, q1, q2)
            if point and point not in graph:
                new_nodes.add(point)
    graph.add_nodes_from(new_nodes)
    return list(new_nodes)


def nearest_node(graph, point):
    return min(graph.nodes, key=lambda node: math.dist(node, point))
