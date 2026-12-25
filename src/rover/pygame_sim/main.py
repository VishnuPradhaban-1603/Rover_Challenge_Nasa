"""Watch a robot drive the route: python -m rover.pygame_sim.main"""
import pygame

from rover import config
from rover.graph import add_intersection_nodes, build_graph, load_roads, nearest_node
from rover.pygame_sim.network import build_network
from rover.pygame_sim.robot import Robot

HEIGHT = 900
WIDTH = int(10460 / 13115 * HEIGHT)
WHITE, ROAD_BLUE, ROBOT_BROWN = (255, 255, 255), (173, 216, 230), (50, 30, 30)


def draw(screen, edges, robot):
    screen.fill(WHITE)
    for edge in edges:
        pygame.draw.line(screen, ROAD_BLUE, edge.p1, edge.p2, 2)
    pygame.draw.rect(screen, ROBOT_BROWN, robot.rect)
    pygame.display.flip()


def main():
    graph = build_graph(load_roads(config.ROADS_FILE))
    add_intersection_nodes(graph)
    nodes, edges = build_network(graph, WIDTH, HEIGHT)
    start = nodes[nearest_node(graph, config.DEFAULT_START)]
    end = nodes[nearest_node(graph, config.DEFAULT_GOAL)]
    robot = Robot(2, start, end, nodes.values())
    if robot.path is None:
        print("No path found")
        return

    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    clock = pygame.time.Clock()
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
        robot.update()
        draw(screen, edges, robot)
        clock.tick(60)
    pygame.quit()


if __name__ == "__main__":
    main()
