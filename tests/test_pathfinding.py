import math
import random

import networkx as nx
import pytest

from rover.pathfinding import bidirectional_a_star, path_length


def random_graph(seed):
    rng = random.Random(seed)
    points = [(rng.random(), rng.random()) for _ in range(30)]
    graph = nx.Graph()
    for p in points:
        for q in sorted(points, key=lambda q: math.dist(p, q))[1:4]:
            graph.add_edge(p, q, weight=math.dist(p, q))
    return graph, points[0], points[1]


def test_finds_the_shortest_path():
    """Compare with networkx on many random graphs, connected or not."""
    for seed in range(300):
        graph, start, goal = random_graph(seed)
        path = bidirectional_a_star(graph, start, goal)
        if not nx.has_path(graph, start, goal):
            assert path is None
            continue
        assert path[0] == start and path[-1] == goal
        assert nx.is_path(graph, path)
        best = nx.shortest_path_length(graph, start, goal, weight="weight")
        assert path_length(path) == pytest.approx(best), f"seed {seed}"


def test_no_path_returns_none():
    graph = nx.Graph()
    graph.add_edge((0, 0), (1, 0), weight=1)
    graph.add_edge((5, 0), (6, 0), weight=1)
    assert bidirectional_a_star(graph, (0, 0), (6, 0)) is None


def test_start_equals_goal():
    graph, start, _ = random_graph(0)
    assert bidirectional_a_star(graph, start, start) == [start]


def test_on_step_reports_progress():
    graph, start, goal = random_graph(0)
    steps = []
    bidirectional_a_star(graph, start, goal, on_step=steps.append)
    assert steps[0].forward_node == start and steps[0].backward_node == goal
