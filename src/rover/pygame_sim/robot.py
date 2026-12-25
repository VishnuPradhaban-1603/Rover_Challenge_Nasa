"""A robot that plans a route with A* and drives along it."""
import math

import pygame


def reconstruct_path(came_from, current):
    path = [current]
    while path[-1] in came_from:
        path.append(came_from[path[-1]])
    path.reverse()
    return path


class Robot:
    def __init__(self, speed, start, end, nodes):
        self.speed = speed
        self.start = start
        self.end = end
        # Exact position; a pygame.Rect only stores whole pixels.
        self.x, self.y = start.p
        self.next_stop = 0
        self.path = self.a_star(nodes)

    def a_star(self, nodes):
        open_nodes = [self.start]
        came_from = {}
        g_score = {node: math.inf for node in nodes}
        f_score = {node: math.inf for node in nodes}
        g_score[self.start] = 0
        f_score[self.start] = math.dist(self.start.p, self.end.p)

        while open_nodes:
            current = min(open_nodes, key=lambda node: f_score[node])
            if current == self.end:
                return reconstruct_path(came_from, current)
            open_nodes.remove(current)
            for neighbor in current.neighbors:
                new_g = g_score[current] + math.dist(current.p, neighbor.p)
                if new_g < g_score[neighbor]:
                    came_from[neighbor] = current
                    g_score[neighbor] = new_g
                    f_score[neighbor] = new_g + math.dist(neighbor.p, self.end.p)
                    if neighbor not in open_nodes:
                        open_nodes.append(neighbor)
        return None

    @property
    def rect(self):
        rect = pygame.Rect(0, 0, 10, 10)
        rect.center = (round(self.x), round(self.y))
        return rect

    def update(self):
        """Drive one frame along the path."""
        distance_left = self.speed
        while self.path and self.next_stop < len(self.path) and distance_left > 0:
            target = self.path[self.next_stop]
            distance = math.dist((self.x, self.y), target.p)
            if distance > distance_left:
                self.x += (target.x - self.x) / distance * distance_left
                self.y += (target.y - self.y) / distance * distance_left
                return
            self.x, self.y = target.p
            self.next_stop += 1
            distance_left -= distance
