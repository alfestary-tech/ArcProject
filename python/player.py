from functools import cache

import arcade

from hitbox import HitBox
from settings import (
    ASSETS,
    PLAYER_MAX_HP,
    PLAYER_SCALE,
    PLAYER_SIZE,
    SHOW_PLAYER_HITBOX,
)


SPRITES = f"{ASSETS}/sprites/ash"
FRAME_COUNT = 24
JUMP_SPEED = 17


@cache
def load_animations():
    idle = arcade.load_texture(f"{SPRITES}/ash.png")
    animations = {
        ("idle", "right"): [idle],
        ("idle", "left"): [idle.flip_left_right()],
    }
    for action in ("run", "jump", "jump_move", "fall", "fall_move"):
        for side in ("left", "right"):
            folder = f"{SPRITES}/{action}/{side}"
            animations[action, side] = [
                arcade.load_texture(f"{folder}/{number:02d}.png")
                for number in range(1, FRAME_COUNT + 1)
            ]
    return animations


class Player:
    def __init__(self, screen_width, builder=None, spawn_x=None):
        if spawn_x is None:
            spawn_x = screen_width / 2
        self.spawn = (spawn_x, PLAYER_SIZE[1] / 2)
        self.coord = list(self.spawn)
        self.hitbox = HitBox(self.coord, PLAYER_SIZE, PLAYER_SIZE, builder)
        self.animations = load_animations()
        self.respawn()

    def respawn(self):
        self.hp = PLAYER_MAX_HP
        self.coord[:] = self.spawn
        self.action = "idle"
        self.side = "right"
        self.frame = 0
        self.vrt_speed = 0
        self.grz_speed = 0
        self.pressed_left = set()
        self.pressed_right = set()
        self.active_jump = False
        self.active_space = False

    def draw(self):
        texture = self.animations[self.action, self.side][self.frame]
        x, y = self.coord
        # У портрета и кадров анимации разные поля вокруг персонажа.
        if self.action == "idle":
            height = 41.6 * PLAYER_SCALE
            offset = 3 * PLAYER_SCALE
        else:
            height = 48 * PLAYER_SCALE
            offset = 2 * PLAYER_SCALE
        if self.side == "right":
            x -= offset
        else:
            x += offset
        width = height * texture.width / texture.height
        rect = arcade.rect.XYWH(x, y, width, height)
        arcade.draw_texture_rect(texture, rect)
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

    def update_animation(self, dx):
        if dx > 0:
            self.side = "right"
        elif dx < 0:
            self.side = "left"

        if self.active_jump:
            # Фаза полёта сохраняется при смене направления в воздухе.
            if self.vrt_speed >= 0:
                self.action = "jump"
                progress = JUMP_SPEED - self.vrt_speed - 1
            else:
                self.action = "fall"
                progress = -self.vrt_speed - 1
            if dx:
                self.action += "_move"
            frame = round(progress * (FRAME_COUNT - 1) / (JUMP_SPEED - 1))
            self.frame = min(FRAME_COUNT - 1, frame)
        elif dx:
            if self.action == "run":
                self.frame = (self.frame + 1) % FRAME_COUNT
            else:
                self.frame = 0
            self.action = "run"
        else:
            self.action = "idle"
            self.frame = 0

    def update(self, screen_width, walls=None):
        previous_x = self.coord[0]
        if self.active_space and not self.active_jump:
            self.active_jump = True
            self.vrt_speed = JUMP_SPEED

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
        self.update_animation(self.coord[0] - previous_x)
