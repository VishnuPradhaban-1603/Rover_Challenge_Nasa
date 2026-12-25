"""Bidirectional A* search. No plotting here: pass on_step to watch it run."""
import heapq
import math
from dataclasses import dataclass


@dataclass(frozen=True)
class SearchStep:
    """The node each side just explored, with its G and H scores."""
    forward_node: tuple
    forward_g: float
    forward_h: float
    backward_node: tuple
    backward_g: float
    backward_h: float


def path_length(path):
    return sum(math.dist(a, b) for a, b in zip(path, path[1:]))


def bidirectional_a_star(graph, start, goal, on_step=None):
    """Return a list of nodes from start to goal, or None if there is no path."""
    fwd_open, bwd_open = [(0, start)], [(0, goal)]
    fwd_g, bwd_g = {start: 0}, {goal: 0}
    fwd_parent, bwd_parent = {}, {}

    while fwd_open and bwd_open:
        _, fwd_node = heapq.heappop(fwd_open)
        _, bwd_node = heapq.heappop(bwd_open)
        if on_step:
            on_step(SearchStep(
                fwd_node, fwd_g[fwd_node], math.dist(fwd_node, goal),
                bwd_node, bwd_g[bwd_node], math.dist(bwd_node, start),
            ))

        meetings = _expand(graph, fwd_node, goal, fwd_open, fwd_g, fwd_parent, bwd_g)
        meetings += _expand(graph, bwd_node, start, bwd_open, bwd_g, bwd_parent, fwd_g)
        if meetings:
            _, meeting_node = min(meetings)
            return _join_paths(meeting_node, fwd_parent, bwd_parent)
    return None


def _expand(graph, node, target, open_heap, g, parent, other_g):
    """Explore node's neighbours. Returns (route length, node) where the sides meet."""
    meetings = []
    for neighbor in graph.neighbors(node):
        new_g = g[node] + graph[node][neighbor]["weight"]
        if new_g < g.get(neighbor, math.inf):
            g[neighbor] = new_g
            parent[neighbor] = node
            heapq.heappush(open_heap, (new_g + math.dist(neighbor, target), neighbor))
            if neighbor in other_g:
                meetings.append((new_g + other_g[neighbor], neighbor))
    return meetings


def _join_paths(meeting_node, fwd_parent, bwd_parent):
    path = [meeting_node]
    while path[-1] in fwd_parent:
        path.append(fwd_parent[path[-1]])
    path.reverse()
    while path[-1] in bwd_parent:
        path.append(bwd_parent[path[-1]])
    return path
