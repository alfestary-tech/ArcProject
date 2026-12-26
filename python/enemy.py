from functools import cache

import arcade

from dir_path import ASSETS
from settings import enemy_settings, player_settings


ENEMY_ATTACK_COOLDOWN = enemy_settings["attack_cooldown"]
ENEMY_ATTACK_DURATION = enemy_settings["attack_duration"]
ENEMY_ATTACK_RANGE = enemy_settings["attack_range"]
ENEMY_DEATH_DURATION = enemy_settings["death_duration"]
ENEMY_MAX_HP = enemy_settings["max_hp"]
ENEMY_SIZE_RATIO = enemy_settings["size_ratio"]
ENEMY_WINDUP = enemy_settings["windup"]
PLAYER_SIZE = player_settings["size"]


SPRITES = f"{ASSETS}/ruin_knight"
SPRITE_HEIGHT = 53  # Высота фигуры без прозрачных полей.
WALK_FRAMES = 6
IDLE_FRAMES = 4
ATTACK_FRAMES = 24
DEATH_FRAMES = 4
HIT_TIME = ENEMY_WINDUP + ENEMY_ATTACK_DURATION / 3
ATTACK_END = ENEMY_WINDUP + ENEMY_ATTACK_DURATION
FRAME_DURATION = 0.12
ENEMY_WIDTH = PLAYER_SIZE[0] * ENEMY_SIZE_RATIO
ENEMY_HEIGHT = PLAYER_SIZE[1] * ENEMY_SIZE_RATIO


# Готовит общий набор текстур для всех действий и направлений рыцарей.
@cache
def load_frames():
    """Загружаем общие кадры для всех рыцарей один раз."""
    frames = {}
    for side in ("right", "left"):
        suffix = "_left" if side == "left" else ""
        for action, count in (
            ("walk", WALK_FRAMES),
            ("idle", IDLE_FRAMES),
            ("death", DEATH_FRAMES),
        ):
            frames[side, action] = [
                arcade.load_texture(f"{SPRITES}/{action}_{i}{suffix}.png")
                for i in range(count)
            ]
        frames[side, "attack"] = [
            arcade.load_texture(f"{SPRITES}/attack/{side}/{i:02d}.png")
            for i in range(1, ATTACK_FRAMES + 1)
        ]
    return frames


class RuinKnight(arcade.Sprite):
    """Обычный противник, патрулирующий выбранную платформу."""

    display_name = "Рыцарь"
    max_hp = ENEMY_MAX_HP
    hit_time = HIT_TIME
    body_width = ENEMY_WIDTH
    body_height = ENEMY_HEIGHT
    sprite_height = SPRITE_HEIGHT
    get_frames = staticmethod(load_frames)

    # Размещает рыцаря на платформе и задаёт границы патруля.
    def __init__(self, platform, patrol_speed=63):
        self.frames = self.get_frames()
        super().__init__(self.frames["right", "idle"][0])
        self.hp = self.max_hp

        (left, _), (right, top) = platform
        self.scale = self.body_height / self.sprite_height
        half_width = self.body_width / 2
        self.left_limit = left + half_width
        self.right_limit = right - half_width
        self.center_x = (self.left_limit + self.right_limit) / 2
        self.platform_left = left
        self.platform_right = right
        self.platform_top = top
        self.center_y = top + self.body_height / 2
        self.facing = 1
        self.patrol_speed = patrol_speed
        self.animation_time = 0.0

        self.attack_time = None
        self.cooldown = 0.0

    # Проверяет, стоит ли герой на платформе этого рыцаря.
    def player_on_platform(self, player):
        (left, _), (right, bottom) = player.hitbox.get_coords()
        return (
            not player.active_jump
            and bottom == self.platform_top
            and left < self.platform_right
            and right > self.platform_left
        )

    # Управляет патрулём, преследованием героя и атакой рыцаря.
    def update(self, delta_time=1 / 60, player=None):
        """Возвращает True только в момент успешного удара."""
        self.cooldown = max(0.0, self.cooldown - delta_time)
        if self.attack_time is not None:
            return self.advance_attack(delta_time, player)

        step = self.patrol_speed * delta_time
        if player is not None and self.player_on_platform(player):
            dx = player.coord[0] - self.center_x
            if dx:
                self.facing = 1 if dx > 0 else -1
            gap = abs(dx) - self.body_width / 2 - player.hitbox.get_left_gran()
            if gap <= 0.000001:
                if self.cooldown <= 0.000001:
                    self.attack_time = 0.0
                    self.cooldown = ENEMY_ATTACK_COOLDOWN
                    self.update_texture("attack", 0)
                else:
                    self.update_texture("idle", 0)
                return False
            step = min(step, gap)

        self.center_x += self.facing * step
        if self.center_x >= self.right_limit:
            self.center_x = self.right_limit
            self.facing = -1
        elif self.center_x <= self.left_limit:
            self.center_x = self.left_limit
            self.facing = 1

        self.animation_time += delta_time
        frame = int(self.animation_time / FRAME_DURATION) % WALK_FRAMES
        self.update_texture("walk", frame)
        return False

    # Продвигает таймер атаки и проверяет попадание в момент удара.
    def advance_attack(self, delta_time, player):
        previous = self.attack_time
        self.attack_time += delta_time
        hit = (
            previous < HIT_TIME <= self.attack_time
            and player is not None
            and self.in_strike_range(player)
        )
        if self.attack_time >= ATTACK_END:
            self.attack_time = None
            self.update_texture("idle", 0)
        else:
            self.update_texture("attack", self.attack_frame())
        return hit

    # Выбирает номер кадра по времени, прошедшему с начала атаки.
    def attack_frame(self):
        # Первые 15 кадров — подготовка, на 19-м кулак достигает цели.
        time = self.attack_time
        if time < ENEMY_WINDUP:
            return int(15 * time / ENEMY_WINDUP)
        if time < HIT_TIME:
            progress = (time - ENEMY_WINDUP) / (HIT_TIME - ENEMY_WINDUP)
            return 15 + int(3 * progress)
        progress = (time - HIT_TIME) / (ATTACK_END - HIT_TIME)
        return min(ATTACK_FRAMES - 1, 18 + int(6 * progress))

    # Прерывает атаку и переключает рыцаря на первый кадр смерти.
    def start_death(self):
        self.attack_time = None
        self.animation_time = 0.0
        self.update_texture("death", 0)

    # Меняет кадры падения и постепенно скрывает погибшего рыцаря.
    def advance_death(self, delta_time):
        """Возвращает True, когда рыцаря можно убрать с экрана."""
        self.animation_time += delta_time
        if self.animation_time >= ENEMY_DEATH_DURATION:
            return True
        progress = self.animation_time / ENEMY_DEATH_DURATION
        self.update_texture("death", int(progress * DEATH_FRAMES))
        # На последнем кадре плавно доводим прозрачность до полной.
        self.alpha = round(255 * min(1, DEATH_FRAMES * (1 - progress)))
        return False

    # Рисует текущий кадр рыцаря с учётом его прозрачности.
    def draw_body(self):
        rect = arcade.rect.XYWH(*self.position, self.width, self.height)
        arcade.draw_texture_rect(self.texture, rect, alpha=self.alpha)

    # Подставляет текстуру для действия, направления и номера кадра.
    def update_texture(self, action, frame):
        side = "right" if self.facing > 0 else "left"
        self.texture = self.frames[side, action][frame]

    # Возвращает границы тела рыцаря для проверки ударов героя.
    def collision_bounds(self):
        return arcade.rect.LBWH(
            self.center_x - self.body_width / 2,
            self.platform_top,
            self.body_width,
            self.body_height,
        )

    # Вычисляет прямоугольную зону удара перед рыцарем.
    def attack_bounds(self):
        body = self.collision_bounds()
        reach = self.body_width * ENEMY_ATTACK_RANGE
        left = body.right if self.facing > 0 else body.left - reach
        return arcade.rect.LBWH(left, body.bottom, reach, self.body_height)

    # Проверяет, находится ли герой перед рыцарем в пределах удара.
    def in_strike_range(self, player):
        bounds = self.attack_bounds()
        (left, top), (right, bottom) = player.hitbox.get_coords()
        if bottom >= bounds.top or top <= bounds.bottom:
            return False
        if self.facing > 0:
            return player.coord[0] >= self.center_x and left <= bounds.right
        return player.coord[0] <= self.center_x and right >= bounds.left
