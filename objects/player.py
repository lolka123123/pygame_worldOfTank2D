import pygame
import pymunk
import math
from data.loader import space
from data import colors
from data.loader import balls


from random import randint



class Ball:
    def __init__(self, x, y, vel):
        self.radius = 6
        self.ricochets = 3

        self.mass = 1000
        self.moment = pymunk.moment_for_circle(self.mass, 0, self.radius)
        self.body = pymunk.Body(self.mass, self.moment)
        self.body.position = x, y
        self.body.velocity = vel

        self.shape = pymunk.Circle(self.body, self.radius)
        self.shape.friction = 0
        self.shape.elasticity = 1

        self.shape.collision_type = 1
        self.shape.owner = self

        space.add(self.body, self.shape)

    def draw(self, surface):
        x, y = self.body.position
        pygame.draw.circle(surface, colors.BLACK, (x, y), self.radius)

class Tank:
    def __init__(self, x, y, angle_deg, color, size=1):
        self.force = 1200 * size**2
        self.max_speed = 1000
        self.max_angular_velocity = 3
        friction = 0.6
        elasticity = 0.2


        self.color = color
        self.width, self.height = 40*size, 50*size
        self.mass = 5*(size**2)
        self.moment = pymunk.moment_for_box(self.mass, (self.width, self.height))
        self.body = pymunk.Body(self.mass, self.moment)
        self.body.position = x, y
        self.body.angle = angle_deg * 3.14159 / 180


        self.shape = pymunk.Poly.create_box(self.body, (self.width, self.height))
        self.shape.friction = friction
        self.shape.elasticity = elasticity
        self.shape.collision_type = 3

        shape2_points = [(self.width*0.075, self.height*0.5), (self.width*0.075, self.height*0.7), (-self.width*0.075, self.height*0.7), (-self.width*0.075, self.height*0.5)]
        shape2 = pymunk.Poly(self.body, shape2_points)
        shape2.collision_type = 3
        shape2.friction = friction
        shape2.elasticity = elasticity

        space.add(self.body, self.shape, shape2)

        self.flag = False

    def handle_input(self, keys, controler, previous_keys, touch_screen=set()):
        controler = {'up': (keys[controler['up']] or 'up' in touch_screen),
                     'down': (keys[controler['down']] or 'down' in touch_screen),
                     'left': (keys[controler['left']] or 'left' in touch_screen),
                     'right': (keys[controler['right']] or 'right' in touch_screen),
                     'fire': (keys[controler['fire']] or 'fire' in touch_screen)}

        if controler['up'] and not controler['right'] and not controler['left']:
            self.body.apply_force_at_local_point((0, self.force))
        if controler['down'] and not controler['right'] and not controler['left']:
            self.body.apply_force_at_local_point((0, -self.force))

        if controler['right']:
            self.body.apply_force_at_local_point((-self.force*0.5, 0), (0, self.height))
            self.body.apply_force_at_local_point((self.force*0.5, 0), (0, -self.height))
        if previous_keys[controler['right']] and not controler['right']:
            self.body.angular_velocity = 0
        if controler['left']:
            self.body.apply_force_at_local_point((self.force*0.5, 0), (0, self.height))
            self.body.apply_force_at_local_point((-self.force*0.5, 0), (0, -self.height))
        if previous_keys[controler['left']] and not controler['left']:
            self.body.angular_velocity = 0


        if controler['fire'] and not self.flag:
            direction = pymunk.Vec2d(0, -1).rotated(self.body.angle)  # направление "вперёд"
            pos_front = self.body.position + direction * -42  # точка перед объектом
            balls.append(Ball(pos_front[0], pos_front[1], direction * -500))
            self.flag = True
        elif not controler['fire'] and self.flag:
            self.flag = False


        vel = self.body.velocity  # глобальная скорость
        angle = self.body.angle  # угол поворота

        self.body.angular_velocity = max(-self.max_angular_velocity,
                                         min(self.body.angular_velocity,
                                             self.max_angular_velocity)) * 0.9


        local_x = +math.cos(angle) * vel.x + math.sin(angle) * vel.y  # "вперёд/назад"
        local_y = -math.sin(angle) * vel.x + math.cos(angle) * vel.y  # "влево/вправо"





        local_x *= 0.9
        local_y = max(-self.max_speed, min(local_y, self.max_speed)) * 0.99

        # Преобразуем обратно в глобальные координаты
        new_vx = math.cos(angle) * local_x - math.sin(angle) * local_y
        new_vy = math.sin(angle) * local_x + math.cos(angle) * local_y

        # # Установим новую скорость
        self.body.velocity = new_vx, new_vy



    def draw(self, surface):
        x, y = self.body.position
        width, height = self.width, self.height

        angle_deg = -self.body.angle * 180 / 3.14159
        rect_surf = pygame.Surface((width, height*1.4), pygame.SRCALPHA)
        pygame.draw.rect(rect_surf, self.color, (0, height*0.2, self.width, self.height), border_radius=1)
        pygame.draw.rect(rect_surf, colors.BLACK, (self.width/2-self.width*0.15/2, self.height/2+self.height*0.2, self.width*0.15, self.height*0.8), border_radius=1)
        # pygame.draw.rect(rect_surf, BLACK, (0, 0, self.width, self.height), border_radius=1)
        rotated = pygame.transform.rotate(rect_surf, angle_deg)
        rect = rotated.get_rect(center=(x, y))
        surface.blit(rotated, rect.topleft)
