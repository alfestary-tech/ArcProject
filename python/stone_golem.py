from functools import cache

import arcade

from dir_path import ASSETS
from settings import enemy_settings
from enemy import DEATH_FRAMES, ENEMY_HEIGHT, ENEMY_WIDTH, RuinKnight


class StoneGolem(RuinKnight):
    """Бьёт кулаком вблизи и сотрясает платформу на расстоянии."""

    display_name = "Голем"
    max_hp = enemy_settings["golem_max_hp"]
    body_width = ENEMY_WIDTH * enemy_settings["golem_size_ratio"]
    body_height = ENEMY_HEIGHT * enemy_settings["golem_size_ratio"]
    sprite_height = 62  # Высота фигуры без прозрачных полей.
    windup = enemy_settings["golem_windup"]
    duration = enemy_settings["golem_attack_duration"]
    hit_time = windup + duration * 0.35

    # Задаёт скорость патруля и начальный тип удара.
    def __init__(self, platform, patrol_speed=38):
        super().__init__(platform, patrol_speed)
        self.attack_kind = "slam"

    # Загружает пять поз для каждого направления один раз.
    @staticmethod
    @cache
    def get_frames():
        frames = {}
        names = {"idle": 0, "walk": 1, "windup": 2, "slam": 3, "punch": 4}
        for side in ("right", "left"):
            suffix = "_left" if side == "left" else ""
            for action, number in names.items():
                texture = arcade.load_texture(
                    f"{ASSETS}/stone_golem/{number:02d}{suffix}.png"
                )
                frames[side, action] = [texture]
            frames[side, "death"] = [frames[side, "idle"][0]] * DEATH_FRAMES
        return frames

    # Выбирает между патрулём, преследованием и подготовкой удара.
    def update(self, delta_time=1 / 60, player=None):
        self.cooldown = max(0.0, self.cooldown - delta_time)
        if self.attack_time is not None:
            return self.advance_attack(delta_time, player)

        if player is not None and self.player_on_platform(player):
            dx = player.coord[0] - self.center_x
            if dx:
                self.facing = 1 if dx > 0 else -1
            gap = abs(dx) - self.body_width / 2 - player.hitbox.get_left_gran()
            if self.cooldown <= 0.000001:
                self.attack_kind = "punch" if gap <= self.body_width * 0.28 else "slam"
                self.attack_time = 0.0
                self.cooldown = enemy_settings["golem_attack_cooldown"]
                self.update_texture("windup", 0)
                return False
            if gap <= 0:
                self.update_texture("idle", 0)
                return False
            step = min(self.patrol_speed * delta_time, gap)
        else:
            step = self.patrol_speed * delta_time

        self.center_x += self.facing * step
        if self.center_x >= self.right_limit:
            self.center_x, self.facing = self.right_limit, -1
        elif self.center_x <= self.left_limit:
            self.center_x, self.facing = self.left_limit, 1
        self.update_texture("walk", 0)
        return False

    # Проверяет попадание один раз и меняет позу после замаха.
    def advance_attack(self, delta_time, player):
        previous = self.attack_time
        self.attack_time += delta_time
        hit = (
            previous < self.hit_time <= self.attack_time
            and player is not None
            and self.in_strike_range(player)
        )
        if self.attack_time >= self.windup + self.duration:
            self.attack_time = None
            self.update_texture("idle", 0)
        elif self.attack_time >= self.windup:
            self.update_texture(self.attack_kind, 0)
        return hit

    # Отсекает часть ударной волны за краями платформы.
    def attack_bounds(self):
        if self.attack_kind == "punch":
            return super().attack_bounds()
        radius = enemy_settings["golem_slam_range"]
        return arcade.rect.LRBT(
            max(self.platform_left, self.center_x - radius),
            min(self.platform_right, self.center_x + radius),
            self.platform_top,
            self.platform_top + self.body_height,
        )

    # От удара по земле можно уклониться прыжком или выйти за радиус.
    def in_strike_range(self, player):
        if self.attack_kind == "punch":
            return super().in_strike_range(player)
        return (
            self.player_on_platform(player)
            and abs(player.coord[0] - self.center_x)
            <= enemy_settings["golem_slam_range"]
        )

    # Под ногами голема на всех кадрах три прозрачных пикселя.
    def draw_body(self):
        bottom = self.platform_top - 3 * self.height / self.texture.height
        rect = arcade.rect.LBWH(
            self.center_x - self.width / 2, bottom, self.width, self.height
        )
        arcade.draw_texture_rect(self.texture, rect, alpha=self.alpha)
