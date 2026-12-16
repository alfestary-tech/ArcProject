import arcade

from hitbox import HitBox
from settings import SHOW_PLAYER_HITBOX


class Player:
    def __init__(self, screen_width, builder=None):
        self.radius = 20
        self.coord = [screen_width / 2, self.radius]
        size = (2 * self.radius, 2 * self.radius)
        self.hitbox = HitBox(self.coord, size, size, builder)
        self.vrt_speed = 0
        self.grz_speed = 0
        self.pressed_left = set()
        self.pressed_right = set()
        self.active_jump = False
        self.active_space = False

    def draw(self):
        arcade.draw_circle_filled(*self.coord, self.radius, arcade.color.WHITE)
        if SHOW_PLAYER_HITBOX:
            (left, top), (right, bottom) = self.hitbox.get_coords()
            bounds = arcade.rect.LRBT(left, right, bottom, top)
            arcade.draw_rect_outline(bounds, arcade.color.RED, 1)

    def on_key_press(self, key):
        if key == arcade.key.SPACE:
            self.active_space = True
        if key in (arcade.key.A, arcade.key.LEFT):
            self.pressed_left.add(key)
        elif key in (arcade.key.D, arcade.key.RIGHT):
            self.pressed_right.add(key)

    def on_key_release(self, key):
        if key == arcade.key.SPACE:
            self.active_space = False
        if key in (arcade.key.A, arcade.key.LEFT):
            self.pressed_left.discard(key)
        elif key in (arcade.key.D, arcade.key.RIGHT):
            self.pressed_right.discard(key)

    def update(self, screen_width, walls=None):
        if self.active_space and not self.active_jump:
            self.active_jump = True
            self.vrt_speed = 17

        direction = 0
        if self.pressed_right:
            direction += 1
        if self.pressed_left:
            direction -= 1

        target_speed = 10 * direction
        acceleration = 2
        if direction == 0:
            acceleration = 3

        if self.grz_speed < target_speed:
            self.grz_speed = min(self.grz_speed + acceleration, target_speed)
        elif self.grz_speed > target_speed:
            self.grz_speed = max(self.grz_speed - acceleration, target_speed)

        self.coord[0] += self.hitbox.allowed_step(0, self.grz_speed, walls)
        right_limit = screen_width - self.hitbox.get_right_gran()
        self.coord[0] = min(self.coord[0], right_limit)
        self.coord[0] = max(self.coord[0], self.hitbox.get_left_gran())
        dy = self.hitbox.allowed_step(1, self.vrt_speed, walls)
        self.coord[1] += dy
        if dy != self.vrt_speed:
            self.active_jump = self.vrt_speed > 0
            self.vrt_speed = 0
        elif (
            not self.active_jump
            and self.coord[1] > self.hitbox.get_down_gran()
        ):
            self.active_jump = self.hitbox.allowed_step(1, -1, walls) < 0

        if self.coord[1] < self.hitbox.get_down_gran():
            self.coord[1] = self.hitbox.get_down_gran()
            self.vrt_speed = 0
            self.active_jump = False
        if self.active_jump:
            self.vrt_speed -= 1
