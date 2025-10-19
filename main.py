import pygame
import pymunk
import pymunk.pygame_util
import math

from data import colors
from data.loader import space, WIDTH, HEIGHT, clock, win, draw_options
from objects.player import Tank
from objects import player


from pymunk.autogeometry import convex_decomposition




def create_wall(x, y, w, h):
    body = pymunk.Body(body_type=pymunk.Body.STATIC)
    body.position = x + w/2, y + h/2
    shape = pymunk.Poly.create_box(body, (w, h))
    shape.friction = 0.7
    shape.elasticity = 1
    shape.collision_type = 2
    space.add(body, shape)
    return shape

def create_ball(x, y):
    mass = 2
    radius = 10
    moment = pymunk.moment_for_circle(mass, 0, radius)
    body = pymunk.Body(mass, moment,body_type=pymunk.Body.DYNAMIC)
    body.position = x, y
    shape = pymunk.Circle(body, radius)

    shape.friction = 0
    shape.elasticity = 1
    space.add(body, shape)
    body.velocity = 1000, 1000

    return body, shape



obstacles = [
    create_wall(0, 0, WIDTH, 20),
    create_wall(WIDTH, 0, WIDTH+200, HEIGHT),
    create_wall(0, HEIGHT, WIDTH, HEIGHT+200),
    create_wall(-200, 0, 200, HEIGHT),

    create_wall(40, 0, 20, 200),
    create_wall(100, 0, 120, 200),

]

# create_ball(400, 300)

controls1 = {"up": pygame.K_w, "down": pygame.K_s, "left": pygame.K_a, "right": pygame.K_d, 'fire': pygame.K_m}
controls2 = {"up": pygame.K_UP, "down": pygame.K_DOWN, "left": pygame.K_LEFT, "right": pygame.K_RIGHT, 'fire': pygame.K_l}


tank1 = Tank(300, 300, -90, colors.RED)
tank2 = Tank(600, 500, 180, colors.YELLOW)



buttons = {
    "left": pygame.Rect(40, 500, 60, 60),
    "right": pygame.Rect(180, 500, 60, 60),
    "up": pygame.Rect(110, 430, 60, 60),
    "down": pygame.Rect(110, 500, 60, 60),
    "fire": pygame.Rect(700, 500, 60, 60),
}

from data.loader import balls


active = set()

previous_keys = pygame.key.get_pressed()


# -----------------------------------------------
CT_BULLET = 1  # collision_type пули
CT_WALL = 2

def _remove_shape(space, shape):
    # снять с физ.мира
    if shape in space.shapes:
        if shape.body in space.bodies:
            space.remove(shape, shape.body)
        else:
            space.remove(shape)
    # снять из вашего списка отрисовки
    owner = getattr(shape, "owner", None)
    if owner is not None:
        owner.alive = False
        try:
            balls.remove(owner)
        except ValueError:
            pass

def bullet_hits_wall(arbiter, space, data):
    # найдём пулю и её shape
    s1, s2 = arbiter.shapes
    bullet_shape = None
    bullet = None
    for s in (s1, s2):
        if getattr(s, "collision_type", 0) == CT_BULLET:
            bullet_shape = s
            bullet = getattr(s, "owner", None)
            break
    if bullet is None:
        return True  # не нашли пулю — ничего не делаем

    bullet.ricochets -= 1
    if bullet.ricochets < 0:
        # второй рикошет — удаляем пулю после шага
        space.add_post_step_callback(_remove_shape, bullet_shape)
        return False   # поглощаем контакт (без отскока на втором ударе)
    return True        # первый удар — даём обычный физический отскок

# РЕГИСТРАЦИЯ обработчика "пуля-стена"
space.on_collision(CT_BULLET, CT_WALL, begin=bullet_hits_wall)


def bullet_remove_on_any(arbiter, space, data):
    # удаляем все шейпы-пули, участвующие в столкновении
    for shp in arbiter.shapes:
        if getattr(shp, "collision_type", 0) == CT_BULLET:
            space.add_post_step_callback(_remove_shape, shp)
    # False — отключить обычную обработку (без отскока/трения)
    return False

# РЕГИСТРАЦИЯ ОБРАБОТЧИКА (wildcard: со всем чем угодно)
space.on_collision(
    CT_BULLET,            # тип A
    CT_BULLET,                 # тип B = None => со всеми типами
    begin=bullet_remove_on_any
)


space.on_collision(
    CT_BULLET,            # тип A
    3,                 # тип B = None => со всеми типами
    begin=bullet_remove_on_any
)
# -----------------------------------------------



running = True
while running:
    dt = clock.tick(60) / 1000
    win.fill(colors.WHITE)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type in [pygame.MOUSEBUTTONDOWN, pygame.MOUSEMOTION]:
            if pygame.mouse.get_pressed()[0]:
                pos = pygame.mouse.get_pos()
                active.clear()
                for name, rect in buttons.items():
                    if rect.collidepoint(pos):
                        active.add(name)
        if event.type == pygame.MOUSEBUTTONUP:
            active.clear()


    keys = pygame.key.get_pressed()

    tank1.handle_input(keys, controls1, previous_keys, active)
    tank2.handle_input(keys, controls2, previous_keys)
    if keys[pygame.K_SPACE]:
        debug = True
    else:
        debug = False




    previous_keys = keys



    space.step(dt)

    tank1.draw(win)
    tank2.draw(win)

    for b in list(balls):  # безопасная итерация
        if b:
            b.draw(win)
        else:
            balls.remove(b)








    for object in obstacles:
        verts = [object.body.local_to_world(v) for v in object.get_vertices()]
        pygame.draw.polygon(win, colors.GRAY, verts)

    if debug:
        space.debug_draw(draw_options)

    for name, rect in buttons.items():
        pygame.draw.rect(win, (200, 200, 200), rect)
        pygame.draw.rect(win, (0, 0, 0), rect, 2)

    pygame.display.flip()

pygame.quit()