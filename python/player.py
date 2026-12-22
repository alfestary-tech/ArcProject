from functools import cache
from math import ceil, sqrt

import arcade

from dir_path import ASSETS
from hitbox import HitBox
from settings import player_settings


PLAYER_ATTACK_COOLDOWN = player_settings["attack_cooldown"]
PLAYER_ATTACK_DURATION = player_settings["attack_duration"]
PLAYER_ATTACK_RANGE = player_settings["attack_range"]
PLAYER_HIT_PROGRESS = player_settings["hit_progress"]
PLAYER_MAX_HP = player_settings["max_hp"]
PLAYER_SCALE = player_settings["scale"]
PLAYER_SIZE = player_settings["size"]
PLAYER_STOMP_COOLDOWN = player_settings["stomp_cooldown"]
PLAYER_STOMP_DURATION = player_settings["stomp_duration"]
PLAYER_STOMP_HEIGHT = player_settings["stomp_height"]
PLAYER_STOMP_MIN_OVERLAP = player_settings["stomp_min_overlap"]
PLAYER_WINDUP = player_settings["windup"]
SHOW_PLAYER_ATTACK_HITBOX = player_settings["show_attack_hitbox"]
SHOW_PLAYER_HITBOX = player_settings["show_hitbox"]


SPRITES = f"{ASSETS}/sprites/ash"
FRAME_COUNT = 24
JUMP_SPEED = 17
HIT_TIME = PLAYER_WINDUP + PLAYER_ATTACK_DURATION * PLAYER_HIT_PROGRESS
ATTACK_END = PLAYER_WINDUP + PLAYER_ATTACK_DURATION


# Загружает и сохраняет в памяти кадры движения и атак героя.
@cache
def load_animations():
    idle = arcade.load_texture(f"{SPRITES}/ash.png")
    animations = {
        ("idle", "right"): [idle],
        ("idle", "left"): [idle.flip_left_right()],
    }
    actions = ("run", "jump", "jump_move", "fall", "fall_move", "attack", "stomp")
    for action in actions:
        for side in ("left", "right"):
            folder = f"{SPRITES}/{action}/{side}"
            animations[action, side] = [
                arcade.load_texture(f"{folder}/{number:02d}.png")
                for number in range(1, FRAME_COUNT + 1)
            ]
    return animations


class Player:
    # Задаёт точку старта, создаёт хитбокс и загружает анимации героя.
    def __init__(self, screen_width, builder=None, spawn_x=None):
        if spawn_x is None:
            spawn_x = screen_width / 2
        self.spawn = (spawn_x, PLAYER_SIZE[1] / 2)
        self.coord = list(self.spawn)
        self.hitbox = HitBox(self.coord, PLAYER_SIZE, PLAYER_SIZE, builder)
        self.animations = load_animations()
        self.respawn()

    # Возвращает героя на старт и сбрасывает здоровье, движение и таймеры.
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
        self.attack_time = None
        self.cooldown = 0.0
        self.previous_x = self.coord[0]
        self.previous_bottom = self.coord[1] - self.hitbox.get_down_gran()
        self.stomp_time = 0.0
        self.stomp_cooldown = 0.0
        self.bounce_top = None

    # Проверяет готовность удара сверху и перекрытие граней при падении.
    def lands_on(self, bounds):
        if self.stomp_cooldown > 0.000001:
            return False
        (left, _), (right, bottom) = self.hitbox.get_coords()
        if not bottom <= bounds.top < self.previous_bottom:
            return False
        fall = self.previous_bottom - bottom
        progress = (self.previous_bottom - bounds.top) / fall
        dx = self.coord[0] - self.previous_x
        offset = dx * (1 - progress)
        overlap_left = max(left - offset, bounds.left)
        overlap_right = min(right - offset, bounds.right)
        required = (right - left) * PLAYER_STOMP_MIN_OVERLAP
        return overlap_right - overlap_left >= required

    # Запускает удар вниз, отскок от рыцаря и перезарядку.
    def stomp(self, bounds):
        self.coord[1] = bounds.top + self.hitbox.get_down_gran()
        self.previous_bottom = bounds.top
        self.attack_time = None
        self.stomp_time = PLAYER_STOMP_DURATION
        self.stomp_cooldown = PLAYER_STOMP_COOLDOWN
        self.stomp_side = "right" if bounds.x >= self.coord[0] else "left"
        self.active_jump = True
        self.bounce_top = self.coord[1] + PLAYER_STOMP_HEIGHT
        self.vrt_speed = ceil((sqrt(1 + 8 * PLAYER_STOMP_HEIGHT) - 1) / 2)

    # Начинает доступный удар клинком и останавливает движение по X.
    def start_attack(self):
        if self.stomp_time > 0:
            return
        if self.attack_time is not None or self.cooldown > 0.000001:
            return
        self.attack_time = 0.0
        self.cooldown = PLAYER_ATTACK_COOLDOWN
        self.grz_speed = 0

    # Обновляет таймеры атак и сообщает, когда проверять удар клинком.
    def advance_attack(self, delta_time):
        self.cooldown = max(0.0, self.cooldown - delta_time)
        self.stomp_time = max(0.0, self.stomp_time - delta_time)
        self.stomp_cooldown = max(0.0, self.stomp_cooldown - delta_time)
        if self.attack_time is None:
            return False
        previous = self.attack_time
        self.attack_time += delta_time
        strike = previous < HIT_TIME <= self.attack_time
        if self.attack_time >= ATTACK_END:
            self.attack_time = None
        return strike

    # Вычисляет зону удара клинком в сторону взгляда героя.
    def attack_bounds(self):
        (left, top), (right, bottom) = self.hitbox.get_coords()
        reach = PLAYER_SIZE[0] * PLAYER_ATTACK_RANGE
        x = right if self.side == "right" else left - reach
        return arcade.rect.LBWH(x, bottom, reach, top - bottom)

    # Проверяет, может ли герой достать рыцаря ударом перед собой.
    def in_strike_range(self, enemy):
        bounds = self.attack_bounds()
        body = enemy.collision_bounds()
        if body.bottom >= bounds.top or body.top <= bounds.bottom:
            return False
        if self.side == "right":
            return enemy.center_x >= self.coord[0] and body.left <= bounds.right
        return enemy.center_x <= self.coord[0] and body.right >= bounds.left

    # Рисует героя в покое, при беге, прыжке или падении.
    def draw_movement(self):
        texture = self.animations[self.action, self.side][self.frame]
        x, y = self.coord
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

    # Выбирает кадр замаха, выпада или возврата клинка по таймеру.
    def attack_frame(self):
        time = self.attack_time
        if time < PLAYER_WINDUP:
            return int(12 * time / PLAYER_WINDUP)
        if time < HIT_TIME:
            progress = (time - PLAYER_WINDUP) / (HIT_TIME - PLAYER_WINDUP)
            return 12 + int(4 * progress)
        progress = (time - HIT_TIME) / (ATTACK_END - HIT_TIME)
        return min(23, 16 + int(8 * progress))

    # Рисует выбранный спрайт обычного удара или удара вниз.
    def draw_attack(self, action, side, frame):
        texture = self.animations[action, side][frame]
        scale = PLAYER_SCALE / 4
        rect = arcade.rect.XYWH(
            *self.coord, texture.width * scale, texture.height * scale
        )
        arcade.draw_texture_rect(texture, rect)

    # Выбирает, как отрисовать героя и какие хитбоксы показать.
    def draw(self):
        if self.stomp_time > 0:
            progress = 1 - self.stomp_time / PLAYER_STOMP_DURATION
            frame = min(FRAME_COUNT - 1, int(progress * FRAME_COUNT))
            self.draw_attack("stomp", self.stomp_side, frame)
        elif self.attack_time is None:
            self.draw_movement()
        else:
            if SHOW_PLAYER_ATTACK_HITBOX:
                bounds = self.attack_bounds()
                color = (90, 195, 255)
                if self.attack_time >= HIT_TIME:
                    color = (65, 255, 170)
                arcade.draw_rect_filled(bounds, (*color, 85))
                arcade.draw_rect_outline(bounds, color, 2)
            self.draw_attack("attack", self.side, self.attack_frame())
        if SHOW_PLAYER_HITBOX:
            (left, top), (right, bottom) = self.hitbox.get_coords()
            bounds = arcade.rect.LRBT(left, right, bottom, top)
            arcade.draw_rect_outline(bounds, arcade.color.RED, 1)

    # Запоминает нажатые клавиши движения и прыжка.
    def on_key_press(self, key):
        if key == arcade.key.SPACE:
            self.active_space = True
        if key in (arcade.key.A, arcade.key.LEFT):
            self.pressed_left.add(key)
        elif key in (arcade.key.D, arcade.key.RIGHT):
            self.pressed_right.add(key)

    # Убирает отпущенную клавишу из активных команд героя.
    def on_key_release(self, key):
        if key == arcade.key.SPACE:
            self.active_space = False
        if key in (arcade.key.A, arcade.key.LEFT):
            self.pressed_left.discard(key)
        elif key in (arcade.key.D, arcade.key.RIGHT):
            self.pressed_right.discard(key)

    # Определяет направление взгляда, состояние движения и кадр.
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

    # Рассчитывает движение, прыжок и отскок с учётом столкновений.
    def update(self, screen_width, walls=None):
        self.previous_x = self.coord[0]
        self.previous_bottom = self.coord[1] - self.hitbox.get_down_gran()
        if self.active_space and not self.active_jump:
            self.active_jump = True
            self.vrt_speed = JUMP_SPEED

        direction = 0
        if self.attack_time is None and self.pressed_right:
            direction += 1
        if self.attack_time is None and self.pressed_left:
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
        if self.bounce_top is not None:
            self.vrt_speed = min(self.vrt_speed, self.bounce_top - self.coord[1])
        dy = self.hitbox.allowed_step(1, self.vrt_speed, walls)
        self.coord[1] += dy
        if dy != self.vrt_speed:
            self.bounce_top = None
            self.active_jump = self.vrt_speed > 0
            self.vrt_speed = 0
        elif self.bounce_top is not None and self.coord[1] >= self.bounce_top:
            self.bounce_top = None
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
        self.update_animation(self.coord[0] - self.previous_x)
