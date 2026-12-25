import math

import geopandas as gpd
import networkx as nx
import pytest
from shapely.geometry import LineString

from rover import config
from rover.graph import (add_intersection_nodes, build_graph, load_roads, nearest_node,
                         segment_intersection)


def graph_of(*lines):
    return build_graph(gpd.GeoDataFrame(geometry=[LineString(line) for line in lines]))


def test_build_graph_uses_segment_length_as_weight():
    graph = graph_of([(0, 0), (3, 4), (3, 5)])
    assert graph.number_of_nodes() == 3
    assert graph[(0, 0)][(3, 4)]["weight"] == 5


def test_segment_intersection():
    assert segment_intersection((0, 0), (2, 2), (0, 2), (2, 0)) == (1, 1)
    assert segment_intersection((0, 0), (1, 0), (0, 1), (1, 1)) is None  # parallel
    assert segment_intersection((0, 0), (1, 1), (5, 0), (5, 9)) is None  # apart


def test_crossing_roads_become_connected():
    graph = graph_of([(0, 0), (2, 2)], [(0, 2), (2, 0)])
    assert add_intersection_nodes(graph) == [(1, 1)]
    assert graph.degree((1, 1)) == 4
    assert not graph.has_edge((0, 0), (2, 2))
    assert nx.shortest_path_length(graph, (0, 0), (2, 0), weight="weight") == pytest.approx(2 * math.sqrt(2))


def test_road_crossed_twice_is_split_in_order():
    graph = graph_of([(0, 0), (9, 0)], [(3, -1), (3, 1)], [(6, -1), (6, 1)])
    add_intersection_nodes(graph)
    assert nx.shortest_path(graph, (0, 0), (9, 0)) == [(0, 0), (3, 0), (6, 0), (9, 0)]


def test_t_junction_connects_to_the_existing_node():
    graph = graph_of([(0, 0), (4, 0)], [(2, 0), (2, 3)])
    assert add_intersection_nodes(graph) == []
    assert graph.degree((2, 0)) == 3


def test_bend_in_a_road_is_not_a_crossing():
    bend = (0.12345678901, 0.98765432109)
    graph = graph_of([(0, 0), bend, (1, 0.3)])
    assert add_intersection_nodes(graph) == []
    assert graph.number_of_nodes() == 3


def test_nearest_node():
    assert nearest_node(graph_of([(0, 0), (10, 0)]), (8, 1)) == (10, 0)


def test_real_road_data_has_a_route():
    graph = build_graph(load_roads(config.ROADS_FILE))
    length_before = graph.size(weight="weight")
    add_intersection_nodes(graph)
    assert graph.size(weight="weight") == pytest.approx(length_before, rel=1e-6)
    start = nearest_node(graph, config.DEFAULT_START)
    goal = nearest_node(graph, config.DEFAULT_GOAL)
    assert nx.has_path(graph, start, goal)
