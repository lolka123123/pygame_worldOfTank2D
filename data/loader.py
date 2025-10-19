import pygame
import pymunk
import pymunk.pygame_util

pygame.init()
WIDTH, HEIGHT = 800, 600
win = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()


space = pymunk.Space()
space.gravity = 0, 0
# space.damping = 0.99
draw_options = pymunk.pygame_util.DrawOptions(win)




balls = []