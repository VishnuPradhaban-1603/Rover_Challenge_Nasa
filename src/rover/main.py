"""Find a route between two points: python -m rover.main"""
import argparse

from rover import config
from rover.graph import add_intersection_nodes, build_graph, load_roads, nearest_node
from rover.pathfinding import bidirectional_a_star, path_length


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--roads", default=config.ROADS_FILE, help="shapefile to load")
    parser.add_argument("--start", nargs=2, type=float, metavar=("X", "Y"), default=config.DEFAULT_START)
    parser.add_argument("--goal", nargs=2, type=float, metavar=("X", "Y"), default=config.DEFAULT_GOAL)
    parser.add_argument("--no-plot", action="store_true", help="print the result without a window")
    args = parser.parse_args(argv)

    roads = load_roads(args.roads)
    graph = build_graph(roads)
    print(f"Added {len(add_intersection_nodes(graph))} intersection nodes")

    start, goal = nearest_node(graph, args.start), nearest_node(graph, args.goal)
    print(f"Start node: {start}\nGoal node: {goal}")

    plot = None
    if not args.no_plot:
        from rover.visualize import SearchPlot
        plot = SearchPlot(roads, start, goal)

    path = bidirectional_a_star(graph, start, goal, on_step=plot.on_step if plot else None)
    if path:
        print(f"Path found: {len(path)} nodes, length {path_length(path):.1f}")
    else:
        print("No path found")
    if plot:
        plot.show_path(path)


if __name__ == "__main__":
    main()
