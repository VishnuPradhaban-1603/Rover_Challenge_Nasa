"""A robot that plans a route with A* and drives along it."""
import math

import pygame


def reconstruct_path(came_from, current):
    total_path = [current]
    for current in came_from.keys():
        total_path.insert(0, came_from[current])
    return total_path


class Robot:
    def __init__(self, speed, start, end, nodes):
        self.speed = speed
        self.start = start
        self.end = end
        self.rect = pygame.Rect(start.x, start.y, 10, 10)
        self.count = 0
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
                    f_score[neighbor] = new_g + math.dist(neighbor, self.end.p)
                    if neighbor not in open_nodes:
                        open_nodes.append(neighbor)
        return None

    def update(self):
        if self.path:
            self.move_towards(self.path[self.count])
            self.count += 1

    def move_towards(self, node):
        dx = node.x - self.rect.centerx
        dy = node.y - self.rect.centery
        distance = math.hypot(dx, dy)
        if distance < self.speed or node == self.end:
            return
        self.rect.move_ip(dx / distance * self.speed, dy / distance * self.speed)
