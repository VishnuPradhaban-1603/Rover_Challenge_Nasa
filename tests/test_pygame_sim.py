import networkx as nx

from rover.pygame_sim.network import build_network
from rover.pygame_sim.robot import Robot


def make_network():
    """A route (0,0)-(5,0)-(10,10) plus a dead end at (0,10)."""
    graph = nx.Graph([((0, 0), (5, 0)), ((5, 0), (10, 10)), ((0, 0), (0, 10))])
    return build_network(graph, 100, 200)


def test_network_is_scaled_to_the_screen_with_y_flipped():
    nodes, edges = make_network()
    assert nodes[(0, 0)].p == (0, 200)
    assert nodes[(10, 10)].p == (100, 0)
    assert len(edges) == 3


def test_robot_route_skips_dead_ends():
    nodes, _ = make_network()
    robot = Robot(3, nodes[(0, 0)], nodes[(10, 10)], nodes.values())
    assert robot.path == [nodes[(0, 0)], nodes[(5, 0)], nodes[(10, 10)]]


def test_robot_has_no_path_to_an_unconnected_node():
    graph = nx.Graph([((0, 0), (1, 0)), ((5, 5), (6, 5))])
    nodes, _ = build_network(graph, 100, 100)
    robot = Robot(3, nodes[(0, 0)], nodes[(6, 5)], nodes.values())
    assert robot.path is None
    robot.update()  # must not crash


def test_robot_drives_to_the_end_and_stops():
    nodes, _ = make_network()
    end = nodes[(10, 10)]
    robot = Robot(1, nodes[(0, 0)], end, nodes.values())
    for _ in range(1000):
        robot.update()
    assert (robot.x, robot.y) == end.p
    assert robot.rect.center == end.p
