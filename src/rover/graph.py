"""Load road data and turn it into a graph. Nodes are (x, y) tuples."""
import math

import geopandas as gpd
import networkx as nx
from shapely import STRtree
from shapely.geometry import LineString

TOLERANCE = 1e-6  # points closer than this (in map units) count as the same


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
    """Return the point where segments a1-a2 and b1-b2 meet, or None.

    If they meet at an existing endpoint, that exact endpoint is returned.
    Parallel segments return None.
    """
    ax, ay = a2[0] - a1[0], a2[1] - a1[1]
    bx, by = b2[0] - b1[0], b2[1] - b1[1]
    denom = ax * by - ay * bx
    if denom == 0:
        return None
    dx, dy = b1[0] - a1[0], b1[1] - a1[1]
    t = (dx * by - dy * bx) / denom  # position along a: 0 is a1, 1 is a2
    u = (dx * ay - dy * ax) / denom  # position along b
    point = (a1[0] + t * ax, a1[1] + t * ay)
    for endpoint in (a1, a2, b1, b2):
        if math.dist(point, endpoint) <= TOLERANCE:
            point = endpoint
            break
    on_a = 0 <= t <= 1 or point in (a1, a2)
    on_b = 0 <= u <= 1 or point in (b1, b2)
    return point if on_a and on_b else None


def add_intersection_nodes(graph):
    """Connect roads wherever they cross, by splitting both at the crossing.

    Returns the newly created nodes. Bridges can't be told apart from
    crossings in this data, so they are connected too.
    """
    edges = list(graph.edges)
    lines = [LineString(edge) for edge in edges]
    splits = {}  # edge -> points to split it at
    new_nodes = set()

    # The tree finds edges that are close together, so we don't compare every pair.
    for i, j in STRtree(lines).query(lines, predicate="dwithin", distance=TOLERANCE).T:
        if i >= j:
            continue
        point = segment_intersection(*edges[i], *edges[j])
        if point is None:
            continue
        for edge in (edges[i], edges[j]):
            if point not in edge:
                splits.setdefault(edge, set()).add(point)
        if point not in graph:
            new_nodes.add(point)

    for (start, end), points in splits.items():
        graph.remove_edge(start, end)
        chain = [start, *sorted(points, key=lambda p: math.dist(start, p)), end]
        for p1, p2 in zip(chain, chain[1:]):
            graph.add_edge(p1, p2, weight=math.dist(p1, p2))
    return list(new_nodes)


def nearest_node(graph, point):
    return min(graph.nodes, key=lambda node: math.dist(node, point))
