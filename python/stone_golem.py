from functools import cache

import arcade

from dir_path import ASSETS
from enemy import ENEMY_DEATH_DURATION, ENEMY_HEIGHT, ENEMY_WIDTH, RuinKnight
from settings import enemy_settings


FRAME_COUNT = 16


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
        self.loop_action = None

    # Загружает кадры один раз и отражает их для движения влево.
    @staticmethod
    @cache
    def get_frames():
        frames = {}
        for action in ("idle", "walk", "punch", "slam", "death"):
            right = [
                arcade.load_texture(f"{ASSETS}/stone_golem/{action}/{i:02d}.png")
                for i in range(1, FRAME_COUNT + 1)
            ]
            frames["right", action] = right
            frames["left", action] = [frame.flip_left_right() for frame in right]
        return frames

    # Повторяет цикл шага или дыхания с учётом времени между кадрами.
    def animate_loop(self, action, delta_time):
        if self.loop_action != action:
            self.loop_action = action
            self.animation_time = 0.0
        self.animation_time += delta_time
        cycle = 1.6 if action == "idle" else 1.2
        frame = int(self.animation_time / cycle * FRAME_COUNT) % FRAME_COUNT
        self.update_texture(action, frame)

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
                self.loop_action = None
                self.update_texture(self.attack_kind, 0)
                return False
            if gap <= 0:
                self.animate_loop("idle", delta_time)
                return False
            step = min(self.patrol_speed * delta_time, gap)
        else:
            step = self.patrol_speed * delta_time

        self.center_x += self.facing * step
        if self.center_x >= self.right_limit:
            self.center_x, self.facing = self.right_limit, -1
        elif self.center_x <= self.left_limit:
            self.center_x, self.facing = self.left_limit, 1
        self.animate_loop("walk", delta_time)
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
        else:
            self.update_texture(self.attack_kind, self.attack_frame())
        return hit

    # Кадры 1–8 показывают замах, 9–10 разгон, 11 — попадание.
    def attack_frame(self):
        time = self.attack_time
        if time < self.windup:
            return int(8 * time / self.windup)
        if time < self.hit_time:
            return 8 + int(2 * (time - self.windup) / (self.hit_time - self.windup))
        recovery = self.windup + self.duration - self.hit_time
        progress = (time - self.hit_time) / recovery
        return min(FRAME_COUNT - 1, 10 + int(6 * progress))

    # Проигрывает разрушение тела и плавно скрывает последние обломки.
    def advance_death(self, delta_time):
        self.animation_time += delta_time
        if self.animation_time >= ENEMY_DEATH_DURATION:
            return True
        progress = self.animation_time / ENEMY_DEATH_DURATION
        self.update_texture("death", int(progress * FRAME_COUNT))
        self.alpha = round(255 * min(1, 4 * (1 - progress)))
        return False

    # Волна идёт от передней грани голема до края его платформы.
    def attack_bounds(self):
        if self.attack_kind == "punch":
            return super().attack_bounds()
        body = self.collision_bounds()
        if self.facing > 0:
            left, right = body.right, self.platform_right
        else:
            left, right = self.platform_left, body.left
        return arcade.rect.LRBT(left, right, body.bottom, body.top)

    # Волна задевает только героя, стоящего в подсвеченной зоне.
    def in_strike_range(self, player):
        if self.attack_kind == "punch":
            return super().in_strike_range(player)
        if not self.player_on_platform(player):
            return False
        bounds = self.attack_bounds()
        (left, _), (right, _) = player.hitbox.get_coords()
        return max(left, bounds.left) < min(right, bounds.right)

    # Под ногами голема на всех кадрах четыре прозрачных пикселя.
    def draw_body(self):
        bottom = self.platform_top - 4 * self.height / self.texture.height
        rect = arcade.rect.LBWH(
            self.center_x - self.width / 2, bottom, self.width, self.height
        )
        arcade.draw_texture_rect(self.texture, rect, alpha=self.alpha)
